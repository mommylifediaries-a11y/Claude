"""Her ask (22 Dec): 5 ways to show the award / JP Nadda part (38.1-47.4), from her reference reels. Run -> award-options.jpg"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, v14c, themefx
from gfx import W, H, project, paste, clamp
v14c.award = lambda *a: None
SRC = np.asarray(Image.open('raw/award-photo-x4.jpg').convert('RGB'))[..., ::-1].astype(np.float32)   # 2716x1808
NAD = (.67, .27)       # JP Nadda in the photo (the right man: face at .67, .18), as fractions
INK, DEEP, LIL = (52, 40, 64), (110, 70, 200), (200, 176, 255)
def pop(n): return ImageFont.truetype('fonts/Poppins-SemiBold.ttf', n)
def frame(t):
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    return fr
def crop(z, fx, fy, w, h):
    """a w x h view of the award photo, zoomed z about (fx, fy)"""
    sh, sw = SRC.shape[:2]; ar = w / h; cw = sw / z; ch = cw / ar
    if ch > sh / z: ch = sh / z; cw = ch * ar
    x0 = np.clip(fx * sw - cw / 2, 0, sw - cw); y0 = np.clip(fy * sh - ch / 2, 0, sh - ch)
    return cv2.resize(SRC[int(y0):int(y0 + ch), int(x0):int(x0 + cw)], (w, h), interpolation=cv2.INTER_AREA)
def text(o, s, x, y, fo, col, anchor='mm'):
    d = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1]); dr = ImageDraw.Draw(d)
    dr.text((x, y), s, font=fo, fill=col, anchor=anchor); o[:] = np.asarray(d)[..., ::-1]
def pill(o, s, x, y, n=40):
    """a white pill with the name (no dark box: white, like her reels' share pill)"""
    fo = pop(n); w = fo.getlength(s) + n * 1.2; h = n * 1.7
    d = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1]); dr = ImageDraw.Draw(d)
    dr.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2, fill=(255, 255, 255)); dr.text((x, y), s, font=fo, fill=DEEP, anchor='mm')
    o[:] = np.asarray(d)[..., ::-1]
def ivory():
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; return np.float32([240, 248, 252]) * (1 - g) + np.float32([218, 232, 240]) * g + np.zeros((H, W, 3), np.float32)
def wave_mask(Y, ph=0):
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    e = H * Y + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1 + ph) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6 - ph * .7)
    return np.clip((e[None, :] - ys) / 2.5, 0, 1), np.clip(1 - np.abs(ys - e[None, :]) / 6, 0, 1)
def card(img, b=16):
    h, w = img.shape[:2]; c = np.full((h + 2 * b, w + 2 * b, 3), 252, np.float32); c[b:b + h, b:b + w] = img; return c
def put(o, img, cx, cy, rot=0, sc=1, sh=.35):
    h, w = img.shape[:2]; paste(o, img, np.ones((h, w), np.float32), project(w, h, cx, cy, rz=rot, sc=sc), 1, shadow=sh)

# A. Split, like the before/after: they slide down, the award photo big on top inside the curve
def A(fr, t, nad):
    img = cv2.warpAffine(fr, np.float32([[1, 0, 0], [0, 1, H * .14]]), (W, H), borderMode=cv2.BORDER_REPLICATE); base = img
    o = img.astype(np.float32); pan = ivory()
    ph_ = crop(2.0 if nad else 1.0, *(NAD if nad else (.5, .5)), W - 80, int(H * .205))
    pan[int(H * .15):int(H * .15) + ph_.shape[0], 40:W - 40] = ph_
    text(pan, 'HealthVerse Awards 2026', W / 2, H * .125, pop(60), INK)
    if nad: pill(pan, 'JP Nadda ji, Union Health Minister', W / 2, H * .33, 34)
    m, ln = wave_mask(.375)
    def draw(L): L[:] = L * (1 - m[..., None]) + pan * m[..., None]; L[:] = L * (1 - ln[..., None]) + np.float32(v14c.MID[::-1]) * ln[..., None]
    themefx.behind(o, base, edit.person_mask, draw); v14c.caps13.draw(o, t); return o
# B. Backdrop: the award photo becomes the wall behind them (R25), their heads in front
def B(fr, t, nad):
    o = fr.astype(np.float32); pic = np.zeros((H, W, 3), np.float32)
    ph_ = crop(2.2 if nad else 1.15, *(NAD if nad else (.5, .45)), W, int(H * .46)); pic[:ph_.shape[0]] = ph_
    m, ln = wave_mask(.44)
    def draw(L): L[:] = L * (1 - m[..., None]) + pic * m[..., None]; L[:] = L * (1 - ln[..., None]) + 255 * ln[..., None]
    themefx.behind(o, fr, edit.person_mask, draw)
    if nad: pill(o, 'JP Nadda ji', W * .3, H * .17, 40)
    v14c.caps13.draw(o, t); return o
