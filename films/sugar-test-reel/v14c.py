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
import rvm, edit, caps12, caps13, v14a
from gfx import W, H, clamp, easeOut, easeIn, backOut, project, paste
from themefx import behind, rgba, cached
FPS = 30
LEAKS = {}   # her note (23 Dec): no light effect; transitions in edit.TRANS      # the same soft light leak as on the cuts in part 1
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
# her pick (22 Dec): the R25 'ChatGPT' move - a panel with a wavy white edge comes down behind her (she stays in front), and the
# before/after photos fill it, feathered; first the Befores, then on 'transform' the Afters
SIDES = [(P1 := ('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg')), ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg')]
PY0, PY1 = .095, .52          # the panel's photos sit from here down to the wave (faces land below the top safe line)
# her notes (22 Dec): not purple, not dark - light grounds that sit with the light purple + white theme
def _grad(top, bot):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; return np.float32(top[::-1]) * (1 - g) + np.float32(bot[::-1]) * g
def _bg_ivory(): return _grad((252, 248, 240), (240, 232, 218))      # warm ivory
def _bg_white(): return _grad((252, 252, 252), (228, 228, 232))      # clean white-grey studio
def _bg_blush(): return _grad((253, 241, 236), (246, 222, 214))      # soft blush peach
def _bg_room():                                                        # their own light room, blurred
    p = edit.src_frames('raw/couple-1080p.mp4', 33.0); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).astype(np.float32); p.kill()
    return cv2.GaussianBlur(fr, (0, 0), 45) * .55 + 255 * .45
BGS = {'ivory': _bg_ivory, 'white': _bg_white, 'blush': _bg_blush, 'room': _bg_room}
BG = _bg_ivory
DEEP = (110, 70, 200)        # a deeper purple so it reads on a light ground
def _panel(which):
    """her layout: 'Before' and 'After' written at the top; under them the same person, Before on the left, After on the right,
    each photo whole and big (half the width); a soft blurred copy of each photo fills its half behind it"""
    import themefx
    # her note 23 Dec: no 'Before'/'After' words on top; first both Befores side by side, then on 'transform' both Afters
    pan = np.zeros((H, W, 3), np.float32); paths = (SIDES[0][which], SIDES[1][which]); hw = W // 2
    ph, pw = int(H * (PANEL_Y - .145)), hw - 26
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    pan[:] = BG()   # her note (22 Dec): not purple - the purple words must read on it
    old = dict(themefx.CROP); themefx.CROP.clear()
    for k, path in enumerate(paths):
        x0 = k * hw
        im = np.asarray(themefx._fit(path, pw, ph))[..., ::-1].astype(np.float32)
        m = np.zeros((ph, pw), np.float32); f = 22; m[f:-f, f:-f] = 1; m = cv2.GaussianBlur(m, (0, 0), f * .5)[..., None]
        xx, yy = x0 + 13, int(H * .125); reg = pan[yy:yy + ph, xx:xx + pw]
        pan[yy:yy + ph, xx:xx + pw] = reg * (1 - m) + im * m
    themefx.CROP.update(old)
    return pan
PANEL_Y = .445
SPLIT = .30          # how far the video slides down (her face then sits mid-screen, clear of the caption)
def _ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)   # smootherstep: starts and stops softly
def _split_k(t):
    if not D0 <= t < D1: return 0.
    return _ss((t - D0) / .55) * (1 - _ss((t - (D1 - .5)) / .5))   # her note: smooth, no jerk - eased at both ends
def split_video(img, t):
    """her ask (22 Dec): split the frame - they slide down, the before/after comes in on top, inside a curve (move T1)"""
    k = _split_k(t)
    if k <= 0: return img
    return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, H * SPLIT * k]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
