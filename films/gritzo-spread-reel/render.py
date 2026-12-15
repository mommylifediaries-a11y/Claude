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
PIECES = [(0.00, 8.22), (10.78, 23.05), (25.50, 28.75), (30.58, 43.62), (44.62, 47.50), (49.28, 64.85), (65.05, 102.95)]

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
 (34.20, 36.57, 'clip', dict(src=(102.90, 105.27))),       # par asli taste to taste ka hai -> the scoop, texture (v10: longer)
     # Udveer tastes and thinks (his reaction), slow push to his face;
                                                           # cut before he raises his fingers, so 10 comes once
 (44.62, 47.50, 'son', {}),                                # zoom punch into Udveer's close-up, "10/10"
 (54.70, 56.90, 'clip', dict(src=(130.00, 132.20))),       # so creamy, chocolatey -> the spoon drip, the texture, one long shot (v10)
                                                           # definitely mom approved -> her own take: eats and smiles (in sync)
 (61.72, 63.18, 'clip', dict(src=(114.00, 115.46))),       # Gritzo Hazelnut Spread -> Udveer licks his fingers, loving it
 (67.75, 69.25, 'clip', dict(src=(111.05, 112.55))),       # (milk,) this chocolate spread -> spread dripping into the milk
 (72.00, 74.28, 'clip', dict(src=(115.95, 118.23))),       # bachhe ... khushi se -> Udveer eating bread
 (74.28, 75.53, 'clip', dict(src=(105.85, 107.10))),       # pee lete hain -> stirring the milk (after the spread went in)
 (100.56, 102.95, 'hero', dict(src=108.00)),              # aap bhi aaj hi order karein -> the jar by the plant (real), TRY IT TODAY
]
# Reframe cuts (v10): a long talking shot is cut to a closer framing of the same take, like a second camera.
# v11 (her note): only gentle reframes, so faces stay inside Instagram's safe area.
REFRAME = {}   # v12: no reframes (her note: no zooming in)

# The ingredients come up out of the jar one by one (her v8 note: none behind, none over the jar).
ORBIT = [  # name, tag, tag pops in (on the spoken word), place in the grid above the jar (fractions of the frame)
 ('chocolate', 'Real Chocolate', 20.00, (0.28, 0.215)),
 ('hazelnut', 'Hazelnuts', 20.72, (0.70, 0.215)),
 ('almond', 'Almonds', 21.18, (0.28, 0.395)),
 ('gud', 'Gud (Jaggery)', 22.55, (0.70, 0.395)),
]
# Transitions on the cuts (voice time of the cut, kind, options). Like her reference creator reels (R9, R10): mostly
# clean cuts on the voice, and a move only where the picture gives a reason, each kind different:
#  push = into the jar and out in the close-up (T43), whip = flicked pan to the other person (T20), punch = jump in
#  her own shot lands zoomed and settles (T22), leak = warm light between parts (T19, as in R10), cube = 3D turn into
#  the ingredients, tilt = looking down, blurdiss = focus pull, title = the words stay while the picture cuts (T42).
TRANS = [   # v14, her picks: push, blur, zoom, left-to-right swipe, focus pull, speed-ramp whip, "she stays, the
             # scene changes", soft golden / white light. Each kind has one job, so the reel speaks one language:
             #   golden light  = into a texture shot (the chocolate itself)    white light = a new part of the story
             #   zoom          = into the product / a close-up                 whip (L->R) = Udveer / energy
             #   focus pull    = a jump inside the same take                   push (L->R) / blur = between talking shots
             #   she stays     = Mom Mode, and the last line into the real jar
 (5.30, 'stay', dict(side=1)),                     # she stays in front while the phone shot sweeps in behind her
 (10.80, 'glow', dict(tone='white')),              # new part: she found it
 (14.00, 'zoomthru', {}),                          # into the jar, onto its front label
 (15.48, 'slide', dict(d=-1)),                     # push back to her
 (19.25, 'focus', {}),                             # focus pulls onto the ingredients
 (25.50, 'slide', dict(d=-1)),                     # push back to her
 (30.58, 'zoomthru', {}),                          # into the label: No Palm Oil
 (32.85, 'ramp', {}),                              # swipe along to the back label: No Preservatives
 (34.20, 'glow', dict(tone='gold')),               # golden light into the texture (the scoop)
 (36.57, 'blurdiss', {}),                          # to her and Udveer
 (44.62, 'ramp', {}),                              # Udveer: 10/10
 (46.20, 'blurdiss', {}),
 (49.28, 'focus', {}),                             # same take, the jump is hidden in a focus pull
 (54.70, 'glow', dict(tone='gold')),               # golden light into the texture (the spoon drip)
 (56.90, 'blurdiss', {}),
 (58.67, 'slide', dict(d=-1)),
 (61.72, 'ramp', {}),                              # Udveer licking his fingers
 (63.18, 'blurdiss', {}),
 (65.10, 'focus', {}),
 (67.75, 'zoomthru', {}),                          # into the milk
 (69.25, 'blurdiss', {}),
 (72.00, 'ramp', {}),                              # Udveer eating bread
 (74.28, 'slide', dict(d=-1)),                     # the stirring
 (75.53, 'glow', dict(tone='white')),              # new part: the almond spread
 (79.80, 'focus', {}),
 (83.77, 'slide', dict(d=-1)),
 (90.00, 'blurdiss', {}),
 (93.20, 'orbit', dict(d=1)),                      # the camera arc round her three angles
 (94.63, 'orbit', dict(d=1)),
 (96.02, 'focus', {}),
 (100.56, 'stay', {}),                             # she stays while the real jar's shot opens behind her, then fades into it
]
TDUR = {'rm': (8, 8), 'focus': (9, 10), 'ramp': (6, 6), 'glow': (9, 11), 'stay': (13, 9), 'slide': (6, 7), 'tilt': (6, 7), 'push': (6, 7), 'land': (0, 11), 'cube': (8, 9), 'blurdiss': (7, 8), 'cut': (0, 0),
        'whip': (5, 6), 'punch': (0, 12), 'leak': (9, 12), 'orbit': (8, 9), 'zoomthru': (6, 7), 'spin': (6, 7), 'zoomcut': (7, 3),
        'cutout': (9, 10), 'circle': (1, 13), 'band': (1, 13), 'strips': (1, 15), 'drip': (2, 17), 'xzoom': (8, 8), 'card': (1, 16), 'enter': (14, 2)}
# Shots that keep their own motion (no added camera move); voice times.
NOCAM = [(12.10, 14.00), (19.25, 23.05), (90.00, 97.88), (100.56, 102.95)]
CONTINUOUS = [12.10]       # effect shots that start without a cut: the shot before ends its camera move at rest

