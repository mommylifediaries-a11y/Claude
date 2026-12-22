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

LP = (126, 82, 228)             # purple (RGB) - her note: a bit deeper so it shows on the light wall
LP_TOP = (196, 172, 255)        # lighter top of the letter faces
DEEP = (86, 52, 170)            # the 3D sides
GREY = (170, 160, 185)

# ---------------- shared pieces ----------------
def extrude(text, size):
    """her note: plain, human text - one flat light purple, no outline, no 3D, no double effect"""
    fo = f(F_SANS, size); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    x0, y0, x1, y1 = d0.multiline_textbbox((0, 0), text, font=fo, align='center')
    pad = 12; im = Image.new('RGBA', (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad))
    ImageDraw.Draw(im).multiline_text((pad - x0, pad - y0), text, font=fo, fill=LP + (255,), align='center')
    return rgba(im)

def _ring_img():
    s = 400; im = Image.new('RGBA', (s, s)); ImageDraw.Draw(im).ellipse((10, 10, s - 10, s - 10), outline=LP + (255,), width=16)
    return rgba(im)
def ring(out, cx, cy, k, r, squash=.45):
    return   # her rule: no rings / sparkles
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
    return   # her rule: no rings / sparkles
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
    paste(lay, rgb, a, flat(rgb, a, cx, cy, sc), al * kout)

# camera shakes on the hits (time, strength in px)
HITS = []   # her note (22 Dec): no screen shake anywhere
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

def white_flash(o, t, times=()):   # her rule: no flashes (the 38.5 s award flash is off)
    for t0, amp in times:
        x = t - t0
        if -.04 <= x < .3:
            a = amp * (clamp((x + .04) / .04) if x < 0 else (1 - x / .3) ** 2)
            o[:] = o * (1 - a) + 255 * a

# ---------------- 1. "25 kgs in 4 months": scale + text centred as one group ----------------
def scale_group(out, t, mask_fn, base, t0=20.36, t1=24.45):
    if not 20.25 <= t < 24.45: return
    import meter                                   # her pick (22 Dec): option 3 from the internet board, the weight meter 0 -> 25 kg
    return meter.OPTIONS[0][1](out, t, mask_fn, base)   # her rule: text goes behind or above her head, never stuck on it. her pick (22 Dec): version 2, the weighing scale with the dial (v7)
    """her note: no weighing machine. Just the words, plain, behind the two of them: '-25 kg' counts up, 'in 4 months' under it"""
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .3)) / .3))
    n = int(round(25 * easeOut(clamp((t - t0) / 1.3))))
    big = cached(('kg', n), lambda: extrude(f'-{n} kg', int(W * .26)))
    small = cached('4m', lambda: extrude('in 4 months', int(W * .115)))
    def draw(lay):
        k = clamp((t - t0) / .3)
        sc = (1 + .06 * math.exp(-max(0, t - 21.66) * 7) * (t >= 21.66)) * (1 + .03 * clamp((t - t0) / (t1 - t0)))
        paste(lay, *big, flat(*big, W * .5, H * .225 + (1 - easeOut(k)) * H * .03, sc), k * kout)    # her note: right behind her head
        k2 = clamp((t - 21.19) / .35)
        if k2 > 0: paste(lay, *small, flat(*small, W * .5, H * .1 + (1 - easeOut(k2)) * H * .02), k2 * kout)
    behind(out, base, mask_fn, draw)

