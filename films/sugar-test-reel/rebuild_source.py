"""Her note (23 Dec): Gagan's shots looked blurred / low quality. The working copy is rebuilt from her 4K original
(2160x3848 HEVC; the first copy was a crf-20 squeeze): every frame brought down to 1080 cleanly, and on Gagan's
close-ups (soft even in the 4K) a natural sharpen at 4K plus a light one at 1080 - no AI, so skin stays real.
Run: python rebuild_source.py 4K_FILE raw/couple-1080p.mp4"""
import sys, subprocess, time, numpy as np, cv2
GAGAN = [(24.60, 31.10), (47.70, 51.033), (64.733, 69.933), (80.10, 83.233), (92.933, 98.13)]   # his close-ups (source seconds)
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
    wr.stdin.write(g.tobytes()); n += 1
    if n % 300 == 0: print(f'{t:.0f}s  {time.time() - t0:.0f}s', flush=True)
wr.stdin.close(); wr.wait(); print('wrote', out, n)
