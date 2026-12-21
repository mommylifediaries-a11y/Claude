"""v6 effects in her chosen theme: light purple + white only (storyboard-v6; her note: light purple).
Calendar doodle, headline wall + award print, checklist, big word behind the head. Everything sits on the wall, never on faces or hands."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import gfx
from gfx import W, H, paste, flat, project, clamp, easeOut, easeIn, backOut

ORANGE = (150, 110, 235)                     # RGB, light purple (name kept so the code below stays as is)
ORANGE_BGR = np.float32(ORANGE[::-1]); WHITE = (255, 255, 255)
gfx.PURPLE = gfx.RED = gfx.GREEN = ORANGE_BGR  # calendar header, note and TODAY tick in the same orange
F_ANTON, F_SANS, F_HAND = '../santa-land-reel/fonts/Anton-Regular.ttf', '../screen-time-talk/fonts/GoogleSans-700.ttf', '../carmesi-razor/edit/fonts/Caveat.ttf'
f = lambda p, s: ImageFont.truetype(p, int(s))

def rgba(im):
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3] / 255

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
    d.multiline_text((w / 2, h / 2), text, font=f(font, size), fill=col + (255,), anchor='mm', align='center', spacing=int(size * .08))
    return rgba(im)

# ---------- calendar doodle: "our Monday diet plan never reaches Monday" ----------
def doodle(out, t, mask_fn, base, t0=26.45, t1=29.72):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25)); k = clamp((t - t0) / .7)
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
    ph = Image.open('raw/award-photo-x4.jpg').convert('RGB').resize((600, 400), Image.LANCZOS)
    im = Image.new('RGBA', (640, 500), WHITE + (255,)); im.paste(ph, (20, 20)); d = ImageDraw.Draw(im)
    d.text((320, 462), 'JP Nadda ji presents the award', font=f(F_SANS, 32), fill=ORANGE + (255,), anchor='mm')
    return rgba(im)

def headlines(out, t, mask_fn, base, t0=38.45, t1=47.34):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    def draw(lay):
        for i, (txt, fill, col, w, h, size, cx, cy, tilt, ta) in enumerate(HEADS):
            k = (t - ta) / .28
            if k <= 0: continue
            rgb, a = cached(('h', i), lambda: card(w, h, fill, txt, col, size))
            sc = 1.35 - .35 * easeOut(k)                             # slaps onto the wall
            M = project(w, h, W * cx, H * cy, rz=tilt, sc=sc)
            paste(lay, rgb, a, M, clamp(k * 2) * kout, shadow=.35)
        k = (t - 43.75) / .35
        if k > 0:
            rgb, a = cached('p', print_card)
            M = project(rgb.shape[1], rgb.shape[0], W * .5, H * .19 + (1 - easeOut(k)) * H * .03, rz=-3, sc=(1.25 - .25 * easeOut(k)) * .92)
            paste(lay, rgb, a, M, clamp(k * 2) * kout, shadow=.45)
    behind(out, base, mask_fn, draw)

# ---------- checklist: "office, home, Udvir" ----------
ITEMS = [('Office', 64.94), ('Home', 65.55), ('Udvir', 65.81)]
def checklist(out, t, t0=64.85, t1=69.80):
    if not t0 <= t < t1: return
    kin = backOut(clamp((t - t0) / .35)); kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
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
    k = easeOut(clamp((t - t0) / .5)); kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    def mk():
        im = Image.new('RGBA', (W, int(H * .2))); ImageDraw.Draw(im).text((W / 2, H * .1), text, font=f(F_ANTON, W * .34), fill=ORANGE + (255,), anchor='mm')
        return rgba(im)
    rgb, a = cached(('w', text), mk)
    def draw(lay):
        sc = 1 + .04 * clamp((t - t0) / (t1 - t0))                   # slow grow while it holds
        paste(lay, rgb, a, flat(rgb, a, W / 2, H * cy + (1 - k) * H * .06, sc), clamp((t - t0) / .25) * kout)
    behind(out, base, mask_fn, draw)
