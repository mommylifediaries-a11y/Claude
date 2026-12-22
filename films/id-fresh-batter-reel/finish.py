"""Finishing pass on a full render of the reel (any size): the sharpening that was approved on the previews, the
studio-cleaned voice, colour labels, and a size cap so the 4K file stays under 100 MB.

usage: [PRESET=slow CRF=17] python3 finish.py render.mp4 voice_mix.wav out.mp4 [maxrate, default 10M; 'none' = no cap]

- Swirl with the orange ring (frames 1273-1300): luma sharpen, fading out over the last 9 frames, captions left alone.
- Mould pour, sunflower corn (851-976) and idli torn (1073-1115): mild luma unsharp.
- voice_mix.wav: the voice with light hiss removal (DeepFilterNet, 12 dB limit, real sounds put back), gentle studio
  EQ/compression, mixed with the natural sounds and limited (see review-v33.md, v33g).
"""
import os, sys, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import colorsafe  # accurate BT.709 both ways

src, wav, out = sys.argv[1:4]
maxrate = sys.argv[4] if len(sys.argv) > 4 else '10M'
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(','))
k = h / 1920                                     # previews were tuned at 1920 high
SWIRL = range(1201, 1220)                            # v40: the swirl with the orange ring
SOFT = [range(811, 1029), range(1541, 1586)]          # v40: mould pour + corn + sunflower, idli torn open
if os.environ.get('SWIRL_F'): SWIRL = range(*[int(x) for x in os.environ['SWIRL_F'].split('-')])   # v38: frames move with the edit
if os.environ.get('SOFT_F'): SOFT = [range(*[int(x) for x in r.split('-')]) for r in os.environ['SOFT_F'].split(',')]
cap = np.ones((h, w), np.float32); cap[int(h * 0.84):int(h * 0.92)] = 0; cap = cv2.GaussianBlur(cap, (0, 0), 8 * k)


def core(d, t=3.0):
    # v44 (her note: no grain in any shot): fine noise (detail smaller than t levels) is not sharpened, only real edges
    return d * np.clip((np.abs(d) - t) / t, 0, 1)


def swirl(a, i):
    s = 1.0 if i < 1292 else max(0.0, 1 - (i - 1291) / 9)
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
    Ls = L + s * (0.7 * core(L - cv2.GaussianBlur(L, (0, 0), 1.6 * k)) + 0.25 * (L - cv2.GaussianBlur(L, (0, 0), 6 * k)))
    lab[..., 0] = np.clip(L * (1 - cap) + Ls * cap, 0, 255)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)


def soft(a):                                     # same as ffmpeg unsharp=5:5:0.75 at 1920, luma only
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
    lab[..., 0] = np.clip(L + 0.75 * core(L - cv2.GaussianBlur(L, (0, 0), 1.0 * k)), 0, 255)
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)


dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30',
                        '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'slow'),
                        '-crf', os.environ.get('CRF', '17'), *([] if maxrate == 'none' else ['-maxrate', maxrate, '-bufsize', '20M']), '-pix_fmt', 'yuv420p',
                        '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                        '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
i = 0
while True:
    buf = dec.stdout.read(w * h * 3)
    if len(buf) < w * h * 3: break
    if i in SWIRL or any(i in r for r in SOFT):
        a = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        buf = (swirl(a, i) if i in SWIRL else soft(a)).tobytes()
    enc.stdin.write(buf); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print('frames', i, file=sys.stderr)
