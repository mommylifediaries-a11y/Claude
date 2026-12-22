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
# Faces in this shot (output frame): Avni x .38-.68, y .15-.41H; Gagan x 0-.13, y .18-.47H. Her rule: nothing on a face.
# So every card stays in the band under their chins (y .45-.74H, above the caption) and inside the safe sides (.12-.88W).
CY = .568
def pA(o):   # two side by side
    put(o, card(P1[1], 'After', 320, 375), .32, CY, -3); put(o, card(P2[1], 'After', 320, 375), .68, CY, 3)
def pB(o):   # one at a time, big, in the middle (person 1, then person 2 in the same spot)
    put(o, card(P1[1], 'After', 380, 440), .5, CY, -2)
def pC(o):   # Before|After pair for one person at a time
    img, al = pair(*P1, 300, 360); putA(o, img, al, .5, CY + .01, -2)
def pD(o):   # a fan of two, overlapping in the middle
    put(o, card(P1[1], 'After', 320, 375), .4, CY + .01, -8); put(o, card(P2[1], 'After', 320, 375), .6, CY, 7)
def pE(o):   # full screen for a moment (the video is hidden, so nothing sits on a face)
    s4(o, 2)
PL = [('A', 'Saath-saath, thodi ke neeche', pA), ('B', 'Ek-ek kar ke, badi', pB), ('C', 'Jodi: Before | After', pC),
      ('D', 'Patton jaisi, beech me', pD), ('E', 'Poori screen, ek pal', pE)]
# ---------- 5 styles (all at placement A), each shown in 3 moments ----------
L2 = ((P1, .32, -3), (P2, .68, 3))
def s1(o, k):   # flip
    for (b, a), cx, rot in L2:
        if k == 0: put(o, card(b, 'Before', 320, 375), cx, CY, rot)
        elif k == 1: put(o, card(b, 'Before', 320, 375), cx, CY, rot, ry=70)
        else: put(o, card(a, 'After', 320, 375), cx, CY, rot)
def s2(o, k):   # slider
    for (b, a), cx, rot in L2:
        cb, ca = card(b, 'Before', 320, 375, lab=False), card(a, 'After', 320, 375, lab=False)
        x = [0, .55, 1][k]; c = cb.copy(); xx = int(c.shape[1] * x); c[:, :xx] = ca[:, :xx]
        if 0 < x < 1: cv2.line(c, (xx, 0), (xx, c.shape[0]), (255, 255, 255), 8); cv2.circle(c, (xx, c.shape[0] // 2), 22, (235, 110, 150), -1)
        put(o, c, cx, CY, rot)
def s3(o, k):   # After comes out from behind the Before, bigger
    for (b, a), cx, rot in L2:
        if k >= 1: put(o, card(a, 'After', 300, 370), cx + (.05 if k == 1 else .08) * (1 if cx > .5 else -1) * 0 + (.04 if k == 1 else .07), CY + .01, 5, sc=.85 if k == 1 else 1.0)
        put(o, card(b, 'Before', 230, 280), cx - .07, CY - .02, -6)
def s4(o, k):   # split screen
    if k == 0: put(o, card(P1[0], 'Before', 320, 375), .5, CY, -3); return
    hh = int(H * .5); top = themefx._fit(P1[0], W, hh); bot = themefx._fit(P1[1], W, hh)
    o[:hh] = np.asarray(top)[..., ::-1]; o[hh:2 * hh] = np.asarray(bot)[..., ::-1]
    d = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)[..., ::-1]); dr = ImageDraw.Draw(d)
    for y, lab, col in ((hh * .82, 'Before', (255, 255, 255)), (hh + hh * .82, 'After', (200, 176, 255))):
        dr.text((W * .5, y), lab, font=v14c._serif(120), fill=col, anchor='mm')
    o[:] = np.asarray(d)[..., ::-1]
    cv2.line(o, (0, hh), (W, hh), (255, 255, 255), 10)
def s5(o, k):   # swipe
    for (b, a), cx, rot in L2:
        put(o, card(b, 'Before', 320, 375), cx, CY, rot)
        if k >= 1: put(o, card(a, 'After', 320, 375), cx + (.12 if k == 1 else 0), CY + (.01 if k == 1 else 0), rot + (10 if k == 1 else 0))
ST = [('1', 'Flip: photo palat kar After', s1), ('2', 'Slider: line chal kar After', s2), ('3', 'Peeche se After bahar aaye', s3),
      ('4', 'Poori screen: upar Before, neeche After', s4), ('5', 'Swipe: After upar se aaye', s5)]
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
