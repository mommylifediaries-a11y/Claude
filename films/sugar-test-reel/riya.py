"""Her note (23 Dec): Riya's photos. On 'Arre aapko Riya yaad hai / tumhari best friend Riya' a photo of Avni and Riya;
on 'She's lost 25 kgs' Riya's weight-loss photo, with the 25 KG counter beside it. Same move and look as the approved
before/after (v14c, move T1): they slide down, an ivory panel with a lilac wavy edge comes in on top; on 'lost' the
second photo wipes down inside the panel."""
import numpy as np, cv2
from PIL import Image
import edit, themefx
from gfx import W, H, clamp, easeOut
from themefx import behind, cached
MID = (150, 110, 235)
R0, RT, R1 = 14.62, 19.55, 23.45          # in after the 14.30 swing settles; second photo on 'She's lost'; out before the purple wall (23.55)
PHOTO1, PHOTO2 = 'raw/riya/riya-avni.jpg', 'raw/riya/riya-after.jpg'
PANEL_Y, SPLIT = .445, .30          # as the approved before/after panel (v14c)
COUNTER_XY = (.73, .285)                  # the 25 KG counter on the panel's right half, inside the safe area

def _put(pan, path, x0, y0, pw, ph):
    im = np.asarray(themefx._fit(path, pw, ph))[..., ::-1].astype(np.float32)
    m = np.zeros((ph, pw), np.float32); f = 22; m[f:-f, f:-f] = 1; m = cv2.GaussianBlur(m, (0, 0), f * .5)[..., None]
    reg = pan[y0:y0 + ph, x0:x0 + pw]; pan[y0:y0 + ph, x0:x0 + pw] = reg * (1 - m) + im * m
def _panel(which):
    pan = np.zeros((H, W, 3), np.float32); g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; pan[:] = np.float32((240, 248, 252)) * (1 - g) + np.float32((218, 232, 240)) * g   # the same warm ivory (BGR)
    old = dict(themefx.CROP); themefx.CROP.clear()
    top = int(H * .118); ph = int(H * (PANEL_Y - .02)) - top
    if which == 0: pw = int(ph * 1408 / 1552); _put(pan, PHOTO1, (W - pw) // 2, top, pw, ph)        # Avni and Riya, whole
    else: pw = W // 2 - 26; _put(pan, PHOTO2, 40, top, pw, ph)                                       # Riya now, on the left
    themefx.CROP.update(old)
    return pan
def _ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def split_k(t):
    if not R0 <= t < R1: return 0.
    return _ss((t - R0) / .55) * (1 - _ss((t - (R1 - .5)) / .5))
def split_video(img, t):
    k = split_k(t)
    if k <= 0: return img
    return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, H * SPLIT * k]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def panel(o, t, base):
    k = split_k(t)
    if k <= 0: return
    pb = cached('riyaP1', lambda: _panel(0)); pa = cached('riyaP2', lambda: _panel(1))
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    def wave(Y, ph_):
        return H * Y + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1 + ph_) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6 - ph_ * .7)
    e1 = wave(-.05 + (PANEL_Y + .05) * k, t * 2.0)
    k2 = easeOut(clamp((t - RT) / .5))
    e2 = wave(-.05 + (PANEL_Y + .1) * k2, t * 2.0 + 1.7) if k2 > 0 else None
    pic = pb if e2 is None else pb * (1 - (m2 := np.clip((np.minimum(e2, e1)[None, :] - ys) / 2.5, 0, 1)[..., None])) + pa * m2
    pic = cv2.warpAffine(pic, np.float32([[1, 0, 0], [0, 1, -H * PANEL_Y * (1 - k)]]), (W, H))
    m = np.clip((e1[None, :] - ys) / 2.5, 0, 1)
    def draw(L):
        L[:] = L * (1 - m[..., None]) + pic * m[..., None]
        for e in ([e1] + ([np.minimum(e2, e1)] if e2 is not None and k2 < 1 else [])):
            ln = np.clip(1 - np.abs(ys - e[None, :]) / 6.0, 0, 1) * (ys < e1[None, :] + 7)
            L[:] = L * (1 - ln[..., None]) + np.float32(MID[::-1]) * ln[..., None]
    behind(o, base, edit.person_mask, draw)
