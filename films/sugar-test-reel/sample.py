"""Render a short low-res sample of one stretch, e.g. option C:  ORBIT=C python sample.py 63.8 70.3 out/sample-C.mp4"""
import sys, subprocess, numpy as np
import edit
t0, t1, dst = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
W, H, FPS = edit.W, edit.H, edit.FPS
rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', 'raw/couple-1080p.mp4', '-vf', f'scale={W}:-2,crop={W}:{H}',
                       '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-ss', str(t0), '-t', str(t1 - t0), '-i', 'raw/couple-1080p.mp4', '-map', '0:v', '-map', '1:a', '-vf', 'scale=540:-2',
                       '-c:v', 'libx264', '-crf', '26', '-preset', 'fast', '-c:a', 'aac', '-shortest', dst], stdin=subprocess.PIPE)
n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    wr.stdin.write(edit.frame(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(), t0 + n / FPS).tobytes()); n += 1
wr.stdin.close(); wr.wait(); print('wrote', dst)
