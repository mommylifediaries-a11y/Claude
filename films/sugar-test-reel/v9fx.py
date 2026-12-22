"""v9 (her notes of 22 Dec): effects must stand out and have impact.
Light purple + white only, one font (Google Sans Bold). Never on a face: positions come from measured head tops.
- 3D extruded purple words that slam in (1 LAKH+, 24/7, -25 kg) with a camera shake, a ring and sparkles
- the weighing scale and its text centred as one group
- the week strip: FRI SAT SUN ticked, MONDAY never comes (it shakes and falls off the wall)
- before/after: bigger cards in front, left and right of her head, flipping to the next person
- award photo: flips in with a camera flash, press flashes, a shine sweep, a punch on 'JP Nadda ji'
- 'Let's do it': the Monday card gets struck out and a TODAY! stamp slams on it
"""
import math, numpy as np, cv2
from PIL import Image, ImageDraw
import gfx, themefx
from gfx import W, H, paste, flat, project, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind, cached, f, F_SANS, WHITE, _fit

LP = (150, 110, 235)            # light purple (RGB)
LP_TOP = (196, 172, 255)        # lighter top of the letter faces
DEEP = (86, 52, 170)            # the 3D sides
GREY = (170, 160, 185)

# ---------------- shared pieces ----------------
def extrude(text, size):
    """3D extruded word: white outline, light purple face (lighter at the top), deep purple sides"""
    fo = f(F_SANS, size); sw = max(3, int(size * .04)); depth = max(6, int(size * .1))
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=fo, stroke_width=sw)
    pad = depth + sw * 2 + 12; w, h = x1 - x0 + pad * 2, y1 - y0 + pad * 2
    ox, oy = pad - x0 - depth // 3, pad - y0 - depth // 2
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    for i in range(depth, 0, -1):                                   # the sides, back to front
        s = .75 + .25 * (1 - i / depth); c = tuple(int(v * s) for v in DEEP) + (255,)
        d.text((ox + i * .45, oy + i), text, font=fo, fill=c, stroke_width=sw, stroke_fill=c)
    d.text((ox, oy), text, font=fo, fill=WHITE + (255,), stroke_width=sw, stroke_fill=WHITE + (255,))   # white rim
    face = Image.new('L', (w, h), 0); ImageDraw.Draw(face).text((ox, oy), text, font=fo, fill=255)
    yy = np.linspace(0, 1, h)[:, None]; fb = face.getbbox() or (0, 0, w, h)
    k = np.clip((yy * h - fb[1]) / max(1, fb[3] - fb[1]), 0, 1)
    grad = np.zeros((h, w, 4), np.uint8)
    for j in range(3): grad[..., j] = (LP_TOP[j] * (1 - k) + LP[j] * k).repeat(w, 1)
    grad[..., 3] = 255
    im.paste(Image.fromarray(grad, 'RGBA'), (0, 0), face)
    return rgba(im)

def _ring_img():
    s = 400; im = Image.new('RGBA', (s, s)); ImageDraw.Draw(im).ellipse((10, 10, s - 10, s - 10), outline=LP + (255,), width=16)
    return rgba(im)
def ring(out, cx, cy, k, r, squash=.45):
    return   # her note: removed (childish)
    """a shock ring that grows and fades (k 0..1)"""
    if not 0 < k < 1: return
    rgb, a = cached('ring', _ring_img); rr = r * (.25 + .75 * easeOut(k)) / 190
    M = np.float32([[rr, 0, cx - 200 * rr], [0, rr * squash, cy - 200 * rr * squash], [0, 0, 1]])
    paste(out, rgb, a, M, (1 - k) ** 1.5)

def _star_img():
    s = 160; im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im); c = s / 2
    d.polygon([(c, 4), (c + 13, c - 13), (s - 4, c), (c + 13, c + 13), (c, s - 4), (c - 13, c + 13), (4, c), (c - 13, c - 13)], fill=WHITE + (255,))
    rgb, a = rgba(im); glow = cv2.GaussianBlur(a, (0, 0), 9)
    col = np.float32(LP[::-1]); rgb = rgb * a[..., None] + col * (1 - a[..., None])
    return rgb, np.clip(a + glow * .8, 0, 1)
