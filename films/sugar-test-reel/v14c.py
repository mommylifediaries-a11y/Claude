"""Part 3 of the SugarFit reel (source 30.88-47.40 s; film 0:29.8-0:46.3), built on her reference reels (R21-R25) and the
moves she picked (6 app icon by the head, 10 photo beside them, 14 the wall turns into a graphic), a change every 2-3 s:
 31.10 cut  snap punch-in on 'But Gagan,' (like 'Seriously?' in part 2, without the flash), released on 'Riya'
 33.6      'the wall fills with people': lilac people-dots pop in behind Avni in a wave from her head (dot reveal, R15/R22),
           with '1 lakh' counting up in the caption
 35.6      'health transform': the dots turn from grey to SugarFit purple in a sweep (the transformation)
 37.1      'with SugarFit': the SugarFit app tile pops by her head with the name (R21/R25 3D logo tile, her move 6)
 38.30 cut 'Aur toh aur': a quick black-and-white beat, then a lilac colour wipe brings the colour back (R25)
 39.6      'awarded': the real award photo pops in as a polaroid with a handwritten label (R23), above their heads
 40.5      'HealthVerse': a hand-drawn lilac underline draws under the label
 45.1      'JP Nadda ji': the photo pushes in to him
 46.1      'presented the award': a 3D gold trophy turns beside the photo (blender/trophy.py)
 47.1      both lift away together
Run: python v14c.py still t... | python v14c.py render 30.88 47.40 sugarfit-v14-part3.mp4"""
import subprocess, sys, math, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit, caps12, caps13, v14a
from gfx import W, H, clamp, easeOut, easeIn, backOut, project, paste
from themefx import behind, rgba, cached
FPS = 30
LEAKS = {31.10: (1, .1), 38.30: (0, 0)}      # the same soft light leak as on the cuts in part 1
MID = (150, 110, 235); LIL = (200, 176, 255); INK = (70, 40, 140)

# ---------- 31.10: snap punch-in on 'But Gagan,' ----------
def punch(img, t):
    u = t - 31.10
    if not 0 <= u < 1.25: return img
    z = 1 + .12 * easeOut(clamp(u / .12)) - .12 * easeOut(clamp((u - .85) / .4))
    cx, cy = W * .58, H * .28
    M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- 33.6-37.1: her two real before/after people (raw/before-after) as photo prints beside Avni ----------
D0, DT, D1 = 33.60, 35.55, 37.08
def _serif(n):
    fo = ImageFont.truetype('fonts/PlayfairDisplay-Italic.ttf', int(n)); fo.set_variation_by_axes([900]); return fo   # the captions' key-word font
def _print(path, label, TW=300, TH=370):
    import themefx
    ph = themefx._fit(path, TW, TH); b, bb = 14, 74
    im = Image.new('RGB', (TW + 2 * b, TH + b + bb), (253, 252, 250)); im.paste(ph, (b, b)); d = ImageDraw.Draw(im)
    d.text((im.width / 2, TH + b + bb * .5), label, font=_serif(44), fill=INK if label == 'Before' else MID, anchor='mm')
    return np.asarray(im)[..., ::-1].astype(np.float32)
