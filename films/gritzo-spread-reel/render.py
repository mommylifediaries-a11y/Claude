"""Gritzo chocolate hazelnut spread reel: the cut, the B-roll and the effects, rendered frame by frame.
Raw video: the user's Google Drive file 1LA-nTiCznuhZBf-r8Zd5Seh-twLkpJBB (2158x3840, 133 s), not in the repo (415 MB).
All times are seconds of the raw video ("voice time"); the film is the voice pieces below, joined.

Usage:  ~/.venv-reel/bin/python render.py RAW.mp4 OUT.mp4 [height]      (960 = low-res preview, 3840 = 4K)
Needs assets/orbit/* from orbit_prep.py."""
import sys, os, json, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, '..', '..', 'my-styles', 'reel-moves', 'sfx', 'sounds')
FPS = 30

# Voice kept; everything between is silence and is cut.
PIECES = [(0.00, 8.22), (10.78, 23.05), (25.50, 28.75), (30.58, 43.62), (44.62, 47.50), (49.28, 64.85), (65.05, 102.55)]

# Picture over the voice, where it is not the same moment of the raw video. (from, to, kind, args)
SEGS = [
 (5.30, 8.22, 'clip', dict(src=(8.23, 10.80))),            # kaafi brands check kiye, ingredient list compare kari -> phone (online)
 (12.10, 12.40, 'jarzoom', {}),                            # "Gritzo..." -> zoom into the jar in her hand
 (12.40, 14.00, 'product', dict(src=(108.00, 109.60))),   # ... the table jar comes out of it
 (14.00, 15.48, 'clip', dict(src=(118.43, 119.91))),       # iske ingredients dekh kar -> finger over the front label
 (19.25, 23.05, 'orbit', {}),                              # real chocolate, hazelnut, badaam, gud -> the jar alone, ingredients circle it in 3D
 # palm oil / preservatives: the label shot as it is (no zoom); a circle draws round the words, big text pops at the top
 (30.58, 32.85, 'label', dict(src=(28.83, 29.70), c=(0.402, 0.594), r=(0.145, 0.028), draw=31.92,
                              text='NO PALM OIL', text_at=32.17)),
 (32.85, 34.20, 'label', dict(src=(29.80, 30.68), c=(0.543, 0.457), r=(0.090, 0.034), draw=32.95,
                              text='NO PRESERVATIVES', text_at=33.17)),
 (35.37, 36.57, 'clip', dict(src=(102.90, 104.10))),       # taste ka hai -> scoop
 (42.10, 43.62, 'push', dict(c=(0.82, 0.50), z=0.55)),     # Udveer tastes and thinks (his reaction), slow push to his face;
                                                           # cut before he raises his fingers, so 10 comes once
 (44.62, 47.50, 'son', {}),                                # zoom punch into Udveer's close-up, "10/10"
 (50.60, 52.55, 'clip', dict(src=(113.05, 115.00))),       # why Udveer gave it a 10 on 10 -> he dips a finger in the jar and licks it
 (54.70, 56.00, 'clip', dict(src=(130.00, 131.30))),       # so creamy -> spoon drip
 (56.00, 56.90, 'clip', dict(src=(126.75, 127.65))),       # chocolatey -> she tastes, eyes closed
                                                           # definitely mom approved -> her own take: eats and smiles (in sync)
 (61.72, 63.18, 'clip', dict(src=(23.40, 24.86))),         # Gritzo Hazelnut Spread -> product shot: the jar with the four bowls
 (66.95, 68.45, 'clip', dict(src=(110.75, 112.25))),       # milk, this chocolate spread -> spread dripping into the milk (first)
 (72.00, 74.50, 'clip', dict(src=(115.95, 118.40))),       # bachhe ... khushi se khaa -> Udveer eating bread
 (74.50, 75.53, 'clip', dict(src=(105.85, 106.88))),       # pee lete hain -> stirring the milk (after the spread went in)
]

# Ingredients circling the jar. Angle on the circle (degrees): 0 = nearest the viewer (low, big), 180 = behind the jar.
ORBIT = [  # name, tag, tag pops in (on the spoken word), resting angle
 ('chocolate', 'Real Chocolate', 20.00, 305),
 ('hazelnut', 'Hazelnuts', 20.72, 115),
 ('almond', 'Almonds', 21.18, 55),
 ('gud', 'Gud (Jaggery)', 22.55, 245),
]
TEN_AT = 45.05          # Udveer says "ten"
CREAM, BROWN, ORANGE = (246, 230, 204), (58, 35, 20), (255, 166, 64)

