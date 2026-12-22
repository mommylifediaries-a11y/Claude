"""her pick (22 Dec): Y2 for '2027 resolution decided' - big 2026 above both heads; the 6 falls off, the 7 drops in with a bounce"""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from gfx import paste, flat, project, clamp, easeOut, easeIn, backOut
import themefx
W, H = 1080, 1920
LP = (228, 82, 126); ANTON = 'fonts/Anton-Regular.ttf'
T0, T1, T7 = 83.23, 85.85, 83.58          # on screen from the cut to the wide shot; '2027' is said at 83.58
CY = H * .215

def _txt(s, size=H * .14):
    fo = ImageFont.truetype(ANTON, int(size)); d = ImageDraw.Draw(Image.new('L', (1, 1))); l, tp, r, b = d.textbbox((0, 0), s, font=fo)
    im = Image.new('L', (r - l + 20, b - tp + 20)); ImageDraw.Draw(im).text((10 - l, 10 - tp), s, font=fo, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    return themefx.lift(np.zeros(a.shape + (3,), np.float32) + LP, a)

def draw(out, t, mask_fn, base):
    if not T0 <= t < T1: return
    WD = themefx.cached('y2w', lambda: (_txt('2')[1].shape[1] - 62) * .93); x0 = W * .5 - WD * 2   # WD: minus the shadow padding
    k = clamp((t - T0) / .15); ko = 1 - easeIn(clamp((t - (T1 - .15)) / .15)); vis = k * ko
    def lay_draw(lay):
        for i, ch in enumerate('202'):
            rgb, a = themefx.cached(('y2', ch), lambda: _txt(ch)); paste(lay, rgb, a, flat(rgb, a, x0 + WD * (i + .5), CY), vis)
        f = clamp((t - T7 + .05) / .45)
        if f < 1:
            rgb, a = themefx.cached(('y2', '6'), lambda: _txt('6'))
            paste(lay, rgb, a, project(a.shape[1], a.shape[0], x0 + WD * 3.5 + f * W * .05, CY + easeIn(f) * H * .55, rz=70 * easeIn(f)), vis)
        d = clamp((t - T7 - .1) / .4)
        if d > 0:
            rgb, a = themefx.cached(('y2', '7'), lambda: _txt('7'))
            paste(lay, rgb, a, flat(rgb, a, x0 + WD * 3.5, CY - (1 - backOut(d, 2.2)) * H * .25), clamp(d * 4) * ko)
    themefx.behind(out, base, mask_fn, lay_draw)
