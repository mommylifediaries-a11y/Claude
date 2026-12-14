"""Gritzo chocolate hazelnut spread reel: the cut, the B-roll and the effects, rendered frame by frame.
Raw video: the user's Google Drive file 1LA-nTiCznuhZBf-r8Zd5Seh-twLkpJBB (2158x3840, 133 s), not in the repo (415 MB).
All times are seconds of the raw video ("voice time"); the film is the voice pieces below, joined.

Usage:  ~/.venv-reel/bin/python render.py RAW.mp4 OUT.mp4 [height]      (960 = low-res preview, 3840 = 4K)
Needs assets/orbit/* from orbit_prep.py."""
import sys, os, json, subprocess, tempfile, collections, bisect
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, '..', '..', 'my-styles', 'reel-moves', 'sfx', 'sounds')
FPS = 30

# Voice kept; everything between is silence and is cut.
PIECES = [(0.00, 8.22), (10.78, 23.05), (25.50, 28.75), (30.58, 43.62), (44.62, 47.50), (49.28, 64.85), (65.05, 102.55)]

# Picture over the voice, where it is not the same moment of the raw video. (from, to, kind, args)
SEGS = [
 (3.70, 5.30, 'mommode', {}),                              # apna MOM MODE ON -> title behind her head, switch flips ON
 (5.30, 8.22, 'clip', dict(src=(8.23, 10.80))),            # kaafi brands check kiye, ingredient list compare kari -> phone (online)
 (12.10, 14.00, 'jarfly', dict(src=108.85)),               # "Gritzo" -> the jar flies out of her hand and lands on the table
 (14.00, 15.48, 'clip', dict(src=(118.43, 119.91))),       # iske ingredients dekh kar -> finger over the front label
 (19.25, 23.05, 'orbit', {}),                              # real chocolate, hazelnut, badaam, gud -> the jar alone, ingredients circle it in 3D
 # palm oil / preservatives: the label shot as it is (no zoom); a circle draws round the words, big text pops at the top
 (30.58, 32.85, 'label', dict(src=(28.83, 29.70), c=(0.402, 0.594), r=(0.145, 0.028), draw=31.92)),
 (32.85, 34.20, 'label', dict(src=(29.80, 30.68), c=(0.543, 0.457), r=(0.090, 0.034), draw=32.95)),
 (35.37, 36.57, 'clip', dict(src=(102.90, 104.10))),       # taste ka hai -> scoop
 (42.10, 43.62, 'push', dict(c=(0.82, 0.50), z=0.55)),     # Udveer tastes and thinks (his reaction), slow push to his face;
                                                           # cut before he raises his fingers, so 10 comes once
 (44.62, 47.50, 'son', {}),                                # zoom punch into Udveer's close-up, "10/10"
 (54.70, 56.00, 'clip', dict(src=(130.00, 131.30))),       # so creamy -> spoon drip
 (56.00, 56.90, 'clip', dict(src=(126.75, 127.65))),       # chocolatey -> she tastes, eyes closed
                                                           # definitely mom approved -> her own take: eats and smiles (in sync)
 (61.72, 63.18, 'clip', dict(src=(114.00, 115.46))),       # Gritzo Hazelnut Spread -> Udveer licks his fingers, loving it
 (67.40, 68.45, 'clip', dict(src=(111.05, 112.10))),       # (milk,) this chocolate spread -> spread dripping into the milk
 (72.00, 74.50, 'clip', dict(src=(115.95, 118.40))),       # bachhe ... khushi se khaa -> Udveer eating bread
 (74.50, 75.53, 'clip', dict(src=(105.85, 106.88))),       # pee lete hain -> stirring the milk (after the spread went in)
]

# The ingredients come up out of the jar one by one (her v8 note: none behind, none over the jar).
ORBIT = [  # name, tag, tag pops in (on the spoken word), place in the grid above the jar (fractions of the frame)
 ('chocolate', 'Real Chocolate', 20.00, (0.28, 0.215)),
 ('hazelnut', 'Hazelnuts', 20.72, (0.70, 0.215)),
 ('almond', 'Almonds', 21.18, (0.28, 0.395)),
 ('gud', 'Gud (Jaggery)', 22.55, (0.70, 0.395)),
]
# Transitions on the cuts (voice time of the cut, kind, options): camera moves, not effects (her v7 note).
#  slide = the camera pans across to the next shot (d = direction), tilt = it tilts down/up,
#  push = it pushes into the subject and comes out in the next shot, land = the next shot settles in,
#  cube = 3D cube turn, only where a new part of the story starts; cut = clean cut (her own in-camera move).
TRANS = [
 (5.30, 'tilt', dict(d=1)),        # mom -> phone (looking down at it)
 (10.80, 'slide', dict(d=-1)),     # phone -> mom with the jar
 (14.00, 'push', dict(f=(0.41, 0.62))),  # table jar -> its front label
 (15.48, 'land', {}),              # -> mom
 (19.25, 'cube', dict(d=1)),       # -> the ingredients (new part)
 (25.50, 'slide', dict(d=1)),      # -> mom at the table
 (30.58, 'push', dict(f=(0.45, 0.62))),  # -> palm oil label
 (32.85, 'slide', dict(d=1)),      # -> back label (the claim stays on through the move)
 (34.20, 'land', {}),              # -> mom in the kitchen
 (35.37, 'push', dict(f=(0.5, 0.62))),   # -> scoop
 (36.57, 'cube', dict(d=-1)),      # -> mom and Udveer (new part)
 (46.20, 'slide', dict(d=-1)),     # Udveer -> mom tastes
 (49.28, 'land', {}),              # jump inside her shot
 (54.70, 'push', dict(f=(0.5, 0.45))),   # -> spoon drip
 (56.00, 'blurdiss', {}),          # -> she tastes, eyes closed
 (56.90, 'land', {}),              # -> she eats and smiles
 (58.67, 'cube', dict(d=1)),       # -> "to parents" (new part)
 (61.72, 'slide', dict(d=1)),      # -> Udveer licks his fingers
 (63.18, 'slide', dict(d=-1)),     # -> mom
 (65.10, 'land', {}),              # -> mom with her hands (the food floats in)
 (67.40, 'tilt', dict(d=1)),       # -> spread into the milk
 (68.45, 'land', {}),              # -> mom
 (72.00, 'slide', dict(d=1)),      # -> Udveer eating bread
 (74.50, 'push', dict(f=(0.5, 0.5))),    # -> stirring the milk
 (75.53, 'cube', dict(d=-1)),      # -> the almond spread (new part)
 (79.80, 'slide', dict(d=1)),
 (83.77, 'blurdiss', {}),
 (90.00, 'cut', {}),               # Californian almonds, crunchy almond chunks, real chocolate: her head goes
 (93.20, 'cut', {}),               # right -> middle -> left across these cuts; clean cuts and no camera move,
 (94.63, 'cut', {}),               # so her own move reads
]
TDUR = {'slide': (5, 6), 'tilt': (5, 6), 'push': (6, 7), 'land': (0, 10), 'cube': (8, 9), 'blurdiss': (7, 8), 'cut': (0, 0)}
# Shots that keep their own motion (no added camera move); voice times.
NOCAM = [(12.10, 14.00), (19.25, 23.05), (42.10, 46.10), (90.00, 102.55)]
CONTINUOUS = [12.10, 42.10]       # effect shots that start without a cut: the shot before ends its camera move at rest