def sparkles(out, pts, t, t0, dur=.55, size=1.):
    return   # her note: removed (childish)
    """white four-point stars with a purple glow: pop, twist, fade"""
    rgb, a = cached('star', _star_img)
    for i, (x, y) in enumerate(pts):
        k = (t - t0 - .05 * i) / dur
        if not 0 < k < 1: continue
        s = size * (.2 + .8 * backOut(min(1, k * 2.2))) * (1 - easeIn(k)) * (.7 + .3 * ((i * 7) % 3) / 2)
        M = project(160, 160, x, y, rz=90 * k * (1 if i % 2 else -1), sc=s)
        paste(out, rgb, a, M, 1)

def _flash_img():
    s = 300; yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) - s / 2; r = np.sqrt(xx * xx + yy * yy) / (s / 2)
    a = np.clip(1 - r, 0, 1) ** 2; ray = np.clip(1 - np.minimum(np.abs(xx), np.abs(yy)) / 6, 0, 1) * np.clip(1 - r, 0, 1)
    return np.full((s, s, 3), 255, np.float32), np.clip(a + ray, 0, 1)
def press_flash(out, x, y, t, t0, size=1.):
    return   # her note: removed (childish)
    """a press camera flash: a white burst with rays, very short"""
    k = (t - t0) / .28
    if not 0 < k < 1: return
    rgb, a = cached('flash', _flash_img); s = size * (.6 + .6 * easeOut(k))
    paste(out, rgb, a, flat(rgb, a, x, y, s), (1 - k) ** 2)

def slam_scale(t, t0, dur=.2):
    """big to normal, lands hard, small squash after: returns (scale, alpha) or None before t0"""
    k = (t - t0) / dur
    if k <= 0: return None
    if k < 1: return 1 + 1.5 * (1 - k) ** 2, clamp(k * 2.5)
    x = t - t0 - dur
    return 1 - .07 * math.exp(-x * 9) * math.cos(x * 34), 1.

def slam_word(lay, rgb, a, cx, cy, t, t0, kout=1., hold_grow=.03, t1=None):
    r = slam_scale(t, t0)
    if r is None: return
    sc, al = r
    if t1: sc *= 1 + hold_grow * clamp((t - t0) / (t1 - t0))
    k = (t - t0) / .2
    if k < 1:                                                       # motion trail while it flies in
        for g in (1.35, 1.18):
            paste(lay, rgb, a, flat(rgb, a, cx, cy, sc * g), al * .18 * kout)
    paste(lay, rgb, a, flat(rgb, a, cx, cy, sc), al * kout, shadow=.35, sh_off=.01, sh_blur=.012)

