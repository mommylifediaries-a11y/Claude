"""Put worked-on frames back into the reel: frames first..last of reel.mp4 are replaced by dir/%03d.png (numbered
from 0 at `first`); everything else, and the sound, is kept as it is.

usage: python3 splice_frames.py reel.mp4 dir first last out.mp4 [crf]
"""
import sys, subprocess, numpy as np, cv2

src, d, first, last, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
crf = sys.argv[6] if len(sys.argv) > 6 else '16'
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(','))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30',
                        '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', crf, '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out],
                       stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(w * h * 3)
    if len(buf) < w * h * 3: break
    if first <= i <= last:
        f = cv2.imread(f'{d}/{i - first:03d}.png')
        if f is not None and f.shape[:2] == (h, w): buf = f.tobytes()
    enc.stdin.write(buf); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print('frames', i, file=sys.stderr)