def _scale(n, on, months, pulse):
    q = 2; w, h = int(W * .44) * q, int(W * .4) * q
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(h * .14), fill=(214, 208, 232, 255))                       # rim
    top = Image.new('L', (w, h), 0); ImageDraw.Draw(top).rounded_rectangle((w * .018, h * .02, w * .982, h * .965), int(h * .13), fill=255)
    g = np.linspace(255, 236, h)[:, None].repeat(w, 1)
    im.paste(Image.merge('RGBA', [Image.fromarray(np.uint8(g)), Image.fromarray(np.uint8(g - 3)), Image.fromarray(np.uint8(np.minimum(255, g + 6))), top]), (0, 0), top)
    d = ImageDraw.Draw(im)
    lx0, ly0, lx1, ly1 = w * .14, h * .08, w * .86, h * .44                                                   # the display
    d.rounded_rectangle((lx0, ly0, lx1, ly1), int(h * .06), fill=(36, 30, 52, 255))
    if on > 0:
        txt = f'-{n} kg'; fo = f(F_SANS, h * .2)
        glow = Image.new('L', (w, h), 0); ImageDraw.Draw(glow).text(((lx0 + lx1) / 2, (ly0 + ly1) / 2), txt, font=fo, fill=255, anchor='mm')
        from PIL import ImageFilter
        gl = np.asarray(glow.filter(ImageFilter.GaussianBlur(h * .025))).astype(np.float32) / 255 * (.8 + .6 * pulse) * on
        lit = tuple(int(min(255, c + 50 * pulse)) for c in LP_TOP)
        arr = np.asarray(im).astype(np.float32); m = (np.zeros((h, w), bool)); m[int(ly0):int(ly1), int(lx0):int(lx1)] = True
        for j in range(3): arr[..., j] = np.where(m, arr[..., j] * (1 - gl) + LP[j] * gl, arr[..., j])
        im = Image.fromarray(np.uint8(arr)); d = ImageDraw.Draw(im)
        d.text(((lx0 + lx1) / 2, (ly0 + ly1) / 2), txt, font=fo, fill=lit + (int(255 * on),), anchor='mm')
    if months > 0:
        d.text((w / 2, h * .555), 'in 4 months', font=f(F_SANS, h * .14), fill=LP + (int(255 * months),), anchor='mm')
    for x0, x1 in [(.1, .46), (.54, .9)]:                                                                     # foot pads
        d.rounded_rectangle((w * x0, h * .7, w * x1, h * .93), int(h * .06), fill=(226, 221, 240, 255))
        for k in range(4):
            y = h * (.75 + k * .05); d.line([(w * (x0 + .04), y), (w * (x1 - .04), y)], fill=(208, 200, 228, 255), width=q * 2)
    return rgba(im.resize((w // q, h // q), Image.LANCZOS))

# ---------------- 2. "our Monday diet plan never reaches Monday": week strip ----------------
TW_, TH_ = int(W * .17), int(H * .064)   # four tiles inside .05W..86W, clear above his head (top at .178H)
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
def week(out, t, mask_fn, base, t0=26.3, t1=29.78, fall=28.89):
    if not t0 <= t < t1: return
    def draw(lay):
        for i, (day, ta, tk) in enumerate(WEEK):
            k = (t - ta) / .4
            if k <= 0: continue
            cx = W * (.15 + .205 * i); cy = H * .128
            ko = clamp((t - (t1 - .3 + .05 * i)) / .2)                 # flips away at the end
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
                # her note (22 Dec): no shaking - the Monday tile just falls
                if t >= fall:
                    kf = (t - fall) / .62; y = cy + H * .7 * easeIn(kf); x = cx + W * .08 * kf; rz = 50 * easeIn(kf); al *= 1 - clamp((kf - .7) / .3)
                    if kf >= 1: continue
                M = project(TW_, TH_, x, y, rx=rx, ry=ry, rz=rz, anchor=(.5, 0) if t < fall else (.5, .5))
                if t < fall: M = project(TW_, TH_, x, y - TH_ / 2, rx=rx, ry=ry, rz=rz, anchor=(.5, 0))
                paste(lay, rgb, a, M, al, shadow=.4)
        sparkles(lay, [(W * .89, H * .05), (W * .8, H * .17)], t, fall)
    behind(out, base, mask_fn, draw)

# ---------------- 3. "Over 1 lakh people": layered caption (her reference 'Giant captions') ----------------
# the big word sits behind her head in a heavy font; the small word comes in white serif at the lower third
BOLD = SERIF_I = 'fonts/Anton-Regular.ttf'   # her pick (C3): one tall font for all of these
def big_word(text, maxw=W * .94, sq=.72, size=700, fit_to=None):
    fo = f(BOLD, size); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    while d0.textlength(fit_to or text, font=fo) * sq > maxw: size = int(size * .95); fo = f(BOLD, size)   # fit_to: keep one size for a counter
    x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=fo)
    im = Image.new('RGBA', (x1 - x0 + 40, y1 - y0 + 40)); ImageDraw.Draw(im).text((20 - x0, 20 - y0), text, font=fo, fill=LP + (255,))
    return themefx.lift(*rgba(im.resize((int(im.width * sq), im.height), Image.LANCZOS)))
def serif_word(text, size=W * .13):
    from PIL import ImageFilter
    fo = f(SERIF_I, size); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=fo)
    im = Image.new('RGBA', (x1 - x0 + 80, y1 - y0 + 80)); ImageDraw.Draw(im).text((40 - x0, 40 - y0), text, font=fo, fill=WHITE + (255,))
    sh = Image.new('RGBA', im.size, (30, 15, 40, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 120 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(14))
    out = Image.new('RGBA', im.size); out.alpha_composite(sh, (0, 6)); out.alpha_composite(im); return rgba(out)
def lower_third(out, t, text, t0, t1):
    if not t0 <= t < t1: return
    rgb, a = cached(('serif', text), lambda: serif_word(text))
    k = easeOut(clamp((t - t0) / .25)); ko = 1 - easeIn(clamp((t - (t1 - .2)) / .2))
    paste(out, rgb, a, flat(rgb, a, W * .5, H * .76 + (1 - k) * H * .025), clamp((t - t0) / .3) * ko)
def indian(n):
    s = str(n); head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts + [tail])
def lakh(out, t, mask_fn, base, t0=32.95, t1=35.31):
    """her pick C3: a tall rolling counter 99,000 -> 1,00,000, then the + pops in; just behind her head"""
    if not t0 <= t < t1: return
    import counters
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    rgb, a = counters.tile_counter(t, t0)   # her note (22 Dec): a proper counter, bigger, centred
    def draw(lay): paste(lay, rgb, a, flat(rgb, a, W * .5, H * .121), kout)   # inside the safe area (her note 22 Dec)   # her note: a little higher so 7 and 0 show
    behind(out, base, mask_fn, draw)
    # her note (22 Dec): 'people' is in the captions now

# ---------------- 4. before / after: bigger, in front, beside her head; the cards flip to the next person ----------------
PAIRS = [('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg'), ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg')]
CW_, CHP = int(W * .2), int(H * .19)
def _card(path, label):
    B = 9; LH = 52; im = Image.new('RGBA', (CW_ + 2 * B, CHP + 2 * B + LH)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 22, fill=WHITE + (255,))
    m = Image.new('L', (CW_, CHP), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW_ - 1, CHP - 1), 15, fill=255); im.paste(_fit(path, CW_, CHP), (B, B), m)
    fo = f(F_SANS, 30); tw = d.textlength(label, font=fo); cx = im.width / 2; ly = CHP + 2 * B + LH / 2 - 6
    d.rounded_rectangle((cx - tw / 2 - 20, ly - 21, cx + tw / 2 + 20, ly + 21), 21, fill=(LP if label == 'AFTER' else GREY) + (255,))
    d.text((cx, ly), label, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def _bigcard(pair):
    """her note (22 Dec): the before/after was too small - one big card, the two photos side by side"""
    pw, ph, B, LH = int(W * .33), int(H * .2), 14, 64
    im = Image.new('RGBA', (2 * pw + 3 * B, ph + 2 * B + LH)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 30, fill=WHITE + (255,))
    for i, (path, lab) in enumerate(zip(PAIRS[pair], ('BEFORE', 'AFTER'))):
        m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 20, fill=255)
        x = B + i * (pw + B); im.paste(_fit(path, pw, ph), (x, B), m)
        fo = f(F_SANS, 38); tw = d.textlength(lab, font=fo); cx = x + pw / 2; cy = B + ph + LH / 2
        d.rounded_rectangle((cx - tw / 2 - 24, cy - 26, cx + tw / 2 + 24, cy + 26), 26, fill=((150, 150, 165) if i == 0 else LP) + (255,))
        d.text((cx, cy), lab, font=fo, fill=WHITE + (255,), anchor='mm')
    return rgba(im)
def _big_before_after(out, t, mask_fn, base, t0=35.31, t1=38.30, swap=36.85):
    """slides up from the bottom over her (not her face), lower middle; flips to the 2nd person on 'with SugarFit'"""
    if not t0 <= t < t1: return
    k = easeOut(clamp((t - t0) / .4)); ko = easeIn(clamp((t - (t1 - .2)) / .2))
    kf = clamp((t - swap) / .4); pair = 1 if kf >= .5 else 0
    rgb, a = cached(('bigba', pair), lambda: _bigcard(pair))
    rx = -50 * (1 - k) + (180 * kf if kf < .5 else 180 * kf - 180)          # tilts up into place, then flips over (top to bottom)
    M = project(rgb.shape[1], rgb.shape[0], W * .5, H * .585 + (1 - k) * H * .3 + ko * H * .05, rx=rx, sc=1 - .1 * ko)
    paste(out, rgb, a, M, clamp((t - t0) / .12) * (1 - ko), shadow=.45, sh_off=.015)
    return

def before_after(out, t, mask_fn, base, t0=35.40, t1=38.30, swap=36.85):
    """her note (22 Dec): stays behind us (on the wall), but much bigger"""
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    for side, label, cx, tin in [(0, 'BEFORE', .25, t0), (1, 'AFTER', .74, t0 + .45)]:   # AFTER inside the safe area
        k = (t - tin) / .4
        if k <= 0: continue
        ts = swap + (.45 if side else 0)                                 # the flip to the next person
        kf = clamp((t - ts) / .36); pair = 1 if kf >= .5 else 0
        rgb, a = cached(('bac', pair, side), lambda: _card(PAIRS[pair][side], label))
        ry = (1 if side else -1) * 75 * (1 - easeOut(k)) + (180 * kf if kf < .5 else 180 * kf - 180)
        x = W * cx + (1 if side else -1) * W * .25 * (1 - easeOut(k))
        M = project(rgb.shape[1], rgb.shape[0], x, H * .185, ry=ry, sc=1.2 * (1 + .06 * math.sin(math.pi * clamp((t - tin - .3) / .3)) * side))   # bigger (her note), behind us
        vis = clamp(k * 3) * kout
        behind(out, base, mask_fn, lambda lay: paste(lay, rgb, a, M, vis, shadow=.45, sh_off=.015))   # behind both of us
        if side:                                                        # the 'after' arrives with sparkles
            for tt in (tin + .25, ts + .2):
                sparkles(out, [(W * .79, H * .035), (W * .97, H * .09), (W * .78, H * .23), (W * .965, H * .26)], t, tt, size=.75)

# ---------------- 5. the award: only the photo, but alive ----------------
PRESS = [(39.47, .16, .06), (39.62, .86, .08), (40.42, .9, .3), (40.82, .1, .28), (41.38, .5, .03), (42.89, .14, .07), (43.36, .85, .05)]
def award(out, t, mask_fn, base, t0=38.45, t1=47.34):
    if not t0 <= t < t1: return
    rgb, a = cached('p0', themefx.photo_card)
    def draw(lay):
        k = clamp((t - t0) / .5)
        ko = clamp((t - (t1 - .2)) / .2)
        punch = .08 * math.exp(-max(0, t - 45.11) * 5) * (t >= 45.11)              # 'JP Nadda ji'
        sc = (1 + punch) * (1 + .025 * clamp((t - t0) / 8.5))
        # her note (22 Dec): each graphic its own move - this one drops in like a photo print and swings to rest
        rz = -14 * (1 - k) * math.cos(k * 9) * (1 - k) + 2 * k
        cy = H * .22 - H * .3 * (1 - easeOut(k)) - H * .45 * easeIn(ko)
        M = project(rgb.shape[1], rgb.shape[0], W * .5, cy, rz=rz, rx=-25 * easeIn(ko), sc=sc * .74, anchor=(.5, .5))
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

# ---------------- 6. "24x7 support": layered caption ----------------
def support(out, t, mask_fn, base, t0=73.89, t1=77.65):
    if not t0 <= t < t1: return
    kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    text = '24/7' if t >= 74.29 else '24'
    rgb, a = cached(('big4', text), lambda: big_word(text, sq=1., maxw=W * .34, fit_to='24/7'))   # her note: 24/7 fully visible above her head
    def draw(lay):
        k = clamp((t - t0) / .25)
        paste(lay, rgb, a, flat(rgb, a, W * .52, H * .178 - a.shape[0] / 2 + 20, 1 + .05 * (1 - easeOut(k))), k * kout)
    behind(out, base, mask_fn, draw)
    # her note (22 Dec): 'support' is in the captions now

def step_zoom(t):
    """her note: three small zoom steps on 'you get 24x7 support / guidance / accountability'"""
    z = 1.
    for ts, dz in ((73.89, .035), (75.2, .035), (76.31, .035)):   # her note: smaller steps, she stays sharp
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
        M = project(w_, h_, cx, cy, ry=ry, sc=.68 * (1 - .3 * easeIn(ko)))   # clear above his head
        card = rgb.copy(); al = a
        if t >= strike:                                                 # a line drawn through MONDAY
            ks = clamp((t - strike) / .3); x0, x1 = w_ * .14, w_ * .14 + w_ * .72 * easeOut(ks)
            lay_ = np.zeros((h_, w_), np.float32); cv2.line(lay_, (int(x0), int(ty)), (int(x1), int(ty)), 1., int(h_ * .035), cv2.LINE_AA)
            card = card * (1 - lay_[..., None]) + np.float32(DEEP[::-1]) * lay_[..., None]
        paste(lay, card, al, M, clamp(k * 3) * (1 - ko), shadow=.45)
        r = slam_scale(t, stamp, .18)
        if r:
            s, sal = r
            Ms = project(srgb.shape[1], srgb.shape[0], cx + W * .01, cy + h_ * .15, ry=ry * .6, rz=-11, sc=.68 * s * (1 - .3 * easeIn(ko)))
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
def pdf(out, t, mask_fn, base, t0=48.94, t1=51.03, cross=50.74):   # ends at the cut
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
        cx = W * .7 + (1 - easeOut(k)) * W * .5; cy = H * .225   # inside the safe area
        shake_x = 0   # her note (22 Dec): no shaking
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