# camera shakes on the hits (time, strength in px)
HITS = [(50.8, 12), (21.75, 10), (28.95, 9), (33.6, 18), (38.5, 10), (45.11, 9), (73.92, 14), (74.32, 10), (82.36, 16)]
def shake(o, t):
    dx = dy = 0.
    for th, amp in HITS:
        x = t - th
        if 0 <= x < .45:
            e = amp * math.exp(-x * 9)
            dx += e * math.sin(x * 75); dy += e * math.cos(x * 61) * .8
    if abs(dx) < .3 and abs(dy) < .3: return o
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(o, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def white_flash(o, t, times=((38.5, .55),)):
    for t0, amp in times:
        x = t - t0
        if -.04 <= x < .3:
            a = amp * (clamp((x + .04) / .04) if x < 0 else (1 - x / .3) ** 2)
            o[:] = o * (1 - a) + 255 * a

# ---------------- 1. "25 kgs in 4 months": scale + text centred as one group ----------------
def scale_group(out, t, mask_fn, base, t0=20.2, t1=24.45):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    def draw(lay):
        # the machine, centred, drops in and lands
        gfx_scale(lay, t, t0, kout)
        n = int(round(25 * easeOut(clamp((t - 20.36) / 1.3))))
        if t >= 20.36:
            rgb, a = cached(('kg', n), lambda: extrude(f'-{n} kg', int(W * .1)))
            sc = 1 + .12 * (1 - easeOut(clamp((t - 21.66) / .25))) * (t >= 21.66)     # pops when it reaches 25
            paste(lay, rgb, a, flat(rgb, a, W * .185, H * .13, sc * (.9 + .1 * backOut(clamp((t - 20.36) / .3)))), clamp((t - 20.36) / .12) * kout, shadow=.3)
        if t >= 21.19:
            rgb, a = cached('4m', lambda: extrude('in 4\nmonths', int(W * .068)))
            paste(lay, rgb, a, flat(rgb, a, W * .815, H * .13, .9 + .1 * backOut(clamp((t - 21.19) / .3))), clamp((t - 21.19) / .12) * kout, shadow=.3)
        if t >= 21.66:
            ring(lay, W * .5, H * .2, (t - 21.66) / .6, W * .3)
            sparkles(lay, [(W * .33, H * .06), (W * .68, H * .055), (W * .3, H * .19), (W * .71, H * .2)], t, 21.66)
    behind(out, base, mask_fn, draw)

_SC = {}
def gfx_scale(lay, t, t0, kout):
    """the bathroom scale from gfx.scale_dial, centred and bigger; it drops in from the top and lands with a bounce"""
    S = int(W * .29); q = 3; s = S * q
    n = 25 * easeOut(clamp((t - 20.36) / 1.3)); key = round(n, 1)
    if key not in _SC:
        _SC.clear()
        im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, s - 1, s - 1), int(s * .17), fill=(206, 206, 214, 255))
        top = Image.new('L', (s, s), 0); ImageDraw.Draw(top).rounded_rectangle((s * .025, s * .02, s * .975, s * .97), int(s * .155), fill=255)
        grad = Image.fromarray(np.uint8(np.linspace(252, 222, s)[:, None].repeat(s, 1)))
        im.paste(Image.merge('RGBA', (grad, grad, grad.point(lambda v: min(255, v + 4)), top)), (0, 0), top)
        d = ImageDraw.Draw(im)
        wx0, wy0, wx1, wy1 = s * .2, s * .1, s * .8, s * .36
        d.rounded_rectangle((wx0, wy0, wx1, wy1), int(s * .05), fill=(34, 34, 42, 255))
        fo = f(F_SANS, s * .085); val = 95 - n; ppk = s * .045; cxw = (wx0 + wx1) / 2
        for v in range(int(val) - 9, int(val) + 10):
            x = cxw + (v - val) * ppk
            if not wx0 + s * .02 < x < wx1 - s * .02: continue
            tall = v % 5 == 0
            d.line([(x, wy1 - s * .02), (x, wy1 - s * (.09 if tall else .05))], fill=(235, 235, 240, 255), width=max(2, int(s * (.008 if tall else .004))))
            if tall: d.text((x, wy0 + s * .08), str(v), font=fo, fill=(245, 245, 250, 255), anchor='mm')
        d.line([(cxw, wy0 + s * .015), (cxw, wy1 - s * .015)], fill=LP + (255,), width=int(s * .014))      # needle in the theme purple
        for x0, x1 in [(.1, .46), (.54, .9)]:
            d.rounded_rectangle((s * x0, s * .45, s * x1, s * .9), int(s * .07), fill=(196, 196, 206, 255))
            for k in range(7):
                y = s * (.5 + k * .055); d.line([(s * (x0 + .04), y), (s * (x1 - .04), y)], fill=(176, 176, 188, 255), width=int(s * .008))
        _SC[key] = rgba(im.resize((S, S), Image.LANCZOS))
    rgb, a = _SC[key]
    k = (t - t0) / .55; e = backOut(k, 1.3)
    cy = H * .125 - (1 - e) * H * .2
    M = project(S, S, W * .5, cy, rx=24, ry=0, rz=4 * (1 - easeOut(k)) * math.sin(k * 9), sc=1.)
    paste(lay, rgb, a, M, clamp(k * 3) * kout, shadow=.5, sh_off=.02)