def out_time(tv):
    o = 0.0
    for a0, a1 in PIECES:
        if a0 <= tv <= a1 + 1e-6: return o + tv - a0
        o += a1 - a0
    raise ValueError(tv)

ease_out = lambda u: 1 - (1 - u) ** 3
ease_io = lambda u: u * u * (3 - 2 * u)
def ease_back(u, k=1.7):
    u -= 1; return 1 + (k + 1) * u ** 3 + k * u ** 2
clamp = lambda u: min(1.0, max(0.0, u))

class Reader:
    """Frames of the raw video from time t, at the working size."""
    def __init__(s, path, t, n, W, H):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{t:.3f}', '-i', path, '-frames:v', str(n + 2),
                                '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        s.W, s.H, s.last = W, H, None
    def read(s):
        b = s.p.stdout.read(s.W * s.H * 3)
        if len(b) == s.W * s.H * 3: s.last = np.frombuffer(b, np.uint8).reshape(s.H, s.W, 3)
        return s.last
    def close(s):
        s.p.stdout.close(); s.p.wait()

def grab(path, t0, t1, W, H):
    r = Reader(path, t0, int(round((t1 - t0) * FPS)), W, H)
    fr = [r.read() for _ in range(int(round((t1 - t0) * FPS)))]
    r.close()
    return [f for f in fr if f is not None]

def zoom(img, s, p, q=None, blur=0.0):
    """Scale by s so that point p (0-1) lands on q; optional zoom blur."""
    H, W = img.shape[:2]
    q = q or p
    def one(ss):
        tx = min(0, max(W - ss * W, q[0] * W - ss * p[0] * W))
        ty = min(0, max(H - ss * H, q[1] * H - ss * p[1] * H))
        return cv2.warpAffine(img, np.float32([[ss, 0, tx], [0, ss, ty]]), (W, H), flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REFLECT)
    if blur <= 0.002: return one(s)
    acc = np.zeros((H, W, 3), np.float32)
    k = 6
    for j in range(k): acc += one(s * (1 + blur * j / (k - 1)))
    return (acc / k).astype(np.uint8)

def font(name, px): return ImageFont.truetype(os.path.join(HERE, 'fonts', name), int(px))

