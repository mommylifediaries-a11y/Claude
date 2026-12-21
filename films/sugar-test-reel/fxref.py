"""Effects copied from her two reference reels (R14, R15 in my-styles/reel-moves): backdrop word, headline wall, flip-clock countdown.
Each one sits on the wall BEHIND the people (U2-Net cut-out in front), never on a face or a hand."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from gfx import W, H, paste, flat, project, rounded, clamp, ease, easeOut, easeIn, backOut

F_ANTON = '../santa-land-reel/fonts/Anton-Regular.ttf'
F_INTER = '../screen-time-talk/fonts/Inter-800.ttf'
F_SCRIPT = '../santa-land-reel/fonts/GreatVibes-Regular.ttf'
F_SERIF = '../gritzo-spread-reel/fonts/DMSerifDisplay-Regular.ttf'

def rgba(im):
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3] / 255

def behind(out, layer, mask_fn, base):
    m = mask_fn(base); out[:] = layer * (1 - m) + out * m

# ---------------- backdrop word: huge warm glowing letters on the wall behind her head ----------------
_BW = {}
def word_img(text, size):
    k = (text, size)
    if k not in _BW:
        f = ImageFont.truetype(F_ANTON, size); d = ImageDraw.Draw(Image.new('L', (1, 1)))
        x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f); pad = size // 2
        m = Image.new('L', (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), 0); ImageDraw.Draw(m).text((pad - x0, pad - y0), text, font=f, fill=255)
        _BW[k] = np.asarray(m).astype(np.float32) / 255
    return _BW[k]

def backdrop_word(out, t, mask_fn, base, text, t0, t1, cx, cy, width, tag=None):
    if not t0 <= t < t1: return
    a = word_img(text, 300); sc = width / a.shape[1]
    ki = easeOut(clamp((t - t0) / .45)); ko = easeIn(clamp((t - (t1 - .3)) / .3)); vis = ki * (1 - ko)
    s = sc * (1.08 - .08 * ki) * (1 + .02 * (t - t0))                   # settles in, then keeps a slow grow
    M = flat(np.zeros((*a.shape, 3), np.float32), a, cx, cy, s)
    al = cv2.warpAffine(a, M[:2], (W, H), flags=cv2.INTER_LINEAR)
    glow = cv2.GaussianBlur(al, (0, 0), W * .025) * (1.1 + .15 * math.sin(t * 5))
    layer = out.copy()
    gold, core = np.float32([40, 170, 255]), np.float32([30, 150, 240])   # BGR: warm yellow glow, pale yellow letters
    layer = layer * (1 - np.clip(glow, 0, 1)[..., None] * .35 * vis) + gold * np.clip(glow, 0, 1)[..., None] * .35 * vis
    layer = layer * (1 - al[..., None] * vis) + core * al[..., None] * vis
    if tag:
        im = Image.new('RGBA', (int(width), int(W * .1)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((width / 2, W * .05), tag, font=ImageFont.truetype(F_SCRIPT, int(W * .075)), fill=(255, 255, 255, 255), anchor='mm')
        r, ta = rgba(im); kt = clamp((t - t0 - .35) / .4)
        paste(layer, np.zeros_like(r), np.clip(cv2.GaussianBlur(ta, (0, 0), 3) * 1.2, 0, 1), flat(r, ta, cx, cy + a.shape[0] * sc * .4 + 3), kt * (1 - ko) * .7)
        paste(layer, r, ta, flat(r, ta, cx, cy + a.shape[0] * sc * .4), kt * (1 - ko))
    behind(out, np.clip(layer, 0, 255), mask_fn, base)

# ---------------- headline wall: newspaper clippings pinned on the wall behind them ----------------
_HW = {}
def paper(w, h, tint=(250, 249, 245)):
    rng = np.random.default_rng(w * 7 + h)
    rgb = np.ones((h, w, 3), np.float32) * np.float32(tint)[::-1]
    rgb += cv2.GaussianBlur(rng.normal(0, 6, (h, w)).astype(np.float32), (0, 0), 1.2)[..., None]
    return rgb

def clip_headline():
    w, h = int(W * .44), int(W * .194)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((w * .05, h * .1, w * .27, h * .22), fill=(232, 60, 110, 255))
    d.text((w * .16, h * .16), 'AWARDED', font=ImageFont.truetype(F_INTER, int(h * .065)), fill=(255, 255, 255, 255), anchor='mm')
    d.text((w * .95, h * .16), 'The Times Network', font=ImageFont.truetype(F_SCRIPT, int(h * .13)), fill=(30, 30, 30, 255), anchor='rm')
    d.line((w * .05, h * .28, w * .95, h * .28), fill=(30, 30, 30, 255), width=3)
    d.text((w * .05, h * .3), 'HEALTHVERSE', font=ImageFont.truetype(F_ANTON, int(h * .36)), fill=(22, 22, 22, 255), anchor='la')
    d.text((w * .05, h * .66), 'AWARDS 2026', font=ImageFont.truetype(F_ANTON, int(h * .2)), fill=(22, 22, 22, 255), anchor='la')
    for k in range(3): d.line((w * .55, h * (.72 + k * .07), w * .95, h * (.72 + k * .07)), fill=(170, 170, 170, 255), width=2)
    r, a = rgba(im); base = paper(w, h)
    return base * (1 - a[..., None]) + r * a[..., None], np.ones((h, w), np.float32)

def clip_photo():
    ph = cv2.imread('raw/award-photo-x4.jpg').astype(np.float32)
    w = int(W * .4); h = int(w / 1.5); b = int(W * .014)
    card = paper(w + 2 * b, h + 2 * b + int(W * .045))
    card[b:b + h, b:b + w] = cv2.resize(ph, (w, h), interpolation=cv2.INTER_AREA)
    im = Image.new('RGBA', (card.shape[1], card.shape[0]), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((b, h + b + W * .022), 'Presented by Union Minister JP Nadda', font=ImageFont.truetype(F_INTER, int(W * .019)), fill=(40, 40, 40, 255), anchor='lm')
    r, a = rgba(im); card = card * (1 - a[..., None]) + r * a[..., None]
    return card, np.ones(card.shape[:2], np.float32)

def clip_tag():
    w, h = int(W * .3), int(W * .17)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((w * .08, h * .22), 'PRESENTED BY', font=ImageFont.truetype(F_INTER, int(h * .12)), fill=(30, 30, 30, 255), anchor='lm')
    d.text((w * .08, h * .5), 'JP NADDA', font=ImageFont.truetype(F_ANTON, int(h * .3)), fill=(22, 22, 22, 255), anchor='lm')
    d.text((w * .08, h * .78), 'Union Health Minister', font=ImageFont.truetype(F_INTER, int(h * .1)), fill=(60, 60, 60, 255), anchor='lm')
    r, a = rgba(im); base = paper(w, h, (246, 236, 120))
    return base * (1 - a[..., None]) + r * a[..., None], np.ones((h, w), np.float32)

def headline_wall(out, t, mask_fn, base):
    t0, t1 = 39.3, 47.5
    if not t0 <= t < t1: return
    if not _HW: _HW.update(head=clip_headline(), photo=clip_photo(), tag=clip_tag())
    ko = easeIn(clamp((t - (t1 - .35)) / .35)); layer = out.copy()
    # (clipping, appears at, centre x, centre y, tilt): each slaps onto the wall with a small overshoot
    for key, ta, cx, cy, rz in (('head', 39.47, .67, .18, 2.5), ('photo', 40.42, .235, .21, -4), ('tag', 45.11, .7, .275, 4)):
        if t < ta: continue
        rgb, a = _HW[key]; k = clamp((t - ta) / .4)
        sc = 1.25 - .25 * backOut(k, 1.4)
        M = project(a.shape[1], a.shape[0], W * cx, H * cy - H * .3 * ko, rz=rz + 6 * (1 - ease(k)), ry=0, sc=sc)
        paste(layer, rgb, a * rounded(a.shape[1], a.shape[0], 4), M, clamp(k * 4) * (1 - ko), shadow=.55, sh_off=.01, sh_blur=.012)
    behind(out, layer, mask_fn, base)

# ---------------- countdown: a dark flip clock on the wall; 2026 flips to 2027 ----------------
_FC = {}
def tile(d):
    if d not in _FC:
        tw, th = int(W * .145), int(W * .2)
        im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, tw - 1, th - 1), int(tw * .1), fill=(26, 26, 28, 255))
        dr.text((tw / 2, th * .5), d, font=ImageFont.truetype(F_ANTON, int(th * .78)), fill=(250, 250, 250, 255), anchor='mm')
        dr.line((0, th / 2, tw, th / 2), fill=(10, 10, 12, 255), width=max(2, th // 60))
        _FC[d] = rgba(im)
    return _FC[d]

def flip_tile(old, new, k):
    """k 0..1: the top half of the old digit folds down onto the bottom, showing the new one"""
    (ro, ao), (rn, an) = tile(old), tile(new)
    th = ao.shape[0]; hh = th // 2
    rgb, a = rn.copy(), an.copy()
    rgb[hh:], a[hh:] = ro[hh:], ao[hh:]                        # bottom still shows the old digit until the flap lands
    if k < .5:                                                 # old top flap folding down
        s = max(1, int(hh * math.cos(math.pi * k)))
        flap = cv2.resize(ro[:hh], (ro.shape[1], s)); fa = cv2.resize(ao[:hh], (ao.shape[1], s))
        y0 = hh - s; rgb[y0:hh] = flap * (1 - .4 * k); a[y0:hh] = fa
    else:                                                      # new bottom flap landing
        s = max(1, int(hh * -math.cos(math.pi * k)))
        flap = cv2.resize(rn[hh:], (rn.shape[1], s)); fa = cv2.resize(an[hh:], (an.shape[1], s))
        rgb[hh:hh + s] = flap * (.6 + .4 * k); a[hh:hh + s] = fa
    return rgb, a

def countdown(out, t, mask_fn, base, t0=83.4, t1=85.95, tflip=83.58):
    if not t0 <= t < t1: return
    ki = backOut(clamp((t - t0) / .4), 1.3); ko = easeIn(clamp((t - (t1 - .3)) / .3)); vis = clamp(ki * 3) * (1 - ko)
    layer = out.copy(); tw = int(W * .145); gap = int(W * .018); cy = H * .205
    x0 = W * .45 - (4 * tw + 3 * gap) / 2 + tw / 2
    k = clamp((t - tflip) / .42)
    for i, dgt in enumerate('2026'):
        if i == 3: rgb, a = (flip_tile('6', '7', k) if 0 < k < 1 else tile('7' if k >= 1 else '6'))
        else: rgb, a = tile(dgt)
        M = flat(rgb, a, x0 + i * (tw + gap), cy - H * .015 * (1 - ki), .9 + .1 * ki)
        paste(layer, rgb, a, M, vis, shadow=.5)
    im = Image.new('RGBA', (int(W * .6), int(W * .06)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((W * .3, W * .03), 'N E W   Y E A R ,   N E W   M E', font=ImageFont.truetype(F_INTER, int(W * .026)), fill=(30, 30, 32, 255), anchor='mm')
    r, a = rgba(im); paste(layer, r, a, flat(r, a, W * .45, cy + W * .135), vis * clamp((t - tflip - .3) / .3))
    behind(out, layer, mask_fn, base)