# ---------------- 2. "our Monday diet plan never reaches Monday": week strip ----------------
TW_, TH_ = int(W * .22), int(H * .14)
def _tile(day, ticked, tick_k=1.):
    w, h = TW_, TH_; hb = int(h * .3)
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=WHITE + (255,))
    d.rounded_rectangle((0, 0, w - 1, hb + 26), 26, fill=(LP if ticked or day != 'MONDAY' else GREY) + (255,)); d.rectangle((0, hb, w - 1, hb + 26), fill=WHITE + (255,))
    d.text((w / 2, hb / 2 + 2), day, font=f(F_SANS, h * .17 if len(day) <= 3 else h * .14), fill=WHITE + (255,), anchor='mm')
    cy = hb + (h - hb) * .4; r = h * .2
    if ticked:
        d.ellipse((w / 2 - r, cy - r, w / 2 + r, cy + r), fill=LP + (255,))
        p = [(w / 2 - r * .5, cy + r * .02), (w / 2 - r * .1, cy + r * .42), (w / 2 + r * .55, cy - r * .38)]
        k = clamp(tick_k) * 2
        if k > 0:
            q1 = (p[0][0] + (p[1][0] - p[0][0]) * min(1, k), p[0][1] + (p[1][1] - p[0][1]) * min(1, k)); d.line([p[0], q1], fill=WHITE + (255,), width=int(r * .26))
        if k > 1:
            q2 = (p[1][0] + (p[2][0] - p[1][0]) * (k - 1), p[1][1] + (p[2][1] - p[1][1]) * (k - 1)); d.line([p[1], q2], fill=WHITE + (255,), width=int(r * .26))
        d.text((w / 2, h * .87), 'diet done', font=f(F_SANS, h * .13), fill=LP + (255,), anchor='mm')
    else:
        for i in range(16):                                         # an empty dashed circle: still to come
            a0 = i * 22.5; d.arc((w / 2 - r, cy - r, w / 2 + r, cy + r), a0, a0 + 12, fill=GREY + (255,), width=5)
        d.text((w / 2, h * .87), 'diet starts?', font=f(F_SANS, h * .12), fill=GREY + (255,), anchor='mm')
    return rgba(im)

WEEK = [('FRI', 26.35, 26.6), ('SAT', 26.74, 26.99), ('SUN', 27.13, 27.38), ('MONDAY', 27.6, None)]
def week(out, t, mask_fn, base, t0=26.3, t1=31.0, fall=28.89):
    if not t0 <= t < t1: return
    def draw(lay):
        for i, (day, ta, tk) in enumerate(WEEK):
            k = (t - ta) / .4
            if k <= 0: continue
            cx = W * (.135 + .243 * i); cy = H * .11
            ko = clamp((t - (t1 - .45 + .07 * i)) / .3)                 # flips away at the end
            if ko >= 1: continue
            rx = -90 * (1 - backOut(k, 1.4)) + 90 * easeIn(ko)
            ry = (.5 - cx / W) * 22
            if tk is not None:
                tick_k = clamp((t - tk) / .25)
                rgb, a = cached(('tile', day, round(tick_k, 2)), lambda: _tile(day, True, tick_k))
                M = project(TW_, TH_, cx, cy, rx=rx, ry=ry, sc=1 + .1 * math.sin(math.pi * tick_k))
                paste(lay, rgb, a, M, clamp(k * 3), shadow=.4)
                if t >= tk: ring(lay, cx, cy + TH_ * .07, (t - tk) / .45, TW_ * .5, squash=1)
            else:                                                       # MONDAY: shakes on 'never', then falls off the wall
                rgb, a = cached(('tile', day), lambda: _tile(day, False))
                rz = 0.; y = cy; x = cx; al = clamp(k * 3)
                if 28.26 <= t < fall: rz = 9 * math.sin((t - 28.26) * 40) * clamp((t - 28.26) / .15)
                if t >= fall:
                    kf = (t - fall) / .9; y = cy + H * .7 * easeIn(kf); x = cx + W * .08 * kf; rz = 50 * easeIn(kf); al *= 1 - clamp((kf - .7) / .3)
                    if kf >= 1: continue
                M = project(TW_, TH_, x, y, rx=rx, ry=ry, rz=rz, anchor=(.5, 0) if t < fall else (.5, .5))
                if t < fall: M = project(TW_, TH_, x, y - TH_ / 2, rx=rx, ry=ry, rz=rz, anchor=(.5, 0))
                paste(lay, rgb, a, M, al, shadow=.4)
        sparkles(lay, [(W * .89, H * .05), (W * .8, H * .17)], t, fall)
    behind(out, base, mask_fn, draw)

# ---------------- 3. "Over 1 lakh people": the big slam ----------------
def lakh(out, t, mask_fn, base, t0=33.57, t1=35.31):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    rgb, a = cached('lakh', lambda: extrude('1 LAKH+', int(W * .19)))
    def draw(lay):
        slam_word(lay, rgb, a, W * .5, H * .08, t, t0, kout, .05, t1)
        ring(lay, W * .5, H * .1, (t - t0 - .2) / .6, W * .55)
        sparkles(lay, [(W * .07, H * .04), (W * .93, H * .05), (W * .12, H * .14), (W * .9, H * .145), (W * .5, H * .015)], t, t0 + .2, size=1.2)
    behind(out, base, mask_fn, draw)

