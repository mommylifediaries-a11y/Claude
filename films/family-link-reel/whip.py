# Whip-pan transitions (motion-blurred slide) at given cut frames, plus a whoosh peaking on each cut.
# Streams the video (any size). Usage: python whip.py <in.mp4> <out.mp4> <cut,cut,...> [outW outH]
import sys, subprocess, numpy as np, cv2
src, dst, cuts = sys.argv[1], sys.argv[2], [int(c) for c in sys.argv[3].split(',')]
W, H = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(','))
OW, OH = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (W, H)
N = 4   # frames each side of the cut
SFX = '/home/user/Claude/my-styles/reel-moves/sfx/sounds/whoosh-deep.wav'
need = {j for c in cuts for j in range(c - N, c + N)}
def frames():
    p = subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'], stdout=subprocess.PIPE)
    sz = W * H * 3
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
keep = {i: f.copy() for i, f in enumerate(frames()) if i in need}
ease = lambda p: p * p * (3 - 2 * p)
def blur(img, k):
    k = int(k) | 1
    return img if k < 3 else cv2.filter2D(img, -1, np.ones((1, k), np.float32) / k)
new = {}
for c in cuts:
    for i in range(c - N, c + N):
        p = ease((i - (c - N) + .5) / (2 * N))
        a = keep[min(i, c - 1)]; b = keep[max(i, c)]
        dx = int(round(p * W))
        new[i] = blur(np.concatenate([a, b], 1)[:, dx:dx + W], np.sin(np.pi * p) * W * .18)
vf = [] if (OW, OH) == (W, H) else ['-vf', f'scale={OW}:{OH}:flags=lanczos,unsharp=5:5:0.4']
fc = ('[2:a]volume=0.55,asplit=%d%s;' % (len(cuts), ''.join(f'[w{k}]' for k in range(len(cuts)))) +
      ''.join(f'[w{k}]adelay={int(max(0, c / 25 - .31) * 1000)}:all=1[d{k}];' for k, c in enumerate(cuts)) +
      '[1:a]' + ''.join(f'[d{k}]' for k in range(len(cuts))) + f'amix=inputs={len(cuts) + 1}:normalize=0:duration=first,alimiter=limit=0.95[a]')
vw = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,'-i',SFX,
    '-filter_complex', fc, '-map','0:v','-map','[a]', *vf, '-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k', dst], stdin=subprocess.PIPE)
for i, f in enumerate(frames()): vw.stdin.write(new.get(i, f).tobytes())
vw.stdin.close(); vw.wait(); print('wrote', dst)
