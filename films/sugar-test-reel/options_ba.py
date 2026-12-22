"""Her ask (22 Dec): 4-5 placements and 4-5 ways to show the two before/after people, photos BIG. Run -> ba-placements.jpg, ba-styles.jpg"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, v14c, themefx
v14c.before_after = lambda *a: None   # the options alone, without the current cards
from gfx import W, H, project, paste
P1 = ('raw/before-after/before-1.png', 'raw/before-after/after-1.jpg'); P2 = ('raw/before-after/before-2.png', 'raw/before-after/after-2.jpg')
INK, MID = (70, 40, 140), (150, 110, 235)
def src(t):
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    return v14c.frame(fr, t).astype(np.float32)   # with the caption already on
def card(path, label, TW, TH, border=14, lab=True):
    ph = themefx._fit(path, TW, TH); bb = int(TH * .2) if lab else border
    im = Image.new('RGB', (TW + 2 * border, TH + border + bb), (253, 252, 250)); im.paste(ph, (border, border))
    if lab: ImageDraw.Draw(im).text((im.width / 2, TH + border + bb * .5), label, font=v14c._serif(bb * .62), fill=INK if label == 'Before' else MID, anchor='mm')
    return np.asarray(im)[..., ::-1].astype(np.float32)
def put(o, img, cx, cy, rot=0, sc=1, ry=0, sh=.35):
    h, w = img.shape[:2]; paste(o, img, np.ones((h, w), np.float32), project(w, h, W * cx, H * cy, rz=rot, ry=ry, sc=sc), 1, shadow=sh)
def pair(path_b, path_a, TW, TH):
    """one card: Before | After side by side, After bigger"""
    b = card(path_b, 'Before', TW, TH); a = card(path_a, 'After', int(TW * 1.15), int(TH * 1.15))
    hh = a.shape[0]; out = np.full((hh, b.shape[1] + a.shape[1] - 10, 3), 0, np.float32); al = np.zeros(out.shape[:2], np.float32)
    out[hh - b.shape[0]:, :b.shape[1]] = b; al[hh - b.shape[0]:, :b.shape[1]] = 1
    out[:, b.shape[1] - 10:] = a; al[:, b.shape[1] - 10:] = 1
    return out, al
def putA(o, img, al, cx, cy, rot=0, sc=1):
    h, w = img.shape[:2]; paste(o, img, al, project(w, h, W * cx, H * cy, rz=rot, sc=sc), 1, shadow=.35)
TB, TA = 34.6, 36.4
# ---------- 5 placements (style: the flip card), shown at the 'After' moment ----------
def pA(o):   # left, stacked
    put(o, card(P1[1], 'After', 380, 470), .22, .27, -4); put(o, card(P2[1], 'After', 380, 470), .27, .57, 4)
def pB(o):   # side by side, low in the middle, over their bodies (above the caption)
    put(o, card(P1[1], 'After', 400, 500), .31, .53, -4); put(o, card(P2[1], 'After', 400, 500), .67, .54, 4)
def pC(o):   # one at a time, very big, on the left (person 1, then person 2 in the same spot)
    put(o, card(P1[1], 'After', 520, 650), .27, .42, -3)
def pD(o):   # diagonal: top left and bottom right
    put(o, card(P1[1], 'After', 380, 470), .22, .27, -4); put(o, card(P2[1], 'After', 380, 470), .64, .55, 4)
def pE(o):   # centre, one big Before|After pair at a time
    img, al = pair(*P1, 330, 420); putA(o, img, al, .5, .52, -2)
PL = [('A', 'Baayein, upar-neeche', pA), ('B', 'Neeche, saath-saath', pB), ('C', 'Ek-ek kar ke, bahut badi', pC),
      ('D', 'Tirchhe (upar + neeche)', pD), ('E', 'Beech me, jodi', pE)]
# ---------- 5 styles (all at placement B), each shown in 2 moments ----------
def s1(o, k):   # flip: the print turns over from Before to After
    for (b, a), cx, rot in ((P1, .31, -4), (P2, .67, 4)):
        if k == 0: put(o, card(b, 'Before', 400, 500), cx, .53, rot)
        elif k == 1: put(o, card(b, 'Before', 400, 500), cx, .53, rot, ry=70)
        else: put(o, card(a, 'After', 400, 500), cx, .53, rot)
def s2(o, k):   # slider: one photo, a white line wipes across to the After
    for (b, a), cx, rot in ((P1, .31, -4), (P2, .67, 4)):
        cb, ca = card(b, 'Before', 400, 500, lab=False), card(a, 'After', 400, 500, lab=False)
        x = [0, .55, 1][k]; c = cb.copy(); xx = int(c.shape[1] * x); c[:, :xx] = ca[:, :xx]
        if 0 < x < 1: cv2.line(c, (xx, 0), (xx, c.shape[0]), (255, 255, 255), 8); cv2.circle(c, (xx, c.shape[0] // 2), 22, (235, 110, 150), -1)
        put(o, c, cx, .53, rot)
def s3(o, k):   # pair: Before small, After slides out from behind it, bigger
    for (b, a), cx, cy in ((P1, .3, .5), (P2, .7, .5)):
        if k >= 1: put(o, card(a, 'After', 330, 420), cx + .06 * min(k, 1.0) + (.03 if k == 2 else 0), cy + .03, 5, sc=1.0 if k == 2 else .9)
        put(o, card(b, 'Before', 260, 330), cx - .08 * (k >= 1), cy - .02, -6, sc=.9)
def s4(o, k):   # split screen: the frame splits, Before on top, After below, full width (Avni's voice continues)
    if k == 0: put(o, card(P1[0], 'Before', 400, 500), .31, .56, -4); return
    for i, (pth, lab) in enumerate((P1[0], 'Before'), ) if False else []: pass
    hh = int(H * .5); top = themefx._fit(P1[0], W, hh); bot = themefx._fit(P1[1], W, hh)
    o[:hh] = np.asarray(top)[..., ::-1]; o[hh:2 * hh] = np.asarray(bot)[..., ::-1]
    d = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1]); dr = ImageDraw.Draw(d)
    for y, lab, col in ((hh * .82, 'Before', (255, 255, 255)), (hh + hh * .82, 'After', (200, 176, 255))):
        dr.text((W * .5, y), lab, font=v14c._serif(120), fill=col, anchor='mm')
    o[:] = np.asarray(d)[..., ::-1]
    cv2.line(o, (0, hh), (W, hh), (255, 255, 255), 10)
def s5(o, k):   # swipe: the After photo slides in over the Before like an Instagram story
    for (b, a), cx, rot in ((P1, .31, -4), (P2, .67, 4)):
        put(o, card(b, 'Before', 400, 500), cx, .53, rot)
        if k >= 1: put(o, card(a, 'After', 400, 500), cx + (.25 if k == 1 else 0), .53 - (.03 if k == 1 else 0), rot + (12 if k == 1 else 0))
ST = [('1', 'Flip: photo palat kar After', s1), ('2', 'Slider: line chal kar After dikhaye', s2), ('3', 'Peeche se After bahar aaye', s3),
      ('4', 'Poori screen: upar Before, neeche After', s4), ('5', 'Swipe: After upar se aa jaaye', s5)]
def sheet(tiles, title, fn, cols):
    tw, th = 300, 533; rows = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (cols * (tw + 10) + 10, 80 + rows * (th + 60)), (250, 248, 255)); d = ImageDraw.Draw(sh)
    d.text((16, 22), title, font=ImageFont.truetype('fonts/Poppins-SemiBold.ttf', 32), fill=(52, 30, 100))
    for i, (lab, im) in enumerate(tiles):
        r, c = divmod(i, cols); x = 10 + c * (tw + 10); y = 76 + r * (th + 60)
        sh.paste(Image.fromarray(cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 8), lab, font=ImageFont.truetype('fonts/Inter.ttf', 19), fill=(40, 36, 52))
    sh.save(fn, quality=88)
A = src(TA); B = src(TB)
tiles = []
for n, lab, f in PL: o = A.copy(); f(o); tiles.append((f'{n}. {lab}', o))
sheet(tiles, 'Before/After: 5 jagah (photos badi)', 'ba-placements.jpg', 5)
tiles = []
for n, lab, f in ST:
    for k in range(3):
        o = (B if k == 0 else A).copy(); f(o, k); tiles.append(((f'{n}. {lab}' if k == 0 else ''), o))
sheet(tiles, 'Before/After: 5 tareeke (har ek 3 pal me)', 'ba-styles.jpg', 6)