def pill(text, H):
    """Small cream name tag with dark brown text, as an RGBA array."""
    f = font('Poppins-700.ttf', H * 0.024)
    l, t, r, b = f.getbbox(text)
    pw, ph = int(H * 0.018), int(H * 0.009)
    w, h = r - l + 2 * pw, b - t + 2 * ph
    sh = int(H * 0.006)
    im = Image.new('RGBA', (w + 2 * sh, h + 2 * sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh + sh // 2, sh + w, sh + h + sh // 2), h // 2, fill=(0, 0, 0, 110))
    im = im.filter(ImageFilter.GaussianBlur(sh * 0.7))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh, sh + w, sh + h), h // 2, fill=CREAM + (255,))
    d.text((sh + pw - l, sh + ph - t), text, font=f, fill=BROWN + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def ten_sprite(H):
    f = font('Poppins-800.ttf', H * 0.085)
    text = '10/10'
    st = int(H * 0.007)
    l, t, r, b = f.getbbox(text, stroke_width=st)
    pad = int(H * 0.02)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l + st, pad - t + st * 1.5), text, font=f, fill=(0, 0, 0, 150), stroke_width=st,
                            stroke_fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(st)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=ORANGE + (255,), stroke_width=st,
                            stroke_fill=BROWN + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def headline(text, W, H):
    """Big cream pill at the top: green tick + bold brown words."""
    px = H * 0.046
    while True:
        f = font('Poppins-800.ttf', px)
        l, t, r, b = f.getbbox(text)
        th = b - t; ck = int(th * 1.25); gap = int(th * 0.45)
        pw, ph = int(th * 0.6), int(th * 0.42)
        w, h = ck + gap + (r - l) + 2 * pw, max(ck, th) + 2 * ph
        if w <= 0.88 * W: break
        px *= 0.95
    sh = int(H * 0.008)
    im = Image.new('RGBA', (w + 2 * sh, h + 3 * sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh * 2, sh + w, sh * 2 + h), h // 2, fill=(0, 0, 0, 120))
    im = im.filter(ImageFilter.GaussianBlur(sh))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sh, sh, sh + w, sh + h), h // 2, fill=CREAM + (255,))
    cx0, cy0 = sh + pw, sh + (h - ck) // 2
    d.ellipse((cx0, cy0, cx0 + ck, cy0 + ck), fill=(46, 160, 67, 255))
    k = ck / 100
    d.line([(cx0 + 27 * k, cy0 + 52 * k), (cx0 + 43 * k, cy0 + 68 * k), (cx0 + 74 * k, cy0 + 35 * k)],
           fill=(255, 255, 255, 255), width=max(2, int(11 * k)), joint='curve')
    d.text((cx0 + ck + gap - l, sh + (h - th) // 2 - t), text, font=f, fill=BROWN + (255,))
    return np.array(im)[..., [2, 1, 0, 3]]

def badge(img, D):
    """Round ingredient close-up (BGRA) at diameter D with a white ring; also a soft shadow and a softer copy."""
    D = int(D); ring = max(2, int(D * 0.035))
    c = cv2.resize(img[..., :3], (D - 2 * ring, D - 2 * ring), interpolation=cv2.INTER_AREA)
    out = np.zeros((D, D, 4), np.uint8)
    cv2.circle(out, (D // 2, D // 2), D // 2 - 1, (255, 255, 255, 255), -1, cv2.LINE_AA)
    a = np.zeros((D - 2 * ring, D - 2 * ring), np.uint8)
    cv2.circle(a, ((D - 2 * ring) // 2, (D - 2 * ring) // 2), (D - 2 * ring) // 2 - 1, 255, -1, cv2.LINE_AA)
    a = a.astype(np.float32)[..., None] / 255
    sub = out[ring:D - ring, ring:D - ring]
    sub[..., :3] = (sub[..., :3] * (1 - a) + c * a).astype(np.uint8)
    soft = out.copy(); soft[..., :3] = cv2.GaussianBlur(out[..., :3], (0, 0), D * 0.012)
    pad = int(D * 0.25)
    shd = np.zeros((D + 2 * pad, D + 2 * pad, 4), np.uint8)
    cv2.circle(shd, (D // 2 + pad, D // 2 + pad), D // 2, (0, 0, 0, 150), -1, cv2.LINE_AA)
    shd[..., 3] = cv2.GaussianBlur(shd[..., 3], (0, 0), D * 0.07)
    return out, soft, shd

def over(dst, spr, cx, cy, s=1.0, a=1.0):
    """Alpha-composite sprite (BGRA) centred at (cx, cy) px, scaled by s."""
    if s <= 0.01 or a <= 0.01: return
    h, w = spr.shape[:2]
    sp = cv2.resize(spr, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_LINEAR) if abs(s - 1) > 1e-3 else spr
    h, w = sp.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    part = sp[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    al = part[..., 3:4] / 255 * a
    dst[Y0:Y1, X0:X1] = (dst[Y0:Y1, X0:X1] * (1 - al) + part[..., :3] * al).astype(np.uint8)

def star(dst, x, y, r, a):
    """Small four-point sparkle."""
    if a <= 0.02 or r < 1: return
    pts = np.array([[x, y - r], [x + r * .22, y - r * .22], [x + r, y], [x + r * .22, y + r * .22],
                    [x, y + r], [x - r * .22, y + r * .22], [x - r, y], [x - r * .22, y - r * .22]], np.int32)
    lay = dst.copy()
    cv2.fillPoly(lay, [pts], (200, 245, 255), lineType=cv2.LINE_AA)
    cv2.addWeighted(lay, a, dst, 1 - a, 0, dst)

# ---------------------------------------------------------------- the effects
class Film:
    def __init__(s, raw, W, H):
        s.raw, s.W, s.H = raw, W, H
        s.tag = {n: pill(t, H) for n, t, *_ in ORBIT}
        s.ten = ten_sprite(H)
        s.head = {a['text']: headline(a['text'], W, H) for *_, k, a in SEGS if k == 'label'}
        # the ingredients shot: jar product shot moved to the middle, background blurred, jar kept sharp
        b = os.path.join(HERE, 'assets', 'orbit')
        fr = cv2.resize(cv2.imread(os.path.join(b, 'frame.jpg')), (W, H), interpolation=cv2.INTER_AREA)
        m = cv2.resize(cv2.imread(os.path.join(b, 'jar_mask.png'), 0), (W, H), interpolation=cv2.INTER_AREA)
        P, Q, Z = (0.405, 0.73), (0.5, 0.62), 1.12
        s.ojar = zoom(fr, Z, P, Q)
        mm = zoom(cv2.merge([m, m, m]), Z, P, Q)[..., 0]
        xs = np.where(mm.max(0) > 128)[0]
        T = np.float32([[1, 0, W / 2 - (xs.min() + xs.max()) / 2], [0, 1, 0]])   # jar to the middle
        s.ojar = cv2.warpAffine(s.ojar, T, (W, H), borderMode=cv2.BORDER_REFLECT)
        mm = cv2.warpAffine(mm, T, (W, H))
        s.omask = mm.astype(np.float32)[..., None] / 255
        bg = cv2.GaussianBlur(s.ojar, (0, 0), H * 0.010).astype(np.float32)
        yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
        vig = 1 - 0.30 * np.clip(xx ** 2 * 0.6 + yy ** 2 * 0.8, 0, 1)
        s.obg = np.clip(bg * 0.82 * vig[..., None], 0, 255).astype(np.uint8)
        ys, xs = np.where(mm > 128)
        s.jbox = (xs.min(), ys.min(), xs.max(), ys.max())
        s.badge = {n: badge(cv2.imread(os.path.join(b, n + '.png'), cv2.IMREAD_UNCHANGED), 0.25 * W) for n, *_ in ORBIT}

    def track_jar(s):
        """Centre of the jar in her hand, 12.0-12.5 s, by template matching (normalised coords per frame)."""
        fr = grab(s.raw, 12.0, 12.5, 540, 960)
        x0, y0, x1, y1 = int(.645 * 540), int(.37 * 960), int(.795 * 540), int(.505 * 960)
        tpl = fr[0][y0:y1, x0:x1]
        out = []
        for f in fr:
            r = cv2.matchTemplate(f, tpl, cv2.TM_CCOEFF_NORMED)
            _, _, _, (mx, my) = cv2.minMaxLoc(r)
            out.append(((mx + (x1 - x0) / 2) / 540, (my + (y1 - y0) / 2) / 960))
        return out

    def frames(s, v0, v1, kind, a):
        n = int(round(out_time(v1) * FPS)) - int(round(out_time(v0) * FPS))
        W, H = s.W, s.H
        if kind in ('clip', 'product'):
            src = grab(s.raw, a['src'][0], a['src'][1], W, H)
            for i in range(n):
                f = src[min(len(src) - 1, int(i * len(src) / n))]
                if kind == 'product':
                    u = clamp(i / (0.45 * FPS)); e = ease_out(u)
                    p = (0.40, 0.735)
                    f = zoom(f, 2.2 - 1.2 * e, p, (0.5 + (p[0] - 0.5) * e, 0.5 + (p[1] - 0.5) * e), blur=0.07 * (1 - e))
                yield f
        elif kind == 'jarzoom':
            tr = s.track_jar()
            r = Reader(s.raw, v0, n, W, H)
            for i in range(n):
                f = r.read(); e = ((i + 1) / n) ** 2
                p = tr[min(len(tr) - 1, int((v0 - 12.0) * FPS) + i)]
                yield zoom(f, 1 + 5 * e, p, (p[0] + (0.5 - p[0]) * e, p[1] + (0.5 - p[1]) * e), blur=0.09 * e)
            r.close()
        elif kind == 'label':
            src = grab(s.raw, a['src'][0], a['src'][1], W, H)
            c, rr = a['c'], a['r']
            # follow the words on the label as the hand moves: match a patch round them, frame by frame
            sm = lambda im: cv2.cvtColor(cv2.resize(im, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
            last = sm(src[-1]); px, py = int(c[0] * W / 2), int(c[1] * H / 2)
            hw, hh = int(rr[0] * W / 2 * 1.2), int(rr[1] * H / 2 * 1.6)
            tpl = last[py - hh:py + hh, px - hw:px + hw]
            offs = []
            for f in src:
                r = cv2.matchTemplate(sm(f), tpl, cv2.TM_CCOEFF_NORMED)
                _, _, _, (mx, my) = cv2.minMaxLoc(r)
                offs.append(((mx - (px - hw)) * 2, (my - (py - hh)) * 2))
            th = max(2, int(W * 0.0085))
            for i in range(n):
                k = min(len(src) - 1, i)                 # normal speed, then hold on the last frame
                f = src[k].copy(); t = v0 + i / FPS
                ox, oy = offs[k]
                u = clamp((t - a['draw']) / 0.40)
                if u > 0:
                    cen = (int(c[0] * W + ox), int(c[1] * H + oy)); ax = (int(rr[0] * W), int(rr[1] * H))
                    sweep = 380 * ease_out(u)
                    cv2.ellipse(f, (cen[0] + 2, cen[1] + 3), ax, -6, -100, -100 + sweep, (20, 12, 8), th + 2, cv2.LINE_AA)
                    cv2.ellipse(f, cen, ax, -6, -100, -100 + sweep, (60, 220, 255), th, cv2.LINE_AA)
                k2 = t - a['text_at']
                if k2 >= 0:
                    over(f, s.head[a['text']], W / 2, H * 0.13, s=ease_back(clamp(k2 / 0.30), 2.0), a=clamp(k2 / 0.08))
                yield f
        elif kind == 'push':
            r = Reader(s.raw, v0, n, W, H)
            c = a['c']
            for i in range(n):
                f = r.read(); e = ease_io(i / max(1, n - 1))
                yield zoom(f, 1 + a['z'] * e, c, (c[0] + (0.5 - c[0]) * 0.5 * e, c[1] + (0.5 - c[1]) * 0.5 * e))
            r.close()
        elif kind == 'son':
            r = Reader(s.raw, v0, n, W, H)
            for i in range(n):
                f = r.read(); t = v0 + i / FPS
                u = clamp(i / (0.28 * FPS))
                if u < 1:
                    e = ease_out(u)
                    f = zoom(f, 1.3 - 0.3 * e, (0.65, 0.35), blur=0.06 * (1 - e))
                if TEN_AT <= t < 46.20:
                    f = f.copy(); k = t - TEN_AT
                    sc = ease_back(clamp(k / 0.28), 2.2)
                    cx, cy = 0.63 * W, 0.15 * H
                    over(f, s.ten, cx, cy, s=max(0.01, sc), a=clamp(k / 0.08))
                    for j in range(10):
                        ang = j * 2 * np.pi / 10 + 0.3
                        u2 = clamp(k / 0.7)
                        d = (0.10 + 0.16 * ease_out(u2)) * W
                        star(f, int(cx + np.cos(ang) * d), int(cy + np.sin(ang) * d * 0.7),
                             H * 0.011 * (1 - u2 * 0.6), 0.9 * (1 - u2) if k > 0.05 else 0)
                yield f
            r.close()
        elif kind == 'orbit':
            x0, y0, x1, y1 = s.jbox
            cx, cy = (x0 + x1) / 2, y0 + 0.45 * (y1 - y0)
            rx, ry = 0.40 * W, 0.20 * H
            for i in range(n):
                t = v0 + i / FPS
                spin = -28 * (1 - ease_out(clamp((t - v0) / (v1 - v0))))
                items = []
                for j, (name, tag, tg, slot) in enumerate(ORBIT):
                    u = clamp((t - (tg - 0.50)) / 0.55)
                    if u <= 0: continue
                    e = ease_out(u)
                    th = np.radians(180 + (slot - 180) * e + spin)
                    rho = 0.15 + 0.85 * e
                    z = np.cos(th)
                    x = cx + rho * rx * np.sin(th)
                    y = cy + rho * ry * z + 0.006 * H * np.sin(2 * np.pi * 0.7 * t + j * 1.7) * e
                    sc = (0.72 + 0.28 * (z + 1) / 2) * (0.45 + 0.55 * e)
                    items.append((z, name, tg, x, y, sc, clamp(u / 0.35)))
                f = s.obg.copy()
                def draw(it):
                    z, name, tg, x, y, sc, al = it
                    spr, soft, shd = s.badge[name]
                    over(f, shd, x, y + 0.035 * H * sc, s=sc, a=al * 0.8)
                    k = clamp(-z)                         # the further back, the softer
                    over(f, spr, x, y, s=sc, a=al * (1 - k * 0.7))
                    if k > 0: over(f, soft, x, y, s=sc, a=al * k)
                for it in sorted(items):
                    if it[0] < 0: draw(it)
                f[:] = (f * (1 - s.omask) + s.ojar * s.omask).astype(np.uint8)   # the jar in front of the back ones
                for it in sorted(items):
                    if it[0] >= 0: draw(it)
                for z, name, tg, x, y, sc, al in items:
                    k = t - tg
                    if k < 0: continue
                    D = s.badge[name][0].shape[0] * sc; tw, th2 = s.tag[name].shape[1], s.tag[name].shape[0]
                    ty = y - D / 2 - th2 * 0.55 if z < 0 else y + D / 2 + th2 * 0.55
                    tx = min(max(x, tw / 2 + 0.02 * W), W - tw / 2 - 0.02 * W)
                    over(f, s.tag[name], tx, ty, s=ease_back(clamp(k / 0.22)), a=clamp(k / 0.08))
                yield zoom(f, 1 + 0.05 * i / n, (0.5, 0.6))

    def run(s, out_video):
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{s.W}x{s.H}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                                '-pix_fmt', 'yuv420p', out_video], stdin=subprocess.PIPE)
        total = 0
        for a0, a1 in PIECES:
            segs = sorted(x for x in SEGS if a0 <= x[0] < a1)
            plan, t = [], a0
            for v0, v1, kind, args in segs:
                if v0 > t: plan.append((t, v0, 'a', {}))
                plan.append((v0, v1, kind, args)); t = v1
            if a1 > t: plan.append((t, a1, 'a', {}))
            for v0, v1, kind, args in plan:
                n = int(round(out_time(v1) * FPS)) - int(round(out_time(v0) * FPS))
                if kind == 'a':
                    r = Reader(s.raw, v0, n, s.W, s.H)
                    gen = (r.read() for _ in range(n))
                else:
                    r, gen = None, s.frames(v0, v1, kind, args)
                k = 0
                for f in gen:
                    if k >= n: break
                    enc.stdin.write(np.ascontiguousarray(f).tobytes()); k += 1
                while k < n:                       # never short
                    enc.stdin.write(np.ascontiguousarray(f).tobytes()); k += 1
                if r: r.close()
                total += n
                print(f'{kind:8s} {v0:7.2f}-{v1:7.2f}  {n} frames', flush=True)
        enc.stdin.close(); enc.wait()
        return total

def audio(raw, out_wav):
    f, al = [], []
    for i, (a0, a1) in enumerate(PIECES):
        f.append(f"[0:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={a1-a0-0.015:.3f}:d=0.015[a{i}]")
        al.append(f'[a{i}]')
    f.append(''.join(al) + f'concat=n={len(al)}:v=0:a=1[voice]')
    fx = [('whoosh-fast', out_time(12.10) - 0.05, -9), ('zoom-in', out_time(44.62) - 0.18, -10),
          ('sparkle', out_time(TEN_AT), -8)]
    for k, b in enumerate(ORBIT):
        fx.append(('whoosh-fast', out_time(b[2] - 0.50), -17))
        fx.append((['pop', 'bubble', 'pop', 'bubble'][k], out_time(b[2]), -11))
    for v0, v1, kind, a in SEGS:
        if kind == 'label':
            fx.append(('ding', out_time(a['text_at']), -12))
    ins = ['-i', raw]
    for j, (name, t, db) in enumerate(fx):
        ins += ['-i', os.path.join(SFX, name + '.wav')]
        f.append(f'[{j+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={int(t*1000)}|{int(t*1000)}[s{j}]')
    f.append('[voice]aformat=sample_rates=48000:channel_layouts=stereo[v]')
    f.append('[v]' + ''.join(f'[s{j}]' for j in range(len(fx))) + f'amix=inputs={len(fx)+1}:normalize=0:duration=first[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(f), '-map', '[a]', out_wav], check=True)

if __name__ == '__main__':
    raw, out = sys.argv[1], sys.argv[2]
    H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
    W = H * 9 // 16
    with tempfile.TemporaryDirectory() as td:
        Film(raw, W, H).run(os.path.join(td, 'v.mp4'))
        audio(raw, os.path.join(td, 'a.wav'))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(td, 'v.mp4'), '-i', os.path.join(td, 'a.wav'),
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