CARDS = [('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg', .22, .265, -4, 0.0),
         ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg', .27, .58, 4, .25)]
def before_after(o, t, base):
    if not D0 <= t < D1: return
    ko = easeIn(clamp((t - (D1 - .25)) / .25))
    def draw(L):
        for b, a, cx, cy, rot, dl in CARDS:
            k = clamp((t - D0 - dl) / .35)
            if k <= 0: continue
            f = clamp((t - DT - dl) / .4); ry = 180 * (f * f * (3 - 2 * f))               # 'transform': the print flips over to the after
            img = cached(('ba', a if ry > 90 else b), lambda: _print(a if ry > 90 else b, 'After' if ry > 90 else 'Before'))
            h, w = img.shape[:2]; sc = (.5 + .5 * backOut(k, 1.7)) * 1.2 * (1 - .1 * ko)
            M = project(w, h, W * cx, H * cy - H * .1 * ko, ry=(ry if ry <= 90 else ry - 180), rz=rot, sc=sc)
            paste(L, img, np.ones((h, w), np.float32), M, clamp(k / .25) * (1 - ko), shadow=.35)
    draw(o)   # her note: in front and clear, on the left beside her, never hidden behind her

# ---------- 37.1: the SugarFit app tile pops by her head ----------
LOGO_T = (37.10, 37.98)
def logo(o, t):
    if not LOGO_T[0] <= t < LOGO_T[1]: return
    (irgb, ia), (nrgb, na), cut, lh = v14a.logo_parts()
    def tile():
        s = 210; im = Image.new('RGBA', (s, s)); ImageDraw.Draw(im).rounded_rectangle((0, 0, s - 1, s - 1), 48, fill=(255, 255, 255, 255))
        t_ = np.asarray(im).astype(np.float32); rgb = t_[..., 2::-1].copy(); a = t_[..., 3] / 255
        f = 140 / max(ia.shape); ic = cv2.resize(irgb, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); ica = cv2.resize(ia, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); h, w = ica.shape
        y0, x0 = (s - h) // 2, (s - w) // 2; A = ica[..., None]
        rgb[y0:y0 + h, x0:x0 + w] = rgb[y0:y0 + h, x0:x0 + w] * (1 - A) + ic * A
        return rgb, a
    trgb, ta = cached('sftile', tile)
    u = t - LOGO_T[0]; k = clamp(u / .28); ko = easeIn(clamp((t - (LOGO_T[1] - .18)) / .18))
    cx, cy = W * .19, H * .15
    M = project(ta.shape[1], ta.shape[0], cx, cy - H * .03 * (1 - easeOut(k)), rx=8, ry=-25 * (1 - easeOut(k)) + 12, rz=-4, sc=(.5 + .5 * backOut(k, 1.8)) * (1 - .2 * ko))
    paste(o, trgb, ta, M, clamp(u / .08) * (1 - ko), shadow=.3)
    kn = clamp((u - .12) / .25)
    if kn > 0:
        M2 = project(na.shape[1], na.shape[0], cx, cy + 150 + 20 * (1 - easeOut(kn)), sc=.5)   # the name under the tile, clear of her hair
        paste(o, nrgb, na, M2, kn * (1 - ko))

# ---------- 38.30: black-and-white beat, then a lilac wipe brings the colour back ----------
BW0, BW1 = 38.30, 38.86
def bw_wipe(img, t):
    if not BW0 <= t < BW1: return img
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32)
    k = easeOut(clamp((t - (BW0 + .3)) / .26)); edge = k * (W + 300) - 150
    xs = np.arange(W, dtype=np.float32)[None, :, None]
    m = np.clip((edge - xs) / 120, 0, 1)                                  # left of the edge: colour back
    band = np.exp(-((xs - edge) / 190) ** 2) * .32 * (0 < k < 1)           # a lilac glow on the wipe's edge
    out = g * (1 - m) + img.astype(np.float32) * m
    out = out * (1 - band) + np.float32([255, 190, 215]) * band
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------- 39.6-47.3: the award polaroid, the underline, the push to JP Nadda, the trophy ----------
PH0, PH1, NADDA, UL, TR0 = 39.64, 47.30, 45.14, 40.50, 46.14
_P = {}
def _hand(n):
    fo = ImageFont.truetype('fonts/Caveat.ttf', int(n))
    try: fo.set_variation_by_axes([700])
    except Exception: pass
    return fo
def photo_img():
    if not _P:
        im = Image.open('raw/award-photo-x4.jpg').convert('RGB'); pw = int(W * .64); ph = int(pw * im.height / im.width)
        _P['src'] = np.asarray(im.resize((pw * 2, ph * 2), Image.LANCZOS))[..., ::-1].astype(np.float32); _P['size'] = (pw, ph)
        b, bb = 16, 78; card = Image.new('RGB', (pw + 2 * b, ph + b + bb), (253, 252, 250)); d = ImageDraw.Draw(card)
        d.text((card.width / 2, ph + b + bb * .5), 'HealthVerse Awards 2026', font=_serif(54), fill=INK, anchor='mm')
        _P['card'] = np.asarray(card)[..., ::-1].astype(np.float32); _P['b'] = b
        lw = _serif(54).getlength('HealthVerse Awards 2026'); _P['ul'] = (card.width / 2 - lw / 2, card.width / 2 + lw / 2, ph + b + bb * .5 + 28)
    return _P