# Words and pictures drawn over the finished picture, so they stay still through the moves (voice times).
OVERLAYS = [
 dict(kind='stack', t0=12.80, t1=14.00, y=0.135, lines=[            # E49 stacking headline on the product shot
      ('Gritzo', 'PlayfairDisplay-900Italic.ttf', 0.072, (255, 249, 240), 0.0),
      ('CHOCOLATE HAZELNUT SPREAD', 'DMSans-600.ttf', 0.019, (255, 249, 240), 0.22)]),
 dict(kind='claims', t1=34.20, y=0.155, items=[('No Palm Oil', 32.17), ('No Preservatives', 33.17)]),   # E55 + T42
 dict(kind='lockup', t0=57.05, t1=58.60, pos=(0.50, 0.155), bold='Mom', script='approved'),          # E52
 dict(kind='food', t1=67.40, items=[('bread', 65.10, (0.15, 0.205)), ('roti', 65.76, (0.845, 0.205)),
                                    ('pancake', 66.30, (0.15, 0.365)), ('milk', 66.98, (0.85, 0.365))]),
 dict(kind='jar3d', t0=76.14, t1=79.78, name='almond', pos=(0.25, 0.255), h=0.20, tagpos=(0.66, 0.255), shine=(76.75, 78.70),
      tag=('Chocolate Almond Spread', 78.70)),
 dict(kind='endcard', t0=100.45, t1=102.55),
 dict(kind='lockup', t0=100.75, t1=102.55, pos=(0.47, 0.165), bold='Try it', script='today!'),      # E52 at the end
]
TEN_AT = 45.05          # Udveer says "ten"
CREAM, BROWN, ORANGE = (246, 230, 204), (58, 35, 20), (255, 166, 64)
LIGHT, PEACH, WARM = (255, 249, 240), (255, 196, 150), (255, 176, 110)     # her v8 note: light colours on screen, with a soft shadow to read
# Instagram safe area (her v8 note): nothing important above 13 % or below 80 % of the height, or in the right 12 %
# where the like / comment buttons sit.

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
# Type: two fonts only (her v8 rule): Playfair Display 900 italic for the big words, DM Sans 600 for small labels.
F_BOLD, F_SANS = 'PlayfairDisplay-900Italic.ttf', 'DMSans-600.ttf'