# Words and pictures drawn over the finished picture, so they stay still through the moves (voice times).
# Words (v11, her pick "3"): DM Serif Display upright in cream with italic accents in light peach, sharp, the
# lines evenly and closely spaced; League Gothic only for MOM MODE. Lines: (text, 'reg' | 'it', cap height).
OVERLAYS = [   # v14: her concept board: the words sit on the jar's own label colour (gold; lilac for the almond
               # spread), one font, one size, upright only, in empty space (never on the jar or a face)
 dict(kind='stack', t0=12.80, t1=14.00, y=0.135, lines=['Gritzo', 'Chocolate Hazelnut Spread']),
 dict(kind='stack', t0=31.49, t1=32.85, y=0.715, lines=['No Palm Oil']),
 dict(kind='stack', t0=32.95, t1=34.20, y=0.748, lines=['No Preservatives']),
 dict(kind='stack', t0=57.05, t1=58.60, y=0.14, lines=['Definitely', 'Mom Approved']),
 dict(kind='food', t1=67.75, items=[('bread', 65.10, (0.135, 0.195)), ('roti', 65.76, (0.378, 0.185)),
                                    ('pancake', 66.30, (0.622, 0.185)), ('milk', 66.98, (0.865, 0.195))]),
 dict(kind='jar', t0=76.14, t1=79.70, name='almond', pos=(0.21, 0.275), h=0.19),
 dict(kind='stack', t0=76.30, t1=79.70, y=0.20, x=0.66, lines=['Chocolate Almond', 'Spread']),
 dict(kind='stack', t0=80.72, t1=83.65, y=0.66, lines=['Real Almond Chunks', 'For That Extra Crunch']),
 dict(kind='carousel', y=0.68, t1=96.00, items=[(('Californian Almonds',), 91.50, 93.20), (('Crunchy Almond Chunks',), 93.20, 94.63),
                                                  (('Real Chocolate',), 94.63, None)]),
 dict(kind='stack', t0=100.85, t1=102.95, y=0.14, lines=['Try It Today', 'gritzo.com']),
]
# v15 (her note: "me in front, feathered, a shot behind me"): voice window, source clip behind her
BGSWAP = [
 (0.30, 2.66, (114.00, 115.46)),     # "Udveer kaafi time se chocolate spread maang raha tha" -> Udveer licking his fingers behind her
 (15.70, 19.16, (121.00, 124.60)),   # "finally... I am bringing something good at home" -> the jar's back label behind her
 (98.32, 100.50, (8.23, 10.80)),     # "maine to apna pack order kar diya hai" -> ordering on gritzo.com behind her
]
HERO_Z = 1.15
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
# Type: one look for the whole reel (her v8 rule): every big word in League Gothic (tall, straight), white with a
# soft shadow; DM Sans 600 only for small lines. No boxes, no pills, no other colours.
F_BIG, F_SANS = 'LeagueGothic.ttf', 'DMSans-600.ttf'
WHITE = (255, 255, 255)
def cap_px(cap_h):
    """Font size whose capital letters are cap_h pixels tall."""
    l, t, r, b = font(F_BIG, 200).getbbox('H'); return cap_h * 200 / (b - t)
def big(text, cap_h, shadow=175):
    return text_sprite(text, F_BIG, cap_px(cap_h), WHITE, shadow=shadow)
def small(text, px, track=0.18):
    return text_sprite(text, F_SANS, px, WHITE, shadow=175, track=track)

