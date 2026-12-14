"""Gritzo chocolate hazelnut spread reel: the cut, the B-roll and the effects, rendered frame by frame.
Raw video: the user's Google Drive file 1LA-nTiCznuhZBf-r8Zd5Seh-twLkpJBB (2158x3840, 133 s), not in the repo (415 MB).
All times are seconds of the raw video ("voice time"); the film is the voice pieces below, joined.

Usage:  ~/.venv-reel/bin/python render.py RAW.mp4 OUT.mp4 [height]      (960 = low-res preview, 3840 = 4K)
Needs assets/orbit/* from orbit_prep.py."""
import sys, os, json, subprocess, tempfile, collections
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, '..', '..', 'my-styles', 'reel-moves', 'sfx', 'sounds')
FPS = 30

# Voice kept; everything between is silence and is cut.
PIECES = [(0.00, 8.22), (10.78, 23.05), (25.50, 28.75), (30.58, 43.62), (44.62, 47.50), (49.28, 64.85), (65.05, 102.55)]

# Picture over the voice, where it is not the same moment of the raw video. (from, to, kind, args)
SEGS = [
 (5.30, 8.22, 'clip', dict(src=(8.23, 10.80))),            # kaafi brands check kiye, ingredient list compare kari -> phone (online)
 (12.10, 12.40, 'jarzoom', {}),                            # "Gritzo..." -> zoom into the jar in her hand
 (12.40, 14.00, 'product', dict(src=(108.00, 109.60))),   # ... the table jar comes out of it
 (14.00, 15.48, 'clip', dict(src=(118.43, 119.91))),       # iske ingredients dekh kar -> finger over the front label
 (19.25, 23.05, 'orbit', {}),                              # real chocolate, hazelnut, badaam, gud -> the jar alone, ingredients circle it in 3D
 # palm oil / preservatives: the label shot as it is (no zoom); a circle draws round the words, big text pops at the top
 (30.58, 32.85, 'label', dict(src=(28.83, 29.70), c=(0.402, 0.594), r=(0.145, 0.028), draw=31.92)),
 (32.85, 34.20, 'label', dict(src=(29.80, 30.68), c=(0.543, 0.457), r=(0.090, 0.034), draw=32.95)),
 (35.37, 36.57, 'clip', dict(src=(102.90, 104.10))),       # taste ka hai -> scoop
 (42.10, 43.62, 'push', dict(c=(0.82, 0.50), z=0.55)),     # Udveer tastes and thinks (his reaction), slow push to his face;
                                                           # cut before he raises his fingers, so 10 comes once
 (44.62, 47.50, 'son', {}),                                # zoom punch into Udveer's close-up, "10/10"
 (50.60, 52.55, 'clip', dict(src=(113.05, 115.00))),       # why Udveer gave it a 10 on 10 -> he dips a finger in the jar and licks it
 (54.70, 56.00, 'clip', dict(src=(130.00, 131.30))),       # so creamy -> spoon drip
 (56.00, 56.90, 'clip', dict(src=(126.75, 127.65))),       # chocolatey -> she tastes, eyes closed
                                                           # definitely mom approved -> her own take: eats and smiles (in sync)
 (61.72, 63.18, 'clip', dict(src=(23.40, 24.86))),         # Gritzo Hazelnut Spread -> product shot: the jar with the four bowls
 (66.95, 68.45, 'clip', dict(src=(110.75, 112.25))),       # milk, this chocolate spread -> spread dripping into the milk (first)
 (72.00, 74.50, 'clip', dict(src=(115.95, 118.40))),       # bachhe ... khushi se khaa -> Udveer eating bread
 (74.50, 75.53, 'clip', dict(src=(105.85, 106.88))),       # pee lete hain -> stirring the milk (after the spread went in)
]