def _trophy(t):
    fs = sorted(glob.glob('out/trophy/trophy_*.png'))
    if not fs: return None
    f = fs[int((t - TR0) * 15) % len(fs)]
    return cached(('tr', f), lambda: rgba(Image.open(f).convert('RGBA')))
def award(o, t, base):
    if not PH0 <= t < PH1: return
    P = photo_img(); pw, ph = P['size']; src = P['src']; b = P['b']
    kz = easeOut(clamp((t - NADDA) / .45)); z = 1.02 + .02 * clamp((t - PH0) / 5) + .55 * kz
    fx, fy = .5 + (.78 - .5) * kz, .5 + (.36 - .5) * kz
    sw, sh = src.shape[1] / z, src.shape[0] / z; x0 = np.clip(fx * src.shape[1] - sw / 2, 0, src.shape[1] - sw); y0 = np.clip(fy * src.shape[0] - sh / 2, 0, src.shape[0] - sh)
    card = P['card'].copy(); card[b:b + ph, b:b + pw] = cv2.resize(src[int(y0):int(y0 + sh), int(x0):int(x0 + sw)], (pw, ph), interpolation=cv2.INTER_AREA)
    ku = easeOut(clamp((t - UL) / .4))                                     # the hand-drawn underline
    if ku > 0:
        u0, u1, uy = P['ul']; xs = np.linspace(u0, u0 + (u1 - u0) * ku, 60); ys = uy + 4 * np.sin(xs / 37)
        cv2.polylines(card, [np.int32(np.stack([xs, ys], 1))], False, MID[::-1], 6, cv2.LINE_AA)
    ch, cw = card.shape[:2]
    k = clamp((t - PH0) / .35); ko = easeIn(clamp((t - (PH1 - .25)) / .25))
    sc = (.5 + .5 * backOut(k, 1.7)); rot = -4 + 1.5 * easeOut(k)
    cx, cy = W * .54, H * .115 + ch / 2 - H * .12 * ko
    R = cv2.getRotationMatrix2D((cw / 2, ch / 2), rot, sc); R[0, 2] += cx - cw / 2; R[1, 2] += cy - ch / 2
    A = cv2.warpAffine(np.ones((ch, cw), np.float32), R, (W, H)) * clamp(k / .25) * (1 - ko); C = cv2.warpAffine(card, R, (W, H))
    S = cv2.GaussianBlur(np.roll(A, (16, 6), (0, 1)), (0, 0), 16) * .35
    def lay(L):
        L[:] = L * (1 - S[..., None]) + np.float32([40, 20, 30]) * S[..., None]
        L[:] = L * (1 - A[..., None]) + C * A[..., None]
    behind(o, base, edit.person_mask, lay)
    tr = _trophy(t) if t >= TR0 else None
    if tr is not None:
        trgb, ta = tr; kt = clamp((t - TR0) / .3)
        M = project(ta.shape[1], ta.shape[0], W * .17, H * .3 - H * .12 * ko + H * .02 * (1 - easeOut(kt)), sc=.75 * (.4 + .6 * backOut(kt, 1.8)))
        paste(o, trgb, ta, M, clamp(kt / .2) * (1 - ko), shadow=.25)

def frame(img, t):
    img = punch(edit.push(img, t), t); base = img
    o = img.astype(np.float32)
    before_after(o, t, base)
    award(o, t, base)
    caps13.draw(o, t)   # her note: 'with SugarFit' written in the captions, no logo tile
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    return out

SFX = [('impact-bass-1', 31.10, .35), ('pop', 33.62, .35), ('pop', 33.87, .3), ('whoosh-short', 35.5, .3), ('chime', 35.85, .3),
       ('pop-bubble', 37.12, .4), ('whoosh-quick', 38.2, .3), ('pop', 39.66, .4), ('click-soft', 40.5, .3),
       ('whoosh-short', 45.1, .3), ('chime', 46.16, .3), ('whoosh-quick', 47.1, .3)]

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
