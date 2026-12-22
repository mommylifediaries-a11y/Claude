"""v12 (her list, 22 Dec): words in the empty parts, the logo only where 'SugarFit' is said, and the ending."""
import numpy as np, cv2
from PIL import Image
from gfx import paste, flat, clamp, easeOut, easeIn, backOut
from themefx import behind, cached
import v10fx
W, H = 1080, 1920
LOGO = 'assets/sugarfit-logo.png'

# ---------- gaps: the same big-word style she approved for 'monday wale / excuses' ----------
def gaps(out, t, mask_fn, base):
    v10fx.word_pair(out, t, mask_fn, base, 'seen it on', 9.95, 'insta', 10.34, 11.9, .5, H * .19, .44)
    v10fx.word_pair(out, t, mask_fn, base, 'does it actually', 12.1, 'work?', 12.44, 14.25, .5, H * .19, .5)
    word_swap(out, t, mask_fn, base, 'managing', 86.91, [('home', 87.61), ('work', 88.04), ('kids', 88.65)], 89.6, .5, H * .74, .5)   # her head is high here: lower third, in white (like 'support')
    v10fx.word_pair(out, t, mask_fn, base, 'figure out everything', 95.89, 'on your own', 97.12, 97.95, .5, H * .2, .66)

def word_swap(out, t, mask_fn, base, lead, lead_t, words, t1, cx, cy, width):
    """one lead line; the big word below it changes on each spoken word (old one slides out left, new one in from the right)"""
    if not lead_t <= t < t1: return
    import v9fx
    lrgb, la = cached(('leadw', lead), lambda: v9fx.serif_word(lead, W * .06))
    kout = clamp((t - (t1 - .2)) / .2)
    def draw(lay):
        kl = easeOut(clamp((t - lead_t) / .2)); bh = H * .1
        paste(lay, lrgb, la, flat(lrgb, la, W * cx, cy - bh * .75 + (1 - kl) * H * .01), kl * (1 - kout))
        for i, (wd, wt) in enumerate(words):
            nt = words[i + 1][1] if i + 1 < len(words) else 1e9
            if not wt <= t < nt + .2: continue
            brgb, ba = cached(('bigw', wd), lambda: v9fx.serif_word(wd, W * .2))
            kin = easeOut(clamp((t - wt) / .2)); ko = easeIn(clamp((t - nt) / .2))
            dx = (1 - kin) * W * .4 - ko * W * .5
            rgb, a = v10fx._hblur(brgb, ba, (1 - kin) * 90 + ko * 90)
            paste(lay, rgb, a, flat(rgb, a, W * cx + dx, cy + ba.shape[0] * .1), clamp(kin * 3) * (1 - ko) * (1 - kout))
    draw(out)   # in front, over her chest (no face)

# ---------- the logo: only where 'SugarFit' is said (not at the start) ----------
def _logo(width):
    im = Image.open(LOGO).convert('RGBA'); im = im.resize((int(width), int(width * im.height / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3] / 255
def _pill():
    rgb, al = _logo(W * .46); w, h = int(W * .62), int(W * .19)
    box = np.zeros((h, w), np.float32); r = h // 2
    cv2.rectangle(box, (r, 0), (w - r, h), 1, -1); cv2.circle(box, (r, r), r, 1, -1); cv2.circle(box, (w - r, r), r, 1, -1)
    c = np.zeros((h, w, 3), np.float32) + 255; y, x = (h - al.shape[0]) // 2, (w - al.shape[1]) // 2
    c[y:y + al.shape[0], x:x + al.shape[1]] = c[y:y + al.shape[0], x:x + al.shape[1]] * (1 - al[..., None]) + rgb * al[..., None]
    return c, cv2.GaussianBlur(box, (0, 0), 1) * .95
LOGO_AT = [(23.555, 24.45), (37.295, 38.25), (94.544, 97.0)]
def logo(out, t):
    for t0, t1 in LOGO_AT:
        if t0 <= t < t1:
            rgb, a = cached('logopill', _pill)
            k = backOut(clamp((t - t0) / .22), 1.4); ko = easeIn(clamp((t - (t1 - .15)) / .15))
            paste(out, rgb, a, flat(rgb, a, W * .45, H * .79 + ko * H * .03, .8 + .2 * k), clamp((t - t0) / .1) * (1 - ko), shadow=.3)

# ---------- the ending: the last shot shrinks into a card, the logo lands under it ----------
def endcard(last, k):
    """k 0..1 over the tail"""
    out = np.full((H, W, 3), 255., np.float32)
    s = 1 - .4 * easeOut(clamp(k / .35))
    v = cv2.resize(last, (int(W * s), int(H * s))).astype(np.float32); va = np.zeros(v.shape[:2], np.float32)
    rr = max(1, int(60 * (1 - s) / .4)); vw, vh = v.shape[1], v.shape[0]
    cv2.rectangle(va, (rr, 0), (vw - rr, vh), 1, -1); cv2.rectangle(va, (0, rr), (vw, vh - rr), 1, -1)
    for x, y in [(rr, rr), (vw - rr, rr), (rr, vh - rr), (vw - rr, vh - rr)]: cv2.circle(va, (x, y), rr, 1, -1, cv2.LINE_AA)
    paste(out, v, va, flat(v, va, W * .5, H * (.5 - .12 * easeOut(clamp(k / .35)))), shadow=.35)
    kl = clamp((k - .3) / .25)
    if kl > 0:
        rgb, a = cached('logoend', lambda: _logo(W * .6))
        paste(out, rgb, a, flat(rgb, a, W * .5, H * .79, .8 + .2 * backOut(kl, 1.4)), clamp(kl * 3))
    return np.clip(out, 0, 255).astype(np.uint8)