# ---------------- 4. before / after: bigger, in front, beside her head; the cards flip to the next person ----------------
PAIRS = [('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg'), ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg')]
CW_, CHP = int(W * .23), int(H * .22)
def _card(path, label):
    B = 9; LH = 52; im = Image.new('RGBA', (CW_ + 2 * B, CHP + 2 * B + LH)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 22, fill=WHITE + (255,))
    m = Image.new('L', (CW_, CHP), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW_ - 1, CHP - 1), 15, fill=255); im.paste(_fit(path, CW_, CHP), (B, B), m)
    fo = f(F_SANS, 30); tw = d.textlength(label, font=fo); cx = im.width / 2; ly = CHP + 2 * B + LH / 2 - 6
    d.rounded_rectangle((cx - tw / 2 - 20, ly - 21, cx + tw / 2 + 20, ly + 21), 21, fill=(LP if label == 'AFTER' else GREY) + (255,))
    d.text((cx, ly), label, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def before_after(out, t, mask_fn, base, t0=35.40, t1=38.30, swap=36.85):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    for side, label, cx, tin in [(0, 'BEFORE', .215, t0), (1, 'AFTER', .875, t0 + .45)]:
        k = (t - tin) / .4
        if k <= 0: continue
        ts = swap + (.45 if side else 0)                                 # the flip to the next person
        kf = clamp((t - ts) / .36); pair = 1 if kf >= .5 else 0
        rgb, a = cached(('bac', pair, side), lambda: _card(PAIRS[pair][side], label))
        ry = (1 if side else -1) * 75 * (1 - easeOut(k)) + (180 * kf if kf < .5 else 180 * kf - 180)
        x = W * cx + (1 if side else -1) * W * .25 * (1 - easeOut(k))
        M = project(rgb.shape[1], rgb.shape[0], x, H * .155, ry=ry, sc=1 + .06 * math.sin(math.pi * clamp((t - tin - .3) / .3)) * side)
        paste(out, rgb, a, M, clamp(k * 3) * kout, shadow=.45, sh_off=.015)
        if side:                                                        # the 'after' arrives with sparkles
            for tt in (tin + .25, ts + .2):
                sparkles(out, [(W * .79, H * .035), (W * .97, H * .09), (W * .78, H * .23), (W * .965, H * .26)], t, tt, size=.75)

# ---------------- 5. the award: only the photo, but alive ----------------
PRESS = [(39.47, .16, .06), (39.62, .86, .08), (40.42, .9, .3), (40.82, .1, .28), (41.38, .5, .03), (42.89, .14, .07), (43.36, .85, .05)]
def award(out, t, mask_fn, base, t0=38.45, t1=47.34):
    if not t0 <= t < t1: return
    rgb, a = cached('p0', themefx.photo_card)
    def draw(lay):
        k = (t - t0) / .55
        ko = clamp((t - (t1 - .35)) / .35)
        punch = .08 * math.exp(-max(0, t - 45.11) * 5) * (t >= 45.11)              # 'JP Nadda ji'
        sc = (.55 + .45 * backOut(k, 1.3)) * (1 + punch) * (1 + .025 * clamp((t - t0) / 8.5))
        ry = 180 * (1 - easeOut(k)); ry = ry if ry < 90 else ry - 180            # turns over like a card being flipped
        cy = H * .185 - H * .45 * easeIn(ko)
        M = project(rgb.shape[1], rgb.shape[0], W * .5, cy, ry=ry, rx=-25 * easeIn(ko), sc=sc)
        paste(lay, rgb, a, M, clamp(k * 3) * (1 - easeIn(ko)), shadow=.5, sh_off=.016)
        # a light sweep across the print on 'awarded' and 'presented'
        for ts in (39.47, 45.95):
            ks = (t - ts) / .7
            if 0 < ks < 1:
                h_, w_ = a.shape; yy, xx = np.mgrid[0:h_:4, 0:w_:4].astype(np.float32)
                band = np.exp(-((xx / w_ - yy / h_ * .35) - (ks * 1.6 - .3)) ** 2 / .004) * .55
                band = cv2.resize(band, (w_, h_)) * a
                paste(lay, np.full((h_, w_, 3), 255, np.float32), band, M, 1)
        for ts, x, y in PRESS: press_flash(lay, W * x, H * y, t, ts, 1.1)
        if t >= 45.95: sparkles(lay, [(W * .1, H * .05), (W * .9, H * .06), (W * .08, H * .3), (W * .92, H * .3), (W * .5, H * .015)], t, 45.95, size=1.1)
    behind(out, base, mask_fn, draw)

# ---------------- 6. "24x7 support" ----------------
def support(out, t, mask_fn, base, t0=73.89, t1=77.65):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    r24 = cached('24', lambda: extrude('24', int(W * .22))); r7 = cached('/7', lambda: extrude('/7', int(W * .22)))
    def draw(lay):
        slam_word(lay, *r24, W * .385, H * .075, t, t0, kout, .03, t1)
        slam_word(lay, *r7, W * .625, H * .075, t, 74.29, kout, .03, t1)
        ring(lay, W * .5, H * .1, (t - 74.49) / .6, W * .5)
        sparkles(lay, [(W * .1, H * .05), (W * .9, H * .04), (W * .12, H * .14), (W * .88, H * .14)], t, 74.49)
    behind(out, base, mask_fn, draw)

def step_zoom(t):
    """her note: three small zoom steps on 'you get 24x7 support / guidance / accountability'"""
    z = 1.
    for ts, dz in ((73.89, .06), (75.2, .06), (76.31, .06)):
        if t >= ts: z += dz * backOut(clamp((t - ts) / .22), 1.2)
    return z

# ---------------- 7. "Let's do it! No more Monday excuses": strike out MONDAY, slam TODAY! ----------------
def _mon_card():
    w, h = int(W * .3), int(W * .3); hb = int(h * .27)
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=WHITE + (255,))
    d.rounded_rectangle((0, 0, w - 1, hb + 30), 30, fill=LP + (255,)); d.rectangle((0, hb, w - 1, hb + 30), fill=WHITE + (255,))
    for x in (.3, .7): d.ellipse((w * x - 10, hb * .5 - 10, w * x + 10, hb * .5 + 10), fill=WHITE + (255,))
    d.text((w / 2, hb + (h - hb) * .36), 'MONDAY', font=f(F_SANS, h * .15), fill=LP + (255,), anchor='mm')
    d.text((w / 2, hb + (h - hb) * .72), 'diet starts', font=f(F_SANS, h * .095), fill=GREY + (255,), anchor='mm')
    return rgba(im), (hb + (h - hb) * .36)
