"""Her note (23 Dec): Riya's photos, her pick C. On 'Arre aapko Riya yaad hai / tumhari best friend Riya' a photo of Avni and
Riya; on 'She's lost 25 kgs' Riya's weight-loss photo, with the 25 KG counter beside it. Each photo sits softly on the wall
above them (no frame, feathered edges), behind their heads (person mask); it fades in, cross-fades on 'lost' and fades out
before the purple wall (23.55)."""
import numpy as np, cv2
from PIL import Image
import edit, rvm
from gfx import W, H, clamp, easeOut
from themefx import behind, cached
R0, R0E = 14.50, 15.42   # her note 23 Dec: the photo of the two of them only on 'Arre aapko Riya yaad hai?' (14.32-15.37 in her voice), not on 'meri college friend'
RT, R1 = 19.55, 23.55     # Riya now: 'She's lost 25 kgs' until the purple wall (23.55)
PHOTO1, PHOTO2 = 'raw/riya/riya-avni.jpg', 'raw/riya/riya-after.jpg'
COUNTER_XY, COUNTER_W = (.79, .2), .28      # the 25 KG counter, right of her photo, inside the safe area

def _fit(img, w, h):
    s = max(w / img.shape[1], h / img.shape[0]); r = cv2.resize(img, (int(img.shape[1] * s) + 1, int(img.shape[0] * s) + 1), interpolation=cv2.INTER_AREA)
    y = int((r.shape[0] - h) * .2); x = (r.shape[1] - w) // 2; return r[y:y + h, x:x + w]
def _photo(which):
    p = np.asarray(Image.open(PHOTO1 if which == 0 else PHOTO2).convert('RGB'))[..., ::-1].astype(np.float32)
    w = 640; h = int(w * p.shape[0] / p.shape[1]); ph = _fit(p, w, h)   # her note 23 Dec: photos bigger, both the same size
    f = 26; m = np.zeros((h, w), np.float32); m[f:-f, f:-f] = 1; m = cv2.GaussianBlur(m, (0, 0), f * .5)
    x0 = int(W * (.37 if which == 0 else .33) - w / 2); y0 = int(H * .115)
    return ph, m, x0, y0
def mask(t):
    """her note 23 Dec (photo flickering through Gagan's hair and her shirt): the steady RVM matte, not U2-Net"""
    return lambda b: rvm.matte(b, t)
def split_video(img, t): return img          # (the split of the first layout is gone: her pick C keeps the frame as it is)
def panel(o, t, base):
    if not (R0 <= t < R0E or RT <= t < R1): return
    a1 = easeOut(clamp((t - R0) / .2)) * clamp((R0E - t) / .2) if t < R0E else 0.
    a2 = clamp((t - RT) / .3) * clamp((R1 - t) / .25) if t >= RT else 0.
    def draw(L):
        for which, a in ((0, a1), (1, a2)):
            if a <= 0: continue
            ph, m, x0, y0 = cached(('riyaC', which), lambda: _photo(which))
            dy = int((1 - easeOut(clamp((t - (R0 if which == 0 else RT)) / .35))) * H * .008)
            h, w = m.shape; reg = L[y0 + dy:y0 + dy + h, x0:x0 + w]; k = (m * a)[..., None]
            L[y0 + dy:y0 + dy + h, x0:x0 + w] = reg * (1 - k) + ph * k
    behind(o, base, mask(t), draw)
