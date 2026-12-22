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
LEAKS = {31.10: (1, .1)}      # the same soft light leak as on the cuts in part 1
MID = (150, 110, 235); LIL = (200, 176, 255); INK = (70, 40, 140)

# ---------- 31.10: snap punch-in on 'But Gagan,' ----------
def punch(img, t):
    u = t - 31.10
    if not 0 <= u < 1.25: return img
    z = 1 + .12 * easeOut(clamp(u / .12)) - .12 * easeOut(clamp((u - .85) / .4))
    cx, cy = W * .58, H * .28
    M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------- 33.6-37.1: the wall fills with people, then they transform ----------
D0, DT, D1 = 33.60, 35.55, 37.08
def _person(r, bg, fg):
    q = 4; s = int(r * 2 * q); im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=bg + (255,))
    d.ellipse((s * .36, s * .2, s * .64, s * .48), fill=fg + (255,))                    # head
    d.pieslice((s * .2, s * .52, s * .8, s * 1.1), 180, 360, fill=fg + (255,))        # shoulders
    m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.split()[3]), np.asarray(m))))
    return rgba(im.resize((s // q, s // q), Image.LANCZOS))
DOTS = []
def _dots():
    if not DOTS:
        rng = np.random.default_rng(7); step = 86; cx, cy = W * .6, H * .24
        for y in np.arange(40, H * .62, step * .87):
            for x in np.arange(-20 + (step / 2 if int(y / step) % 2 else 0), W + 40, step):
                xx, yy = x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)
                DOTS.append((xx, yy, math.hypot(xx - cx, yy - cy) / 1400 + rng.uniform(0, .08), (xx + rng.uniform(0, 120)) / (W + 120)))
    return DOTS
def crowd(o, t, base):
    if not D0 <= t < D1: return
    grey = cached('pg', lambda: _person(30, (232, 230, 238), (170, 166, 184))); purp = cached('pp', lambda: _person(30, MID, (255, 255, 255)))
    ko = easeIn(clamp((t - (D1 - .25)) / .25))
    def draw(L):
        veil = .35 * clamp((t - D0) / .3) * (1 - ko)                          # the wall goes a soft lilac-white first
        L[:] = L * (1 - veil) + np.float32([250, 244, 248]) * veil
        for x, y, dd, sx in _dots():
            k = clamp((t - D0 - dd * .9) / .18)
            if k <= 0: continue
            sc = backOut(k, 2.0) * (1 - ko); tr = clamp((t - DT - sx * .7) / .15)
            for (rgb, a), v in ((grey, 1 - tr), (purp, tr)):
                if v <= 0: continue
                h, w = a.shape; ww = max(2, int(w * sc)); hh = max(2, int(h * sc))
                x0, y0 = int(x - ww / 2), int(y - hh / 2)
                if x0 < 0 or y0 < 0 or x0 + ww > W or y0 + hh > H: continue
                aa = cv2.resize(a, (ww, hh))[..., None] * v * .95; cc = cv2.resize(rgb, (ww, hh))
                L[y0:y0 + hh, x0:x0 + ww] = L[y0:y0 + hh, x0:x0 + ww] * (1 - aa) + cc * aa
    behind(o, base, edit.person_mask, draw)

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
        im = Image.open('raw/award-photo-x4.jpg').convert('RGB'); pw = int(W * .44); ph = int(pw * im.height / im.width)
        _P['src'] = np.asarray(im.resize((pw * 2, ph * 2), Image.LANCZOS))[..., ::-1].astype(np.float32); _P['size'] = (pw, ph)
        b, bb = 16, 78; card = Image.new('RGB', (pw + 2 * b, ph + b + bb), (253, 252, 250)); d = ImageDraw.Draw(card)
        d.text((card.width / 2, ph + b + bb * .5), 'HealthVerse Awards 2026', font=_hand(50), fill=INK, anchor='mm')
        _P['card'] = np.asarray(card)[..., ::-1].astype(np.float32); _P['b'] = b
        lw = _hand(50).getlength('HealthVerse Awards 2026'); _P['ul'] = (card.width / 2 - lw / 2, card.width / 2 + lw / 2, ph + b + bb * .5 + 26)
    return _P
def _trophy(t):
    fs = sorted(glob.glob('out/trophy/trophy_*.png'))
    if not fs: return None
    f = fs[int((t - TR0) * 15) % len(fs)]
    return cached(('tr', f), lambda: rgba(Image.open(f).convert('RGBA')))
def award(o, t):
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
    o[:] = o * (1 - S[..., None]) + np.float32([40, 20, 30]) * S[..., None]
    o[:] = o * (1 - A[..., None]) + C * A[..., None]
    tr = _trophy(t) if t >= TR0 else None
    if tr is not None:
        trgb, ta = tr; kt = clamp((t - TR0) / .3)
        M = project(ta.shape[1], ta.shape[0], W * .14, H * .2 - H * .12 * ko + H * .02 * (1 - easeOut(kt)), sc=1.0 * (.4 + .6 * backOut(kt, 1.8)))
        paste(o, trgb, ta, M, clamp(kt / .2) * (1 - ko), shadow=.25)

def frame(img, t):
    img = bw_wipe(punch(edit.push(img, t), t), t); base = img
    o = img.astype(np.float32)
    crowd(o, t, base)
    award(o, t)
    logo(o, t)
    if not LOGO_T[0] <= t < LOGO_T[1]: caps13.draw(o, t)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    return out

SFX = [('impact-bass-1', 31.10, .35), ('sparkle', 33.62, .35), ('pop', 34.42, .25), ('riser', 35.4, .2), ('chime', 35.9, .3),
       ('pop-bubble', 37.12, .4), ('glitch-1', 38.30, .18), ('whoosh-short', 38.6, .3), ('pop', 39.66, .4), ('click-soft', 40.5, .3),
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
