"""Gritzo chocolate hazelnut spread reel: the cut, the B-roll and the effects, rendered frame by frame.
Raw video: the user's Google Drive file 1LA-nTiCznuhZBf-r8Zd5Seh-twLkpJBB (2158x3840, 133 s), not in the repo (415 MB).
All times are seconds of the raw video ("voice time"); the film is the voice pieces below, joined.

Usage:  ~/.venv-reel/bin/python render.py RAW.mp4 OUT.mp4 [height]      (960 = low-res preview, 3840 = 4K)
Needs assets/bowls/* from bowls_prep.py."""
import sys, os, json, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, '..', '..', 'my-styles', 'reel-moves', 'sfx', 'sounds')
FPS = 30

# Voice kept; everything between is silence and is cut.
PIECES = [(0.00, 8.22), (10.78, 23.05), (25.50, 28.75), (30.58, 42.55), (44.62, 47.50), (49.28, 64.85), (65.05, 102.55)]

# Picture over the voice, where it is not the same moment of the raw video. (from, to, kind, args)
SEGS = [
 (5.30, 8.22, 'clip', dict(src=(8.23, 10.80))),            # kaafi brands check kiye, ingredient list compare kari -> phone (online)
 (12.10, 12.40, 'jarzoom', {}),                            # "Gritzo..." -> zoom into the jar in her hand
 (12.40, 14.00, 'product', dict(src=(108.00, 109.60))),   # ... the table jar comes out of it
 (19.25, 23.05, 'bowls', {}),                              # real chocolate, hazelnut, badaam, gud -> bowls drop in one by one
 (30.58, 32.85, 'label', dict(src=(28.83, 29.70), c=(0.40, 0.60), z=0.38)),   # palm oil -> finger on NO PALM OIL, push in
 (32.85, 34.20, 'label', dict(src=(29.80, 30.68), c=(0.55, 0.45), z=0.25)),   # preservatives -> No Preservatives, push in
 (14.00, 15.48, 'clip', dict(src=(118.43, 119.91))),       # iske ingredients dekh kar -> finger over the front label
 (35.37, 36.57, 'clip', dict(src=(102.90, 104.10))),       # taste ka hai -> scoop
 (44.62, 47.50, 'son', {}),                                # zoom punch into Udveer's close-up, "10/10"
 (50.60, 52.55, 'clip', dict(src=(113.05, 115.00))),       # why Udveer gave it a 10 on 10 -> he dips a finger in the jar and licks it
 (54.70, 56.00, 'clip', dict(src=(130.00, 131.30))),       # so creamy -> spoon drip
 (56.00, 56.90, 'clip', dict(src=(126.75, 127.65))),       # chocolatey -> she tastes, eyes closed
                                                           # definitely mom approved -> her own take: eats and smiles (in sync)
 (66.95, 68.45, 'clip', dict(src=(105.85, 107.35))),       # milk, this chocolate spread -> stirring it into milk
 (72.00, 74.50, 'clip', dict(src=(115.95, 118.40))),       # bachhe ... khushi se khaa -> Udveer eating bread
 (74.50, 75.53, 'clip', dict(src=(110.90, 111.93))),       # pee lete hain -> spread dripping into the milk
]

# A back bowl only comes in after the front bowl in front of it (its cut-out has that bowl taken away).
BOWLS = [  # name, tag, start of the drop, tag pops in (on the spoken word), back/front, tag above/below
 ('chocolate', 'Real Chocolate', 19.72, 20.02, 'front', 'below'),
 ('almond', 'Almonds', 20.12, 21.12, 'front', 'below'),
 ('hazelnut', 'Hazelnuts', 20.47, 20.80, 'back', 'above'),
 ('gud', 'Gud (Jaggery)', 22.25, 22.55, 'back', 'above'),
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
        s.tag = {n: pill(t, H) for n, t, *_ in BOWLS}
        s.ten = ten_sprite(H)
        b = os.path.join(HERE, 'assets', 'bowls')
        box = json.load(open(os.path.join(b, 'boxes.json')))
        sw, shh = box['size']
        s.bsx, s.bsy = W / sw, H / shh
        rs = lambda im: cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
        s.plate = rs(cv2.imread(os.path.join(b, 'plate.png')))
        s.jar = rs(cv2.imread(os.path.join(b, 'jar_mask.png'), 0)).astype(np.float32)[..., None] / 255
        s.bowl = {n: rs(cv2.imread(os.path.join(b, n + '.png'), cv2.IMREAD_UNCHANGED)) for n, *_ in BOWLS}
        s.box = {n: [v * (s.bsx if i % 2 == 0 else s.bsy) for i, v in enumerate(box['bowls'][n])] for n, *_ in BOWLS}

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
            c = a['c']
            for i in range(n):
                f = src[min(len(src) - 1, i)]           # normal speed, then hold on the last frame
                e = ease_io(i / max(1, n - 1))
                yield zoom(f, 1 + a['z'] * e, c, (c[0] + (0.5 - c[0]) * 0.3 * e, c[1] + (0.5 - c[1]) * 0.3 * e))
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
        elif kind == 'bowls':
            for i in range(n):
                t = v0 + i / FPS
                f = s.plate.copy()
                def put(name, start, layer):
                    if t < start: return
                    u = clamp((t - start) / 0.35)
                    x0, y0, x1, y1 = s.box[name]
                    ax, ay = (x0 + x1) / 2, y1
                    if layer == 'front':           # drops in from above with a little bounce
                        sc = 0.8 + 0.2 * ease_back(u)
                        dy = -0.10 * H * (1 - ease_out(u))
                    else:                          # rises from behind the front bowl, kept inside its own place,
                        sc = 1.0                   # so its cut edge never shows
                        dy = 0.05 * H * (1 - ease_back(u, 1.2))
                    M = np.float32([[sc, 0, ax - sc * ax], [0, sc, ay - sc * ay + dy]])
                    spr = cv2.warpAffine(s.bowl[name], M, (W, H), flags=cv2.INTER_LINEAR)
                    al = spr[..., 3:4].astype(np.float32) / 255 * clamp(u / 0.3)
                    if layer == 'back':
                        al *= s.bowl[name][..., 3:4].astype(np.float32) / 255
                    f[:] = (f * (1 - al) + spr[..., :3] * al).astype(np.uint8)
                for name, _, st, _, layer, _ in BOWLS:
                    if layer == 'back': put(name, st, layer)
                f[:] = (f * (1 - s.jar) + s.plate * s.jar).astype(np.uint8)   # the jar stands in front of the back bowls
                for name, _, st, _, layer, _ in BOWLS:
                    if layer == 'front': put(name, st, layer)
                for name, _, _, tg, layer, pos in BOWLS:
                    k = t - tg
                    if k < 0: continue
                    x0, y0, x1, y1 = s.box[name]
                    th = s.tag[name].shape[0]
                    cy = y0 - th * 0.75 if pos == 'above' else y1 + th * 0.75
                    cx = min(max((x0 + x1) / 2, s.tag[name].shape[1] / 2 + 0.03 * W), W - s.tag[name].shape[1] / 2 - 0.03 * W)
                    over(f, s.tag[name], cx, cy, s=ease_back(clamp(k / 0.22)), a=clamp(k / 0.08))
                yield zoom(f, 1 + 0.05 * i / n, (0.48, 0.62))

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
    for k, b in enumerate(BOWLS):
        fx.append((['pop', 'bubble', 'pop', 'bubble'][k], out_time(b[3]), -11))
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
