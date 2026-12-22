"""Part 3 of the SugarFit reel (source 30.88-47.40 s; film 0:29.8-0:46.3). Same look as parts 1-2:
her captions (caps13), the plain SugarFit logo where 'SugarFit' is said, light leaks on the cuts.
- '1 lakh' counts up in the caption.
- the real award photo (raw/award-photo-x4.jpg) pops in above their heads on 'awarded', and on 'JP Nadda ji' the photo pushes in to him.
Run: python v14c.py still t... | python v14c.py render 30.88 47.40 sugarfit-v14-part3.mp4"""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import edit, caps12, caps13, v14a, v14b
from gfx import W, H, clamp, easeOut, easeIn, backOut
FPS = 30
LEAKS = {31.10: (1, .1), 38.30: (0, 0)}      # the same soft light leak as on the cuts in part 1

# ---------- SugarFit logo, plain (her note: no animation, no purple wall) ----------
LOGO_T = (37.10, 37.95)
_L = {}
def logo(o, t):
    """Avni's head fills the top centre in this shot, so the logo sits a little smaller on the clear wall at the top left"""
    if not LOGO_T[0] <= t < LOGO_T[1]: return
    if not _L:
        k = np.zeros((H, W, 3), np.float32); w = np.full((H, W, 3), 255, np.float32)
        v14a.logo_top(k, 10.0, 8.0, 20.0); v14a.logo_top(w, 10.0, 8.0, 20.0)
        a = np.clip(1 - (w - k).mean(2, keepdims=True) / 255, 0, 1); c = np.where(a > 1e-3, k / np.maximum(a, 1e-3), 0)
        sc, cx, cy = .62, W * .27, H * .135
        M = np.float32([[sc, 0, cx - sc * W * .5], [0, sc, cy - sc * H * .19]])
        _L['c'] = cv2.warpAffine(c, M, (W, H)); _L['a'] = cv2.warpAffine(a, M, (W, H))[..., None]
    a = _L['a'] * clamp((t - LOGO_T[0]) / .08)
    o[:] = o * (1 - a) + _L['c'] * a

# ---------- the award photo ----------
PH0, PH1, NADDA = 39.64, 47.30, 45.14
_P = {}
def photo_img():
    if not _P:
        im = Image.open('raw/award-photo-x4.jpg').convert('RGB'); pw = int(W * .52); ph = int(pw * im.height / im.width)
        _P['src'] = np.asarray(im.resize((pw * 2, ph * 2), Image.LANCZOS))[..., ::-1].astype(np.float32); _P['size'] = (pw, ph)
    return _P
def award(o, t):
    if not PH0 <= t < PH1: return
    P = photo_img(); pw, ph = P['size']; src = P['src']
    # inside the frame: a slow drift, then a push to JP Nadda (right, ~.78 x .36 of the photo) on his name
    kz = easeOut(clamp((t - NADDA) / .45)); z = 1.02 + .02 * clamp((t - PH0) / 5) + .55 * kz
    fx, fy = .5 + (.78 - .5) * kz, .5 + (.36 - .5) * kz
    sw, sh = src.shape[1] / z, src.shape[0] / z; x0 = np.clip(fx * src.shape[1] - sw / 2, 0, src.shape[1] - sw); y0 = np.clip(fy * src.shape[0] - sh / 2, 0, src.shape[0] - sh)
    inner = cv2.resize(src[int(y0):int(y0 + sh), int(x0):int(x0 + sw)], (pw, ph), interpolation=cv2.INTER_AREA)
    b = 14; card = np.full((ph + 2 * b, pw + 2 * b, 3), 252, np.float32); card[b:b + ph, b:b + pw] = inner   # a photo print's white edge
    ch, cw = card.shape[:2]
    k = clamp((t - PH0) / .35); ko = easeIn(clamp((t - (PH1 - .25)) / .25))
    sc = (.55 + .45 * backOut(k, 1.6)) * (1 - .1 * ko); rot = -3 + 1.5 * easeOut(k)
    cx, cy = W * .5, H * .125 + ch / 2 + H * .02 * ko
    R = cv2.getRotationMatrix2D((cw / 2, ch / 2), rot, sc); R[0, 2] += cx - cw / 2; R[1, 2] += cy - ch / 2
    alpha = np.ones((ch, cw), np.float32)
    A = cv2.warpAffine(alpha, R, (W, H)) * clamp(k / .25) * (1 - ko); C = cv2.warpAffine(card, R, (W, H))
    S = cv2.GaussianBlur(np.roll(A, (16, 6), (0, 1)), (0, 0), 16) * .35
    o[:] = o * (1 - S[..., None]) + np.float32([40, 20, 30]) * S[..., None]
    o[:] = o * (1 - A[..., None]) + C * A[..., None]

def frame(img, t):
    img = edit.push(img, t)
    o = img.astype(np.float32)
    award(o, t)
    logo(o, t)
    if not LOGO_T[0] <= t < LOGO_T[1]: caps13.draw(o, t)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    return out

SFX = [('whoosh-quick', 31.0, .3), ('pop', 33.6, .25), ('pop', 37.12, .3), ('whoosh-quick', 38.2, .3),
       ('pop-bubble', 39.66, .45), ('whoosh-short', 45.1, .3), ('whoosh-quick', 47.12, .25)]

def render(a, b, dst):
    vid = 'out/v14c-video.mp4'
    rd = edit.src_frames('raw/couple-1080p.mp4', a)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    for i in range(int(round((b - a) * FPS))):
        fr = rd.stdout.read(W * H * 3)
        if len(fr) < W * H * 3: break
        wr.stdin.write(frame(np.frombuffer(fr, np.uint8).reshape(H, W, 3).copy(), a + i / FPS).tobytes())
        if i % 60 == 0: print(f'{a + i / FPS:.1f}s', flush=True)
    wr.stdin.close(); wr.wait(); rd.kill()
    v14a.SFX = SFX; v14a.mix_audio(a, b, vid, dst)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        outs = []
        for t in map(float, sys.argv[2:]):
            p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
            outs.append(cv2.resize(frame(fr, t), (360, 640)))
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14c.jpg', np.hstack(outs))
    else:
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
