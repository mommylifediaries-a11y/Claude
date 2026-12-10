"""The cut line 'Mamma, I understand your concern' (our timeline 2.80-5.56) as its own short, edited like the reel:
her colour look, Mummy ji's outfit calmed to the same tan-brown, running English captions, original voice.
Usage: CAPTIONS=1 GRADED=<graded video> python cutline.py W H out.mp4 [ds lift]"""
import sys, subprocess, numpy as np
import edit as E
W, H, dst = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
E.W, E.H = W, H
if len(sys.argv) > 5: E.TONE_EDGE, E.TONE_EDGE_K = [(-2, 0)], (float(sys.argv[4]), float(sys.argv[5]))
E.TONE_T = -1
T0, T1 = 2.80, 5.56
E.her_time = lambda t: t + 100   # its own captions (not the reel's timeline)
E.CAPS = [(102.86, 103.92, 'Mom, I understand'), (103.92, 105.56, 'your concern, but…')]
r = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(T0 - .5), '-i', E.GRADED, '-t', str(T1 - T0 + 1), '-vf', f'scale={W}:{H}',
                      '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
sz = W * H * 3; G = []
while True:
    b = r.stdout.read(sz)
    if len(b) < sz: break
    G.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '25', '-i', '-',
                       '-ss', str(T0), '-t', str(T1 - T0), '-i', E.GRADED, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16',
                       '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', dst], stdin=subprocess.PIPE)
E._TO_PREV = None
for k in range(int(round((T1 - T0) * 25))):
    s = T0 + k / 25
    j = min(len(G) - 1, int(round((s - (T0 - .5)) * E.FPS)))
    wr.stdin.write(E.frame(G[j].copy(), s).tobytes())
wr.stdin.close(); wr.wait(); print('wrote', dst)
