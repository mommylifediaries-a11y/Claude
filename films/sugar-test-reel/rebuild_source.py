"""Her note (23 Dec): Gagan's shots looked blurred / low quality. The working copy is rebuilt from her 4K original
(2160x3848 HEVC; the first copy was a crf-20 squeeze): every frame brought down to 1080 cleanly, and on Gagan's
close-ups (soft even in the 4K) a natural sharpen at 4K plus a light one at 1080 - no AI, so skin stays real.
Run: python rebuild_source.py 4K_FILE raw/couple-1080p.mp4"""
import sys, subprocess, time, json, numpy as np, cv2
import edit
edit.W, edit.H = 1080, 1924
FG = json.load(open('out/facegain.json'))   # exposure.py: steady face light per person (her note 23 Dec: the light on the faces jumps)
XR = np.clip((np.arange(1080) / 1080 - .42) / .16, 0, 1).astype(np.float32)[None, :]   # left person -> right person across the middle
def even_faces(img, n):
    gl, gr = FG[min(n, len(FG) - 1)]
    if abs(gl - 1) < .005 and abs(gr - 1) < .005: return img
    m = edit.person_mask(img)[..., 0]
    g = 1 + ((gl + (gr - gl) * XR) - 1) * m
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); lab[..., 0] = np.clip(lab[..., 0] * g, 0, 255)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)
GAGAN = []   # her note 23 Dec: the sharpening brought grain - none now, just a clean 4K-to-1080 resize
def sharp(f4k):
    b = cv2.GaussianBlur(f4k, (0, 0), 3.0); us = cv2.addWeighted(f4k, 2.0, b, -1.0, 0)
    s = cv2.resize(us, (1080, 1924), interpolation=cv2.INTER_AREA)
    return cv2.addWeighted(s, 1.4, cv2.GaussianBlur(s, (0, 0), 1.0), -.4, 0)
src, out = sys.argv[1], sys.argv[2]
rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1924', '-r', '30', '-i', '-', '-i', src,
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], stdin=subprocess.PIPE)
n = 0; t0 = time.time(); N = 2160 * 3848 * 3
while True:
    b = rd.stdout.read(N)
    if len(b) < N: break
    f = np.frombuffer(b, np.uint8).reshape(3848, 2160, 3); t = n / 30
    g = sharp(f) if any(a - .04 <= t < e for a, e in GAGAN) else cv2.resize(f, (1080, 1924), interpolation=cv2.INTER_AREA)
    wr.stdin.write(even_faces(g, n).tobytes()); n += 1
    if n % 300 == 0: print(f'{t:.0f}s  {time.time() - t0:.0f}s', flush=True)
wr.stdin.close(); wr.wait(); print('wrote', out, n)
