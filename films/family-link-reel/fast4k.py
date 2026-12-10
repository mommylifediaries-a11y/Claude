# Reuse the finished 1080p (original outfit): calm the outfit per frame, take the Google-title frames from a fresh render.
import sys, subprocess, numpy as np
sys.path.insert(0, '/home/user/Claude/films/family-link-reel')
import edit as E
S = '/tmp/claude-0/s/069041852599/scratchpad'
W, H = 1080, 1920; sz = W * H * 3
src = 'family-link-captions-1080p-original-outfit.mp4'
def frames(p):
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while True:
        b = pr.stdout.read(sz)
        if len(b) < sz: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
T0, T1 = 32.20, 34.90   # the title's frames come whole from the patch render (it starts at TEST_FROM=31.8 for warm-up)
patch = {}
for k, f in enumerate(frames(S + '/k4/title.mp4')):
    i = int(round(31.80 * 25)) + k
    if T0 <= i / 25 <= T1: patch[i] = f.copy()
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '25', '-i', '-',
                       '-i', S + '/dl2/v.bin', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast',
                       '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', S + '/k4/base1080.mp4'], stdin=subprocess.PIPE)
for i, f in enumerate(frames(src)):
    t = i / 25
    if i in patch: out = patch[i]
    else: E.TONE_T = t; out = E.tone_outfit(f)
    wr.stdin.write(out.tobytes())
wr.stdin.close(); wr.wait(); print('patched frames', len(patch))
