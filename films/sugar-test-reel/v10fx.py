"""v10 (her pick, 22 Dec): the R19/R20 way of texting, in her light purple + white.
- one big spoken word behind the heads (her C3 font, Anton) that slides in sideways with motion blur,
  with the two or three words said just before it tiny and thin above it (R20)
- a frosted glass bar low in the frame with an icon, a short label and a tick that pops on the beat (R20)
- glass counter cards under the numbers (R20): a weight bar 95 -> 70 kg, people icons lighting up for 1 lakh
- an italic + bold word pair in front for 'pdf diet chart' (R20)
Sounds for all of these are in build.sh."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gfx import W, H, paste, flat, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind, cached

ANTON, SANS, THIN, SERIF_I = 'fonts/Anton-Regular.ttf', '../screen-time-talk/fonts/GoogleSans-700.ttf', 'fonts/Inter.ttf', 'fonts/InstrumentSerif-Italic.ttf'
LP, LP_TOP, DEEP, WHITE = (126, 82, 228), (196, 172, 255), (86, 52, 170), (255, 255, 255)   # LP a bit deeper (her note)
f = lambda p, s: ImageFont.truetype(p, int(s))

def _txt(text, font, size, col, wght=None):
    fo = f(font, size)
    if wght: fo.set_variation_by_axes(list(wght))
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), text, font=fo)
    im = Image.new('RGBA', (x1 - x0 + 24, y1 - y0 + 24)); ImageDraw.Draw(im).text((12 - x0, 12 - y0), text, font=fo, fill=col + (255,))
    return im

def big_img(text, width):
    size = 700
    while _txt(text, ANTON, size, LP).width > width: size *= .95
    import themefx; return themefx.lift(*rgba(_txt(text, ANTON, size, LP)))

def lead_img(text, size=W * .062):
    return rgba(_txt(text, THIN, size, DEEP, (24, 560)))

def _hblur(rgb, a, px):
    """horizontal motion blur on a sprite (her R20 slide)"""
    px = int(px)
    if px < 3: return rgb, a
    k = (px, 1); pm = rgb * a[..., None]
    pm = cv2.blur(pm, k); a2 = cv2.blur(a, k)
    return pm / np.maximum(a2[..., None], 1e-4), a2

def word_pair(out, t, mask_fn, base, lead, lead_t, big, big_t, t1, cx, cy, width):
    """tiny lead-in words (spoken just before) above one big word; the big word slides in from the right with blur"""
    if not lead_t <= t < t1: return
    brgb, ba = cached(('big10', big, width), lambda: big_img(big, W * width))
    lrgb, la = cached(('lead10', lead), lambda: lead_img(lead))
    kout = clamp((t - (t1 - .22)) / .22)
    def draw(lay):
        # lead: rises in softly on its own word
        kl = easeOut(clamp((t - lead_t) / .2))
        ly = cy - ba.shape[0] / 2 - la.shape[0] / 2 + 6
        paste(lay, lrgb, la, flat(lrgb, la, W * cx - (W * .3 * easeIn(kout)), ly + (1 - kl) * H * .01), kl * (1 - kout))
        if t >= big_t:
            k = clamp((t - big_t) / .28); e = easeOut(k)
            dx = (1 - e) * W * .45 - W * .55 * easeIn(kout)
            speed = (W * .45 * (1 - easeOut(clamp(k + .04))) - W * .45 * (1 - e)) + W * .55 * (easeIn(clamp(kout + .05)) - easeIn(kout))
            rgb, a = _hblur(brgb, ba, abs(speed) * 1.4)
            paste(lay, rgb, a, flat(rgb, a, W * cx + dx, cy, 1 + .02 * clamp((t - big_t) / (t1 - big_t))), clamp(k * 3) * (1 - kout))
    behind(out, base, mask_fn, draw)

# ---------------- glass bar (R20) ----------------
def _icon(kind, d):
    im = Image.new('RGBA', (d, d)); g = ImageDraw.Draw(im)
    g.ellipse((0, 0, d - 1, d - 1), fill=LP + (255,)); c = d / 2; w = max(3, d // 16)
    if kind == 'scale':
        g.rounded_rectangle((d * .25, d * .28, d * .75, d * .74), d * .08, outline=WHITE + (255,), width=w)
        g.arc((d * .36, d * .34, d * .64, d * .58), 200, 340, fill=WHITE + (255,), width=w); g.line((c, d * .47, c + d * .07, d * .38), fill=WHITE + (255,), width=w)
    elif kind == 'trophy':
        g.rounded_rectangle((d * .34, d * .26, d * .66, d * .5), d * .1, fill=WHITE + (255,))
        g.arc((d * .22, d * .28, d * .4, d * .46), 90, 270, fill=WHITE + (255,), width=w); g.arc((d * .6, d * .28, d * .78, d * .46), 270, 90, fill=WHITE + (255,), width=w)
        g.rectangle((c - w, d * .5, c + w, d * .64), fill=WHITE + (255,)); g.rounded_rectangle((d * .36, d * .64, d * .64, d * .72), 3, fill=WHITE + (255,))
    elif kind == 'clock':
        g.ellipse((d * .26, d * .26, d * .74, d * .74), outline=WHITE + (255,), width=w)
        g.line((c, c, c, d * .34), fill=WHITE + (255,), width=w); g.line((c, c, d * .62, c), fill=WHITE + (255,), width=w)
    return im

def _bar_img(icon, label, k_tick):
    bw, bh = int(W * .72), int(W * .115); im = Image.new('RGBA', (bw, bh)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, bw - 1, bh - 1), bh // 2, outline=(255, 255, 255, 70), width=2)
    d = int(bh * .66); im.alpha_composite(_icon(icon, d), (int(bh * .17), (bh - d) // 2))
    g.text((bh * .17 + d + bh * .22, bh / 2), label, font=f(SANS, bh * .34), fill=WHITE + (255,), anchor='lm')
    if k_tick > 0:
        s = backOut(k_tick); r = bh * .3 * s; x, y = bw - bh * .5, bh / 2
        g.ellipse((x - r, y - r, x + r, y + r), fill=LP + (255,))
        if s > .5: g.line([(x - r * .45, y), (x - r * .1, y + r * .35), (x + r * .5, y - r * .35)], fill=WHITE + (255,), width=max(3, int(r * .22)), joint='curve')
    return im

def glass_bar(out, t, icon, label, t0, t1, tick_t, cy=.735):
    if not t0 <= t < t1: return
    k = easeOut(clamp((t - t0) / .3)); ko = 1 - easeIn(clamp((t - (t1 - .25)) / .25)); vis = clamp((t - t0) / .2) * ko
    if vis <= 0: return
    im = _bar_img(icon, label, clamp((t - tick_t) / .25))
    bw, bh = im.size; x0 = int(W * .44 - bw / 2); y0 = int(H * cy - bh / 2 + (1 - k) * H * .03)
    if y0 < 0 or y0 + bh > H: return
    # frosted: the picture under the bar blurred and darkened, inside the rounded shape
    reg = out[y0:y0 + bh, x0:x0 + bw]
    fro = cv2.GaussianBlur(reg, (0, 0), 18) * .45 + np.float32([60, 30, 40]) * .25
    m = Image.new('L', (bw, bh)); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bh - 1), bh // 2, fill=255)
    m = (np.asarray(m, np.float32) / 255 * vis)[..., None]
    reg[:] = reg * (1 - m) + fro * m
    rgb, a = rgba(im); out[y0:y0 + bh, x0:x0 + bw] = out[y0:y0 + bh, x0:x0 + bw] * (1 - a[..., None] * vis) + rgb * a[..., None] * vis

def _frost(out, x0, y0, w, h, vis, r):
    x0, y0 = int(x0), int(y0); w, h = int(w), int(h)
    reg = out[y0:y0 + h, x0:x0 + w]
    fro = cv2.GaussianBlur(reg, (0, 0), 20) * .5 + np.float32([60, 30, 40]) * .22
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    m = (np.asarray(m, np.float32) / 255 * vis)[..., None]; reg[:] = reg * (1 - m) + fro * m

def _over(out, im, x0, y0, vis):
    rgb, a = rgba(im); h, w = a.shape; x0, y0 = int(x0), int(y0)
    out[y0:y0 + h, x0:x0 + w] = out[y0:y0 + h, x0:x0 + w] * (1 - a[..., None] * vis) + rgb * a[..., None] * vis

# ---------------- 1. 25 kg ----------------
def kg(out, t, mask_fn, base):
    word_pair(out, t, mask_fn, base, "she's lost", 19.89, '25 kg', 20.36, 24.45, .5, H * .235, .46)
    # weight card in front of the body: the number counts 95 -> 70 while the bar empties (R20 counter widget)
    t0, t1 = 20.55, 24.45
    if t0 <= t < t1:
        k = clamp((t - t0) / .3); ko = 1 - easeIn(clamp((t - (t1 - .25)) / .25)); vis = clamp(k * 2) * ko
        kc = easeOut(clamp((t - 20.7) / 1.2)); v = 95 - 25 * kc
        cw, ch = int(W * .6), int(W * .2); x0, y0 = W * .44 - cw / 2, H * .585 - ch / 2 + (1 - easeOut(k)) * H * .03
        _frost(out, x0, y0, cw, ch, vis, int(ch * .22))
        im = Image.new('RGBA', (cw, ch)); g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, cw - 1, ch - 1), int(ch * .22), outline=(255, 255, 255, 70), width=2)
        g.text((ch * .22, ch * .36), f'{v:.0f}', font=f(SANS, ch * .38), fill=WHITE + (255,), anchor='lm')
        g.text((ch * .22 + f(SANS, ch * .38).getlength(f'{v:.0f}') + 10, ch * .42), 'kg', font=f(SANS, ch * .17), fill=(220, 210, 245, 255), anchor='lm')
        g.text((cw - ch * .22, ch * .36), 'in 4 months' if t >= 21.19 else '', font=f(THIN, ch * .16), fill=(230, 222, 250, 255), anchor='rm')
        bx0, bx1, by = ch * .22, cw - ch * .22, ch * .72
        g.rounded_rectangle((bx0, by - 9, bx1, by + 9), 9, fill=(255, 255, 255, 60))
        g.rounded_rectangle((bx0, by - 9, bx0 + (bx1 - bx0) * (v - 55) / 40, by + 9), 9, fill=LP_TOP + (255,))
        _over(out, im, x0, y0, vis)
    glass_bar(out, t, 'scale', 'lost 25 kg in 4 months', 21.31, 24.45, 21.95)

# ---------------- 3. 1 lakh: people icons light up under the counter ----------------
def _person(d, col):
    im = Image.new('RGBA', (d, d)); g = ImageDraw.Draw(im)
    g.ellipse((d * .32, d * .08, d * .68, d * .44), fill=col); g.rounded_rectangle((d * .18, d * .5, d * .82, d * .98), d * .28, fill=col); return im

def people(out, t, mask_fn, base, t0=33.45, t1=35.31):
    if not t0 <= t < t1: return
    k = clamp((t - t0) / .3); ko = 1 - easeIn(clamp((t - (t1 - .25)) / .25)); vis = clamp(k * 2) * ko
    lit = int(40 * easeOut(clamp((t - t0) / .95)))
    cw, ch = int(W * .62), int(W * .25); x0, y0 = W * .44 - cw / 2, H * .585 - ch / 2 + (1 - easeOut(k)) * H * .03
    _frost(out, x0, y0, cw, ch, vis, int(ch * .16))
    def build(n):
        im = Image.new('RGBA', (cw, ch)); g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, cw - 1, ch - 1), int(ch * .16), outline=(255, 255, 255, 70), width=2)
        d = int(ch * .19); gx = (cw - ch * .16 * 2) / 10
        for i in range(40):
            r, c = divmod(i, 10); on = i < n
            im.alpha_composite(_person(d, (LP_TOP if on else (255, 255, 255)) + ((255,) if on else (55,))), (int(ch * .16 + c * gx + (gx - d) / 2), int(ch * .1 + r * d * 1.05)))
        return im
    _over(out, cached(('ppl', lit), lambda: build(lit)), x0, y0, vis)

# ---------------- 4. award: glass bar ----------------
def award_bar(out, t): glass_bar(out, t, 'trophy', 'Times Health Awards', 40.42, 47.30, 42.89)

# ---------------- 5. pdf diet chart: italic + bold pair in front ----------------
def pdf_words(out, t, t0=49.18, t1=50.70):
    if not t0 <= t < t1: return
    ko = 1 - easeIn(clamp((t - (t1 - .2)) / .2))
    it = cached('pdfi', lambda: rgba(_txt('pdf', SERIF_I, W * .13, WHITE)))
    bd = cached('pdfb', lambda: rgba(_txt('diet chart', ANTON, W * .15, LP_TOP)))
    cx, cy = W * .4, H * .6
    k1 = easeOut(clamp((t - t0) / .22)); paste(out, *it, flat(*it, cx - W * .14, cy - bd[1].shape[0] * .82 + (1 - k1) * H * .01), k1 * ko)
    if t >= 49.37:
        k2 = clamp((t - 49.37) / .25); rgb, a = _hblur(*bd, (1 - easeOut(k2)) * 80)
        paste(out, rgb, a, flat(rgb, a, cx + (1 - easeOut(k2)) * W * .3, cy), clamp(k2 * 3) * ko)

# ---------------- 6. 24/7: 'you get' tiny above the big 24/7 ----------------
def support_lead(out, t, mask_fn, base, t0=73.28, t1=77.65):
    if not t0 <= t < t1: return
    import v9fx
    big = cached(('big', '24/7'), lambda: v9fx.big_word('24/7', sq=1., maxw=W * .56, fit_to='24/7'))
    lrgb, la = cached(('lead10', 'you get'), lambda: lead_img('you get'))
    top = H * .255 - big[1].shape[0] + 20
    kl = easeOut(clamp((t - t0) / .2)); ko = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    behind(out, base, mask_fn, lambda lay: paste(lay, lrgb, la, flat(lrgb, la, W * .5, top - la.shape[0] / 2 + 14 + (1 - kl) * H * .01), kl * ko))

# ---------------- 7. end: 'monday' tiny above a big 'excuses' behind Gagan ----------------
def excuses(out, t, mask_fn, base):
    word_pair(out, t, mask_fn, base, 'monday wale', 81.61, 'excuses', 82.33, 83.12, .3, H * .19, .46)

def all_(out, t, mask_fn, base):
    # her note (22 Dec): only the 'monday wale / excuses' part stays. No Times Network bar, no new 25 kg text/card,
    # no people grid (the 1 lakh counter was already done), no pdf words, no 'you get'.
    excuses(out, t, mask_fn, base)
