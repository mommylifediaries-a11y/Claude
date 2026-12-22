"""Her pick A (22 Dec): the Blender-rendered bathroom scale (blender/scale.py) for '25 kg in 4 months'.
It swings in on the wall above Gagan's head (behind both of them), then its display counts 95.0 -> 70.0 kg
in glowing light-purple LED digits, blinks on 70.0, floats gently, and lifts away at the cut."""
import math, json, numpy as np, cv2
from gfx import W, H, clamp, easeOut, easeIn
from themefx import behind

T0, T1 = 20.36, 24.45
CX, CY, SC = .245, .215, 1.2        # where it sits (fraction of W, H) and the sprite scale
LIT, DIM = (196, 172, 255), (70, 50, 110)
_S = {}

def _find_display(rgb, a):
    """the dark display window in the render, as 4 corners TL, TR, BR, BL (fractions of the render size)"""
    n = a.shape[0]; dark = ((rgb.max(2) < 110) & (a > .9)).astype(np.uint8)
    cs, _ = cv2.findContours(dark, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs: return [[.45, .45], [.55, .45], [.55, .5], [.45, .5]]
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
    s, d = c.sum(1), c[:, 0] - c[:, 1]
    q = [c[s.argmin()], c[d.argmax()], c[s.argmax()], c[d.argmin()]]
    return [[float(x) / n, float(y) / n] for x, y in q]

def _load():
    if 'f' not in _S:
        fr = []
        for i in range(13):
            a = cv2.imread(f'out/scale/f{i:02d}.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
            fr.append((a[..., :3], a[..., 3] / 255))
        _S['f'] = fr; _S['c'] = {str(i): _find_display(*fr[i]) for i in range(13)}
    return _S['f'], _S['c']

SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcfgd'}
def _digit(img, ch, x, y, w, h, on_col, off_col):
    t = max(3, int(w * .16)); g = t // 3
    segs = {'a': (x + g, y, x + w - g, y + t), 'd': (x + g, y + h - t, x + w - g, y + h), 'g': (x + g, y + h // 2 - t // 2, x + w - g, y + h // 2 + t // 2),
            'f': (x, y + g, x + t, y + h // 2 - g), 'b': (x + w - t, y + g, x + w, y + h // 2 - g),
            'e': (x, y + h // 2 + g, x + t, y + h - g), 'c': (x + w - t, y + h // 2 + g, x + w, y + h - g)}
    lit = SEG.get(ch, '')
    for s, (x0, y0, x1, y1) in segs.items():
        cv2.rectangle(img, (x0, y0), (x1, y1), on_col if s in lit else off_col, -1, cv2.LINE_AA)

def _display(v, on=True):
    """LED read-out 'NN.N kg' on a 440 x 168 display (BGR float + alpha)"""
    w, h = 440, 168; img = np.zeros((h, w, 3), np.uint8)
    on_c = LIT[::-1] if on else DIM[::-1]; off_c = tuple(int(c * .35) for c in DIM[::-1])
    txt = f'{v:4.1f}'.rjust(4)
    dw, dh, x = 62, 104, 34; y = (h - dh) // 2 - 6
    for ch in txt:
        if ch == '.':
            cv2.circle(img, (x + 2, y + dh - 6), 7, on_c, -1, cv2.LINE_AA); x += 22; continue
        _digit(img, ch if ch != ' ' else '', x, y, dw, dh, on_c, off_c); x += dw + 16
    cv2.putText(img, 'kg', (x + 6, y + dh - 4), cv2.FONT_HERSHEY_SIMPLEX, 1.25, on_c, 3, cv2.LINE_AA)
    img = img.astype(np.float32); a = (img.max(2) > 1).astype(np.float32)
    glow = cv2.GaussianBlur(img, (0, 0), 9)
    return img + glow * .9, np.clip(a + cv2.GaussianBlur(a, (0, 0), 9) * .9, 0, 1)

def value(t):
    return 95 - 25 * easeOut(clamp((t - 20.8) / 1.1))

def draw(out, t, mask_fn, base):
    if not T0 <= t < T1: return
    frames, corners = _load()
    i = min(12, int((t - T0) * 30)); rgb, a = frames[i]; n = rgb.shape[0]
    hold = clamp((t - T0 - .43) / 3.5)
    bob = math.sin((t - T0) * 2.4) * H * .004 * clamp((t - T0 - .43) / .3)
    ko = clamp((t - (T1 - .3)) / .3)                      # lifts away at the end
    sc = SC * (1 + .03 * hold) * (1 - .25 * easeIn(ko))
    ox, oy = W * CX - n * sc / 2, H * CY - n * sc / 2 + bob - H * .12 * easeIn(ko)
    M = np.float32([[sc, 0, ox], [0, sc, oy]])
    vis = 1 - ko
    def lay_draw(lay):
        sp = cv2.warpAffine(rgb * a[..., None], M, (W, H)); sa = cv2.warpAffine(a, M, (W, H))
        sh = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[sc, 0, ox + W * .015], [0, sc, oy + H * .02]]), (W, H)), (0, 0), 22) * .28 * vis
        lay[:] = lay * (1 - sh[..., None]) + np.float32([60, 40, 70]) * sh[..., None]
        lay[:] = lay * (1 - sa[..., None] * vis) + sp * vis
        if t >= 20.75:                                       # the LED read-out on the display
            blink = 21.95 <= t < 22.55 and int((t - 21.95) / .1) % 2 == 1
            d, da = _display(value(t), on=not blink)
            src = np.float32([[0, 0], [440, 0], [440, 168], [0, 168]])
            dst = np.float32([[x * n * sc + ox, y * n * sc + oy] for x, y in corners[str(i)]])
            Hm = cv2.getPerspectiveTransform(src, dst)
            dd = cv2.warpPerspective(d, Hm, (W, H)); daa = cv2.warpPerspective(da, Hm, (W, H))[..., None] * vis * clamp((t - 20.75) / .1)
            lay[:] = lay * (1 - daa * .35) + dd * daa       # glowing LEDs on the dark glass
    behind(out, base, mask_fn, lay_draw)