# C. News card (R22): an article card behind their heads, the headline highlighted
def C(fr, t, nad):
    o = fr.astype(np.float32); cw, chh = int(W * .8), int(H * .30)
    c = Image.new('RGB', (cw, chh), (255, 255, 255)); d = ImageDraw.Draw(c)
    d.text((30, 26), 'TIMES NETWORK', font=pop(24), fill=(150, 140, 160))
    hl = 'JP Nadda ji presents the award' if nad else 'HealthVerse Summit & Awards 2026'
    tw = pop(44).getlength(hl); d.rectangle((26, 70, 34 + tw, 128), fill=(255, 236, 120)); d.text((30, 74), hl, font=pop(44), fill=INK)
    c = np.asarray(c)[..., ::-1].astype(np.float32).copy()
    ph_ = crop(1.9 if nad else 1.0, *(NAD if nad else (.5, .5)), cw - 60, chh - 170); c[150:150 + ph_.shape[0], 30:30 + ph_.shape[1]] = ph_
    themefx.behind(o, fr, edit.person_mask, lambda L: put(L, c, W * .5, H * .27, -2))
    v14c.caps13.draw(o, t); return o
# D. Photo print + a lilac ring round JP Nadda and his name (her R21 doodle move, no cursive)
def D(fr, t, nad):
    o = fr.astype(np.float32); pw = int(W * .64); ph = int(pw * SRC.shape[0] / SRC.shape[1])
    c = card(crop(1.0, .5, .5, pw, ph))
    if nad:
        cx, cy = 16 + NAD[0] * pw, 16 + (NAD[1] - .02) * ph
        cv2.ellipse(c, (int(cx), int(cy)), (75, 150), -4, 0, 360, v14c.MID[::-1], 7, cv2.LINE_AA)
    def draw(L):
        put(L, c, W * .5, H * .25, -2)
        if nad: pill(L, 'JP Nadda ji', W * .3, H * .15, 36)
    themefx.behind(o, fr, edit.person_mask, draw); v14c.caps13.draw(o, t); return o
# E. Fan of prints (R24): three views of the moment fan out; on his name his close-up comes to the front
def E(fr, t, nad):
    o = fr.astype(np.float32); pw = int(W * .42); ph = int(pw * 1.2)
    views = [crop(1.0, .5, .5, pw, ph), crop(1.6, .45, .45, pw, ph), crop(2.3, *NAD, pw, ph)]
    order = [(0, .3, -9), (1, .7, 9), (2, .5, 0)] if nad else [(2, .5, 0), (0, .3, -9), (1, .7, 9)]
    def draw(L):
        for i, x, r in order: put(L, card(views[i], 12), W * x, H * .25, r, sc=.85 if i != 2 or not nad else .95)
    themefx.behind(o, fr, edit.person_mask, draw)
    if nad: pill(o, 'JP Nadda ji', W * .5, H * .155, 36)
    v14c.caps13.draw(o, t); return o
OPTS = [('A', 'Split: aap neeche, award upar', A), ('B', 'Photo hi deewar ban jaaye', B), ('C', 'Akhbaar jaisa card', C),
        ('D', 'Photo + gol ghera JP Nadda par', D), ('E', 'Teen photos ka pankha', E)]
f1, f2 = frame(40.3), frame(45.8)
tiles = []
for n, lab, fn in OPTS:
    tiles += [(f'{n}. {lab}', fn(f1.copy(), 40.3, False)), ('   JP Nadda ji par', fn(f2.copy(), 45.8, True))]
tw, th = 250, 444; cols = 10
sh = Image.new('RGB', (cols * (tw + 8) + 8, th + 120), (250, 248, 255)); d = ImageDraw.Draw(sh)
d.text((14, 16), 'Award / JP Nadda: 5 tareeke (har ek 2 pal)', font=pop(30), fill=(52, 30, 100))
for i, (lab, im) in enumerate(tiles):
    x = 8 + i * (tw + 8); sh.paste(Image.fromarray(cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS), (x, 66))
    d.text((x + 2, 66 + th + 8), lab, font=ImageFont.truetype('fonts/Inter.ttf', 16), fill=(40, 36, 52))
sh.save('award-options.jpg', quality=88)