MM_WORDS = [('Mom', 4.18), ('Mode', 4.18)]   # 'Mom Mode' comes in as one (her v8 note)
MM_FILL, MM_GLOW = (255, 176, 110), (255, 196, 150)   # colour of the words when ON, and their glow
MM_SW, MM_ON = 4.40, 4.92                     # the switch appears; it flips ON on "on"
def mom_mode(W, H):
    """'Mom Mode' words: hollow (off) and filled (on) versions plus a warm glow, laid out across the frame."""
    px = H * 0.112
    while True:
        f = font(F_BOLD, px); gap = f.getlength(' ') * 0.9
        total = sum(f.getlength(t) for t, _ in MM_WORDS) + gap
        if total < 0.74 * W: break
        px *= 0.95
    st = max(2, int(px * 0.03)); x = (W - total) / 2; words = []
    for text, t in MM_WORDS:
        l, tp, r, b = f.getbbox(text, stroke_width=st); pad = int(px * 0.70)   # room for the glow to fade out
        size = (r - l + 2 * pad, b - tp + 2 * pad); org = (pad - l, pad - tp)
        hol = Image.new('RGBA', size, (0, 0, 0, 0))
        ImageDraw.Draw(hol).text((org[0], org[1] + px * 0.03), text, font=f, fill=(0, 0, 0, 0), stroke_width=st + 1, stroke_fill=(40, 25, 15, 150))
        hol = hol.filter(ImageFilter.GaussianBlur(px * 0.03))
        ImageDraw.Draw(hol).text(org, text, font=f, fill=(255, 255, 255, 90), stroke_width=st, stroke_fill=MM_FILL + (255,))
        fil = Image.new('RGBA', size, (0, 0, 0, 0))
        sh = Image.new('RGBA', size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((org[0], org[1] + px * 0.04), text, font=f, fill=(40, 25, 15, 170))
        fil = Image.alpha_composite(fil, sh.filter(ImageFilter.GaussianBlur(px * 0.05)))
        ImageDraw.Draw(fil).text(org, text, font=f, fill=MM_FILL + (255,), stroke_width=max(1, st // 2), stroke_fill=LIGHT + (255,))
        glo = Image.new('RGBA', size, (0, 0, 0, 0))
        ImageDraw.Draw(glo).text(org, text, font=f, fill=MM_GLOW + (255,), stroke_width=st * 4, stroke_fill=MM_GLOW + (255,))
        glo = glo.filter(ImageFilter.GaussianBlur(px * 0.16))
        bgra = lambda im: np.array(im)[..., [2, 1, 0, 3]]
        w = f.getlength(text)
        words.append(dict(t=t, x=x + (l + r) / 2, hollow=bgra(hol), fill=bgra(fil), glow=bgra(glo)))
        x += w + gap
    return words

def pill(text, H):
    """Small cream name tag with dark brown text, as an RGBA array."""
    f = font(F_SANS, H * 0.024)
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
    f = font(F_BOLD, H * 0.072)
    text = '10/10'
    st = int(H * 0.007)
    l, t, r, b = f.getbbox(text, stroke_width=st)
    pad = int(H * 0.02)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l + st, pad - t + st * 1.5), text, font=f, fill=(0, 0, 0, 150), stroke_width=st,
                            stroke_fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(st)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=LIGHT + (255,), stroke_width=st,
                            stroke_fill=ORANGE + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def claim(text, W, H):
    """Cream pill: green tick + the claim in Playfair italic (E55 claim box)."""
    f = font(F_SANS, H * 0.031)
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
def rot_scale(img, sc, ang, p=(0.5, 0.5), dx=0.0, dy=0.0):
    """Scale and turn the picture about point p (0-1), then shift by (dx, dy) fractions of the frame."""
    H, W = img.shape[:2]
    M = cv2.getRotationMatrix2D((p[0] * W, p[1] * H), ang, sc)
    M[0, 2] += dx * W; M[1, 2] += dy * H
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def cube(A, B, k, d):
    """3D cube turn: A on the front face turns away, B on the side face turns to the front; the camera pulls back a little."""
    H, W = A.shape[:2]
    th = np.radians(90 * ease_io(k)) * (-d)
    D = 2.4 * W
    g = 1 - 0.22 * np.sin(np.pi * k)                 # pull back mid-turn so the cube reads
    bg = defocus(mix(A, B, ease_io(k)), 0.05 * W)
    out = (bg.astype(np.float32) * 0.35).astype(np.uint8)
    def proj(x, y, z):                                # cube centre at depth W/2, rotate about the vertical axis
        X = x * np.cos(th) - z * np.sin(th); Z = x * np.sin(th) + z * np.cos(th) + W / 2
        f = D / (D + Z) * g
        return [W / 2 + X * f, H / 2 + y * f], Z
    faces = []
    # A: front face (x from -W/2 to W/2 at z = -W/2)
    qa, za = zip(*[proj(x, y, -W / 2) for x, y in [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]])
    na = np.cos(th)                                    # how much it faces the camera
    faces.append((np.mean([z for z in za]), A, qa, na))
    # B: side face, sharing A's edge on the side the cube turns towards
    xs = W / 2 * d
    pts = [(xs, -H / 2, -W / 2), (xs, -H / 2, W / 2), (xs, H / 2, W / 2), (xs, H / 2, -W / 2)] if d > 0 else \
          [(xs, -H / 2, W / 2), (xs, -H / 2, -W / 2), (xs, H / 2, -W / 2), (xs, H / 2, W / 2)]
    qb, zb = zip(*[proj(*p) for p in pts])
    nb = abs(np.sin(th))
    faces.append((np.mean(zb), B, qb, nb))
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    for z, img, q, nrm in sorted(faces, key=lambda x: -x[0]):
        if nrm < 0.03: continue
        M = cv2.getPerspectiveTransform(src, np.float32(q))
        lit = (img.astype(np.float32) * (0.55 + 0.45 * nrm)).astype(np.uint8)
        cv2.warpPerspective(lit, M, (W, H), dst=out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    return out

def transition(kind, o, A, B, k, c):
    """A = outgoing frame, B = incoming frame, k = progress 0..1, c = where the cut sits in k."""
    H, W = A.shape[:2]
    if kind in ('slide', 'tilt'):                     # the camera pans (or tilts) from one shot to the next
        e = ease_io(k); d = o.get('d', 1); out = np.empty_like(B)
        z = 1 + 0.05 * np.sin(np.pi * k)               # leans in a touch while it moves
        if kind == 'slide':
            n = int(W * e)
            if d > 0: out[:, :W - n] = A[:, n:]; out[:, W - n:] = B[:, :n]
            else: out[:, n:] = A[:, :W - n]; out[:, :n] = B[:, W - n:]
            return scale_at(smear(out, 0.14 * W * np.sin(np.pi * k)), z)
        n = int(H * e)
        if d > 0: out[:H - n] = A[n:]; out[H - n:] = B[:n]
        else: out[n:] = A[:H - n]; out[:n] = B[H - n:]
        return scale_at(smear(out, 0.08 * H * np.sin(np.pi * k), vertical=True), z)
    if kind == 'push':                               # push into the subject, come out in the next shot
        p = o.get('f', (0.5, 0.5))
        if k < c: u = k / c; return radial(scale_at(A, 1 + 0.5 * ease_in(u), p), 0.10 * u, p)
        u = (k - c) / (1 - c); e = ease_out(u)
        b = radial(scale_at(B, 1 + 0.25 * (1 - e)), 0.09 * (1 - u))
        return mix(scale_at(A, 1.5, p), b, clamp(u / 0.25))
    if kind == 'land':                               # the next shot arrives a little big and turned, and settles
        e = ease_out(k)
        b = rot_scale(B, 1 + 0.10 * (1 - e), 2.2 * (1 - e), (0.5, 0.45), 0, 0.02 * (1 - e))
        if k < 0.35: b = smear(b, 0.04 * H * (1 - k / 0.35), vertical=True)
        return mix(A, b, clamp(k / 0.25)) if k < 0.25 else b
    if kind == 'cube':
        return cube(A, B, k, o.get('d', 1))
    if kind == 'blurdiss':
        e = ease_io(k)
        a = defocus(scale_at(A, 1 + 0.06 * e), 0.02 * W * e)
        b = defocus(scale_at(B, 1.05 - 0.05 * e), 0.02 * W * (1 - e))
        return mix(a, b, e)
    raise ValueError(kind)

# ---------------------------------------------------------------- 3D cut-outs (jars, food)
def card3d(spr, ay, s=1.0, shade=True):
    """Turn a BGRA cut-out about its vertical axis by ay degrees, in perspective, scaled by s."""
    h, w = spr.shape[:2]
    if abs(s - 1) > 1e-3:
        spr = cv2.resize(spr, (max(2, int(w * s)), max(2, int(h * s))), interpolation=cv2.INTER_AREA); h, w = spr.shape[:2]
    a = np.radians(ay); D = 2.0 * max(w, h); px, py = int(0.12 * w) + 2, int(0.12 * h) + 2
    pts = []
    for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        X, Z = x * np.cos(a), x * np.sin(a); f = D / (D + Z)
        pts.append([X * f + w / 2 + px, y * f + h / 2 + py])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(pts))
    out = cv2.warpPerspective(spr, M, (w + 2 * px, h + 2 * py), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                              borderValue=(0, 0, 0, 0))
    if shade: out[..., :3] = (out[..., :3] * (0.80 + 0.20 * np.cos(a))).astype(np.uint8)
    return out

def shine(spr, pos, width=0.10, amt=0.55):
    """A diagonal band of light across a cut-out; pos -0.3..1.3 is where the band is."""
    h, w = spr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = (xx / w * 0.8 + yy / h * 0.45) / 1.25 - pos
    band = np.exp(-d * d / (2 * width ** 2)) * amt * (spr[..., 3:4] / 255.0)[..., 0]
    out = spr.copy()
    out[..., :3] = np.clip(spr[..., :3] + (255 - spr[..., :3].astype(np.float32)) * band[..., None], 0, 255).astype(np.uint8)
    return out

def shadow_of(spr, blur, alpha=0.5):
    """Soft black shadow with the cut-out's shape."""
    sh = np.zeros_like(spr)
    sh[..., 3] = (cv2.GaussianBlur(spr[..., 3], (0, 0), max(1, blur)) * alpha).astype(np.uint8)
    return sh

def rot2d(spr, ang):
    """Turn a BGRA sprite in the picture plane (degrees), keeping all of it."""
    if abs(ang) < 0.2: return spr
    h, w = spr.shape[:2]; R = int(np.hypot(w, h)) + 2
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1); M[0, 2] += (R - w) / 2; M[1, 2] += (R - h) / 2
    return cv2.warpAffine(spr, M, (R, R), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

def toggle(W, H, u, alpha=1.0):
    """Mom Mode switch, like a phone's on/off switch: light grey track when off, green when on, a round white knob.
    u = 0 off (knob left) .. 1 on (knob right). BGRA, drawn 2x for smooth edges."""
    k = 2; tw, th = int(0.20 * W * k), int(0.12 * W * k); pad = int(0.03 * W * k)
    im = Image.new('RGBA', (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + th * 0.10, pad + tw, pad + th * 1.10), th // 2, fill=(0, 0, 0, 90))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(th * 0.12)))
    d = ImageDraw.Draw(im)
    off, on = np.array((229, 229, 234)), np.array((52, 199, 89))
    col = tuple(int(v) for v in off + (on - off) * clamp(u)) + (255,)
    d.rounded_rectangle((pad, pad, pad + tw, pad + th), th // 2, fill=col)
    r = th / 2 - th * 0.07; cx = pad + th / 2 + (tw - th) * u; cy = pad + th / 2
    kn = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(kn).ellipse((cx - r, cy - r + th * 0.06, cx + r, cy + r + th * 0.06), fill=(0, 0, 0, 70))
    im = Image.alpha_composite(im, kn.filter(ImageFilter.GaussianBlur(th * 0.05)))
    ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255))
    im = im.resize((im.width // k, im.height // k), Image.LANCZOS)
    a = np.array(im)[..., [2, 1, 0, 3]]
    if alpha < 1: a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
    return a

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
                            text_sprite(o['script'], F_BOLD, H * 0.050, PEACH, shadow=210)]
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
        P, Q, Z = (0.405, 0.73), (0.5, 0.62), 1.03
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
        s.badge = {n: badge(cv2.imread(os.path.join(b, n + '.png'), cv2.IMREAD_UNCHANGED), 0.20 * W) for n, *_ in ORBIT}
        # the jar that flies from her hand onto the table: cut out of the table shot; the table without it
        s.plate = cv2.resize(cv2.imread(os.path.join(b, 'plate.jpg')), (W, H), interpolation=cv2.INTER_AREA)
        ys, xs = np.where(m > 20)
        bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        s.fjar = np.dstack([fr[by0:by1, bx0:bx1], m[by0:by1, bx0:bx1]])
        s.fjar_c = ((bx0 + bx1) / 2 / W, (by0 + by1) / 2 / H); s.fjar_bot = by1 / H
        s.mm = mom_mode(W, H)
        # food stickers (her picture) and the two Gritzo jars (her gritzo.com screenshots)
        s.food = {}
        for n_ in ['bread', 'roti', 'pancake', 'milk']:
            im = cv2.imread(os.path.join(HERE, 'assets', 'icons', n_ + '.png'), cv2.IMREAD_UNCHANGED)
            sc = 0.22 * W / max(im.shape[:2]); s.food[n_] = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        s.brand = {n_: cv2.imread(os.path.join(HERE, 'assets', 'brand', n_ + '.png'), cv2.IMREAD_UNCHANGED) for n_ in ['almond', 'hazelnut']}
        def by_h(img, h):
            sc = h / img.shape[0]; return cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        for o in s.ov:
            if o['kind'] == 'jar3d':
                o['spr'] = by_h(s.brand[o['name']], o['h'] * H); o['tagspr'] = pill(o['tag'][0], H)
        s.endjar = {n_: by_h(im, 0.27 * H) for n_, im in s.brand.items()}
        gw, gh = int(0.95 * W), int(0.16 * H)            # a pool of warm light for the jars to stand on
        pool = np.zeros((gh, gw, 4), np.uint8)
        cv2.ellipse(pool, (gw // 2, gh // 2), (int(gw * 0.40), int(gh * 0.30)), 0, 0, 360, (150, 205, 255, 150), -1)
        pool[..., 3] = cv2.GaussianBlur(pool[..., 3], (0, 0), gh * 0.14); s.pool = pool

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
        if kind == 'clip':
            src = grab(s.raw, a['src'][0], a['src'][1], W, H)
            for i in range(n):
                yield src[min(len(src) - 1, int(i * len(src) / n))]
        elif kind == 'mommode':
            # "apna MOM MODE ON": the words rise from behind her head (her cut-out stays in front), the switch flips ON
            r = Reader(s.raw, v0, n, W, H)
            for i in range(n):
                f = r.read(); t = v0 + i / FPS
                lay = f.copy()
                on = clamp((t - MM_ON) / 0.10)
                pop = 1 + 0.07 * np.sin(np.pi * clamp((t - MM_ON) / 0.28))
                y0 = 0.172 * H
                for wd in s.mm:
                    k = t - wd['t']
                    if k <= 0: continue
                    e = ease_out(clamp(k / 0.40)); al = clamp(k / 0.12)
                    x, y = wd['x'], y0 + 0.045 * H * (1 - e)
                    if on > 0: over(lay, wd['glow'], x, y, s=pop, a=on * (0.95 - 0.55 * clamp((t - MM_ON) / 0.5)))
                    if on < 1: over(lay, wd['hollow'], x, y, s=pop, a=al * (1 - on))
                    if on > 0: over(lay, wd['fill'], x, y, s=pop, a=al * on)
                mk = cv2.imread(os.path.join(HERE, 'assets', 'mommode', f'{min(i, 50):03d}.png'), 0)
                mk = cv2.GaussianBlur(cv2.resize(mk, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), max(0.8, W / 600))
                mk = mk.astype(np.float32)[..., None] / 255
                f = (lay * (1 - mk) + f * mk).astype(np.uint8)
                k = t - MM_SW
                if k > 0:
                    u = ease_back(clamp((t - MM_ON) / 0.22), 1.6) if t > MM_ON else 0.0
                    over(f, toggle(W, H, u), 0.19 * W, 0.275 * H, s=max(0.01, ease_back(clamp(k / 0.30), 1.8)), a=clamp(k / 0.08))
                k = t - MM_ON
                if 0 < k < 0.8:                            # sparkles burst round the switch and the words
                    for j in range(12):
                        ang = j * 2 * np.pi / 12 + 0.4; u2 = clamp(k / 0.8)
                        cx, cy = (0.19 * W, 0.275 * H) if j % 2 else (W / 2, y0)
                        d = ((0.08 + 0.08 * ease_out(u2)) if j % 2 else (0.16 + 0.22 * ease_out(u2))) * W
                        star(f, int(cx + np.cos(ang) * d), int(cy + np.sin(ang) * d * 0.45), H * 0.010 * (1 - 0.6 * u2), 0.9 * (1 - u2))
                yield f
            r.close()
        elif kind == 'jarfly':
            # "Gritzo": the jar leaves her hand, flies up and over (one turn) and lands on the table; the camera follows it
            tr = s.track_jar()
            p0 = tr[min(len(tr) - 1, int(round((v0 - 12.0) * FPS)))]
            p1 = s.fjar_c; jar = s.fjar; s0 = 0.115 * H / jar.shape[0]
            pc = (0.70, 0.06)
            FLY = 0.52; T1 = v0 + FLY
            r = Reader(s.raw, v0, int(FLY * FPS) + 3, W, H)
            prod = Reader(s.raw, a['src'], n, W, H)
            shm = np.zeros((H, W), np.float32)
            cv2.ellipse(shm, (int(p1[0] * W), int(s.fjar_bot * H - 0.008 * H)), (int(jar.shape[1] * 0.42), int(0.016 * H)), 0, 0, 360, 1.0, -1)
            shm = cv2.GaussianBlur(shm, (0, 0), W * 0.012)[..., None]
            def at(k):
                u = 0.45 * k + 0.55 * ease_io(k)
                x = (1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * pc[0] + u * u * p1[0]
                y = (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * pc[1] + u * u * p1[1]
                return x * W, y * H, s0 + (1 - s0) * ease_io(k), 360 * ease_io(k)
            def remove_jar(img, c):
                d = 4; sm = _down(img, d); mk = np.zeros(sm.shape[:2], np.uint8)
                cv2.ellipse(mk, (int(c[0] * W / d), int(c[1] * H / d)), (int(0.10 * W / d), int(0.075 * H / d)), 0, 0, 360, 255, -1)
                fill = _up(cv2.inpaint(sm, mk, 5, cv2.INPAINT_TELEA), img)
                al = cv2.GaussianBlur(_up(mk, img), (0, 0), W * 0.012).astype(np.float32)[..., None] / 255
                return (img * (1 - al) + fill * al).astype(np.uint8)
            for i in range(n):
                t = v0 + i / FPS; k = (t - v0) / FLY
                if k < 1:
                    her = remove_jar(r.read(), tr[min(len(tr) - 1, int(round((t - 12.0) * FPS)))])
                    hb = defocus(scale_at(her, 1 + 0.35 * ease_in(k), p0), 0.045 * W * clamp(k / 0.35))
                    pb = defocus(scale_at(s.plate, 1 + 0.30 * (1 - ease_out(k)), (p1[0], s.fjar_bot)),
                                 0.045 * W * (1 - clamp((k - 0.35) / 0.65)))
                    f = mix(hb, pb, ease_io(clamp((k - 0.20) / 0.40)))
                    if k > 0.5:                            # its shadow grows on the table as it comes down
                        f = (f * (1 - 0.6 * clamp((k - 0.5) / 0.5) * shm)).astype(np.uint8)
                    for g, ga in ((0.10, 0.15), (0.05, 0.25), (0.0, 1.0)):   # a faint trail behind it
                        if k - g < 0: continue
                        x, y, sc, ang = at(k - g)
                        spr = rot2d(cv2.resize(jar, (max(2, int(jar.shape[1] * sc)), max(2, int(jar.shape[0] * sc))),
                                               interpolation=cv2.INTER_AREA), ang)
                        over(f, spr, x, y, a=ga)
                    yield f
                else:
                    f = prod.read(); kb = t - T1
                    bump = 0.03 * np.exp(-kb / 0.07) * np.cos(kb * 38)
                    push = 0.05 * (t - T1) / max(0.1, v1 - T1)
                    f = rot_scale(f, 1 + push + abs(bump), 0, (p1[0], 0.62), 0, -0.4 * bump)
                    if kb < 0.35:                          # a soft ring of light where it lands
                        u = kb / 0.35; rg = np.zeros((H, W), np.float32); jw = jar.shape[1]
                        cv2.ellipse(rg, (int(p1[0] * W), int(s.fjar_bot * H)), (int(jw * (0.5 + 0.6 * u)), int(0.03 * H * (1 + u))),
                                    0, 0, 360, 1.0, max(2, int(W * 0.006)), cv2.LINE_AA)
                        rg = cv2.GaussianBlur(rg, (0, 0), 2.5)[..., None] * 0.30 * (1 - u)
                        f = (f * (1 - rg) + 245 * rg).astype(np.uint8)
                    yield f
            r.close(); prod.close()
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
                    cx, cy = 0.29 * W, 0.20 * H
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
            # each ingredient rises out of the jar on its word, turning in 3D, into a 2 x 2 grid above the jar
            # (same size, all in front, never over the jar), its name under it
            x0, y0, x1, y1 = s.jbox
            sx, sy = (x0 + x1) / 2, y0 + 0.08 * (y1 - y0)        # the mouth of the jar
            for i in range(n):
                t = v0 + i / FPS
                f = s.obg.copy(); late = []
                for j, (name, tag, tg, slot) in enumerate(ORBIT):
                    u = clamp((t - (tg - 0.45)) / 0.60)
                    if u <= 0: continue
                    e = ease_out(u); X, Y = slot[0] * W, slot[1] * H
                    x = sx + (X - sx) * e
                    y = sy + (Y - sy) * e - 0.05 * H * np.sin(np.pi * e)
                    sc = 0.35 + 0.65 * ease_back(u, 1.3)
                    side = -1 if slot[0] < 0.5 else 1
                    ay = side * 80 * (1 - e) + 10 * np.sin(2 * np.pi * 0.4 * t + j * 1.6)
                    y += 0.005 * H * np.sin(2 * np.pi * 0.6 * t + j * 1.7) * e
                    spr, soft, shd = s.badge[name]
                    c3 = card3d(spr, ay, sc)
                    it = (name, tg, x, y, c3, shd, sc, clamp(u / 0.25))
                    (late if u > 0.25 else []).append(it)
                    if u <= 0.25:                          # still coming out of the jar: behind it
                        over(f, c3, x, y, a=it[7])
                f[:] = (f * (1 - s.omask) + s.ojar * s.omask).astype(np.uint8)
                for name, tg, x, y, c3, shd, sc, al in late:
                    over(f, shd, x, y + 0.03 * H * sc, s=sc, a=al * 0.7)
                    over(f, c3, x, y, a=al)
                    k = t - tg
                    if k > 0:
                        tg_ = s.tag[name]; D = s.badge[name][0].shape[0] * sc
                        over(f, tg_, x, y + D / 2 + tg_.shape[0] * 0.55, s=ease_back(clamp(k / 0.22)), a=clamp(k / 0.08))
                yield zoom(f, 1 + 0.04 * i / n, (0.5, 0.6))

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
            elif o['kind'] == 'food':
                # bread, roti, pancake, milk: real food cut-outs pop in on each word and float in 3D; then fly past the camera
                end = out_time(o['t1'])
                if t >= end: continue
                for j, (name, tw, pos) in enumerate(o['items']):
                    k = t - out_time(tw)
                    if k < 0: continue
                    side = -1 if pos[0] < 0.5 else 1
                    e = ease_back(clamp(k / 0.42), 1.7)
                    ex = ease_in(clamp((t - (end - 0.24)) / 0.24))
                    ay = 14 * np.sin(2 * np.pi * 0.42 * t + j * 1.3) + side * 75 * (1 - ease_out(clamp(k / 0.55)))
                    rz = 5 * np.sin(2 * np.pi * 0.55 * t + j * 2.1) - side * 12 * (1 - ease_out(clamp(k / 0.5)))
                    c3 = rot2d(card3d(s.food[name], ay, max(0.02, e) * (1 + 0.8 * ex)), rz)
                    bob = 0.006 * H * np.sin(2 * np.pi * 0.65 * t + j * 1.9)
                    x = pos[0] * W + side * 0.35 * W * ex
                    y = pos[1] * H + bob + 0.06 * H * (1 - ease_out(clamp(k / 0.42))) + (pos[1] - 0.3) * H * 0.5 * ex
                    al = clamp(k / 0.08) * (1 - ex)
                    over(f, shadow_of(c3, c3.shape[0] * 0.045, 0.42), x + 0.012 * W, y + 0.035 * H, a=al)
                    over(f, c3, x, y, a=al)
            elif o['kind'] == 'jar3d':
                # the almond spread jar swings in beside her in 3D, turns gently in the light; its name pops on "almond"
                t0, t1 = out_time(o['t0']), out_time(o['t1'])
                if not (t0 <= t < t1): continue
                k, kx = t - t0, t1 - t
                ein = ease_out(clamp(k / 0.70)); eback = ease_back(clamp(k / 0.70), 1.4)
                eout = ease_in(clamp(1 - kx / 0.32))
                sd = -1 if o['pos'][0] < 0.5 else 1     # comes in from (and leaves to) its own side
                spr = o['spr']
                for ts in o['shine']:
                    u = (t - out_time(ts)) / 0.65
                    if 0 <= u <= 1: spr = shine(spr, -0.3 + 1.6 * u)
                ay = -sd * 85 * (1 - eback) + 13 * np.sin(2 * np.pi * 0.30 * k) + sd * 88 * eout
                c3 = card3d(spr, ay, 1 - 0.2 * eout)
                x = (o['pos'][0] + sd * (0.55 * (1 - ein) + 0.40 * eout)) * W
                y = o['pos'][1] * H + 0.010 * H * np.sin(2 * np.pi * 0.45 * k)
                al = clamp(k / 0.12) * (1 - eout)
                over(f, s.pool, x, y + spr.shape[0] * 0.50, s=0.55, a=al * 0.8)
                over(f, shadow_of(c3, c3.shape[0] * 0.04, 0.45), x + 0.015 * W, y + 0.022 * H, a=al)
                over(f, c3, x, y, a=al)
                kt = t - out_time(o['tag'][1])
                if kt > 0:
                    tg = o['tagspr']; tx, ty = o['tagpos'][0] * W, o['tagpos'][1] * H
                    over(f, tg, tx, ty, s=max(0.01, ease_back(clamp(kt / 0.25))), a=clamp(kt / 0.08) * (1 - eout))
            elif o['kind'] == 'endcard':
                # the end: her shot goes soft and dark, both Gritzo jars swing in on a pool of light, with reflections
                t0, t1 = out_time(o['t0']), out_time(o['t1'])
                if not (t0 <= t < t1): continue
                k = t - t0; e = ease_io(clamp(k / 0.45))
                bg = defocus(f, 0.035 * W * e).astype(np.float32)
                yy = np.linspace(-1, 1, H)[:, None, None]
                f[:] = np.clip(bg * (1 - 0.50 * e) * (1 - 0.25 * e * yy ** 2), 0, 255).astype(np.uint8)
                base = 0.66 * H
                over(f, s.pool, W / 2, base + 0.005 * H, a=e)
                for j, (name, px, side) in enumerate([('hazelnut', 0.29, -1), ('almond', 0.66, 1)]):
                    kk = k - 0.10 - 0.16 * j
                    if kk < 0: continue
                    eb = ease_back(clamp(kk / 0.65), 1.3); eo = ease_out(clamp(kk / 0.65))
                    spr = s.endjar[name]
                    u = (t - out_time(101.35) - 0.1 * j) / 0.6
                    if 0 <= u <= 1: spr = shine(spr, -0.3 + 1.6 * u)
                    ay = -side * (16 + 70 * (1 - eb)) + 4 * np.sin(2 * np.pi * 0.4 * kk + j)
                    c3 = card3d(spr, ay)
                    x = (px + side * 0.6 * (1 - eo)) * W
                    y = base - spr.shape[0] / 2 - 0.006 * H * np.sin(2 * np.pi * 0.5 * kk + j * 1.5)
                    al = clamp(kk / 0.10)
                    ref = c3[::-1].copy()                  # reflection on the glossy floor, fading down
                    ramp = np.clip(1 - np.linspace(0, 1, ref.shape[0]) / 0.45, 0, 1) * 0.28
                    ref[..., 3] = (ref[..., 3] * ramp[:, None]).astype(np.uint8)
                    over(f, ref, x, y + spr.shape[0] - 0.003 * H, a=al)   # mirrored about the jar's foot
                    over(f, c3, x, y, a=al)
                ks = k - 0.9
                if 0 < ks < 1.2:
                    for j in range(8):
                        ang = j * 2 * np.pi / 8 + 0.2; u2 = clamp(ks / 1.2)
                        d = (0.30 + 0.12 * ease_out(u2)) * W
                        star(f, int(W / 2 + np.cos(ang) * d), int(base - 0.15 * H + np.sin(ang) * d * 0.55),
                             H * 0.010 * (1 - 0.5 * u2), 0.85 * np.sin(np.pi * u2))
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
        fr = lambda t: int(round(out_time(t) * FPS))
        cuts = sorted((fr(t), kind, o) for t, kind, o in TRANS)
        # shots, for the camera moves: every cut, every joint between voice pieces, every inserted shot
        bt = {t for t, *_ in TRANS} | {a0 for a0, _ in PIECES} | {x[0] for x in SEGS if x[2] != 'mommode'} | \
             {x[1] for x in SEGS if x[2] != 'mommode'}
        bnd = []
        for f0 in sorted(fr(t) for t in bt if t < PIECES[-1][1]):
            if not bnd or f0 - bnd[-1] > 3: bnd.append(f0)
        nocam = [(fr(a0) - 3, fr(a1) - 3 if a1 < PIECES[-1][1] else total) for a0, a1 in NOCAM]
        cont = [fr(t) for t in CONTINUOUS]
        MOVES = ['in', 'right', 'out', 'left', 'in', 'up', 'out', 'right', 'in', 'left']
        def cam(j, img):
            """A slow camera move inside each shot: push in, pull out, drift left/right, rise; it starts again on every cut."""
            q = bisect.bisect_right(bnd, j) - 1
            st = bnd[q] if q >= 0 else 0; en = bnd[q + 1] if q + 1 < len(bnd) else total
            if any(x0 <= st < x1 for x0, x1 in nocam): return img
            L = max(1, en - st); u = (j - st) / L; dur = L / FPS
            e = 0.35 * u + 0.65 * ease_io(u)
            amp = min(0.075, 0.026 * dur + 0.012); dr = min(0.022, 0.008 * dur + 0.004)
            mv = 'pull' if any(abs(en - c) <= 3 for c in cont) else MOVES[q % len(MOVES)]
            p = (0.5, 0.40)
            if mv == 'in': return scale_at(img, 1 + amp * e, p)
            if mv == 'out': return scale_at(img, 1 + amp * (1 - e), p)
            if mv == 'pull': return scale_at(img, 1 + amp * (1 - ease_io(u)), p)
            sc = 1 + 2.3 * dr
            if mv == 'right': return rot_scale(img, sc, 0, p, -dr * (2 * e - 1), 0)
            if mv == 'left': return rot_scale(img, sc, 0, p, dr * (2 * e - 1), 0)
            return rot_scale(img, sc, 0, p, 0, dr * (2 * e - 1))           # up
        src = s.stream(); buf = {}; cbuf = {}; nxt = 0; LOOK = 16
        def get(j):
            nonlocal nxt
            while nxt <= min(j, total - 1):
                try: buf[nxt] = next(src)
                except StopIteration: buf[nxt] = buf[nxt - 1]
                nxt += 1
            return buf[min(j, total - 1)]
        def C(j):
            if j not in cbuf: cbuf[j] = cam(j, get(j))
            return cbuf[j]
        def diff(j):
            a, b = get(j - 1), get(j)
            return float(np.mean(cv2.absdiff(_down(a, 8), _down(b, 8))))
        win = []
        for i in range(total):
            get(i + LOOK)
            while cuts and cuts[0][0] - 14 <= i:
                ce, kind, o = cuts.pop(0)
                c = max(range(ce - 2, ce + 3), key=diff)      # snap to the real change of picture
                for q, b0 in enumerate(bnd):                   # and start the shot's camera move there
                    if abs(b0 - ce) <= 3: bnd[q] = c
                pre, post = TDUR[kind]; win.append((c - pre, c + post, c, kind, o))
            f = C(i)
            for w0, w1, c, kind, o in win:
                if w0 <= i < w1:
                    A = C(i) if i < c else C(c - 1)
                    B = C(c) if i < c else C(i)
                    k = (i - w0 + 0.5) / (w1 - w0)
                    f = transition(kind, o, A, B, k, (c - w0) / (w1 - w0))
            f = s.words(np.ascontiguousarray(f).copy(), i)
            enc.stdin.write(f.tobytes())
            for j in [j for j in buf if j < i - 16]: del buf[j]
            for j in [j for j in cbuf if j < i - 16]: del cbuf[j]
        enc.stdin.close(); enc.wait()
        return total

def audio(raw, out_wav):
    f, al = [], []
    for i, (a0, a1) in enumerate(PIECES):
        f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={a1-a0-0.015:.3f}:d=0.015[a{i}]")
        al.append(f'[a{i}]')
    f.append(''.join(al) + f'concat=n={len(al)}:v=0:a=1[voice]')
    fx = [('pop', out_time(MM_WORDS[0][1]), -15), ('pop', out_time(MM_WORDS[1][1]), -15),      # Mom ... Mode
          ('bubble', out_time(MM_SW), -16), ('click', out_time(MM_ON), -6), ('sparkle', out_time(MM_ON), -13),  # ... ON
          ('whoosh-fast', out_time(12.10) - 0.04, -10), ('impact', out_time(12.10 + 0.52) - 0.02, -15),   # the jar flies, lands
          ('zoom-in', out_time(44.62) - 0.18, -10), ('sparkle', out_time(TEN_AT), -8)]
    for k, b in enumerate(ORBIT):
        fx.append(('whoosh-fast', out_time(b[2] - 0.50), -17))
        fx.append((['pop', 'bubble', 'pop', 'bubble'][k], out_time(b[2]), -11))
    for o in OVERLAYS:
        if o['kind'] == 'claims':
            fx += [('ding', out_time(t0), -13) for _, t0 in o['items']]
        if o['kind'] == 'food':
            fx += [(['pop', 'bubble'][j % 2], out_time(t0), -12) for j, (_, t0, _) in enumerate(o['items'])]
            fx.append(('whoosh-fast', out_time(o['t1']) - 0.25, -19))
        if o['kind'] == 'jar3d':
            fx += [('whoosh-deep', out_time(o['t0']) - 0.05, -15), ('sparkle', out_time(o['tag'][1]), -14)]
        if o['kind'] == 'endcard':
            fx += [('whoosh-deep', out_time(o['t0']), -14), ('sparkle', out_time(101.35), -13)]
    for t, kind, o in TRANS:                      # soft air on the camera moves; nothing on the clean cuts
        if kind in ('slide', 'tilt'): fx.append(('swipe', out_time(t) - 0.12, -21))
        if kind == 'cube': fx.append(('whoosh-deep', out_time(t) - 0.28, -17))
        if kind == 'push': fx.append(('whoosh-fast', out_time(t) - 0.15, -21))
    ins = ['-i', raw]
    for j, (name, t, db) in enumerate(fx):
        ins += ['-i', os.path.join(SFX, name + '.wav')]
        f.append(f'[{j+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={int(t*1000)}|{int(t*1000)}[s{j}]')
    f.append('[voice]aformat=sample_rates=48000:channel_layouts=stereo[v]')
    f.append('[v]' + ''.join(f'[s{j}]' for j in range(len(fx))) + f'amix=inputs={len(fx)+1}:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]')   # no clipping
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