MM_T, MM_SW, MM_ON = 4.18, 4.40, 4.92     # MOM MODE rises (as one) / the switch appears / it flips ON on "on"
def mom_mode(W, H):
    """MOM MODE in tall white letters (League Gothic); the bottom of the letters goes behind her head."""
    spr = big('MOM MODE', 0.125 * H)
    if spr.shape[1] > 0.90 * W:
        sc = 0.90 * W / spr.shape[1]; spr = cv2.resize(spr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    glow = np.zeros_like(spr); glow[..., :3] = 255
    glow[..., 3] = cv2.GaussianBlur(cv2.dilate(spr[..., 3], np.ones((5, 5), np.uint8)), (0, 0), H * 0.012)
    return dict(spr=spr, glow=glow)

F_SERIF, F_SERIF_IT = 'DMSerifDisplay-Regular.ttf', 'DMSerifDisplay-Italic.ttf'
CREAM_T, PEACH_T = (255, 246, 232), (255, 196, 176)
def serif(text, cap_h, style='reg', maxw=None):
    """Her style 3: DM Serif Display upright in cream, or italic in light peach; cap_h = capital height in pixels."""
    fn = F_SERIF if style == 'reg' else F_SERIF_IT
    l, t, r, b = font(fn, 200).getbbox('H'); px = cap_h * 200 / (b - t)
    spr = text_sprite(text, fn, px, CREAM_T if style == 'reg' else PEACH_T, shadow=160)
    if maxw and spr.shape[1] > maxw:
        sc = maxw / spr.shape[1]; spr = cv2.resize(spr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    return spr
def ink(spr):
    """Rows of a sprite where the letters themselves are (not the shadow): top, bottom."""
    cnt = (spr[..., 3] >= 200).sum(1)
    rows = np.where(cnt > 0)[0]
    if not len(rows): return (0, spr.shape[0] - 1)
    base = np.where(cnt >= 0.25 * cnt.max())[0][-1]      # the baseline: descenders (p, y, f) are left out
    return (rows[0], base)
def line_pos(sprs, ytop, gap):
    """Centre y of each line so the gap between the letters of one line and the next is always `gap`."""
    out, y = [], ytop
    for spr in sprs:
        it, ib = ink(spr); out.append(y - it + spr.shape[0] / 2); y += (ib - it) + gap
    return out

LABEL_GOLD, LABEL_LILAC, LABEL_INK = (98, 176, 233), (196, 146, 196), (16, 28, 62)    # BGR, from the jars' labels
LABEL_CAP = 0.024            # one size for every word on screen (capital height, fraction of the height)
def label(lines, H, fill='gold', cap=LABEL_CAP):
    """Words on a soft rounded panel in the jar's label colour: DM Serif Display, upright, chocolate brown, one size."""
    ss = 3; ch = cap * H * ss
    f = font(F_SERIF, 200); l, t, r, b = f.getbbox('H'); px = ch * 200 / (b - t); f = font(F_SERIF, px)
    boxes = [f.getbbox(x) for x in lines]
    tw = max(bx[2] - bx[0] for bx in boxes); gap = 0.62 * ch
    pw, ph = int(tw + 1.5 * ch), int(len(lines) * ch + (len(lines) - 1) * gap + 1.3 * ch)
    pad = int(0.5 * ch)
    im = Image.new('RGBA', (pw + 2 * pad, ph + 2 * pad), (0, 0, 0, 0))
    col = {'gold': LABEL_GOLD, 'lilac': LABEL_LILAC}[fill][::-1]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + int(0.10 * ch), pad + pw, pad + ph + int(0.10 * ch)], int(0.42 * ch), fill=(40, 18, 8, 95))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(0.25 * ch)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([pad, pad, pad + pw, pad + ph], int(0.42 * ch), fill=col + (255,))
    y = pad + 0.65 * ch
    for x, bx in zip(lines, boxes):
        d.text((pad + pw / 2 - (bx[2] - bx[0]) / 2 - bx[0], y - t * px / 200), x, font=f, fill=LABEL_INK[::-1] + (255,))
        y += ch + gap
    a = np.array(im)[..., [2, 1, 0, 3]]
    return cv2.resize(a, (a.shape[1] // ss, a.shape[0] // ss), interpolation=cv2.INTER_AREA)

def pill(text, H):
    """Name under an ingredient: the same label, same font."""
    return label([text], H, cap=0.019)

def ten_sprite(H):
    return label(['10/10'], H, cap=0.040)

def text_sprite(text, fname, px, fill, shadow=150, track=0.0, ss=4):
    """Words as an RGBA sprite with a soft drop shadow; track = extra letter spacing (fraction of size). Drawn ss times
    bigger and scaled down, so small words stay sharp and evenly spaced (v11: no gaps inside words)."""
    if ss > 1:
        big_ = text_sprite(text, fname, px * ss, fill, shadow, track, ss=1)
        h, w = big_.shape[:2]
        return cv2.resize(big_, (max(1, w // ss), max(1, h // ss)), interpolation=cv2.INTER_AREA)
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
    col = np.stack([135 + 90 * np.exp(-d * d / 0.004), 198 + 45 * np.exp(-d * d / 0.004), np.full_like(d, 255)], -1)   # golden to white
    lay = cv2.resize((band[..., None] * col).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    f = img.astype(np.float32)
    return np.clip(255 - (255 - f) * (255 - lay) / 255, 0, 255).astype(np.uint8)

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

_PM = {}
def person_mask(img):
    """Soft mask of the person in a frame (rembg, human model), cached."""
    key = img[::41, ::37].tobytes()
    if key not in _PM:
        from rembg import remove, new_session
        if 'ses' not in _PM: _PM['ses'] = new_session('u2net_human_seg')
        H, W = img.shape[:2]; sc = 540 / W
        small = cv2.resize(img, (540, int(H * sc)), interpolation=cv2.INTER_AREA)
        rgba = np.array(remove(Image.fromarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB)), session=_PM['ses']))
        m = cv2.resize(rgba[..., 3], (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
        m = np.clip((m - 0.15) / 0.7, 0, 1)
        _PM[key] = cv2.GaussianBlur(m, (0, 0), max(1.0, W / 260))       # feathered edge
    return _PM[key]
MASKS = {}      # cut-out masks for the cut-out transitions (filled by Film)
def transition(kind, o, A, B, k, c):
    """A = outgoing frame, B = incoming frame, k = progress 0..1, c = where the cut sits in k."""
    f = _transition(kind, o, A, B, k, c)
    if kind in ('slide', 'blurdiss', 'ramp', 'zoomthru'):   # a soft golden-white light leak sweeps across at the cut
        f = leak(f, -0.35 + 1.7 * k, 0.55 * np.sin(np.pi * k) ** 1.2)
    return f

def _transition(kind, o, A, B, k, c):
    H, W = A.shape[:2]
    if kind in ('slide', 'tilt'):                     # the camera pans (or tilts) from one shot to the next:
        e = ease_io(k); d = o.get('d', 1); sn = np.sin(np.pi * k)     # both shots travel, soft join, motion blur
        vert = kind == 'tilt'; L = H if vert else W; n = L * e * d
        def sh(img, off):
            M = np.float32([[1, 0, 0], [0, 1, off]]) if vert else np.float32([[1, 0, off], [0, 1, 0]])
            return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        a, b = sh(A, -n), sh(B, L * d - n)
        seam = L - n if d > 0 else -n
        xx = np.arange(L, dtype=np.float32)
        m = np.clip((xx - seam) / (0.18 * L) * d + 0.5, 0, 1)
        m = m[:, None, None] if vert else m[None, :, None]
        out = (a * (1 - m) + b * m).astype(np.uint8)
        return smear(out, (0.06 * H if vert else 0.08 * W) * sn * sn, vertical=vert)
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
    if kind == 'whip':                               # a fast flicked pan with heavy motion blur (T20, her pick in R2)
        e = ease_io(k); out = np.empty_like(B); n = int(W * e); d = o.get('d', 1)
        if d > 0: out[:, :W - n] = A[:, n:]; out[:, W - n:] = B[:, :n]
        else: out[:, n:] = A[:, :W - n]; out[:, :n] = B[:, W - n:]
        return smear(out, 0.32 * W * np.sin(np.pi * k))
    if kind == 'punch':                              # the next shot lands zoomed in and settles with a bounce (T22)
        z = 1 + 0.2 * (1 - ease_back(k)); out = scale_at(B, max(z, 0.985))
        return radial(out, 0.08 * (1 - k)) if k < 0.5 else out
    if kind == 'leak':                               # warm light leak sweeps across while the shots cross (T19)
        pos = -0.3 + 1.6 * k; st = 0.9 * np.sin(np.pi * k)
        if k < c: return leak(A, pos, st)
        return leak(mix(A, B, ease_io(clamp((k - c) / (1 - c) / 0.5))), pos, st)
    if kind == 'cutout':                             # T14: she (cut out) stays in front while the next shot slides in
        m = MASKS.get(o['mask'] + str(o.get('idx', 0)))  # behind her, then she whips off the other way
        e = ease_io(clamp(k / 0.75)); n = int(W * e)
        bg = np.empty_like(B); bg[:, :W - n] = A[:, n:] if n < W else bg[:, :0]; bg[:, W - n:] = B[:, :n]
        bg = smear(bg, 0.06 * W * np.sin(np.pi * clamp(k / 0.75)))
        if m is None or k > 0.97: return bg
        u = clamp((k - 0.62) / 0.35); off = -int(W * 1.1 * ease_in(u))
        her = A if k < c else A
        fg = cv2.warpAffine(her, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))
        mm = cv2.warpAffine(m, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))[..., None]
        if u > 0: fg = smear(fg, 0.25 * W * np.sin(np.pi * u)); mm = smear((mm * 255).astype(np.uint8), 0.25 * W * np.sin(np.pi * u)).astype(np.float32)[..., None] / 255 if mm.ndim == 3 else mm
        return (bg * (1 - mm) + fg * mm).astype(np.uint8)
    if kind in ('circle', 'band', 'strips', 'drip', 'card'):   # reveals: the old shot holds, the new one opens over it
        if k < c: return A
        u = (k - c) / (1 - c); e = ease_io(u)
        if kind == 'circle':                         # T16: a circle opens from a face, thin white edge
            fx, fy = o.get('f', (0.5, 0.5)); cx, cy = int(fx * W), int(fy * H)
            rmax = np.hypot(max(cx, W - cx), max(cy, H - cy)) + 4; r = max(1, int(rmax * e))
            m = np.zeros((H, W), np.float32); cv2.circle(m, (cx, cy), r, 1.0, -1, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
            out = (A * (1 - 0.35 * e)) * (1 - m) + B * m
            if e < 0.98: cv2.circle(out, (cx, cy), r, (255, 255, 255), max(1, W // 300), cv2.LINE_AA)
            return np.clip(out, 0, 255).astype(np.uint8)
        if kind == 'band':                           # T27: a thin band across the middle opens up and down
            hh = max(1, int(H / 2 * e)); yy = np.abs(np.arange(H) - H / 2)
            m = np.clip((hh - yy) / 3 + 0.5, 0, 1).astype(np.float32)[:, None, None]
            bb = scale_at(B, 1.06 - 0.06 * e)
            return ((A * (1 - 0.35 * e)) * (1 - m) + bb * m).astype(np.uint8)
        if kind == 'strips':                         # four strips of the new shot slide in, from above and below in turn
            out = (A * (1 - 0.35 * e)).astype(np.uint8); sw = W / 4
            for j in range(4):
                p = ease_out(clamp((u - 0.10 * j) / 0.60)); dy = int((1 - p) * H * (1 if j % 2 else -1))
                x0, x1 = int(j * sw), int((j + 1) * sw)
                st = np.roll(B[:, x0:x1], dy, axis=0)
                if dy > 0: st[:dy] = out[:dy, x0:x1]
                elif dy < 0: st[dy:] = out[dy:, x0:x1]
                out[:, x0:x1] = st
            return out
        if kind == 'drip':                           # chocolate drip: the new shot runs down over the old one in drips,
            if 'drip' not in _LEAK:                  # with a glossy chocolate edge
                rng = np.random.default_rng(5); xs = np.arange(W, dtype=np.float32)
                prof = np.zeros(W, np.float32)
                for _ in range(9):
                    c0 = rng.uniform(0, W); wd = rng.uniform(0.025, 0.06) * W; ln = rng.uniform(0.10, 0.28)
                    prof = np.maximum(prof, ln * np.exp(-((xs - c0) / wd) ** 2))
                prof += 0.02 * np.sin(xs / W * 9.0)
                _LEAK['drip'] = prof
            prof = _LEAK['drip']
            front = (-0.30 + 1.65 * e) * H + prof * H * (1 - 0.3 * e)
            yy = np.arange(H, dtype=np.float32)[:, None]
            m = np.clip((front[None, :] - yy) / 2.0, 0, 1)[..., None]
            edge = np.clip(1 - np.abs(front[None, :] - yy) / (0.010 * H), 0, 1)[..., None]
            out = A * (1 - m) + B * m
            choc = np.array([28, 52, 92], np.float32)            # BGR: milk chocolate
            out = out * (1 - 0.85 * edge) + choc * 0.85 * edge
            hl = np.clip(1 - np.abs(front[None, :] - 0.004 * H - yy) / (0.002 * H), 0, 1)[..., None]
            out = out + 90 * hl * (e < 0.97)
            return np.clip(out, 0, 255).astype(np.uint8)
        if kind == 'card':                           # the old shot shrinks to a rounded card and flies up, the new one is under it
            s1 = 1 - 0.16 * ease_out(clamp(u / 0.35)); dy = -1.15 * H * ease_in(clamp((u - 0.25) / 0.75))
            bb = (scale_at(B, 1.05 - 0.05 * e) * (0.65 + 0.35 * e)).astype(np.uint8)
            cw, ch = int(W * s1), int(H * s1)
            card = cv2.resize(A, (cw, ch), interpolation=cv2.INTER_AREA)
            rr = int(0.05 * W); mk = np.zeros((ch, cw), np.uint8)
            cv2.rectangle(mk, (rr, 0), (cw - rr, ch), 255, -1); cv2.rectangle(mk, (0, rr), (cw, ch - rr), 255, -1)
            for (x_, y_) in [(rr, rr), (cw - rr, rr), (rr, ch - rr), (cw - rr, ch - rr)]: cv2.circle(mk, (x_, y_), rr, 255, -1, cv2.LINE_AA)
            spr = np.dstack([card, mk])
            if u > 0.25: spr = smear(spr, 0.10 * H * np.sin(np.pi * clamp((u - 0.25) / 0.75)), vertical=True)
            out = bb.copy()
            sh = np.zeros((ch, cw, 4), np.uint8); sh[..., 3] = (mk * 0.55).astype(np.uint8)
            over(out, cv2.GaussianBlur(sh, (0, 0), W * 0.02), W / 2, H / 2 + dy + 0.015 * H)
            over(out, spr, W / 2, H / 2 + dy)
            return out
    if kind == 'xzoom':                              # T31: both shots push in about 10 % while they dissolve
        e = ease_io(k)
        return mix(scale_at(A, 1 + 0.10 * e), scale_at(B, 1.10 - 0.10 * e + 0.0), e)
    if kind == 'enter':                              # T25: the next shot's subject (the real jar, cut out of it) slides in
        m = MASKS.get('hero')                         # over the current shot first, lands where it sits, then its shot appears
        if k >= c or m is None: return B if k >= c else A
        u = k / c; e = ease_out(u); off = int(W * 0.9 * (1 - e))
        fg = cv2.warpAffine(B, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))
        mm = cv2.warpAffine(m, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))[..., None]
        if u < 0.8: fg = smear(fg, 0.10 * W * (1 - e)); mm = smear((mm[..., 0] * 255).astype(np.uint8), 0.10 * W * (1 - e)).astype(np.float32)[..., None] / 255
        base = (A * (1 - 0.25 * e)).astype(np.float32)
        return np.clip(base * (1 - mm) + fg * mm, 0, 255).astype(np.uint8)
    if kind == 'zoomthru':                           # zoom through: the shot rushes in, the next one settles out of it
        if k < c:
            u = ease_in(k / c); return radial(scale_at(A, 1 + 0.30 * u), 0.10 * u)
        u = (k - c) / (1 - c); e = ease_out(u)
        return radial(scale_at(B, 1 + 0.30 * (1 - e)), 0.10 * (1 - e))
    if kind == 'spin':                               # a smooth turn: the shot turns and zooms away, the next turns in
        d = o.get('d', 1)
        if k < c:
            u = ease_in(k / c); img, ang, sc = A, 22 * u * d, 1 + 0.35 * u; sp = 6 * u
        else:
            u = 1 - ease_out((k - c) / (1 - c)); img, ang, sc, sp = B, -22 * u * d, 1 + 0.35 * u, 6 * u
        acc = np.zeros(img.shape, np.float32)            # spin blur: several turned copies
        for j in range(5): acc += rot_scale(img, sc, ang + sp * (j - 2) / 2 * d)
        return (acc / 5).astype(np.uint8)
    if kind == 'zoomcut':                            # a smooth zoom into the closer framing of the same take
        z, p = o.get('z', 1.06), o.get('f', (0.5, 0.4))
        if k < c:
            u = ease_in(k / c); return radial(scale_at(A, 1 + (z - 1) * u, p), 0.05 * u, p)
        return radial(B, 0.05 * (1 - (k - c) / (1 - c)), p)
    if kind == 'orbit':                              # the camera arcs round her to the next angle (v10): the picture
        e = ease_io(k); d = o.get('d', 1); sn = np.sin(np.pi * k)   # travels sideways and turns a little, soft seam
        n = W * e * d
        a = cv2.warpAffine(A, np.float32([[1, 0, -n], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        b = cv2.warpAffine(B, np.float32([[1, 0, W * d - n], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        seam = W - n if d > 0 else -n
        xx = np.arange(W, dtype=np.float32)
        m = np.clip((xx - seam) / (0.22 * W) * d + 0.5, 0, 1)[None, :, None]
        out = (a * (1 - m) + b * m).astype(np.uint8)
        out = smear(out, 0.05 * W * sn * sn)
        y = 0.055 * sn * d                             # the turn: one side of the frame comes nearer
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dst = np.float32([[0, -y * H], [W, y * H], [W, H - y * H], [0, H + y * H]])
        out = cv2.warpPerspective(out, cv2.getPerspectiveTransform(src, dst), (W, H), borderMode=cv2.BORDER_REFLECT)
        return scale_at(out, 1 + 0.07 * sn)
    if kind == 'focus':                              # focus pull: A slips out of focus into soft light, B comes into focus
        ra = 0.030 * W * ease_io(clamp(k / 0.55)); rb = 0.030 * W * (1 - ease_io(clamp((k - 0.45) / 0.55)))
        w = ease_io(clamp((k - 0.3) / 0.4)); g = 0.08 * np.sin(np.pi * k)
        out = mix(defocus(A, ra), defocus(B, rb), w).astype(np.float32)
        return np.clip(out * (1 + g) + 14 * g, 0, 255).astype(np.uint8)
    if kind == 'ramp':                               # speed-ramped whip, left to right: the camera swings from A to B
        u = k * k * (3 - 2 * k); u = u * u * (3 - 2 * u)               # slow - very fast - slow
        x0 = int(round(W * (1 - u)))
        strip = np.hstack([B, A]); out = np.ascontiguousarray(strip[:, x0:x0 + W])
        return smear(out, 0.17 * W * np.sin(np.pi * k) ** 2)
    if kind == 'glow':                               # soft golden (or white) light blooms, the shots cross inside it
        tone = np.array([150, 214, 255] if o.get('tone') == 'gold' else [246, 248, 255], np.float32)   # BGR
        g = 0.72 * np.sin(np.pi * k) ** 1.5
        base = mix(A, B, ease_io(clamp((k - 0.35) / 0.30))).astype(np.float32)
        bloom = cv2.GaussianBlur(base, (0, 0), 0.035 * W)
        out = base + 0.35 * g * bloom
        out = 255 - (255 - out) * (1 - g * tone / 255)                  # screen the light over the picture
        return np.clip(out, 0, 255).astype(np.uint8)
    if kind == 'stay':                               # she stays in front while the next shot opens behind her (wipe up),
        m = person_mask(A)                           # then she fades into it
        r = clamp(k / 0.62); e = ease_io(r)
        if o.get('side'):                            # the next shot sweeps in from the side behind her, motion-blurred
            xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
            wm = np.broadcast_to(np.clip((xx - (1.1 - 1.3 * e)) / 0.10, 0, 1), (H, W))
            bb = smear(B, 0.12 * W * np.sin(np.pi * r))
        else:
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
            wm = np.broadcast_to(np.clip((yy - (1.1 - 1.45 * e)) / 0.16, 0, 1), (H, W)); bb = B
        back = A.astype(np.float32) * (1 - wm[..., None]) + bb.astype(np.float32) * wm[..., None]
        u = clamp((k - 0.52) / 0.30)                 # then she leaves: a quick whip off to the left, no see-through ghost
        off = -W * 1.15 * ease_in(u)
        M = np.float32([[1, 0, off], [0, 1, 0]])
        her = cv2.warpAffine(A, M, (W, H)); mm = cv2.warpAffine(m, M, (W, H))
        if u > 0:
            px = 0.22 * W * np.sin(np.pi * u); her = smear(her, px)
            mm = smear((mm * 255).astype(np.uint8), px).astype(np.float32) / 255
        fg = mm[..., None]
        return np.clip(back * (1 - fg) + her.astype(np.float32) * fg, 0, 255).astype(np.uint8)
    if kind == 'blurdiss':
        e = ease_io(k)
        a = defocus(scale_at(A, 1 + 0.06 * e), 0.02 * W * e)
        b = defocus(scale_at(B, 1.05 - 0.05 * e), 0.02 * W * (1 - e))
        return mix(a, b, e)
    raise ValueError(kind)

_GRADE = {}
def grade(img):
    """One calm film look for every shot (v10): soft S-curve, lifted blacks, warm highlights, gentle vignette."""
    H, W = img.shape[:2]
    if (W, H) not in _GRADE:
        x = np.arange(256, dtype=np.float32) / 255
        y = x - 0.022 * np.sin(2 * np.pi * (x - 0.5))              # gentle S
        y = 0.010 + 0.990 * y                                      # a touch of matte
        lut = np.stack([y * (1 - 0.02 * x), y, np.minimum(1, y * (1 + 0.025 * x))], -1)   # B G R: warm highlights
        yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
        vig = (1 - 0.08 * np.clip((xx ** 2) * 0.7 + (yy ** 2) * 0.5, 0, 1) ** 1.3).astype(np.float32)[..., None]
        _GRADE[(W, H)] = (np.clip(lut * 255, 0, 255).astype(np.uint8), vig)
    lut, vig = _GRADE[(W, H)]
    out = np.dstack([cv2.LUT(img[..., c], lut[:, c]) for c in range(3)]).astype(np.float32)
    gr = out.mean(2, keepdims=True); out = gr + (out - gr) * 1.06          # a little richer colour
    return np.clip(out * vig, 0, 255).astype(np.uint8)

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
        s.ov = []; s._shade = None                  # words on screen, drawn over the finished picture
        for o in OVERLAYS:
            o = dict(o)
            GAP = 0.014 * H
            if o['kind'] == 'claims':
                o['spr'] = [serif(t, sz * H, st, 0.86 * W) for t, st, sz, _ in o['items']]
                o['ys'] = line_pos(o['spr'], o['y'] * H, GAP)   # (unused in v14)
            if o['kind'] == 'carousel':
                o['spr'] = [[label(list(ls), H, o.get('fill', 'gold'))] for ls, *_ in o['items']]
                o['ys'] = [[o['y'] * H] for _ in o['spr']]
            if o['kind'] == 'stack':
                o['spr'] = [label(o['lines'], H, o.get('fill', 'gold'))]
                o['ys'] = [o['y'] * H + o['spr'][0].shape[0] / 2]     # y = top of the panel
            if 't1' in o:
                T1 = out_time(o['t1']); T0 = out_time(o.get('t0', min([x[1] for x in o.get('items', [])] or [o['t1'] - 5])))
                for tc, kd, _ in TRANS:
                    ws = out_time(tc) - TDUR[kd][0] / FPS
                    if T0 + 0.4 < ws < T1 + 0.25: T1 = min(T1, ws - 0.04)
                o['T1'] = T1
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
        bg = cv2.GaussianBlur(s.ojar, (0, 0), H * 0.007).astype(np.float32)
        yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
        vig = 1 - 0.15 * np.clip(xx ** 2 * 0.6 + yy ** 2 * 0.8, 0, 1)
        s.obg = np.clip(bg * 0.97 * vig[..., None], 0, 255).astype(np.uint8)
        ys, xs = np.where(mm > 128)
        s.jbox = (xs.min(), ys.min(), xs.max(), ys.max())
        s.badge = {n: badge(cv2.imread(os.path.join(b, n + '.png'), cv2.IMREAD_UNCHANGED), 0.20 * W) for n, *_ in ORBIT}
        # the jar that flies from her hand onto the table: cut out of the table shot; the table without it
        s.plate = cv2.resize(cv2.imread(os.path.join(b, 'plate.jpg')), (W, H), interpolation=cv2.INTER_AREA)
        ys, xs = np.where(m > 20)
        bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        s.fjar = np.dstack([fr[by0:by1, bx0:bx1], m[by0:by1, bx0:bx1]])
        s.fjar_c = ((bx0 + bx1) / 2 / W, (by0 + by1) / 2 / H); s.fjar_bot = by1 / H
        s.jfull = (bx0, by0, bx1, by1)
        s.jmask = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255
        s.mm = mom_mode(W, H)
        mk = cv2.imread(os.path.join(HERE, 'assets', 'mommode', '048.png'), 0)
        mk = cv2.GaussianBlur(cv2.resize(mk, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), max(0.8, W / 500))
        MASKS['mommode48'] = mk.astype(np.float32) / 255
        hm = zoom(cv2.merge([m, m, m]), HERO_Z, (0.5, 0.76), (0.5, 0.645))[..., 0]
        MASKS['hero'] = cv2.GaussianBlur(hm, (0, 0), 1.0).astype(np.float32) / 255
        # food stickers (her picture) and the two Gritzo jars (her gritzo.com screenshots)
        s.food = {}                                   # (v15: smaller, in a row above her head)
        for n_ in ['bread', 'roti', 'pancake', 'milk']:
            im = cv2.imread(os.path.join(HERE, 'assets', 'icons', n_ + '.png'), cv2.IMREAD_UNCHANGED)
            sc = 0.20 * W / max(im.shape[:2]); s.food[n_] = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        s.brand = {n_: cv2.imread(os.path.join(HERE, 'assets', 'brand', n_ + '.png'), cv2.IMREAD_UNCHANGED) for n_ in ['almond', 'hazelnut']}
        def by_h(img, h):
            sc = h / img.shape[0]; return cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        # the almond jar made to sit on the real table (v11): softened and warmed like the camera's picture
        aj = s.brand['almond'].astype(np.float32)
        aj[..., :3] = cv2.GaussianBlur(aj[..., :3], (0, 0), 1.6) * np.array([0.90, 0.95, 1.0]) * 0.93 + 6
        s.ajar = np.clip(aj, 0, 255).astype(np.uint8)
        s.jmask_full = m

    def place_jar(s, img, cx, bottom, h, behind=False):
        """Stand the almond jar on the real table: contact shadow, size h, centred at cx, its base at `bottom`.
        behind=True: the real hazelnut jar stays in front of it."""
        W, H = s.W, s.H
        sc = h / s.ajar.shape[0]; spr = cv2.resize(s.ajar, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, (int(cx), int(bottom - 0.004 * H)), (int(spr.shape[1] * 0.47), int(0.012 * H)), 0, 0, 360, 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), W * 0.010)[..., None]
        out = img.astype(np.float32) * (1 - 0.55 * sh)
        lay = np.zeros((H, W, 4), np.float32)
        x = int(cx - spr.shape[1] / 2); y = int(bottom - spr.shape[0])
        xa, ya = max(0, x), max(0, y); xb, yb = min(W, x + spr.shape[1]), min(H, y + spr.shape[0])
        lay[ya:yb, xa:xb] = spr[ya - y:yb - y, xa - x:xb - x]
        al = lay[..., 3:] / 255
        if behind: al = al * (1 - s.jmask[..., None])
        out = out * (1 - al) + lay[..., :3] * al
        return np.clip(out, 0, 255).astype(np.uint8)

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
        elif kind == 'hero':
            # the ending (v11): the real hazelnut jar by the plant with the almond jar beside it, just behind; slow push
            r = Reader(s.raw, a['src'], n, W, H)
            x0, y0, x1, y1 = s.jfull
            jh = (y1 - y0) * 0.86
            for i in range(n):
                f = r.read()                       # v12: the real jar only (her note: no pasted jars)
                u = i / max(1, n - 1)
                yield zoom(f, HERO_Z, (0.5, 0.76), (0.5, 0.645 - 0.02 * ease_io(u)))
            r.close()
        elif kind == 'almondjar':
            # the almond spread standing on the same table, where the hazelnut jar stood; slow push in
            x0, y0, x1, y1 = s.jfull
            base = s.place_jar(s.plate.copy(), (x0 + x1) / 2, y1, (y1 - y0) * 1.0)
            rng = np.random.default_rng(3)
            for i in range(n):
                u = i / max(1, n - 1)
                f = zoom(base, 1.15 + 0.06 * ease_io(u), (0.42, 0.76), (0.5, 0.64))
                g = rng.normal(0, 2.2, f.shape[:2]).astype(np.float32)[..., None]   # the camera's grain, so the still breathes
                yield np.clip(f + g, 0, 255).astype(np.uint8)
        elif kind == 'mommode':
            # "apna MOM MODE ON": MOM MODE rises as one from behind her head (her cut-out stays in front, only the
            # bottom of the letters is hidden); it is dim until "on", when the green switch flips and it lights up
            r = Reader(s.raw, v0, n, W, H)
            spr, glow = s.mm['spr'], s.mm['glow']
            yc = 0.205 * H - 0.125 * H * 0.12
            for i in range(n):
                f = r.read(); t = v0 + i / FPS
                lay = f.copy(); k = t - MM_T
                if k > 0:
                    e = ease_out(clamp(k / 0.45)); on = clamp((t - MM_ON) / 0.10)
                    pop = 1 + 0.05 * np.sin(np.pi * clamp((t - MM_ON) / 0.25))
                    y = yc + 0.07 * H * (1 - e)
                    if on > 0: over(lay, glow, W / 2, y, s=pop, a=0.85 * on * (1 - 0.6 * clamp((t - MM_ON) / 0.5)))
                    over(lay, spr, W / 2, y, s=pop, a=clamp(k / 0.15) * (0.55 + 0.45 * on))
                mk = cv2.imread(os.path.join(HERE, 'assets', 'mommode', f'{min(i, 50):03d}.png'), 0)
                mk = cv2.GaussianBlur(cv2.resize(mk, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), max(0.8, W / 600))
                mk = mk.astype(np.float32)[..., None] / 255
                f = (lay * (1 - mk) + f * mk).astype(np.uint8)
                k = t - MM_SW
                if k > 0:
                    u = ease_back(clamp((t - MM_ON) / 0.22), 1.6) if t > MM_ON else 0.0
                    over(f, toggle(W, H, u), 0.19 * W, 0.30 * H, s=max(0.01, ease_back(clamp(k / 0.30), 1.8)), a=clamp(k / 0.08))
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
                    hb = defocus(scale_at(her, 1 + 0.25 * ease_in(k), p0), 0.012 * W * clamp(k / 0.35))
                    pb = defocus(scale_at(s.plate, 1 + 0.30 * (1 - ease_out(k)), (p1[0], s.fjar_bot)),
                                 0.012 * W * (1 - clamp((k - 0.35) / 0.65)))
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
                    push = 0.015 * (t - T1) / max(0.1, v1 - T1)
                    f = rot_scale(f, 1 + push + abs(bump), 0, (p1[0], 0.62), 0, -0.4 * bump)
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
                    cv2.ellipse(f, cen, ax, -6, -100, -100 + sweep, (255, 255, 255), th, cv2.LINE_AA)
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
                if TEN_AT <= t < 46.20:
                    f = f.copy(); k = t - TEN_AT
                    e = ease_out(clamp(k / 0.35))
                    cx, cy = 0.29 * W, 0.20 * H
                    over(f, s.ten, cx, cy + 0.025 * H * (1 - e), a=e)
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
                    sc = 0.35 + 0.65 * e
                    side = -1 if slot[0] < 0.5 else 1
                    ay = side * 50 * (1 - e)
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
                        over(f, tg_, x, y + D / 2 + tg_.shape[0] * 0.55 + 0.015 * H * (1 - ease_out(clamp(k / 0.35))), a=clamp(k / 0.25))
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
        """Draw the words on screen at output frame i. Every title moves the same way: it rises a little and fades in."""
        W, H = s.W, s.H; t = i / FPS
        def band(yc, a_):                          # a soft darker band behind words on busy patterns (no box)
            if a_ <= 0.01: return
            yy = np.arange(H, dtype=np.float32)
            g = np.exp(-((yy - yc) / (0.075 * H)) ** 2) * a_
            r0, r1 = int(max(0, yc - 0.2 * H)), int(min(H, yc + 0.2 * H))
            f[r0:r1] = (f[r0:r1] * (1 - g[r0:r1, None, None])).astype(np.uint8)
        def rise(spr, x, y, k, out_a=1.0):
            sc = 0.55 + 0.45 * ease_back(clamp(k / 0.42), 2.2)          # pops in with a small overshoot
            if 0.30 < k < 1.10: spr = shine(spr, -0.3 + 1.6 * (k - 0.30) / 0.8, 0.12, 0.45)   # a light sweeps across once
            sc *= 0.88 + 0.12 * out_a                                    # and pops out
            over(f, spr, x, y, s=sc, a=clamp(k / 0.12) * out_a)
        for o in s.ov:
            if o['kind'] == 'claims':
                end = out_time(o['t1'])
                for (txt, st, sz, t0), spr, y in zip(o['items'], o['spr'], o['ys']):
                    k = t - out_time(t0)
                    if k >= 0 and t < end: rise(spr, W / 2, y, k, clamp((end - t) / 0.12))
            elif o['kind'] == 'stack':
                t0, t1 = out_time(o['t0']), o['T1']
                if not (t0 <= t < t1): continue
                if False:                          # (v14: the label panel needs no darker sky) behind titles on bright, busy shots (no box)
                    a_ = 0.38 * ease_out(clamp((t - t0) / 0.4)) * clamp((t1 - t) / 0.15)
                    if s._shade is None or s._shade.shape[0] != H:
                        g = np.clip(1 - np.linspace(0, 1, int(0.36 * H)) ** 1.6, 0, 1).astype(np.float32)
                        s._shade = g
                    g = s._shade; f[:len(g)] = (f[:len(g)] * (1 - a_ * g[:, None, None])).astype(np.uint8)
                if False:
                    band(np.mean(o['ys']), 0.40 * ease_out(clamp((t - t0) / 0.4)) * clamp((t1 - t) / 0.15))
                for j, (spr, y) in enumerate(zip(o['spr'], o['ys'])):
                    k = t - t0 - 0.18 * j
                    if k > 0: rise(spr, o.get('x', 0.5) * W, y, k, ease_io(clamp((t1 - t) / 0.20)))
            elif o['kind'] == 'jar':               # the almond spread: a clean picture of the jar on the empty curtain
                t0, t1 = out_time(o['t0']), o['T1']
                if not (t0 <= t < t1): continue
                if 'spr' not in o:
                    im = s.brand[o['name']]; sc = o['h'] * H / im.shape[0]
                    o['spr'] = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
                k = t - t0; ex = ease_io(clamp((t1 - t) / 0.20))
                sc = (0.55 + 0.45 * ease_back(clamp(k / 0.45), 2.0)) * (0.88 + 0.12 * ex)
                sp = shine(o['spr'], -0.3 + 1.6 * (k - 0.35) / 0.8, 0.12, 0.40) if 0.35 < k < 1.15 else o['spr']
                over(f, sp, o['pos'][0] * W, o['pos'][1] * H + 0.006 * H * np.sin(2 * np.pi * k / 2.2), s=sc, a=clamp(k / 0.12) * ex)
            elif o['kind'] == 'carousel':
                c0, c1 = out_time(o['items'][0][1]), out_time(o['t1'])
                if False: band(np.mean(o['ys'][0]), 0.40 * ease_out(clamp((t - c0) / 0.4)) * clamp((c1 - t) / 0.3) * (t < c1))
                # three ingredient names travel sideways with the camera arc, one per angle of her (v10)
                for (lines, ti, to), sprs in zip(o['items'], o['spr']):
                    t_in = out_time(ti)                    # the old name leaves before the cut, the new one after it
                    if t < t_in: continue
                    u = clamp((t - t_in) / 0.50); x = 0.5 * W + 0.40 * W * (1 - ease_out(u)); al = ease_out(clamp(u / 0.6))
                    if to is not None:
                        u2 = clamp((t - (out_time(to) - 0.32)) / 0.32)
                        if u2 >= 1: continue
                        x -= 0.40 * W * ease_in(u2); al *= 1 - ease_in(u2)
                    else:
                        al *= clamp((out_time(o['t1']) - t) / 0.30)
                        if al <= 0: continue
                    for spr, y in zip(sprs, o['ys'][o['items'].index((lines, ti, to))]):
                        over(f, spr, x, y, a=al)
            elif o['kind'] == 'food':
                # bread, roti, pancake, milk: her food pictures pop in on each word at the sides, sway gently, then go
                end = o['T1']
                if t >= end: continue
                for j, (name, tw, pos) in enumerate(o['items']):
                    k = t - out_time(tw)
                    if k < 0: continue
                    ex = ease_io(clamp((end - t) / 0.22))                 # pops out where it is
                    spr = s.food[name]
                    sc = ease_back(clamp(k / 0.40), 2.4) * (0.6 + 0.4 * ex)
                    ang = 9 * np.sin(k * 9) * np.exp(-k * 3.5) * (1 if j % 2 else -1)   # a little wiggle as it lands
                    if abs(ang) > 0.3: spr = rot2d(spr, ang)
                    x = pos[0] * W; y = pos[1] * H + 0.006 * H * np.sin(2 * np.pi * (k / 1.6 + j * 0.25))   # floats
                    over(f, spr, x, y, s=sc, a=clamp(k / 0.10) * ex)
        return f

    def run(s, out_video, dump=None, rmvid=None):
        """dump: a folder to save both shots of each Remotion transition in (pass 1, no video written);
        rmvid: Remotion's render of those transitions, read back in order (pass 2)."""
        man = []; rmr = Reader(rmvid, 0, 10 ** 6, s.W, s.H) if rmvid else None
        enc = None if dump else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{s.W}x{s.H}',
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
        refr = [(fr(t), v) for t, v in REFRAME.items()]
        DRIFT = ['right', 'up', 'left', 'right', 'down', 'left', 'up']   # v12: slight drifts only (her note)
        def cam(j, img):
            """A slow camera move inside each shot: push in, pull out, drift left/right, rise; it starts again on every cut."""
            q = bisect.bisect_right(bnd, j) - 1
            st = bnd[q] if q >= 0 else 0; en = bnd[q + 1] if q + 1 < len(bnd) else total
            if any(x0 <= st < x1 for x0, x1 in nocam): return img
            L = max(1, en - st); u = (j - st) / L; dur = L / FPS
            e = 0.35 * u + 0.65 * ease_io(u)
            amp = min(0.075, 0.026 * dur + 0.012); dr = min(0.022, 0.008 * dur + 0.004)
            mv = 'pull' if any(abs(en - c) <= 3 for c in cont) else DRIFT[q % len(DRIFT)]
            p = (0.5, 0.22) if st == 0 else (0.5, 0.40)
            amp = min(0.025, 0.006 * dur + 0.006); dr = min(0.011, 0.0035 * dur + 0.003)
            rz = [v for f0, v in refr if abs(f0 - st) <= 3]
            if rz:
                z0, p = rz[0]; return scale_at(img, z0 * (1 + amp * e), p)
            if mv == 'in': return scale_at(img, 1 + amp * e, p)
            if mv == 'out': return scale_at(img, 1 + amp * (1 - e), p)
            if mv == 'pull': return scale_at(img, 1 + amp * (1 - ease_io(u)), p)
            sc = 1 + 2.3 * dr
            if mv == 'right': return rot_scale(img, sc, 0, p, -dr * (2 * e - 1), 0)
            if mv == 'left': return rot_scale(img, sc, 0, p, dr * (2 * e - 1), 0)
            if mv == 'down': return rot_scale(img, sc, 0, p, 0, -dr * (2 * e - 1))
            return rot_scale(img, sc, 0, p, 0, dr * (2 * e - 1))           # up
        src = s.stream(); buf = {}; cbuf = {}; nxt = 0; LOOK = 16
        def get(j):
            nonlocal nxt
            while nxt <= min(j, total - 1):
                try: buf[nxt] = next(src)
                except StopIteration: buf[nxt] = buf[nxt - 1]
                nxt += 1
            return buf[min(j, total - 1)]
        bgs = []
        for v0, v1, (s0, s1) in BGSWAP:
            f0, f1 = fr(v0), fr(v1)
            clipf = grab(s.raw, s0, s1, s.W, s.H)
            bgs.append((f0, f1, clipf, v0))
        mdir = os.path.join(HERE, 'out', 'masks'); os.makedirs(mdir, exist_ok=True)
        prevm = {}
        def swap(j, img):
            for f0, f1, clipf, v0 in bgs:
                if not (f0 <= j < f1): continue
                u = (j - f0) / max(1, f1 - f0 - 1)
                bg = clipf[min(len(clipf) - 1, int(u * (len(clipf) - 1)))]
                bg = cv2.GaussianBlur(bg, (0, 0), 0.0035 * s.W)
                bg = (bg.astype(np.float32) * 0.92).astype(np.uint8)
                mp = os.path.join(mdir, f'{v0:.2f}_{j - f0:04d}.png')
                if os.path.exists(mp):
                    m = cv2.imread(mp, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
                    m = cv2.resize(m, (s.W, s.H), interpolation=cv2.INTER_LINEAR)
                else:
                    m = person_mask(img)
                    if v0 in prevm and prevm[v0].shape == m.shape: m = 0.65 * m + 0.35 * prevm[v0]   # steady edges
                    cv2.imwrite(mp, cv2.resize((m * 255).astype(np.uint8), (540, 960), interpolation=cv2.INTER_AREA))
                prevm[v0] = m
                fade = ease_io(clamp(min(j - f0, f1 - 1 - j) / (0.35 * FPS)))   # the shot behind her fades in and out
                a = (1 - m)[..., None] * fade
                return (img.astype(np.float32) * (1 - a) + bg.astype(np.float32) * a).astype(np.uint8)
            return img
        def C(j):
            if j not in cbuf: cbuf[j] = swap(j, cam(j, get(j)))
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
                    if kind != 'rm': f = transition(kind, o, A, B, k, (c - w0) / (w1 - w0)); continue
                    if dump:
                        d = f'r{w0:05d}'
                        if i == w0:
                            os.makedirs(os.path.join(dump, d), exist_ok=True)
                            man.append(dict(name=o['name'], opts=o['opts'], n=w1 - w0, dir=d))
                        for side, img in (('a', A), ('b', B)):
                            cv2.imwrite(os.path.join(dump, d, f'{side}_{i - w0:03d}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
                    else:
                        f = rmr.read().copy()
            if dump: 
                for j in [j for j in buf if j < i - 16]: del buf[j]
                for j in [j for j in cbuf if j < i - 16]: del cbuf[j]
                continue
            f = s.words(grade(np.ascontiguousarray(f)), i)
            enc.stdin.write(f.tobytes())
            for j in [j for j in buf if j < i - 16]: del buf[j]
            for j in [j for j in cbuf if j < i - 16]: del cbuf[j]
        if dump:
            json.dump(dict(W=s.W, H=s.H, list=man), open(os.path.join(dump, 'manifest.json'), 'w'))
            return total
        if rmr: rmr.close()
        enc.stdin.close(); enc.wait()
        return total

def audio(raw, out_wav):
    f, al = [], []
    for i, (a0, a1) in enumerate(PIECES):
        f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={a1-a0-0.015:.3f}:d=0.015[a{i}]")
        al.append(f'[a{i}]')
    f.append(''.join(al) + f'concat=n={len(al)}:v=0:a=1[voice]')
    # v10: few, soft sounds (her note: gaudy and cheap) - only where something real happens
    fx = [('whoosh-fast', out_time(MM_T) - 0.05, -22),                                          # MOM MODE rises
          ('click', out_time(MM_ON), -8),                                                         # the switch: ON
          ('whoosh-fast', out_time(12.10) - 0.04, -15), ('impact', out_time(12.10 + 0.52) - 0.02, -22)]   # the jar flies, lands
    for k, b in enumerate(ORBIT):
        fx.append(('pop', out_time(b[2]), -21))
    for o in OVERLAYS:
        if o['kind'] == 'food':
            fx += [('pop', out_time(t0), -21) for _, t0, _ in o['items']]
    for t, kind, o in TRANS:
        if kind in ('ramp', 'zoomthru'): fx.append(('whoosh-fast', out_time(t) - 0.12, -23))
        if kind == 'glow': fx.append(('riser', out_time(t) - 0.35, -30))
        if kind == 'stay': fx.append(('swipe', out_time(t) - 0.10, -25))
        if kind in ('tilt', 'slide', 'band', 'circle', 'cutout'): fx.append(('swipe', out_time(t) - 0.15, -23))
        if kind in ('whip', 'card', 'strips', 'enter'): fx.append(('whoosh-fast', out_time(t) - 0.15, -23))
        if kind == 'rm':
            n = o['name']
            snd = 'whoosh-fast' if n in ('crossZoom', 'zoomBlur', 'zoomInOut', 'cube', 'flip', 'swap', 'bookFlip', 'pushCut') else 'swipe'
            fx.append((snd, out_time(t) - 0.18, -24))
        if kind == 'drip': fx.append(('whoosh-deep', out_time(t) - 0.05, -25))
        if kind in ('push', 'orbit', 'spin'): fx.append(('whoosh-fast', out_time(t) - 0.20, -23))
    ins = ['-i', raw]
    for j, (name, t, db) in enumerate(fx):
        ins += ['-i', os.path.join(SFX, name + '.wav')]
        f.append(f'[{j+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={int(t*1000)}|{int(t*1000)}[s{j}]')
    # v11: a soft piano bed (music.py), ducked under her voice
    ins += ['-i', os.path.join(HERE, 'assets', 'music', 'bed.m4a')]; mj = len(fx) + 1
    f.append('[voice]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[v][vk]')
    f.append(f'[{mj}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-9dB[mu]')
    f.append('[mu][vk]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=450[mus]')
    f.append('[v][mus]' + ''.join(f'[s{j}]' for j in range(len(fx))) + f'amix=inputs={len(fx)+2}:normalize=0:duration=first,afade=t=out:st={out_time(PIECES[-1][1]) - 0.6:.3f}:d=0.6,alimiter=limit=0.74:level=false[a]')   # no clipping
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(f), '-map', '[a]', out_wav], check=True)

if __name__ == '__main__':
    raw, out = sys.argv[1], sys.argv[2]
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
    W = H * 9 // 16
    with tempfile.TemporaryDirectory() as td:
        film = Film(raw, W, H)
        rm = os.path.join(td, 'rm'); rmv = os.path.join(td, 'rm.mp4')
        if any(kd == 'rm' for _, kd, _ in TRANS):
            film.run(None, dump=rm)                               # pass 1: both shots of each Remotion transition
            env = dict(os.environ, PATH='/opt/node22/bin:' + os.environ.get('PATH', ''))
            subprocess.run(['node', 'render-transitions.mjs', rm, os.path.join(rm, 'manifest.json'), rmv],
                           cwd=os.path.join(HERE, 'remotion'), env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            film.run(os.path.join(td, 'v.mp4'), rmvid=rmv)        # pass 2: the film, with Remotion's transitions
        else:
            film.run(os.path.join(td, 'v.mp4'))
        audio(raw, os.path.join(td, 'a.wav'))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(td, 'v.mp4'), '-i', os.path.join(td, 'a.wav'),
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