def _stamp():
    w, h = int(W * .34), int(W * .14); im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 7, h - 7), 24, fill=LP + (255,), outline=WHITE + (255,), width=8)
    d.text((w / 2, h / 2 + 2), 'TODAY!', font=f(F_SANS, h * .52), fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def monday_today(out, t, mask_fn, base, t0=80.74, t1=83.12, strike=81.61, stamp=82.33):
    if not t0 <= t < t1: return
    (rgb, a), ty = cached('mon', _mon_card); srgb, sa = cached('stamp', _stamp)
    h_, w_ = a.shape
    def draw(lay):
        k = (t - t0) / .45; ko = clamp((t - (t1 - .3)) / .3)
        cx, cy = W * .71, H * .155
        ry = -14 + 3 * math.sin(t * 1.5) - 80 * (1 - backOut(k, 1.3))
        M = project(w_, h_, cx, cy, ry=ry, sc=(1 - .3 * easeIn(ko)))
        card = rgb.copy(); al = a
        if t >= strike:                                                 # a line drawn through MONDAY
            ks = clamp((t - strike) / .3); x0, x1 = w_ * .14, w_ * .14 + w_ * .72 * easeOut(ks)
            lay_ = np.zeros((h_, w_), np.float32); cv2.line(lay_, (int(x0), int(ty)), (int(x1), int(ty)), 1., int(h_ * .035), cv2.LINE_AA)
            card = card * (1 - lay_[..., None]) + np.float32(DEEP[::-1]) * lay_[..., None]
        paste(lay, card, al, M, clamp(k * 3) * (1 - ko), shadow=.45)
        r = slam_scale(t, stamp, .18)
        if r:
            s, sal = r
            Ms = project(srgb.shape[1], srgb.shape[0], cx + W * .01, cy + h_ * .22, ry=ry * .6, rz=-11, sc=s * (1 - .3 * easeIn(ko)))
            paste(lay, srgb, sa, Ms, sal * (1 - ko), shadow=.5)
            ring(lay, cx, cy + h_ * .22, (t - stamp - .18) / .55, W * .32)
            sparkles(lay, [(cx - W * .17, cy - H * .06), (cx + W * .16, cy - H * .07), (cx + W * .18, cy + H * .08), (cx - W * .15, cy + H * .085)], t, stamp + .18, size=.9)
    behind(out, base, mask_fn, draw)

# ---------------- 8. "Just hand you a PDF diet chart? Oh no!" ----------------
def _pdf():
    w, h = int(W * .3), int(W * .39); im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); fold = int(w * .17)
    d.polygon([(0, 0), (w - fold, 0), (w, fold), (w, h), (0, h)], fill=WHITE + (255,))
    d.polygon([(w - fold, 0), (w - fold, fold), (w, fold)], fill=(222, 214, 240, 255))          # folded corner
    d.rounded_rectangle((w * .08, h * .06, w * .34, h * .14), 10, fill=LP + (255,))
    d.text((w * .21, h * .1), 'PDF', font=f(F_SANS, h * .055), fill=WHITE + (255,), anchor='mm')
    d.text((w * .39, h * .1), 'Diet chart', font=f(F_SANS, h * .058), fill=(60, 50, 80, 255), anchor='lm')
    return rgba(im)
