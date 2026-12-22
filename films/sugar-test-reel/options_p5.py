"""Her note (22 Dec): the icons in part 5 look 'tech', not nice. Options without icons, in the reel's own look:
Office / Ghar / Udvir with HER photos (raw/stock), and 24x7 support / guidance / accountability with type, not icons.
Writes options-p5-photos.jpg and options-p5-support.jpg"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, v14c
from gfx import W, H, project, paste
from themefx import behind, rgba
PS = lambda n: ImageFont.truetype('fonts/Poppins-SemiBold.ttf', int(n))
INK, DEEP, MID, LP, LIL, TL = (60, 52, 70), (110, 70, 200), (150, 110, 235), (200, 176, 255), (236, 230, 248), (222, 214, 240)
PH = [('raw/stock/office.jpg', 'Office', (.5, .45)), ('raw/stock/home.jpg', 'Ghar', (.5, .5)), ('raw/stock/kid.jpg', 'Udvir', (.62, .3))]

def crop(path, w, h, c):
    im = Image.open(path).convert('RGB'); W0, H0 = im.size; s = max(w / W0, h / H0) * 1.0
    im = im.resize((int(W0 * s) + 1, int(H0 * s) + 1), Image.LANCZOS); x = min(max(0, int(c[0] * im.width - w / 2)), im.width - w); y = min(max(0, int(c[1] * im.height - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h))
def print_(i, w=260, h=250, label=True):
    """a white-bordered print, the word under the photo in the straight font"""
    path, word, c = PH[i]; b = 14; lb = 62 if label else b
    im = Image.new('RGBA', (w + 2 * b, h + b + lb), (255, 255, 255, 255)); im.paste(crop(path, w, h, c), (b, b))
    if label: ImageDraw.Draw(im).text(((w + 2 * b) / 2, h + b + lb / 2), word, font=PS(36), fill=INK + (255,), anchor='mm')
    return rgba(im)
def rounded(i, w, h, r=28):
    path, word, c = PH[i]; im = crop(path, w, h, c).convert('RGBA'); m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); im.putalpha(m)
    return rgba(im)
def circle(i, s):
    path, word, c = PH[i]; im = crop(path, s, s, c).convert('RGBA'); m = Image.new('L', (s, s)); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    bg = Image.new('RGBA', (s + 16, s + 16)); ImageDraw.Draw(bg).ellipse((0, 0, s + 15, s + 15), fill=(255, 255, 255, 255)); im.putalpha(m); bg.alpha_composite(im, (8, 8))
    return rgba(bg)

def frame_at(t):
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    return edit.push(fr, t)
def text(o, s, x, y, font, col, anchor='mm'):
    im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1]); ImageDraw.Draw(im).text((x, y), s, font=font, fill=col, anchor=anchor)
    o[:] = np.asarray(im)[..., ::-1]
def panel(o, base, img_fill, y_edge, shift):
    """the template split: the picture slides down, an ivory panel above a wavy lilac edge"""
    sh = cv2.warpAffine(base, np.float32([[1, 0, 0], [0, 1, H * shift]]), (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    o[:] = sh; pan = v14c.BG().copy() * np.ones((H, W, 3), np.float32); img_fill(pan)
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    e = H * y_edge + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6)
    mm = np.clip((e[None, :] - ys) / 2.5, 0, 1)[..., None]; ln = np.clip(1 - np.abs(ys - e[None, :]) / 6.0, 0, 1)[..., None]
    base2 = sh.astype(np.uint8)
    def draw(L):
        L[:] = L * (1 - mm) + pan * mm; L[:] = L * (1 - ln) + np.float32(MID[::-1]) * ln
    behind(o, base2, edit.person_mask, draw)

# ---------------- Office / Ghar / Udvir (Gagan, 66.8) ----------------
def pA(o, base):     # A: three photo prints down the wall, tilted like pinned photos
    def draw(L):
        for i, (y, rz) in enumerate([(.145, -4), (.255, 3), (.365, -2)]):
            rgb, a = print_(i, 200, 150); paste(L, rgb, a, project(a.shape[1], a.shape[0], W * .76, H * y, rz=rz), 1, shadow=.35)
    behind(o, base, edit.person_mask, draw)
def pB(o, base):     # B: the split panel (like before/after), three photos in a row with the word under each
    def fill(pan):
        for i in range(3):
            rgb, a = rounded(i, 300, 330); paste(pan, rgb, a, project(300, 330, W * (.19 + .31 * i), H * .17), 1, shadow=.25)
            text(pan, PH[i][1], W * (.19 + .31 * i), H * .275, PS(44), INK)
    panel(o, base.astype(np.float32), fill, .32, .2)
def pC(o, base):     # C: round photos on the wall with the word beside, no frame behind the word
    def draw(L):
        for i, y in enumerate([.16, .27, .38]):
            rgb, a = circle(i, 170); paste(L, rgb, a, project(a.shape[1], a.shape[0], W * .66, H * y), 1, shadow=.3)
    behind(o, base, edit.person_mask, draw)
    for i, y in enumerate([.16, .27, .38]): text(o, PH[i][1], W * .755, H * y, PS(52), INK, 'lm')
def pD(o, base):     # D: a fan of three prints at top right, like photos in a hand
    def draw(L):
        for i, (dx, rz) in enumerate([(-.14, 10), (0, 0), (.14, -10)]):
            rgb, a = print_(i, 170, 180); paste(L, rgb, a, project(a.shape[1], a.shape[0], W * (.68 + dx), H * (.22 + abs(dx) * .15), rz=rz), 1, shadow=.35)
    behind(o, base, edit.person_mask, draw)

# ---------------- 24x7 support / guidance / accountability (Avni, 77.4) ----------------
def sA(o, base):     # A: the split panel, big '24x7' in the captions' key-word font, the three words under it
    def fill(pan):
        text(pan, '24x7', W / 2, H * .13, v14c._serif(190), DEEP)
        text(pan, 'Support  ·  Guidance  ·  Accountability', W / 2, H * .245, PS(44), INK)
    panel(o, base.astype(np.float32), fill, .32, .2)
def sB(o, base):     # B: the split panel, the three words stacked big, a lilac tick before each (the diet card's tick)
    def fill(pan):
        im = Image.fromarray(np.clip(pan, 0, 255).astype(np.uint8)[..., ::-1]); d = ImageDraw.Draw(im)
        for j, w in enumerate(['24x7 Support', 'Guidance', 'Accountability']):
            y = H * (.085 + .085 * j); cx = W * .2; r = 30
            d.ellipse((cx - r, y - r, cx + r, y + r), fill=MID); d.line([(cx - 14, y), (cx - 4, y + 11), (cx + 15, y - 11)], fill=(255, 255, 255), width=8)
            d.text((W * .27, y), w, font=PS(66), fill=INK, anchor='lm')
        pan[:] = np.asarray(im)[..., ::-1]
    panel(o, base.astype(np.float32), fill, .32, .2)
def sC(o, base):     # C: no panel - the words on the wall left of her head, in the caption look (key word big)
    text(o, '24x7', W * .22, H * .13, v14c._serif(130), DEEP)
    for j, w in enumerate(['support', 'guidance', 'accountability']): text(o, w, W * .22, H * (.19 + .045 * j), PS(46), INK)
def sD(o, base):     # D: the split panel with the template's paper card: 'Your SugarFit coach' and three ticked lines
    def fill(pan):
        cw, ch, q = 760, 440, 2; im = Image.new('RGBA', (cw * q, ch * q)); d = ImageDraw.Draw(im); fold = 70 * q
        d.polygon([(0, 0), (cw * q - fold, 0), (cw * q, fold), (cw * q, ch * q), (0, ch * q)], fill=(255, 255, 255, 255)); d.polygon([(cw * q - fold, 0), (cw * q - fold, fold), (cw * q, fold)], fill=TL + (255,))
        d.text((50 * q, 70 * q), 'Your SugarFit coach', font=PS(46 * q), fill=INK + (255,), anchor='lm')
        for j, w in enumerate(['24x7 support', 'Guidance', 'Accountability']):
            y = (170 + 92 * j) * q; cx = 76 * q; r = 26 * q
            d.ellipse((cx - r, y - r, cx + r, y + r), fill=(126, 82, 228, 255)); d.line([(cx - 12 * q, y), (cx - 3 * q, y + 10 * q), (cx + 13 * q, y - 10 * q)], fill=(255, 255, 255, 255), width=7 * q)
            d.text((124 * q, y), w, font=PS(44 * q), fill=INK + (255,), anchor='lm')
        rgb, a = rgba(im.resize((cw, ch), Image.LANCZOS)); paste(pan, rgb, a, project(cw, ch, W / 2, H * .155, rz=-1.5), 1, shadow=.3)
    panel(o, base.astype(np.float32), fill, .32, .2)

def board(t, opts, names, dst, title):
    base = frame_at(t); tiles = []
    for fn, nm in zip(opts, names):
        o = base.astype(np.float32).copy(); fn(o, base)
        im = cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (432, 768)); pad = np.full((840, 432, 3), 255, np.uint8); pad[72:] = im
        cv2.putText(pad, nm, (14, 52), cv2.FONT_HERSHEY_DUPLEX, 1.25, (120, 60, 90), 2); tiles.append(pad)
    out = np.hstack([np.pad(x, ((0, 0), (8, 8), (0, 0)), constant_values=255) for x in tiles])
    cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 90]); print('wrote', dst)

if __name__ == '__main__' and len(__import__('sys').argv) == 1:
    board(66.8, [pA, pB, pC, pD], ['A  prints', 'B  split', 'C  round', 'D  fan'], 'options-p5-photos.jpg', '')
    board(77.4, [sA, sB, sC, sD], ['A  24x7 big', 'B  ticks', 'C  on wall', 'D  coach card'], 'options-p5-support.jpg', '')

# ---------------- her note (22 Dec): not the split again - other ways (Gagan, 66.8) ----------------
def qA(o, base):     # A: pile-up - each print lands on the one before, a stack piling up beside him
    def draw(L):
        for i, (dx, dy, rz) in enumerate([(-.03, .07, -9), (.03, .0, 7), (-.01, -.07, -3)]):
            rgb, a = print_(i, 250, 200); paste(L, rgb, a, project(a.shape[1], a.shape[0], W * (.72 + dx), H * (.24 + dy), rz=rz), 1, shadow=.4)
    behind(o, base, edit.person_mask, draw)
def qB(o, base):     # B: orbit - the three prints circle round his head, passing behind him
    def draw(L):
        for i, ang in enumerate([215, 325, 270]):
            r = np.radians(ang); x = W * (.46 + .32 * np.cos(r)); y = H * (.25 + .09 * np.sin(r)); s = .9 + .15 * np.sin(-r)
            rgb, a = print_(i, 210, 170); paste(L, rgb, a, project(a.shape[1], a.shape[0], x, y, ry=-25 * np.cos(r), rz=6 * np.cos(r), sc=s), 1, shadow=.35)
    behind(o, base, edit.person_mask, draw)
def qC(o, base):     # C: one big print on the wall that flips to the next photo on each word (now: Udvir)
    def draw(L):
        rgb, a = print_(2, 300, 280); paste(L, rgb, a, project(a.shape[1], a.shape[0], W * .74, H * .24, ry=-12, rz=3), 1, shadow=.4)
    behind(o, base, edit.person_mask, draw)
def qD(o, base):     # D: the words stand on the wall in the captions' look, each with its photo in a small circle
    def draw(L):
        for i, y in enumerate([.15, .245, .34]):
            rgb, a = circle(i, 150); paste(L, rgb, a, project(a.shape[1], a.shape[0], W * .64, H * y), 1, shadow=.3)
    behind(o, base, edit.person_mask, draw)
    for i, y in enumerate([.15, .245, .34]): text(o, PH[i][1].lower(), W * .72, H * y, v14c._serif(84), (126, 82, 228), 'lm')

if __name__ == '__main__' and len(__import__('sys').argv) > 1 and __import__('sys').argv[1] == 'nosplit':
    board(66.8, [qA, qB, qC, qD], ['A  pile-up', 'B  orbit', 'C  flip', 'D  words'], 'options-p5-nosplit.jpg', '')
