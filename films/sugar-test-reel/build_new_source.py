"""Her note (23 Dec): use the shots of the new 4K file (her Drive, 2158x3840, 107.7 s) in the same edit.
It is the same shoot at natural speed; the first file was it sped up 1.1x (checked frame by frame: same framing,
new frame = 1.1 x old frame - 4.8, everywhere). So every old frame i takes new frame round(1.1 i - 4.8): the edit,
captions, effects and her cleaned voice all stay exactly in sync. Writes the 1080 working copy and a 4K copy.
Run: python build_new_source.py NEW.mp4 OLD.mp4 raw/couple-1080p.mp4 OUT_4K.mp4"""
import sys, subprocess, numpy as np, cv2
new, old, out1, out4 = sys.argv[1:5]
NW, NH = 2158, 3840; N = 2943
rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', new, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
def enc(dst, w, h, crf):
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-i', old,
                             '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], stdin=subprocess.PIPE)
w1, w4 = enc(out1, 1080, 1924, 17), enc(out4, 2160, 3848, 14)
cur, k, frame = -1, 0, None; B = NW * NH * 3
for i in range(N):
    j = max(0, int(round(1.1 * i - 4.8)))
    while cur < j:
        b = rd.stdout.read(B)
        if len(b) < B: break
        frame = np.frombuffer(b, np.uint8).reshape(NH, NW, 3); cur += 1
    w4.stdin.write(cv2.resize(frame, (2160, 3848), interpolation=cv2.INTER_LINEAR).tobytes())
    w1.stdin.write(cv2.resize(frame, (1080, 1924), interpolation=cv2.INTER_AREA).tobytes())
    if i % 300 == 0: print(i, j, flush=True)
for w in (w1, w4): w.stdin.close(); w.wait()
rd.kill(); print('wrote', out1, out4)