ROWS = [('Breakfast', 49.37), ('Lunch', 49.55), ('Dinner', 49.73)]
def pdf(out, t, mask_fn, base, t0=48.94, t1=51.40, cross=50.74):
    if not t0 <= t < t1: return
    rgb0, a = cached('pdf', _pdf); h_, w_ = a.shape
    rgb = rgb0.copy()
    for j, (lab, ta) in enumerate(ROWS):                               # the rows write themselves in
        k = clamp((t - ta) / .25)
        if k <= 0: continue
        y = h_ * (.24 + .25 * j)
        lr, la = cached(('row', lab), lambda: rgba(_row(lab, w_)))
        gfx.stamp_into(rgb, lr, la * k, 0, y)
        for q in range(2):
            x1 = w_ * .1 + (w_ * (.8 - .2 * q)) * easeOut(clamp(k * 1.4 - .2 * q))
            cv2.rectangle(rgb, (int(w_ * .1), int(y + h_ * (.09 + .055 * q))), (int(x1), int(y + h_ * (.115 + .055 * q))), (222, 214, 228), -1)
    def draw(lay):
        k = (t - t0) / .5; ko = clamp((t - (t1 - .25)) / .25)
        cx = W * .8 + (1 - easeOut(k)) * W * .5; cy = H * .205
        shake_x = math.sin((t - cross) * 60) * 10 * (1 - clamp((t - cross) / .3)) if t >= cross else 0
        M = project(w_, h_, cx + shake_x, cy + H * .3 * easeIn(ko), ry=-60 * (1 - easeOut(k)) - 8, rz=6 - 14 * (1 - easeOut(k)) + 25 * easeIn(ko))
        paste(lay, rgb, a, M, clamp(k * 3), shadow=.45, sh_off=.015)
        r = slam_scale(t, cross, .18)
        if r:                                                            # a big X slams onto it
            s, al = r; xr, xa = cached('X', _cross)
            paste(lay, xr, xa, project(xr.shape[1], xr.shape[0], cx + shake_x, cy + H * .3 * easeIn(ko), rz=25 * easeIn(ko), sc=s), al, shadow=.4)
    behind(out, base, mask_fn, draw)
def _row(lab, w):
    im = Image.new('RGBA', (w, int(w * .1))); ImageDraw.Draw(im).text((w * .1, w * .05), lab, font=f(F_SANS, w * .075), fill=(90, 80, 110, 255), anchor='lm'); return im
def _cross():
    s = int(W * .34); im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im); lw = int(s * .13)
    for p in [((s * .12, s * .12), (s * .88, s * .88)), ((s * .88, s * .12), (s * .12, s * .88))]:
        d.line(p, fill=WHITE + (255,), width=lw + 16)
    for p in [((s * .12, s * .12), (s * .88, s * .88)), ((s * .88, s * .12), (s * .12, s * .88))]:
        d.line(p, fill=DEEP + (255,), width=lw)
    return rgba(im)