# Ingredients circling the jar. Angle on the circle (degrees): 0 = nearest the viewer (low, big), 180 = behind the jar.
ORBIT = [  # name, tag, tag pops in (on the spoken word), resting angle
 ('chocolate', 'Real Chocolate', 20.00, 305),
 ('hazelnut', 'Hazelnuts', 20.72, 115),
 ('almond', 'Almonds', 21.18, 55),
 ('gud', 'Gud (Jaggery)', 22.55, 245),
]
# Transitions on the cuts (voice time of the cut, kind, options). Never the same kind twice in a row (her R2 notes);
# her favourites: whip pan, flash, zoom-out punch, slide up; light-leak sweeps open each new section.
TRANS = [
 (5.30, 'slideup', {}),          # -> phone
 (10.80, 'punch', {}),           # -> mom with the jar
 (14.00, 'blurdiss', {}),        # product -> front label
 (15.48, 'whip', dict(d=1)),     # -> mom
 (19.25, 'leak', {}),            # -> the ingredients (new section)
 (25.50, 'flash', {}),           # -> mom at the table
 (30.58, 'whip', dict(d=-1)),    # -> palm oil label
 (32.85, 'zoom', dict(f=(0.55, 0.50))),  # -> back label (the claim stays on through the cut)
 (34.20, 'blurdiss', {}),        # -> mom in the kitchen
 (35.37, 'punch', {}),           # -> scoop
 (36.57, 'leak', {}),            # -> mom and Udveer (new section)
 (46.20, 'whip', dict(d=1)),     # Udveer -> mom tastes
 (49.28, 'punch', {}),           # jump inside her shot
 (50.60, 'zoom', dict(f=(0.50, 0.32))),  # -> Udveer licks his finger
 (52.55, 'blurdiss', {}),        # -> mom
 (54.70, 'whip', dict(d=-1)),    # -> spoon drip
 (56.00, 'flash', {}),           # -> she tastes, eyes closed
 (56.90, 'blurdiss', {}),        # -> she eats and smiles
 (58.67, 'leak', {}),            # -> "to parents" (new section)
 (61.72, 'whip', dict(d=1)),     # -> product shot
 (63.18, 'punch', {}),           # -> mom
 (65.10, 'slideup', {}),         # -> mom with her hands
 (66.95, 'blurdiss', {}),        # -> spread into the milk
 (68.45, 'whip', dict(d=-1)),    # -> mom
 (72.00, 'punch', {}),           # -> Udveer eating bread
 (74.50, 'flash', {}),           # -> stirring the milk
 (75.53, 'leak', {}),            # -> the almond spread (new section)
 (79.80, 'whip', dict(d=1)),
 (83.77, 'blurdiss', {}),
 (90.00, 'punch', {}),
 (93.20, 'whip', dict(d=-1)),
 (94.63, 'flash', {}),
]
TDUR = {'whip': (4, 5), 'slideup': (4, 6), 'flash': (2, 10), 'punch': (0, 12), 'blurdiss': (7, 8), 'zoom': (6, 9),
        'leak': (9, 12)}        # frames before / after the cut

# Words on screen, drawn over the finished picture so they stay still through the cuts (voice times).
OVERLAYS = [
 dict(kind='stack', t0=12.55, t1=14.00, y=0.075, lines=[            # E49 stacking headline on the product shot
      ('Gritzo', 'PlayfairDisplay-900Italic.ttf', 0.072, (58, 35, 20), 0.0),
      ('CHOCOLATE HAZELNUT SPREAD', 'DMSans-600.ttf', 0.019, (58, 35, 20), 0.22)]),
 dict(kind='claims', t1=34.20, y=0.11, items=[('No Palm Oil', 32.17), ('No Preservatives', 33.17)]),   # E55 + T42
 dict(kind='lockup', t0=57.05, t1=58.60, pos=(0.50, 0.11), bold='Mom', script='approved'),          # E52
 dict(kind='lockup', t0=100.50, t1=102.55, pos=(0.50, 0.83), bold='Try it', script='today!'),       # E52 at the end
]
TEN_AT = 45.05          # Udveer says "ten"
CREAM, BROWN, ORANGE = (246, 230, 204), (58, 35, 20), (255, 166, 64)

def out_time(tv):
    o = 0.0
    for a0, a1 in PIECES:
        if a0 <= tv <= a1 + 1e-6: return o + tv - a0
        o += a1 - a0
    raise ValueError(tv)

ease_out = lambda u: 1 - (1 - u) ** 3
ease_io = lambda u: u * u * (3 - 2 * u)
def ease_back(u, k=1.7):
    u -= 1; return 1 + (k + 1) * u ** 3 + k * u ** 2
clamp = lambda u: min(1.0, max(0.0, u))

class Reader:
    """Frames of the raw video from time t, at the working size."""
    def __init__(s, path, t, n, W, H):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{t:.3f}', '-i', path, '-frames:v', str(n + 2),
                                '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        s.W, s.H, s.last = W, H, None
    def read(s):
        b = s.p.stdout.read(s.W * s.H * 3)
        if len(b) == s.W * s.H * 3: s.last = np.frombuffer(b, np.uint8).reshape(s.H, s.W, 3)
        return s.last
    def close(s):
        s.p.stdout.close(); s.p.wait()

def grab(path, t0, t1, W, H):
    r = Reader(path, t0, int(round((t1 - t0) * FPS)), W, H)
    fr = [r.read() for _ in range(int(round((t1 - t0) * FPS)))]
    r.close()
    return [f for f in fr if f is not None]

def zoom(img, s, p, q=None, blur=0.0):
    """Scale by s so that point p (0-1) lands on q; optional zoom blur."""
    H, W = img.shape[:2]
    q = q or p
    def one(ss):
        tx = min(0, max(W - ss * W, q[0] * W - ss * p[0] * W))
        ty = min(0, max(H - ss * H, q[1] * H - ss * p[1] * H))
        return cv2.warpAffine(img, np.float32([[ss, 0, tx], [0, ss, ty]]), (W, H), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REFLECT)
    if blur <= 0.002: return one(s)
    acc = np.zeros((H, W, 3), np.float32)
    k = 6
    for j in range(k): acc += one(s * (1 + blur * j / (k - 1)))
    return (acc / k).astype(np.uint8)