# her note 24 Dec: one person at a time - Before, a slider wipe to After; a swipe to the second Before, a wipe to After
SEQ_W1, SEQ_S, SEQ_W2, SEQ_D = 34.30, 35.15, 35.85, .30      # wipe 1 / swipe / wipe 2 start times, each .30 s
def _photo(path):
    """one photo, big, centred in the panel, feathered; returns (rgb, alpha) at full frame size"""
    import themefx
    ph_, pw_ = int(H * .315), int(W * .56); x0, y0 = (W - pw_) // 2, int(H * .118)
    im = np.asarray(themefx._fit(path, pw_, ph_))[..., ::-1].astype(np.float32)
    m = np.zeros((ph_, pw_), np.float32); f = 18; m[f:-f, f:-f] = 1; m = cv2.GaussianBlur(m, (0, 0), f * .5)
    rgb = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
    rgb[y0:y0 + ph_, x0:x0 + pw_] = im; a[y0:y0 + ph_, x0:x0 + pw_] = m
    return rgb, a, (x0, y0, pw_, ph_)
def _seq_pic(t):
    """the panel at time t: ivory ground + the photo(s) of this moment"""
    bg = cached('baBG', lambda: BG() * np.ones((H, W, 3), np.float32))
    P = [cached(('baP', i), lambda i=i: _photo(SIDES[i // 2][i % 2])) for i in range(4)]   # B1, A1, B2, A2
    def over(L, p, dx=0.):
        rgb, a, _ = p
        if dx: M = np.float32([[1, 0, dx], [0, 1, 0]]); rgb = cv2.warpAffine(rgb, M, (W, H)); a = cv2.warpAffine(a, M, (W, H))
        L[:] = L * (1 - a[..., None]) + rgb * a[..., None]
    def wipe(L, pb, pa, u):          # a slider line crosses left to right; the After is left of it
        over(L, pb); x0, y0, pw_, ph_ = pb[2]; xl = x0 + pw_ * u
        rgb, a, _ = pa; xs = np.arange(W, dtype=np.float32)[None, :]
        ma = a * np.clip((xl - xs) / 2.0, 0, 1); L[:] = L * (1 - ma[..., None]) + rgb * ma[..., None]
        if 0 < u < 1:
            ln = np.clip(1 - np.abs(xs - xl) / 3.0, 0, 1) * (np.maximum(pb[1], pa[1]) > .5)
            L[:] = L * (1 - ln[..., None]) + 255 * ln[..., None]
    L = bg.copy(); e = lambda x: x * x * (3 - 2 * x)
    if t < SEQ_W1: over(L, P[0])
    elif t < SEQ_W1 + SEQ_D: wipe(L, P[0], P[1], e((t - SEQ_W1) / SEQ_D))
    elif t < SEQ_S: over(L, P[1])
    elif t < SEQ_S + SEQ_D:          # a swipe, like the next picture in a carousel
        u = e((t - SEQ_S) / SEQ_D); over(L, P[1], -W * u); over(L, P[2], W * (1 - u))
    elif t < SEQ_W2: over(L, P[2])
    elif t < SEQ_W2 + SEQ_D: wipe(L, P[2], P[3], e((t - SEQ_W2) / SEQ_D))
    else: over(L, P[3])
    return L
def before_after(o, t, base):
    k = _split_k(t)
    if k <= 0: return
    pic = _seq_pic(t)
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    def wave(Y, ph_):
        return H * Y + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1 + ph_) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6 - ph_ * .7)
    e1 = wave(-.05 + (PANEL_Y + .05) * k, t * 2.0)                     # the panel's curved lower edge follows the video down
    e2 = None
    pic = cv2.warpAffine(pic, np.float32([[1, 0, 0], [0, 1, -H * PANEL_Y * (1 - k)]]), (W, H))   # the panel slides down with the edge
    m = np.clip((e1[None, :] - ys) / 2.5, 0, 1)
    def draw(L):
        L[:] = L * (1 - m[..., None]) + pic * m[..., None]
        for e in [e1]:
            ln = np.clip(1 - np.abs(ys - e[None, :]) / 6.0, 0, 1) * (ys < e1[None, :] + 7)
            L[:] = L * (1 - ln[..., None]) + np.float32(MID[::-1]) * ln[..., None]      # a lilac curve, so it shows on the white wall
    behind(o, base, lambda b: rvm.matte(b, t), draw)   # her head can come up over the curve, like move T1 (her rule 23 Dec: the steady RVM matte)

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
        b, bb = 16, 16; card = Image.new('RGB', (pw + 2 * b, ph + b + bb), (253, 252, 250)); d = ImageDraw.Draw(card)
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
    fx, fy = .5 + (.67 - .5) * kz, .5 + (.27 - .5) * kz   # JP Nadda: face at (.67, .18) of the photo
    sw, sh = src.shape[1] / z, src.shape[0] / z; x0 = np.clip(fx * src.shape[1] - sw / 2, 0, src.shape[1] - sw); y0 = np.clip(fy * src.shape[0] - sh / 2, 0, src.shape[0] - sh)
    card = P['card'].copy(); card[b:b + ph, b:b + pw] = cv2.resize(src[int(y0):int(y0 + sh), int(x0):int(x0 + sw)], (pw, ph), interpolation=cv2.INTER_AREA)
    ku = easeOut(clamp((t - UL) / .4))                                     # the hand-drawn underline
    if False and ku > 0:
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
        M = project(ta.shape[1], ta.shape[0], W * .12, H * .19 - H * .12 * ko + H * .02 * (1 - easeOut(kt)), sc=.5 * (.4 + .6 * backOut(kt, 1.8)))
        paste(o, trgb, ta, M, clamp(kt / .2) * (1 - ko), shadow=.25)

# ---------- her pick (22 Dec): the award as a split, like the before/after - they slide down, the award photo comes in on top ----------
AW0, AW1 = 39.62, 47.36; AW_SHIFT, AW_Y = .14, .375
_AW = {}
def _aw_k(t):
    if not AW0 <= t < AW1: return 0.
    return _ss((t - AW0) / .55) * (1 - _ss((t - (AW1 - .5)) / .5))
def split_award(img, t):
    k = _aw_k(t)
    if k <= 0: return img
    return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, H * AW_SHIFT * k]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def _aw_view(t, w, h):
    """the award photo, framed on the three men with their faces in (her note: never cut a face); on 'JP Nadda ji' it pushes in to him"""
    if 'src' not in _AW: _AW['src'] = np.asarray(Image.open('raw/award-photo-x4.jpg').convert('RGB'))[..., ::-1].astype(np.float32)
    src = _AW['src']; sh_, sw_ = src.shape[:2]
    kz = easeOut(clamp((t - NADDA) / .5)); kd = clamp((t - AW0) / 5.5)
    z = (1.25 + .05 * kd) * (1 - kz) + 2.0 * kz
    fx = .45 * (1 - kz) + .66 * kz; fy = .31 * (1 - kz) + .26 * kz      # the men's faces are at y .15-.2 of the photo, JP Nadda's at (.67, .18)
    cw = sw_ / z; ch = cw * h / w
    if ch > sh_: ch = sh_; cw = ch * w / h
    x0 = np.clip(fx * sw_ - cw / 2, 0, sw_ - cw); y0 = np.clip(fy * sh_ - ch / 2, 0, sh_ - ch)
    return cv2.resize(src[int(y0):int(y0 + ch), int(x0):int(x0 + cw)], (w, h), interpolation=cv2.INTER_AREA)
def award(o, t, base):
    k = _aw_k(t)
    if k <= 0: return
    if 'pan' not in _AW:
        pan = BG().copy() * np.ones((H, W, 3), np.float32); d = Image.fromarray(np.clip(pan, 0, 255).astype(np.uint8)[..., ::-1])
        ImageDraw.Draw(d).text((W / 2, H * .125), 'HealthVerse Awards 2026', font=ImageFont.truetype('fonts/Poppins-SemiBold.ttf', 60), fill=(60, 52, 70), anchor='mm')
        _AW['pan'] = np.asarray(d)[..., ::-1].astype(np.float32)
    pan = _AW['pan'].copy(); pw, ph = W - 70, int(H * .205); y0 = int(H * .148)
    ph_ = _aw_view(t, pw, ph); m = np.zeros((ph, pw), np.float32); f = 18; m[f:-f, f:-f] = 1; m = cv2.GaussianBlur(m, (0, 0), f * .5)[..., None]
    reg = pan[y0:y0 + ph, 35:35 + pw]; pan[y0:y0 + ph, 35:35 + pw] = reg * (1 - m) + ph_ * m
    kp = clamp((t - (NADDA + .25)) / .25)
    if kp > 0:                                                               # his name, in a white pill, on the photo's lower edge
        d = Image.fromarray(np.clip(pan, 0, 255).astype(np.uint8)[..., ::-1]); dr = ImageDraw.Draw(d); fo = ImageFont.truetype('fonts/Poppins-SemiBold.ttf', 36)
        s_ = 'JP Nadda ji, Union Health Minister'; w_ = fo.getlength(s_) + 44; h_ = 62; cx, cy = W / 2, H * .335 + (1 - easeOut(kp)) * 12
        lay = Image.new('RGBA', d.size); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), h_ / 2, fill=(255, 255, 255, int(255 * kp))); ld.text((cx, cy), s_, font=fo, fill=DEEP + (int(255 * kp),), anchor='mm')
        d = d.convert('RGBA'); d.alpha_composite(lay); pan = np.asarray(d.convert('RGB'))[..., ::-1].astype(np.float32)
    pic = cv2.warpAffine(pan, np.float32([[1, 0, 0], [0, 1, -H * AW_Y * (1 - k)]]), (W, H))   # slides down with its curve
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    e = H * (-.05 + (AW_Y + .05) * k) + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1 + t * 2) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6 - t * 1.4)
    mm = np.clip((e[None, :] - ys) / 2.5, 0, 1); ln = np.clip(1 - np.abs(ys - e[None, :]) / 6.0, 0, 1)
    def draw(L):
        L[:] = L * (1 - mm[..., None]) + pic * mm[..., None]
        L[:] = L * (1 - ln[..., None]) + np.float32(MID[::-1]) * ln[..., None]
    behind(o, base, edit.person_mask, draw)

