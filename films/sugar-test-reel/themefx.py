"""v6 effects in her chosen theme: light purple + white only (storyboard-v6; her note: light purple).
Calendar doodle, headline wall + award print, checklist, big word behind the head. Everything sits on the wall, never on faces or hands."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import gfx
from gfx import W, H, paste, flat, project, clamp, easeOut, easeIn, backOut

ORANGE = (150, 110, 235)                     # RGB, light purple (name kept so the code below stays as is)
ORANGE_BGR = np.float32(ORANGE[::-1]); WHITE = (255, 255, 255)
gfx.PURPLE = ORANGE_BGR; gfx.RED = gfx.GREEN = np.float32(ORANGE)  # calendar body (BGR) and its texts (RGB) in the same light purple
gfx.F_POP = gfx.F_HAND = gfx.F_SANS_M = gfx.F_SANS  # her note: one font for the whole reel (Google Sans Bold)
F_SANS = '../screen-time-talk/fonts/GoogleSans-700.ttf'
F_ANTON = F_HAND = F_SANS     # one font everywhere
f = lambda p, s: ImageFont.truetype(p, int(s))

def rgba(im):
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3] / 255

def lift(rgb, a, blur=12, op=.38, dy=7):
    """her note (22 Dec): the purple words on top were hard to see - a soft shadow under them (no outline)"""
    import cv2
    p = blur * 2 + dy; h, w = a.shape
    A = np.zeros((h + 2 * p, w + 2 * p), np.float32); A[p:p + h, p:p + w] = a
    R = np.zeros((h + 2 * p, w + 2 * p, 3), np.float32); R[p:p + h, p:p + w] = rgb
    S = np.roll(cv2.GaussianBlur(A, (0, 0), blur), dy, axis=0) * op
    oa = A + S * (1 - A); orgb = (R * A[..., None] + np.float32([40, 18, 30]) * (S * (1 - A))[..., None]) / np.maximum(oa, 1e-4)[..., None]
    return orgb, oa

def behind(out, base, mask_fn, draw):
    """draw onto a copy, then keep the people in front"""
    lay = out.copy(); draw(lay)
    m = mask_fn(base); out[:] = lay * (1 - m) + out * m

_C = {}
def cached(k, fn):
    if k not in _C: _C[k] = fn()
    return _C[k]

def card(w, h, fill, text, col, size, font=F_ANTON):
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(h * .12), fill=fill + (255,))
    while size > 10:
        bb = d.multiline_textbbox((0, 0), text, font=f(font, size), spacing=int(size * .08))
        if bb[2] - bb[0] <= w * .86 and bb[3] - bb[1] <= h * .78: break
        size -= 2
    d.multiline_text((w / 2, h / 2), text, font=f(font, size), fill=col + (255,), anchor='mm', align='center', spacing=int(size * .08))
    return rgba(im)

# ---------- calendar doodle: "our Monday diet plan never reaches Monday" ----------
def doodle(out, t, mask_fn, base, t0=26.45, t1=29.72):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25)); k = clamp((t - t0) / .35)
    boil = int(t / .12) % 3                                   # hand-drawn wobble, 3 frames looping
    rng = np.random.RandomState(boil)
    def draw(lay):
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
        cx, cy, rx, ry = W * .62, H * .155, W * .16, H * .05   # high on the wall, clear of both faces
        n = int(80 * easeOut(k)); pts = []
        for i in range(n + 1):
            a = -math.pi * .6 + 2.15 * math.pi * i / 80
            j = rng.uniform(-4, 4); pts.append((cx + (rx + j) * math.cos(a), cy + (ry + j) * math.sin(a)))
        if len(pts) > 1: d.line(pts, fill=ORANGE + (255,), width=10, joint='curve')
        tk = clamp((t - t0 - .45) / .35)
        if tk > 0:
            d.multiline_text((cx + rng.uniform(-2, 2), cy + rng.uniform(-2, 2)), 'never\nMonday', font=f(F_HAND, W * .06),
                             fill=ORANGE + (int(255 * tk),), anchor='mm', align='center', spacing=-6)
        for i, (x, y) in enumerate([(W * .42, H * .1), (W * .83, H * .11)]):
            s = (30 + 6 * ((boil + i) % 2)) * backOut(clamp((t - t0 - .6 - .15 * i) / .3)); r2 = s * .28
            if s > 1: d.polygon([(x + (s if q % 2 == 0 else r2) * math.cos(q * math.pi / 4), y + (s if q % 2 == 0 else r2) * math.sin(q * math.pi / 4)) for q in range(8)], fill=ORANGE + (255,))
        rgb, a = rgba(im); lay[:] = lay * (1 - a[..., None] * kout) + rgb * a[..., None] * kout
    behind(out, base, mask_fn, draw)

# ---------- headline wall + award print: 38.4 - 47.34 ----------
HEADS = [  # (text, card fill, text colour, w, h, size, cx, cy, tilt, lands at)
    ('SUGARFIT\nWINS', ORANGE, WHITE, 360, 160, 58, .21, .285, -5, 38.62),
    ('TIMES\nNETWORK', WHITE, ORANGE, 380, 170, 62, .22, .14, 4, 40.25),
    ('HEALTHVERSE\nAWARDS 2026', WHITE, ORANGE, 560, 250, 80, .66, .17, -3, 41.15),
]
def print_card():
    """the award photo on its own card, the award name in a band on top (so nothing is hidden behind it)"""
    ph = Image.open('raw/award-photo-x4.jpg').convert('RGB').resize((600, 400), Image.LANCZOS)
    im = Image.new('RGBA', (640, 580), WHITE + (255,)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 18, 620, 76), 16, fill=ORANGE + (255,))
    d.text((320, 47), 'TIMES NETWORK HEALTHVERSE AWARDS 2026', font=f(F_SANS, 27), fill=WHITE + (255,), anchor='mm')
    im.paste(ph, (20, 92)); d.text((320, 540), 'JP Nadda ji presents the award', font=f(F_SANS, 32), fill=ORANGE + (255,), anchor='mm')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 639, 579), 22, fill=255); im.putalpha(m)
    return rgba(im)

def photo_card():
    """her note: just the award photo, bigger, in a thin white frame"""
    pw = int(W * .78); ph = pw * 2 // 3; b = 16
    p = Image.open('raw/award-photo-x4.jpg').convert('RGB').resize((pw, ph), Image.LANCZOS)
    im = Image.new('RGBA', (pw + 2 * b, ph + 2 * b), WHITE + (255,)); im.paste(p, (b, b))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), 20, fill=255); im.putalpha(m)
    return rgba(im)

def headlines(out, t, mask_fn, base, t0=38.45, t1=47.34, swap=43.55):
    """her note: the photo must not cover the headlines. The headline cards fly off to the sides first, then the photo turns in alone."""
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    def draw(lay):                                                   # her note: no headline tiles, only the award photo, bigger
        k = (t - t0) / .5
        rgb, a = cached('p0', photo_card)
        M = project(rgb.shape[1], rgb.shape[0], W * .5, H * .19, ry=60 * (1 - easeOut(k)), sc=.9 + .1 * easeOut(k))
        paste(lay, rgb, a, M, clamp(k * 3) * kout, shadow=.45)
    behind(out, base, mask_fn, draw)

# ---------- checklist: "office, home, Udvir" ----------
ITEMS = [('Office', 64.94), ('Home', 65.55), ('Udvir', 65.81)]
def checklist(out, t, t0=64.85, t1=69.80):
    if not t0 <= t < t1: return
    kin = backOut(clamp((t - t0) / .22)); kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    w, h = 640, 330; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=WHITE + (250,))
    done = sum(t >= ta for _, ta in ITEMS)
    d.text((44, 58), "GAGAN'S DAY", font=f(F_SANS, 40), fill=ORANGE + (255,), anchor='lm')
    d.rounded_rectangle((w - 140, 34, w - 36, 82), 24, fill=ORANGE + (255,)); d.text((w - 88, 58), f'{done}/3', font=f(F_SANS, 30), fill=WHITE + (255,), anchor='mm')
    for i, (it, ta) in enumerate(ITEMS):
        y = 140 + i * 66; k = clamp((t - ta) / .18)
        d.rounded_rectangle((44, y - 23, 90, y + 23), 11, outline=ORANGE + (255,), width=4, fill=(ORANGE + (int(255 * k),)) if k > 0 else None)
        if k > 0: d.text((67, y + 1), '\u2713', font=f(F_SANS, 34), fill=WHITE + (int(255 * k),), anchor='mm')
        d.text((116, y), it, font=f(F_SANS, 40), fill=(40, 30, 30, 255), anchor='lm')
    rgb, a = rgba(im)
    paste(out, rgb, a, flat(rgb, a, W * .5, H * .125, .62 + .38 * kin), clamp((t - t0) / .15) * kout, shadow=.35)

# ---------- big word behind the head: "24x7", "2027" ----------
def word(out, t, mask_fn, base, text, t0, t1, cy=.2):
    if not t0 <= t < t1: return
    k = easeOut(clamp((t - t0) / .3)); kout = 1 - easeIn(clamp((t - (t1 - .2)) / .2))
    def mk():
        im = Image.new('RGBA', (W, int(H * .2))); ImageDraw.Draw(im).text((W / 2, H * .1), text, font=f(F_ANTON, W * (.3 if len(text) <= 4 else .22)), fill=ORANGE + (255,), anchor='mm')
        return rgba(im)
    rgb, a = cached(('w', text), mk)
    def draw(lay):
        sc = 1 + .04 * clamp((t - t0) / (t1 - t0))                   # slow grow while it holds
        paste(lay, rgb, a, flat(rgb, a, W / 2, H * cy + (1 - k) * H * .06, sc), clamp((t - t0) / .25) * kout)
    behind(out, base, mask_fn, draw)

# ---------- "2027 resolution decided": a 3D wall calendar, the 2026 page flips over the top to 2027 ----------
CW, CH = 470, 420                                  # calendar size in px
def _year_page(year, sub):
    im = Image.new('RGBA', (CW, CH - 90), WHITE + (255,)); d = ImageDraw.Draw(im)
    for i in range(CH - 90): d.line((0, i, CW, i), fill=(255 - i // 40, 255 - i // 40, 255 - i // 50, 255))   # soft paper shade
    d.text((CW / 2, (CH - 90) * .44), year, font=f(F_SANS, 170), fill=ORANGE + (255,), anchor='mm')
    d.text((CW / 2, (CH - 90) * .8), sub, font=f(F_SANS, 34), fill=(70, 60, 80, 255), anchor='mm')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CH - 91), 22, fill=255); im.putalpha(m)
    return rgba(im)
def _year_body():
    im = Image.new('RGBA', (CW, CH)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, CW - 1, CH - 1), 28, fill=(238, 236, 244, 255))            # page stack
    d.rounded_rectangle((0, 0, CW - 1, 110), 28, fill=ORANGE + (255,)); d.rectangle((0, 70, CW - 1, 110), fill=ORANGE + (255,))
    d.text((CW / 2, 62), 'MY RESOLUTION', font=f(F_SANS, 34), fill=WHITE + (255,), anchor='mm')
    for x in (.28, .72):                                                                    # binder rings
        d.rounded_rectangle((CW * x - 10, -14, CW * x + 10, 34), 10, fill=(70, 60, 80, 255))
    return rgba(im)

def year_flip(out, t, mask_fn, base, t0=83.10, t1=85.80, flip=83.62):
    if not t0 <= t < t1: return
    kin = backOut(clamp((t - t0) / .28)); kout = 1 - easeIn(clamp((t - (t1 - .2)) / .2))
    body = cached('yb', _year_body); old = cached('y6', lambda: _year_page('2026', '')); new = cached('y7', lambda: _year_page('2027', 'Healthy with SugarFit'))
    cx, top = W * .5, H * .085
    sway = 6 * math.sin((t - t0) * 2.2)                                  # it hangs on the wall and turns a little in 3D
    ry, rx, sc = -22 + sway, 12, .7 + .4 * kin
    def draw(lay):
        paste(lay, *body, project(CW, CH, cx, top, rx=rx, ry=ry, sc=sc, anchor=(.5, 0)), clamp((t - t0) / .2) * kout, shadow=.5, sh_off=.02, sh_blur=.02)
        py = top + 95 * sc
        paste(lay, *new, project(CW, CH - 90, cx, py, rx=rx, ry=ry, sc=sc, anchor=(.5, 0)), kout)
        k = clamp((t - flip) / .35); ang = -200 * (k * k * (3 - 2 * k))     # 2026 page lifts and folds over the top
        if ang > -90:
            rgb, a = old; shade = 1 - .45 * abs(ang) / 90                     # darker as it turns away from the light
            paste(lay, rgb * shade, a, project(CW, CH - 90, cx, py, rx=rx + ang, ry=ry, sc=sc, anchor=(.5, 0)), kout, shadow=.25 * (1 - k))
        sk = clamp((t - flip - .4) / .5)                                     # sparkles when 2027 shows
        if 0 < sk < 1:
            im = Image.new('RGBA', (W, int(H * .45))); d = ImageDraw.Draw(im)
            for i in range(10):
                ang2 = i * math.pi / 5 + .3; r = (180 + 120 * sk) * sc; s = 26 * (1 - sk) + 4
                x, y = cx + r * math.cos(ang2) * 1.2, py + 170 * sc + r * math.sin(ang2) * .8
                d.polygon([(x + (s if q % 2 == 0 else s * .3) * math.cos(q * math.pi / 4), y + (s if q % 2 == 0 else s * .3) * math.sin(q * math.pi / 4)) for q in range(8)], fill=ORANGE + (255,))
            rgb, a = rgba(im); lay[:int(H * .45)] = lay[:int(H * .45)] * (1 - a[..., None]) + rgb * a[..., None]
    behind(out, base, mask_fn, draw)

# ---------- "office, home, Udvir": icon bubbles circle around Gagan's head (her note: back to the circle, with icons) ----------
ORBIT_ITEMS = [('office', 'Office', 64.94), ('home', 'Ghar', 65.55), ('kid', 'Udvir', 65.81)]   # her photos (22 Dec)
def _bubble(kind, label, S=170):
    im = Image.new('RGBA', (S + 80, S + 90)); d = ImageDraw.Draw(im); cx, cy = (S + 80) / 2, S / 2 + 8; r = S / 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE + (255,), outline=ORANGE + (255,), width=5)
    P = ORANGE + (255,); w = 9; s = S * .3
    if kind == 'office':                                     # briefcase
        d.rounded_rectangle((cx - s, cy - s * .45, cx + s, cy + s * .7), 12, outline=P, width=w)
        d.rounded_rectangle((cx - s * .38, cy - s * .8, cx + s * .38, cy - s * .45), 8, outline=P, width=w)
        d.line((cx - s, cy + s * .05, cx + s, cy + s * .05), fill=P, width=w)
        d.rounded_rectangle((cx - s * .15, cy - s * .05, cx + s * .15, cy + s * .18), 4, fill=P)
    elif kind == 'home':                                     # house
        d.line([(cx - s * 1.05, cy - s * .05), (cx, cy - s * .95), (cx + s * 1.05, cy - s * .05)], fill=P, width=w, joint='curve')
        d.line([(cx - s * .75, cy - s * .3), (cx - s * .75, cy + s * .75), (cx + s * .75, cy + s * .75), (cx + s * .75, cy - s * .3)], fill=P, width=w, joint='curve')
        d.rounded_rectangle((cx - s * .22, cy + s * .2, cx + s * .22, cy + s * .75), 6, fill=P)
    else:                                                    # a child: big head, small body, arms out
        d.ellipse((cx - s * .42, cy - s * .95, cx + s * .42, cy - s * .12), outline=P, width=w)
        d.ellipse((cx - s * .17, cy - s * .62, cx - s * .07, cy - s * .52), fill=P); d.ellipse((cx + s * .07, cy - s * .62, cx + s * .17, cy - s * .52), fill=P)
        d.arc((cx - s * .18, cy - s * .55, cx + s * .18, cy - s * .3), 20, 160, fill=P, width=5)
        d.rounded_rectangle((cx - s * .38, cy - s * .02, cx + s * .38, cy + s * .62), 16, fill=P)
        d.line([(cx - s * .38, cy + s * .12), (cx - s * .8, cy - s * .2)], fill=P, width=w); d.line([(cx + s * .38, cy + s * .12), (cx + s * .8, cy - s * .2)], fill=P, width=w)
        d.line([(cx - s * .18, cy + s * .6), (cx - s * .22, cy + s * .95)], fill=P, width=w); d.line([(cx + s * .18, cy + s * .6), (cx + s * .22, cy + s * .95)], fill=P, width=w)
    fo = f(F_SANS, 38); tw = d.textlength(label, font=fo); ly = S + 42
    d.rounded_rectangle((cx - tw / 2 - 20, ly - 26, cx + tw / 2 + 20, ly + 26), 26, fill=ORANGE + (255,))
    d.text((cx, ly), label, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)

def orbit(out, t, mask_fn, base, t0=64.85, t1=69.80):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    cx, cy, rx, ry = W * .47, H * .17, W * .27, H * .03   # inside the safe area (her note 22 Dec)          # a tilted ring round his head, above his face
    items = []
    for j, (kind, label, ta) in enumerate(ORBIT_ITEMS):
        k = (t - ta) / .45
        if k <= 0: continue
        ang = math.radians(210 - 120 * j) + (t - t0) * .5          # her note (22 Dec): keep them going round Gagan's head
        depth = math.sin(ang)                                        # +1 in front of him, -1 behind
        bob = 6 * math.sin(t * 2.4 + j)                              # a gentle float
        items.append((depth, kind, label, cx + rx * math.cos(ang), cy + ry * depth + bob, k))
    items.sort()
    back = [it for it in items if it[0] < -.1]; front = [it for it in items if it[0] >= -.1]
    def put(lay, depth, kind, label, x, y, k):
        rgb, a = cached(('o', kind), lambda: _bubble(kind, label))   # _bubble -> photo tiles (see _tile)
        sc = .8 * (.9 + .18 * depth) * backOut(k, 2.0)
        paste(lay, rgb, a, flat(rgb, a, x, y, sc), clamp(k * 3) * kout * (.75 + .25 * (depth + 1) / 2), shadow=.35)
    back = [it for it in items if it[0] < -.1]; front = [it for it in items if it[0] >= -.1]
    if back: behind(out, base, mask_fn, lambda lay: [put(lay, *it) for it in back])   # going behind his head
    for it in front: put(out, *it)                    # coming round in front, above his face

def _tile(kind, label, TW=230, TH=290):
    """photo tile (her note: like the reference's tiles, a photo in each): white border, rounded, label pill under it"""
    ph = Image.open(f'raw/stock/{kind}.jpg').convert('RGB'); r = max(TW / ph.width, TH / ph.height)
    ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
    ph = ph.crop(((ph.width - TW) // 2, (ph.height - TH) // 2, (ph.width - TW) // 2 + TW, (ph.height - TH) // 2 + TH))
    B = 10; im = Image.new('RGBA', (TW + 2 * B + 40, TH + 2 * B + 70)); d = ImageDraw.Draw(im); x0 = 20
    d.rounded_rectangle((x0, 0, x0 + TW + 2 * B, TH + 2 * B), 26, fill=WHITE + (255,))
    m = Image.new('L', (TW, TH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, TH - 1), 18, fill=255)
    im.paste(ph, (x0 + B, B), m)
    fo = f(F_SANS, 38); tw = d.textlength(label, font=fo); cx = im.width / 2; ly = TH + 2 * B + 2
    d.rounded_rectangle((cx - tw / 2 - 22, ly - 28, cx + tw / 2 + 22, ly + 28), 28, fill=ORANGE + (255,))
    d.text((cx, ly), label, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
_bubble_icons = _bubble
_bubble = _tile          # tiles with photos now; icon bubbles kept above as the other option

# ---------- "have transformed their health": before/after cards, a wipe shows the after (her photos) ----------
BA = [('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg', .21, .2, -4, 35.40),
      ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg', .76, .22, 4, 36.30)]
CROP = {'before-1': (0, .18, 1, .89), 'after-1': (.15, .27, .75, .84), 'before-2': (0, .08, 1, .79), 'after-2': (.2, .15, .8, .82)}   # head to waist
def _fit(path, TW, TH):
    from PIL import ImageOps
    ph = ImageOps.exif_transpose(Image.open(path)).convert('RGB'); key = path.rsplit('/', 1)[-1].split('.')[0]   # phone photos carry a rotation tag
    if key in CROP: x0, y0, x1, y1 = CROP[key]; ph = ph.crop((int(x0 * ph.width), int(y0 * ph.height), int(x1 * ph.width), int(y1 * ph.height)))
    r = max(TW / ph.width, TH / ph.height)
    ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
    top = int((ph.height - TH) * .2)
    return ph.crop(((ph.width - TW) // 2, top, (ph.width - TW) // 2 + TW, top + TH))
def _ba_card(b, a, wipe, TW=300, TH=380):
    B = 10; im = Image.new('RGBA', (TW + 2 * B, TH + 2 * B + 50)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, TW + 2 * B - 1, TH + 2 * B + 49), 22, fill=WHITE + (255,))
    pb, pa = cached(('bb', b), lambda: _fit(b, TW, TH)), cached(('ba', a), lambda: _fit(a, TW, TH))
    x = int(TW * wipe); ph = pb.copy()
    if x > 0: ph.paste(pa.crop((0, 0, x, TH)), (0, 0))
    m = Image.new('L', (TW, TH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, TH - 1), 16, fill=255); im.paste(ph, (B, B), m)
    if 0 < wipe < 1: d.rectangle((B + x - 3, B, B + x + 3, B + TH), fill=WHITE + (255,)); d.ellipse((B + x - 16, B + TH / 2 - 16, B + x + 16, B + TH / 2 + 16), fill=ORANGE + (255,))
    lab = 'After' if wipe >= .5 else 'Before'; fo = f(F_SANS, 30); tw = d.textlength(lab, font=fo); cx = im.width / 2; ly = TH + 2 * B + 22
    d.rounded_rectangle((cx - tw / 2 - 18, ly - 21, cx + tw / 2 + 18, ly + 21), 21, fill=(ORANGE if wipe >= .5 else (170, 160, 185)) + (255,))
    d.text((cx, ly), lab, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def before_after(out, t, mask_fn, base, t0=35.31, t1=38.30):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    def draw(lay):
        for b, a, cx, cy, tilt, ta in BA:
            k = (t - ta) / .35
            if k <= 0: continue
            wipe = clamp((t - ta - .55) / .5); wipe = wipe * wipe * (3 - 2 * wipe)
            rgb, al = _ba_card(b, a, wipe)
            M = project(rgb.shape[1], rgb.shape[0], W * cx, H * cy + (1 - easeOut(k)) * H * .03, sc=(1.25 - .25 * easeOut(k)) * .95)   # straight, no tilt (her note)
            paste(lay, rgb, al, M, clamp(k * 2) * kout, shadow=.4)
    behind(out, base, mask_fn, draw)

# ---------- option C for "office, home, Udvir": a wall of photo tiles fills in behind him and the camera pulls back ----------
def _wall_tile(kind, i, TW=200, TH=250, label=None):
    ph = Image.open(f'raw/stock/{kind}.jpg').convert('RGB')
    if i % 2: ph = ph.transpose(Image.FLIP_LEFT_RIGHT)
    z = 1 + .25 * (i % 3); r = max(TW / ph.width, TH / ph.height) * z
    ph = ph.resize((int(ph.width * r) + 1, int(ph.height * r) + 1), Image.LANCZOS)
    ox, oy = int((ph.width - TW) * (.2 + .3 * (i % 3))), int((ph.height - TH) * .5)
    ph = ph.crop((ox, oy, ox + TW, oy + TH)); B = 8
    im = Image.new('RGBA', (TW + 2 * B, TH + 2 * B)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, TW + 2 * B - 1, TH + 2 * B - 1), 18, fill=WHITE + (255,))
    m = Image.new('L', (TW, TH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, TH - 1), 12, fill=255); im.paste(ph, (B, B), m)
    if label:
        fo = f(F_SANS, 34); tw = d.textlength(label, font=fo); cx = im.width / 2; ly = TH - 20
        d.rounded_rectangle((cx - tw / 2 - 16, ly - 24, cx + tw / 2 + 16, ly + 24), 24, fill=ORANGE + (255,)); d.text((cx, ly), label, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def tile_wall(out, t, mask_fn, base, t0=64.85, t1=69.80):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3)); pull = 1.3 - .3 * easeOut(clamp((t - t0) / .8))
    kinds = ['office', 'home', 'kid']; cx0, cy0 = W * .47, H * .2
    cells = [(c, r) for r in range(-1, 3) for c in range(-2, 3)]
    cells.sort(key=lambda p: abs(p[0]) + abs(p[1] - .5))
    starts = {'office': 64.94, 'home': 65.55, 'kid': 65.81}
    def draw(lay):
        dim = .82 + .18 * (1 - clamp((t - t0) / .4) * kout); lay *= dim                  # the room dims a little under the tiles
        for n, (c, r) in enumerate(cells):
            kind = kinds[n % 3]; main = n < 3
            ta = starts[kind] if main else 65.9 + .05 * n
            k = (t - ta) / .3
            if k <= 0: continue
            rgb, a = cached(('wt', n), lambda: _wall_tile(kind, n, label={'office': 'Office', 'home': 'Home', 'kid': 'Udvir'}[kind] if main else None))
            x = cx0 + c * 236 * pull; y = cy0 + (r - .5) * 286 * pull
            paste(lay, rgb, a, flat(rgb, a, x, y, pull * (.6 + .4 * backOut(k, 2.0))), clamp(k * 2) * kout * (1 if main else .9), shadow=.3)
    behind(out, base, mask_fn, draw)

# her note: Before on the left, After on the right; pair 1 first, then pair 2 replaces it
PAIRS = [('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg', 35.40, 36.80),
         ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg', 36.85, 38.30)]
def _one_card(path, label, TW=300, TH=380):
    B = 10; im = Image.new('RGBA', (TW + 2 * B, TH + 2 * B + 50)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, TW + 2 * B - 1, TH + 2 * B + 49), 22, fill=WHITE + (255,))
    m = Image.new('L', (TW, TH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, TH - 1), 16, fill=255); im.paste(_fit(path, TW, TH), (B, B), m)
    fo = f(F_SANS, 30); tw = d.textlength(label, font=fo); cx = im.width / 2; ly = TH + 2 * B + 22
    d.rounded_rectangle((cx - tw / 2 - 18, ly - 21, cx + tw / 2 + 18, ly + 21), 21, fill=(ORANGE if label == 'After' else (170, 160, 185)) + (255,))
    d.text((cx, ly), label, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def before_after(out, t, mask_fn, base):
    for b, a, ta, tb in PAIRS:
        if not ta <= t < tb: continue
        kout = 1 - easeIn(clamp((t - (tb - .2)) / .2))
        def draw(lay):
            for path, label, cx, cy, tin in [(b, 'Before', .21, .2, ta), (a, 'After', .76, .2, ta + .45)]:
                k = (t - tin) / .35
                if k <= 0: continue
                rgb, al = cached(('one', path), lambda: _one_card(path, label))
                M = project(rgb.shape[1], rgb.shape[0], W * cx, H * cy + (1 - easeOut(k)) * H * .03, sc=(1.25 - .25 * easeOut(k)) * .95)
                paste(lay, rgb, al, M, clamp(k * 2) * kout, shadow=.4)
        behind(out, base, mask_fn, draw)