def font(name, px): return ImageFont.truetype(os.path.join(HERE, 'fonts', name), int(px))
# Type: Playfair Display (elegant serif) for words on screen, Great Vibes script for the soft word, DM Sans for small caps.
F_BOLD, F_ITAL, F_SCRIPT, F_SANS = 'PlayfairDisplay-900Italic.ttf', 'PlayfairDisplay-600Italic.ttf', 'GreatVibes-Regular.ttf', 'DMSans-600.ttf'

def pill(text, H):
    """Small cream name tag with dark brown text, as an RGBA array."""
    f = font(F_ITAL, H * 0.027)
    l, t, r, b = f.getbbox(text)
    pw, ph = int(H * 0.018), int(H * 0.009)
    w, h = r - l + 2 * pw, b - t + 2 * ph
    sh = int(H * 0.006)
    im = Image.new('RGBA', (w + 2 * sh, h + 2 * sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh + sh // 2, sh + w, sh + h + sh // 2), h // 2, fill=(0, 0, 0, 110))
    im = im.filter(ImageFilter.GaussianBlur(sh * 0.7))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh, sh + w, sh + h), h // 2, fill=CREAM + (255,))
    d.text((sh + pw - l, sh + ph - t), text, font=f, fill=BROWN + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def ten_sprite(H):
    f = font(F_BOLD, H * 0.090)
    text = '10/10'
    st = int(H * 0.007)
    l, t, r, b = f.getbbox(text, stroke_width=st)
    pad = int(H * 0.02)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l + st, pad - t + st * 1.5), text, font=f, fill=(0, 0, 0, 150), stroke_width=st,
                            stroke_fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(st)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=ORANGE + (255,), stroke_width=st,
                            stroke_fill=BROWN + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def claim(text, W, H):
    """Cream pill: green tick + the claim in Playfair italic (E55 claim box)."""
    f = font(F_BOLD, H * 0.036)
    l, t, r, b = f.getbbox(text)
    th = int(H * 0.036 * 0.75); ck = int(th * 1.25); gap = int(th * 0.45)
    pw, ph = int(th * 0.65), int(th * 0.45)
    w, h = ck + gap + (r - l) + 2 * pw, max(ck, b - t) + 2 * ph
    sh = int(H * 0.008)
    im = Image.new('RGBA', (w + 2 * sh, h + 3 * sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh * 2, sh + w, sh * 2 + h), h // 2, fill=(0, 0, 0, 110))
    im = im.filter(ImageFilter.GaussianBlur(sh))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh, sh + w, sh + h), h // 2, fill=CREAM + (250,))
    cx0, cy0 = sh + pw, sh + (h - ck) // 2
    d.ellipse((cx0, cy0, cx0 + ck, cy0 + ck), fill=(46, 140, 70, 255))
    k = ck / 100
    d.line([(cx0 + 27 * k, cy0 + 52 * k), (cx0 + 43 * k, cy0 + 68 * k), (cx0 + 74 * k, cy0 + 35 * k)],
           fill=(255, 255, 255, 255), width=max(2, int(10 * k)), joint='curve')
    d.text((cx0 + ck + gap - l, sh + (h - (b - t)) // 2 - t), text, font=f, fill=BROWN + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def text_sprite(text, fname, px, fill, shadow=150, track=0.0):
    """Words as an RGBA sprite with a soft drop shadow; track = extra letter spacing (fraction of size)."""
    f = font(fname, px)
    sp = px * track
    widths = [f.getlength(ch) + sp for ch in text]
    l, t, r, b = f.getbbox(text)
    pad = int(px * 0.35)
    w = int(sum(widths) - sp + (r - f.getlength(text)) - l) + 2 * pad if track else (r - l) + 2 * pad
    h = (b - t) + 2 * pad
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    def put(d, off, col):
        if not track: d.text((pad - l + off[0], pad - t + off[1]), text, font=f, fill=col); return
        x = pad - l + off[0]
        for ch, cw in zip(text, widths): d.text((x, pad - t + off[1]), ch, font=f, fill=col); x += cw
    put(ImageDraw.Draw(sh), (0, int(px * 0.05)), (0, 0, 0, shadow))
    im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(px * 0.07)), im)
    put(ImageDraw.Draw(im), (0, 0), fill + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def badge(img, D):
    """Round ingredient close-up (BGRA) at diameter D with a white ring; also a soft shadow and a softer copy."""
    D = int(D); ring = max(2, int(D * 0.035))
    c = cv2.resize(img[..., :3], (D - 2 * ring, D - 2 * ring), interpolation=cv2.INTER_AREA)
    out = np.zeros((D, D, 4), np.uint8)
    cv2.circle(out, (D // 2, D // 2), D // 2 - 1, (255, 255, 255, 255), -1, cv2.LINE_AA)
    a = np.zeros((D - 2 * ring, D - 2 * ring), np.uint8)
    cv2.circle(a, ((D - 2 * ring) // 2, (D - 2 * ring) // 2), (D - 2 * ring) // 2 - 1, 255, -1, cv2.LINE_AA)
    a = a.astype(np.float32)[..., None] / 255
    sub = out[ring:D - ring, ring:D - ring]
    sub[..., :3] = (sub[..., :3] * (1 - a) + c * a).astype(np.uint8)
    soft = out.copy(); soft[..., :3] = cv2.GaussianBlur(out[..., :3], (0, 0), D * 0.012)
    pad = int(D * 0.25)
    shd = np.zeros((D + 2 * pad, D + 2 * pad, 4), np.uint8)
    cv2.circle(shd, (D // 2 + pad, D // 2 + pad), D // 2, (0, 0, 0, 150), -1, cv2.LINE_AA)
    shd[..., 3] = cv2.GaussianBlur(shd[..., 3], (0, 0), D * 0.07)
    return out, soft, shd

def over(dst, spr, cx, cy, s=1.0, a=1.0):
    """Alpha-composite sprite (BGRA) centred at (cx, cy) px, scaled by s."""
    if s <= 0.01 or a <= 0.01: return
    h, w = spr.shape[:2]
    sp = cv2.resize(spr, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_LINEAR) if abs(s - 1) > 1e-3 else spr
    h, w = sp.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    part = sp[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    al = part[..., 3:4] / 255 * a
    dst[Y0:Y1, X0:X1] = (dst[Y0:Y1, X0:X1] * (1 - al) + part[..., :3] * al).astype(np.uint8)

def star(dst, x, y, r, a):
    """Small four-point sparkle."""
    if a <= 0.02 or r < 1: return
    pts = np.array([[x, y - r], [x + r * .22, y - r * .22], [x + r, y], [x + r * .22, y + r * .22],
                    [x, y + r], [x - r * .22, y + r * .22], [x - r, y], [x - r * .22, y - r * .22]], np.int32)
    lay = dst.copy()
    cv2.fillPoly(lay, [pts], (200, 245, 255), lineType=cv2.LINE_AA)
    cv2.addWeighted(lay, a, dst, 1 - a, 0, dst)

# ---------------------------------------------------------------- transitions (both shots, k = 0..1 over the move)
def _down(img, d):
    return cv2.resize(img, (max(1, img.shape[1] // d), max(1, img.shape[0] // d)), interpolation=cv2.INTER_AREA)
def _up(img, ref):
    return cv2.resize(img, (ref.shape[1], ref.shape[0]), interpolation=cv2.INTER_LINEAR)
def smear(img, px, vertical=False):
    """Motion blur along x (or y), px long at full size; done small, it is heavy blur anyway."""
    if px < 2: return img
    d = max(1, int(px // 48)); sm = _down(img, d); k = max(1, int(px / d))
    return _up(cv2.blur(sm, (1, k) if vertical else (k, 1)), img)
def defocus(img, r):
    if r < 1: return img
    d = max(1, int(r // 6)); return _up(cv2.GaussianBlur(_down(img, d), (0, 0), r / 2 / d), img)
def mix(a, b, w):
    return cv2.addWeighted(a, 1 - w, b, w, 0)
def scale_at(img, sc, p=(0.5, 0.5)):
    H, W = img.shape[:2]; px, py = p[0] * W, p[1] * H
    return cv2.warpAffine(img, np.float32([[sc, 0, px - sc * px], [0, sc, py - sc * py]]), (W, H),
                          flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def radial(img, amt, p=(0.5, 0.5)):
    if amt < 0.004: return img
    acc = np.zeros(img.shape, np.float32)
    for j in range(5): acc += scale_at(img, 1 + amt * j / 4, p)
    return (acc / 5).astype(np.uint8)
ease_in = lambda u: u ** 3
_LEAK = {}
def leak(img, pos, strength):
    """Warm light leak: a soft diagonal band of orange-pink-white light at pos (-0.3..1.3), screen-blended."""
    H, W = img.shape[:2]; key = (W, H)
    if key not in _LEAK:
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
        _LEAK[key] = (xx / (W / 8) + 0.35 * yy / (H / 8)) / 1.35
    d = _LEAK[key] - pos; band = np.exp(-d * d / (2 * 0.16 ** 2)) * strength
    col = np.stack([110 + 70 * np.clip(-d * 4, 0, 1), 150 + 50 * np.exp(-d * d / 0.002), np.full_like(d, 255)], -1)
    lay = cv2.resize((band[..., None] * col).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    f = img.astype(np.float32)
    return np.clip(255 - (255 - f) * (255 - lay) / 255, 0, 255).astype(np.uint8)

def transition(kind, o, A, B, k, c):
    """A = outgoing frame, B = incoming frame, k = progress 0..1, c = where the cut sits in k."""
    H, W = A.shape[:2]
    if kind in ('whip', 'slideup'):
        e = ease_io(k); out = np.empty_like(B)
        if kind == 'whip':
            n = int(W * e); d = o.get('d', 1)
            if d > 0: out[:, :W - n] = A[:, n:]; out[:, W - n:] = B[:, :n]
            else: out[:, n:] = A[:, :W - n]; out[:, :n] = B[:, W - n:]
            return smear(out, 0.32 * W * np.sin(np.pi * k))
        n = int(H * e); out[:H - n] = A[n:]; out[H - n:] = B[:n]
        return smear(out, 0.12 * H * np.sin(np.pi * k), vertical=True)
    if kind == 'flash':
        if k < c: f = (k / c) ** 2; img = A
        else: f = (1 - (k - c) / (1 - c)) ** 2.2; img = scale_at(B, 1 + 0.05 * f)
        x = img.astype(np.float32); return np.clip(x + (255 - x) * 0.85 * f, 0, 255).astype(np.uint8)
    if kind == 'punch':
        z = 1 + 0.2 * (1 - ease_back(k)); out = scale_at(B, max(z, 0.985))
        return radial(out, 0.08 * (1 - k)) if k < 0.5 else out
    if kind == 'blurdiss':
        e = ease_io(k)
        a = defocus(scale_at(A, 1 + 0.06 * e), 0.02 * W * e)
        b = defocus(scale_at(B, 1.05 - 0.05 * e), 0.02 * W * (1 - e))
        return mix(a, b, e)
    if kind == 'zoom':
        p = o.get('f', (0.5, 0.5))
        if k < c: u = k / c; return radial(scale_at(A, 1 + 0.45 * ease_in(u), p), 0.12 * u, p)
        u = (k - c) / (1 - c); e = ease_out(u)
        b = radial(scale_at(B, 1 + 0.3 * (1 - e)), 0.12 * (1 - u))
        return mix(A, b, clamp(u / 0.3))
    if kind == 'leak':
        pos = -0.3 + 1.6 * k; st = 0.9 * np.sin(np.pi * k)
        if k < c: return leak(A, pos, st)
        return leak(mix(A, B, ease_io(clamp((k - c) / (1 - c) / 0.5))), pos, st)
    raise ValueError(kind)

# ---------------------------------------------------------------- the effects
class Film:
    def __init__(s, raw, W, H):
        s.raw, s.W, s.H = raw, W, H
        s.tag = {n: pill(t, H) for n, t, *_ in ORBIT}
        s.ten = ten_sprite(H)
        s.ov = []                                   # words on screen, drawn over the finished picture
        for o in OVERLAYS:
            o = dict(o)
            if o['kind'] == 'claims': o['spr'] = [claim(t, W, H) for t, _ in o['items']]
            if o['kind'] == 'stack': o['spr'] = [text_sprite(t, fn, H * sz, c, track=tr) for t, fn, sz, c, tr in o['lines']]
            if o['kind'] == 'lockup':
                o['spr'] = [text_sprite(o['bold'], F_BOLD, H * 0.075, (255, 248, 236)),
                            text_sprite(o['script'], F_SCRIPT, H * 0.070, ORANGE, shadow=200)]
                bw = int(max(o['spr'][0].shape[1], o['spr'][1].shape[1]) * 1.5); bh = int(H * 0.17)
                sc = np.zeros((bh, bw, 4), np.uint8)          # a soft dark glow behind, so the words read on any picture
                cv2.ellipse(sc, (bw // 2, bh // 2), (int(bw * 0.38), int(bh * 0.33)), 0, 0, 360, (0, 0, 0, 120), -1)
                sc[..., 3] = cv2.GaussianBlur(sc[..., 3], (0, 0), bh * 0.12)
                o['scrim'] = sc
            s.ov.append(o)
        # the ingredients shot: jar product shot moved to the middle, background blurred, jar kept sharp
        b = os.path.join(HERE, 'assets', 'orbit')
        fr = cv2.resize(cv2.imread(os.path.join(b, 'frame.jpg')), (W, H), interpolation=cv2.INTER_AREA)
        m = cv2.resize(cv2.imread(os.path.join(b, 'jar_mask.png'), 0), (W, H), interpolation=cv2.INTER_AREA)
        P, Q, Z = (0.405, 0.73), (0.5, 0.62), 1.12
        s.ojar = zoom(fr, Z, P, Q)
        mm = zoom(cv2.merge([m, m, m]), Z, P, Q)[..., 0]
        xs = np.where(mm.max(0) > 128)[0]
        T = np.float32([[1, 0, W / 2 - (xs.min() + xs.max()) / 2], [0, 1, 0]])   # jar to the middle
        s.ojar = cv2.warpAffine(s.ojar, T, (W, H), borderMode=cv2.BORDER_REFLECT)
        mm = cv2.warpAffine(mm, T, (W, H))
        s.omask = mm.astype(np.float32)[..., None] / 255
        bg = cv2.GaussianBlur(s.ojar, (0, 0), H * 0.010).astype(np.float32)
        yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
        vig = 1 - 0.30 * np.clip(xx ** 2 * 0.6 + yy ** 2 * 0.8, 0, 1)
        s.obg = np.clip(bg * 0.82 * vig[..., None], 0, 255).astype(np.uint8)
        ys, xs = np.where(mm > 128)
        s.jbox = (xs.min(), ys.min(), xs.max(), ys.max())
        s.badge = {n: badge(cv2.imread(os.path.join(b, n + '.png'), cv2.IMREAD_UNCHANGED), 0.25 * W) for n, *_ in ORBIT}

    def track_jar(s):
        """Centre of the jar in her hand, 12.0-12.5 s, by template matching (normalised coords per frame)."""
        fr = grab(s.raw, 12.0, 12.5, 540, 960)
        x0, y0, x1, y1 = int(.645 * 540), int(.37 * 960), int(.795 * 540), int(.505 * 960)
        tpl = fr[0][y0:y1, x0:x1]
        out = []
        for f in fr:
            r = cv2.matchTemplate(f, tpl, cv2.TM_CCOEFF_NORMED)
            _, _, _, (mx, my) = cv2.minMaxLoc(r)
            out.append(((mx + (x1 - x0) / 2) / 540, (my + (y1 - y0) / 2) / 960))
        return out

    def frames(s, v0, v1, kind, a):
        n = int(round(out_time(v1) * FPS)) - int(round(out_time(v0) * FPS))
        W, H = s.W, s.H
        if kind in ('clip', 'product'):
            src = grab(s.raw, a['src'][0], a['src'][1], W, H)
            for i in range(n):
                f = src[min(len(src) - 1, int(i * len(src) / n))]
                if kind == 'product':
                    u = clamp(i / (0.45 * FPS)); e = ease_out(u)
                    p = (0.40, 0.735)
                    f = zoom(f, 2.2 - 1.2 * e, p, (0.5 + (p[0] - 0.5) * e, 0.5 + (p[1] - 0.5) * e), blur=0.07 * (1 - e))
                yield f
        elif kind == 'jarzoom':
            tr = s.track_jar()
            r = Reader(s.raw, v0, n, W, H)
            for i in range(n):
                f = r.read(); e = ((i + 1) / n) ** 2
                p = tr[min(len(tr) - 1, int((v0 - 12.0) * FPS) + i)]
                yield zoom(f, 1 + 5 * e, p, (p[0] + (0.5 - p[0]) * e, p[1] + (0.5 - p[1]) * e), blur=0.09 * e)
            r.close()
        elif kind == 'label':
            src = grab(s.raw, a['src'][0], a['src'][1], W, H)
            c, rr = a['c'], a['r']
            # follow the words on the label as the hand moves: match a patch round them, frame by frame
            sm = lambda im: cv2.cvtColor(cv2.resize(im, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
            last = sm(src[-1]); px, py = int(c[0] * W / 2), int(c[1] * H / 2)
            hw, hh = int(rr[0] * W / 2 * 1.2), int(rr[1] * H / 2 * 1.6)
            tpl = last[py - hh:py + hh, px - hw:px + hw]
            offs = []
            for f in src:
                r = cv2.matchTemplate(sm(f), tpl, cv2.TM_CCOEFF_NORMED)
                _, _, _, (mx, my) = cv2.minMaxLoc(r)
                offs.append(((mx - (px - hw)) * 2, (my - (py - hh)) * 2))
            th = max(2, int(W * 0.0085))
            for i in range(n):
                k = min(len(src) - 1, i)                 # normal speed, then hold on the last frame
                f = src[k].copy(); t = v0 + i / FPS
                ox, oy = offs[k]
                u = clamp((t - a['draw']) / 0.40)
                if u > 0:
                    cen = (int(c[0] * W + ox), int(c[1] * H + oy)); ax = (int(rr[0] * W), int(rr[1] * H))
                    sweep = 380 * ease_out(u)
                    cv2.ellipse(f, (cen[0] + 2, cen[1] + 3), ax, -6, -100, -100 + sweep, (20, 12, 8), th + 2, cv2.LINE_AA)
                    cv2.ellipse(f, cen, ax, -6, -100, -100 + sweep, (60, 220, 255), th, cv2.LINE_AA)
                yield f
        elif kind == 'push':
            r = Reader(s.raw, v0, n, W, H)
            c = a['c']
            for i in range(n):
                f = r.read(); e = ease_io(i / max(1, n - 1))
                yield zoom(f, 1 + a['z'] * e, c, (c[0] + (0.5 - c[0]) * 0.5 * e, c[1] + (0.5 - c[1]) * 0.5 * e))
            r.close()
        elif kind == 'son':
            r = Reader(s.raw, v0, n, W, H)
            for i in range(n):
                f = r.read(); t = v0 + i / FPS
                u = clamp(i / (0.28 * FPS))
                if u < 1:
                    e = ease_out(u)
                    f = zoom(f, 1.3 - 0.3 * e, (0.65, 0.35), blur=0.06 * (1 - e))
                if TEN_AT <= t < 46.20:
                    f = f.copy(); k = t - TEN_AT
                    sc = ease_back(clamp(k / 0.28), 2.2)
                    cx, cy = 0.63 * W, 0.15 * H
                    over(f, s.ten, cx, cy, s=max(0.01, sc), a=clamp(k / 0.08))
                    for j in range(10):
                        ang = j * 2 * np.pi / 10 + 0.3
                        u2 = clamp(k / 0.7)
                        d = (0.10 + 0.16 * ease_out(u2)) * W
                        star(f, int(cx + np.cos(ang) * d), int(cy + np.sin(ang) * d * 0.7),
                             H * 0.011 * (1 - u2 * 0.6), 0.9 * (1 - u2) if k > 0.05 else 0)
                yield f
            r.close()
        elif kind == 'orbit':
            x0, y0, x1, y1 = s.jbox
            cx, cy = (x0 + x1) / 2, y0 + 0.45 * (y1 - y0)
            rx, ry = 0.40 * W, 0.20 * H
            for i in range(n):
                t = v0 + i / FPS
                spin = -28 * (1 - ease_out(clamp((t - v0) / (v1 - v0))))
                items = []
                for j, (name, tag, tg, slot) in enumerate(ORBIT):
                    u = clamp((t - (tg - 0.50)) / 0.55)
                    if u <= 0: continue
                    e = ease_out(u)
                    th = np.radians(180 + (slot - 180) * e + spin)
                    rho = 0.15 + 0.85 * e
                    z = np.cos(th)
                    x = cx + rho * rx * np.sin(th)
                    y = cy + rho * ry * z + 0.006 * H * np.sin(2 * np.pi * 0.7 * t + j * 1.7) * e
                    sc = (0.72 + 0.28 * (z + 1) / 2) * (0.45 + 0.55 * e)
                    items.append((z, name, tg, x, y, sc, clamp(u / 0.35)))
                f = s.obg.copy()
                def draw(it):
                    z, name, tg, x, y, sc, al = it
                    spr, soft, shd = s.badge[name]
                    over(f, shd, x, y + 0.035 * H * sc, s=sc, a=al * 0.8)
                    k = clamp(-z)                         # the further back, the softer
                    over(f, spr, x, y, s=sc, a=al * (1 - k * 0.7))
                    if k > 0: over(f, soft, x, y, s=sc, a=al * k)
                for it in sorted(items):
                    if it[0] < 0: draw(it)
                f[:] = (f * (1 - s.omask) + s.ojar * s.omask).astype(np.uint8)   # the jar in front of the back ones
                for it in sorted(items):
                    if it[0] >= 0: draw(it)
                for z, name, tg, x, y, sc, al in items:
                    k = t - tg
                    if k < 0: continue
                    D = s.badge[name][0].shape[0] * sc; tw, th2 = s.tag[name].shape[1], s.tag[name].shape[0]
                    ty = y - D / 2 - th2 * 0.55 if z < 0 else y + D / 2 + th2 * 0.55
                    tx = min(max(x, tw / 2 + 0.02 * W), W - tw / 2 - 0.02 * W)
                    over(f, s.tag[name], tx, ty, s=ease_back(clamp(k / 0.22)), a=clamp(k / 0.08))
                yield zoom(f, 1 + 0.05 * i / n, (0.5, 0.6))

    def stream(s):
        """Every frame of the film in order (before transitions and words)."""
        for a0, a1 in PIECES:
            segs = sorted(x for x in SEGS if a0 <= x[0] < a1)
            plan, t = [], a0
            for v0, v1, kind, args in segs:
                if v0 > t: plan.append((t, v0, 'a', {}))
                plan.append((v0, v1, kind, args)); t = v1
            if a1 > t: plan.append((t, a1, 'a', {}))
            for v0, v1, kind, args in plan:
                n = int(round(out_time(v1) * FPS)) - int(round(out_time(v0) * FPS))
                if kind == 'a':
                    r = Reader(s.raw, v0, n, s.W, s.H)
                    gen = (r.read() for _ in range(n))
                else:
                    r, gen = None, s.frames(v0, v1, kind, args)
                k = 0
                for f in gen:
                    if k >= n: break
                    yield f; k += 1
                while k < n:                       # never short
                    yield f; k += 1
                if r: r.close()
                print(f'{kind:8s} {v0:7.2f}-{v1:7.2f}  {n} frames', flush=True)

    def words(s, f, i):
        """Draw the words on screen at output frame i."""
        W, H = s.W, s.H; t = i / FPS
        for o in s.ov:
            if o['kind'] == 'claims':
                end = out_time(o['t1'])
                y = H * o['y']
                for (txt, t0), spr in zip(o['items'], o['spr']):
                    k = t - out_time(t0)
                    if k >= 0 and t < end:
                        a = clamp(k / 0.10) * clamp((end - t) / 0.12)
                        over(f, spr, W / 2, y + H * 0.02 * (1 - ease_out(clamp(k / 0.30))), s=ease_back(clamp(k / 0.30), 1.6), a=a)
                    y += spr.shape[0] * 0.92
            elif o['kind'] == 'stack':
                t0, t1 = out_time(o['t0']), out_time(o['t1'])
                if not (t0 <= t < t1): continue
                y = H * o['y']
                for j, spr in enumerate(o['spr']):
                    k = t - t0 - 0.18 * j
                    if k > 0:
                        e = ease_out(clamp(k / 0.35))
                        over(f, spr, W / 2, y + spr.shape[0] / 2 + H * 0.025 * (1 - e), a=e * clamp((t1 - t) / 0.15))
                    y += spr.shape[0] * 0.80
            elif o['kind'] == 'lockup':
                t0, t1 = out_time(o['t0']), out_time(o['t1'])
                if not (t0 <= t < t1): continue
                k = t - t0; out_a = clamp((t1 - t) / 0.18)
                bold, scr = o['spr']; cx, cy = o['pos'][0] * W, o['pos'][1] * H
                over(f, o['scrim'], cx + bold.shape[1] * 0.06, cy + bold.shape[0] * 0.3, a=clamp(k / 0.25) * out_a)
                over(f, bold, cx, cy, s=ease_back(clamp(k / 0.30), 1.6), a=clamp(k / 0.08) * out_a)
                u = clamp((k - 0.22) / 0.55)                   # the script writes on from left to right
                if u > 0:
                    sp = scr.copy(); w = sp.shape[1]; edge = int(w * (u * 1.1))
                    ramp = np.clip((edge - np.arange(w)) / max(1, w * 0.08), 0, 1)
                    sp[..., 3] = (sp[..., 3] * ramp[None, :]).astype(np.uint8)
                    over(f, sp, cx + bold.shape[1] * 0.12, cy + bold.shape[0] * 0.52, a=out_a)
        return f

    def run(s, out_video):
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{s.W}x{s.H}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                                '-pix_fmt', 'yuv420p', out_video], stdin=subprocess.PIPE)
        total = int(round(out_time(PIECES[-1][1]) * FPS))
        cuts = sorted((int(round(out_time(t) * FPS)), kind, o) for t, kind, o in TRANS)
        src = s.stream(); buf = {}; nxt = 0; LOOK = 16
        def get(j):
            nonlocal nxt
            while nxt <= min(j, total - 1):
                try: buf[nxt] = next(src)
                except StopIteration: buf[nxt] = buf[nxt - 1]
                nxt += 1
            return buf[min(j, total - 1)]
        def diff(j):
            a, b = get(j - 1), get(j)
            return float(np.mean(cv2.absdiff(_down(a, 8), _down(b, 8))))
        win = []
        for i in range(total):
            get(i + LOOK)
            while cuts and cuts[0][0] - 14 <= i:
                ce, kind, o = cuts.pop(0)
                c = max(range(ce - 2, ce + 3), key=diff)      # snap to the real change of picture
                pre, post = TDUR[kind]; win.append((c - pre, c + post, c, kind, o))
            f = buf[i]
            for w0, w1, c, kind, o in win:
                if w0 <= i < w1:
                    A = buf[i] if i < c else buf[c - 1]
                    B = buf[c] if i < c else buf[i]
                    k = (i - w0 + 0.5) / (w1 - w0)
                    f = transition(kind, o, A, B, k, (c - w0) / (w1 - w0))
            f = s.words(np.ascontiguousarray(f).copy(), i)
            enc.stdin.write(f.tobytes())
            for j in [j for j in buf if j < i - 16]: del buf[j]
        enc.stdin.close(); enc.wait()
        return total

def audio(raw, out_wav):
    f, al = [], []
    for i, (a0, a1) in enumerate(PIECES):
        f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={a1-a0-0.015:.3f}:d=0.015[a{i}]")
        al.append(f'[a{i}]')
    f.append(''.join(al) + f'concat=n={len(al)}:v=0:a=1[voice]')
    fx = [('whoosh-fast', out_time(12.10) - 0.05, -9), ('zoom-in', out_time(44.62) - 0.18, -10),
          ('sparkle', out_time(TEN_AT), -8)]
    for k, b in enumerate(ORBIT):
        fx.append(('whoosh-fast', out_time(b[2] - 0.50), -17))
        fx.append((['pop', 'bubble', 'pop', 'bubble'][k], out_time(b[2]), -11))
    for o in OVERLAYS:
        if o['kind'] == 'claims':
            fx += [('ding', out_time(t0), -13) for _, t0 in o['items']]
    for t, kind, o in TRANS:                      # quiet sounds on the bigger moves only
        if kind == 'whip': fx.append(('whoosh-fast', out_time(t) - 0.12, -17))
        if kind == 'leak': fx.append(('whoosh-deep', out_time(t) - 0.30, -18))
    ins = ['-i', raw]
    for j, (name, t, db) in enumerate(fx):
        ins += ['-i', os.path.join(SFX, name + '.wav')]
        f.append(f'[{j+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={int(t*1000)}|{int(t*1000)}[s{j}]')
    f.append('[voice]aformat=sample_rates=48000:channel_layouts=stereo[v]')
    f.append('[v]' + ''.join(f'[s{j}]' for j in range(len(fx))) + f'amix=inputs={len(fx)+1}:normalize=0:duration=first[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(f), '-map', '[a]', out_wav], check=True)

if __name__ == '__main__':
    raw, out = sys.argv[1], sys.argv[2]
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
    W = H * 9 // 16
    with tempfile.TemporaryDirectory() as td:
        Film(raw, W, H).run(os.path.join(td, 'v.mp4'))
        audio(raw, os.path.join(td, 'a.wav'))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(td, 'v.mp4'), '-i', os.path.join(td, 'a.wav'),
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