def frame(img, t):
    img = split_award(split_video(punch(edit.push(img, t), t), t), t); base = img
    o = img.astype(np.float32)
    before_after(o, t, base)
    award(o, t, base)
    caps13.draw(o, t)   # her note: 'with SugarFit' written in the captions, no logo tile
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    out = edit.cam_transition(edit.transition(out, t), t, base)   # her note (23 Dec): every scene change has its transition (they were never applied in v14)
    return out

SFX = [('impact-bass-1', 31.10, .35),   # (whoosh-quick 30.9 out, her note 24 Dec)
       ('whoosh-short', 33.5, .35), ('sparkle', 34.30, .3), ('whoosh', 35.15, .3), ('sparkle', 35.85, .3),   # her note 24 Dec: wipe / swipe / wipe
       ('pop-bubble', 37.12, .4), ('whoosh-quick', 38.2, .3), ('whoosh-short', 39.55, .35),
       ('whoosh-short', 45.1, .3), ('pop', 45.42, .3), ('whoosh-quick', 47.0, .3)]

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
    v14a.SFX = [s for s in SFX if a <= s[1] < b]; v14a.mix_audio(a, b, vid, dst)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        outs = []
        for t in map(float, sys.argv[2:]):
            p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
            outs.append(cv2.resize(frame(fr, t), (360, 640)))
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14c.jpg', np.hstack(outs))
    else:
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
