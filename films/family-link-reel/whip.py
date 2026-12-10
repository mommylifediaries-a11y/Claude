# Whip-pan transitions (motion-blurred slide) at given cut frames, plus a whoosh peaking on each cut.
import sys, subprocess, numpy as np, cv2
src, dst, cuts = sys.argv[1], sys.argv[2], [int(c) for c in sys.argv[3].split(',')]
W, H = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(','))
N = 4   # frames each side of the cut
r = subprocess.run(['ffmpeg','-loglevel','error','-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
F = np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
out = F.copy()
ease = lambda p: p*p*(3-2*p)
def blur(img, k):
    k = int(k) | 1
    if k < 3: return img
    return cv2.filter2D(img, -1, np.ones((1,k),np.float32)/k)
for c in cuts:
    A, B = F[c-1], F[c]
    for i in range(c-N, c+N):
        p = ease((i-(c-N)+.5)/(2*N))
        a = F[min(i,c-1)]; b = F[max(i,c)]
        dx = int(round(p*W))
        strip = np.concatenate([a, b], 1)          # outgoing then incoming, side by side
        fr = strip[:, dx:dx+W]
        speed = np.sin(np.pi*p)                     # fastest in the middle
        out[i] = blur(fr, speed*W*.18)
vw = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-i',src,
    '-i','/home/user/Claude/my-styles/reel-moves/sfx/sounds/whoosh-deep.wav',
    '-filter_complex', '[2:a]volume=0.55,asplit=%d%s;' % (len(cuts), ''.join(f'[w{k}]' for k in range(len(cuts)))) +
    ''.join(f'[w{k}]adelay={int(max(0,c/25-.31)*1000)}:all=1[d{k}];' for k,c in enumerate(cuts)) +
    '[1:a]' + ''.join(f'[d{k}]' for k in range(len(cuts))) + f'amix=inputs={len(cuts)+1}:normalize=0:duration=first,alimiter=limit=0.95[a]',
    '-map','0:v','-map','[a]','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',dst], stdin=subprocess.PIPE)
vw.stdin.write(out.tobytes()); vw.stdin.close(); vw.wait(); print('wrote', dst)
