"""Layout options for Riya's photos (her note 23 Dec: the split panel 'does not look nice')."""
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit, v14a, v14b, v14g, riya, v9fx
from gfx import W, H, paste, project
from themefx import behind, cached
riya.R0 = riya.R1 = 999; v14g.K0 = 999   # the old split and counter off for the mock-ups
import caps13
P1 = np.asarray(Image.open(riya.PHOTO1).convert('RGB'))[..., ::-1].astype(np.float32)
P2 = np.asarray(Image.open(riya.PHOTO2).convert('RGB'))[..., ::-1].astype(np.float32)
def src(t):
    p = edit.src_frames('raw/couple-1080p.mp4', t); f = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill(); return f
def fit(img, w, h):
    s = max(w / img.shape[1], h / img.shape[0]); r = cv2.resize(img, (int(img.shape[1] * s) + 1, int(img.shape[0] * s) + 1), interpolation=cv2.INTER_AREA)
    y = int((r.shape[0] - h) * .2); x = (r.shape[1] - w) // 2; return r[y:y + h, x:x + w]
def polaroid(img, w, h, b=18, bb=18):
    card = np.full((h + b + bb, w + 2 * b, 3), 252, np.float32); card[b:b + h, b:b + w] = fit(img, w, h); return card
def put(o, rgb, cx, cy, rz=0, sh=.35, a=None):
    a = np.ones(rgb.shape[:2], np.float32) if a is None else a
    paste(o, rgb, a, project(rgb.shape[1], rgb.shape[0], cx, cy, rz=rz), 1, shadow=sh)
def counter(o, x, y, maxw=.34):
    rgb, a = v9fx.big_word('25 KG', sq=1., maxw=W * maxw, fit_to='25 KG'); paste(o, rgb, a, project(a.shape[1], a.shape[0], W * x, H * y), 1)
def feather(img, f=26):
    m = np.zeros(img.shape[:2], np.float32); m[f:-f, f:-f] = 1; return cv2.GaussianBlur(m, (0, 0), f * .5)
# A: a polaroid print pinned on the wall, behind their heads
def A(o, base, which):
    def d(L):
        put(L, polaroid(P1, 400, 441), W * .31, H * .245, rz=-5)
        if which: put(L, polaroid(P2, 380, 419), W * .36, H * .255, rz=4); counter(L, .73, .2, .3)   # the 'now' print lands on top of the old one
    behind(o, base, edit.person_mask, d)
# B: the photo comes in full screen for a moment (a cut-away), her caption stays
def B(o, base, which):
    p = P1 if which == 0 else P2
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; o[:] = np.float32((240, 248, 252)) * (1 - g) + np.float32((218, 232, 240)) * g
    w = int(W * .86); h = int(w * p.shape[0] / p.shape[1]); ph = fit(p, w, h); m = feather(ph, 3)[..., None]
    y0 = int(H * .14); x0 = (W - w) // 2; o[y0:y0 + h, x0:x0 + w] = o[y0:y0 + h, x0:x0 + w] * (1 - m) + ph * m
    if which: counter(o, .5, .72, .45)
    pass   # (her captions pause for this moment: white text would not read on the light ground)
# C: the photo softly on the wall above them (no frame, feathered), behind their heads
def C(o, base, which):
    def d(L):
        p = P1 if which == 0 else P2; w = 470 if which == 0 else 400; h = int(w * p.shape[0] / p.shape[1]); ph = fit(p, w, h); m = feather(ph)
        x0 = int(W * (.3 if which else .42) - w / 2); y0 = int(H * .12); reg = L[y0:y0 + h, x0:x0 + w]; L[y0:y0 + h, x0:x0 + w] = reg * (1 - m[..., None]) + ph * m[..., None]
        if which: counter(L, .75, .2, .3)
    behind(o, base, edit.person_mask, d)
# D: a round photo bubble beside her head, white ring
def D(o, base, which):
    p = P1 if which == 0 else P2; s = 380; ph = fit(p, s, s); yy, xx = np.mgrid[:s, :s]; r = np.hypot(xx - s / 2, yy - s / 2)
    ring = np.full((s + 24, s + 24, 3), 255, np.float32); a = np.zeros((s + 24, s + 24), np.float32)
    rr = np.hypot(*np.mgrid[:s + 24, :s + 24] - (s + 24) / 2); a[:] = np.clip((s / 2 + 12 - rr), 0, 1)
    ring[12:12 + s, 12:12 + s] = np.where((r < s / 2)[..., None], ph, 255)
    put(o, ring, W * .3, H * .225, sh=.35, a=a)
    if which: counter(o, .74, .2, .3)
opts = {'A': A, 'B': B, 'C': C, 'D': D}
f1, f2 = src(15.6), src(20.5)
rows = []
for k, fn in opts.items():
    pair = []
    for which, (t, fr, mod) in enumerate(((15.6, f1, v14a), (20.5, f2, v14b))):
        out = mod.frame(fr.copy(), t).astype(np.float32); base = fr
        fn(out, base, which); out = np.clip(out, 0, 255).astype(np.uint8)
        pair.append(cv2.resize(out, (405, 720), interpolation=cv2.INTER_AREA))
    im = np.hstack(pair); cv2.putText(im, k, (16, 60), cv2.FONT_HERSHEY_DUPLEX, 2, (120, 60, 160), 3); rows.append(im)
board = np.vstack([np.hstack(rows[:2]), np.hstack(rows[2:])])
cv2.imwrite('riya-options.jpg', board, [cv2.IMWRITE_JPEG_QUALITY, 88])
