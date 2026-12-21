# Five ways to show the three points ("metabolic tests at home", "doctors decode", "personalised plan"),
# each 3.6 s on her close-up, for the user to pick. Usage: python options.py  -> out/points-options.mp4
import math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H, FPS = 1080, 1920, 30
F_SANS = '../screen-time-talk/fonts/GoogleSans-700.ttf'
F_SANS_M = '../screen-time-talk/fonts/GoogleSans-500.ttf'
F_POP = '../screen-time-talk/fonts/Poppins-800.ttf'
F_TALL = '../gritzo-spread-reel/fonts/LeagueGothic.ttf'
PURPLE = np.float32([251, 76, 124]); DEEP = np.float32([140, 30, 70]); LILAC = np.float32([255, 214, 232])
POINTS = ['Metabolic tests at home', 'Doctors decode your results', 'Your personalised plan']
SHORT = [('TEST', 'at home'), ('DECODE', 'by doctors'), ('PLAN', 'made for you')]
T_IN = [0.15, 1.25, 2.35]; DUR = 3.6

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(k): k = clamp(k); return 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
def easeOut(k): k = clamp(k); return 1 - (1 - k) ** 3
def backOut(k, c=1.7): k = clamp(k); return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

# ---------- 3D helpers ----------
def project(img, a, cx, cy, ry=0., rx=0., rz=0., z=0., sc=1., f=1600.):
    """place a flat picture (rgb float, alpha) in 3D: turned ry/rx/rz degrees, z pixels away, centre at (cx, cy)"""
    h, w = a.shape
    P = np.float32([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]]) * sc
    a1, a2, a3 = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a1), -math.sin(a1)], [0, math.sin(a1), math.cos(a1)]])
    Ry = np.array([[math.cos(a2), 0, math.sin(a2)], [0, 1, 0], [-math.sin(a2), 0, math.cos(a2)]])
    Rz = np.array([[math.cos(a3), -math.sin(a3), 0], [math.sin(a3), math.cos(a3), 0], [0, 0, 1]])
    Q = P @ (Rz @ Ry @ Rx).T; Q[:, 2] += f + z
    dst = np.float32([[cx + q[0] * f / q[2], cy + q[1] * f / q[2]] for q in Q])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)
    return M, dst

def paste(out, rgb, a, M, vis=1., shadow=0., blur=0):
    c = cv2.warpPerspective(rgb, M, (W, H), flags=cv2.INTER_LINEAR)
    al = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR) * vis
    if blur: c = cv2.blur(c, (blur, 1)); al = cv2.blur(al, (blur, 1))
    if shadow:
        sh = cv2.GaussianBlur(np.roll(al, int(W * .012), 0), (0, 0), W * .014) * shadow
        out *= (1 - sh)[..., None]
    out[:] = out * (1 - al[..., None]) + c * al[..., None]

def rounded(w, h, r):
    m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), r * 3, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255

def text_rgba(text, font, size, colour=(255, 255, 255)):
    f = ImageFont.truetype(font, size); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    im = Image.new('RGBA', (x1 - x0 + size // 2, y1 - y0 + size // 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((size // 4 - x0, size // 4 - y0), text, font=f, fill=tuple(colour) + (255,))
    arr = np.asarray(im).astype(np.float32); return arr[..., 2::-1].copy(), arr[..., 3] / 255

def soft_text(out, text, font, size, cx, cy, vis=1., colour=(255, 255, 255)):
    rgb, a = text_rgba(text, font, size, colour); h, w = a.shape
    M = np.float32([[1, 0, cx - w / 2], [0, 1, cy - h / 2], [0, 0, 1]])
    sh = cv2.GaussianBlur(a, (0, 0), W * .005)
    paste(out, np.zeros_like(rgb), np.clip(sh, 0, 1), M @ np.float32([[1, 0, 0], [0, 1, 3], [0, 0, 1]]), vis * .9)
    paste(out, rgb, a, M, vis)

# ---------- icons drawn in code (white line art) ----------
def icon(kind, s):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lw = max(3, s // 14); c = (255, 255, 255, 255)
    if kind == 0:   # test tube with liquid
        d.rounded_rectangle((s * .38, s * .12, s * .62, s * .86), s * .12, outline=c, width=lw)
        d.rounded_rectangle((s * .38 + lw, s * .52, s * .62 - lw, s * .86 - lw), s * .1, fill=(255, 170, 210, 255))
        d.line((s * .3, s * .12, s * .7, s * .12), fill=c, width=lw)
    elif kind == 1:  # heartbeat line in a circle
        d.ellipse((s * .1, s * .1, s * .9, s * .9), outline=c, width=lw)
        d.line([(s * .2, s * .52), (s * .38, s * .52), (s * .46, s * .32), (s * .55, s * .7), (s * .62, s * .52), (s * .8, s * .52)], fill=c, width=lw, joint='curve')
    else:            # plate with a leaf
        d.ellipse((s * .12, s * .2, s * .88, s * .9), outline=c, width=lw)
        d.ellipse((s * .26, s * .34, s * .74, s * .76), outline=(255, 255, 255, 160), width=max(2, lw // 2))
        d.chord((s * .36, s * .38, s * .7, s * .72), 200, 20, fill=(150, 230, 160, 255))
    arr = np.asarray(im).astype(np.float32); return arr[..., 2::-1].copy(), arr[..., 3] / 255

# ---------- option 1: 3D glass cards fan in from depth ----------
def glass_card(i):
    w, h = int(W * .46), int(W * .2); a = rounded(w, h, int(h * .22))
    g = np.linspace(0, 1, w)[None, :, None]
    rgb = (PURPLE * (1 - g) + DEEP * g) * np.ones((h, 1, 1), np.float32)
    rgb = rgb * .85 + 255 * .15
    ir, ia = icon(i, int(h * .62)); y0 = (h - ia.shape[0]) // 2; x0 = int(h * .18)
    rgb[y0:y0 + ia.shape[0], x0:x0 + ia.shape[1]] = rgb[y0:y0 + ia.shape[0], x0:x0 + ia.shape[1]] * (1 - ia[..., None]) + ir * ia[..., None]
    words = POINTS[i].split(' ', 1) if i != 2 else ['Personalised', 'plan']
    if i == 1: words = ['Doctors decode', 'your results']
    if i == 0: words = ['Metabolic tests', 'at home']
    for j, wd in enumerate(words):
        tr, ta = text_rgba(wd, F_SANS if j == 0 else F_SANS_M, int(h * (.19 if j == 0 else .16)))
        ty = int(h * (.2 if j == 0 else .52)); tx = int(h * .92)
        hh, ww = ta.shape; ww = min(ww, w - tx - 4)
        rgb[ty:ty + hh, tx:tx + ww] = rgb[ty:ty + hh, tx:tx + ww] * (1 - ta[:, :ww, None]) + tr[:, :ww] * ta[:, :ww, None]
    edge = np.clip(a - cv2.erode(a, np.ones((5, 5), np.uint8)), 0, 1)[..., None]
    rgb = rgb * (1 - edge * .6) + 255 * edge * .6
    sheen = np.clip(1 - np.abs(np.linspace(-1, 1, h))[:, None] * 2.2, 0, 1)[..., None] * .0
    return rgb + sheen, a * .96

_GC = {}
def opt_cards(out, t):
    for i, t0 in enumerate(T_IN):
        k = (t - t0) / .55
        if k <= 0: continue
        if i not in _GC: _GC[i] = glass_card(i)
        rgb, a = _GC[i]; e = easeOut(k); b = backOut(k, 1.2)
        float_y = math.sin((t - t0) * 2.2 + i) * 6
        cx = W * .30 + (1 - e) * W * -.15; cy = H * (.17 + .085 * i) + float_y
        M, _ = project(rgb.astype(np.float32), a, cx, cy, ry=32 - 10 * b + 4 * math.sin(t * 1.3 + i), rx=-6,
                       z=(1 - e) * 2600, sc=1.)
        paste(out, rgb.astype(np.float32), a, M, clamp(k * 2.5), shadow=.45)

# ---------- option 2: chunky 3D numbers flip up ----------
def extruded(text, size, face=(255, 255, 255), side=DEEP, depth=None):
    tr, ta = text_rgba(text, F_POP, size); depth = depth or int(size * .09)
    h, w = ta.shape; pad = depth + 4
    rgb = np.zeros((h + pad, w + pad, 3), np.float32); a = np.zeros((h + pad, w + pad), np.float32)
    for d in range(depth, 0, -1):           # side layers going back down-right, darker further back
        sh = side * (.55 + .45 * (1 - d / depth))
        sl = (slice(d, d + h), slice(d, d + w))
        rgb[sl] = rgb[sl] * (1 - ta[..., None]) + sh * ta[..., None]; a[sl] = np.maximum(a[sl], ta)
    g = np.linspace(0, 1, h)[:, None, None]
    facec = np.float32(face)[None, None] * (1 - g * .12) + PURPLE * g * .12
    rgb[:h, :w] = rgb[:h, :w] * (1 - ta[..., None]) + facec * ta[..., None]; a[:h, :w] = np.maximum(a[:h, :w], ta)
    return rgb, a

_NUM = {}
def opt_numbers(out, t):
    i = max([j for j, t0 in enumerate(T_IN) if t >= t0] or [-1])
    if i < 0: return
    k = (t - T_IN[i]) / .5; kout = clamp((t - (T_IN[i + 1] - .2)) / .2) if i < 2 else 0
    if i not in _NUM:
        _NUM[i] = (extruded(str(i + 1), int(W * .34), face=(255, 255, 255), side=PURPLE * .8),
                   text_rgba(['Metabolic tests', 'Doctors decode', 'Personalised'][i], F_SANS, int(W * .062)),
                   text_rgba(['at home', 'your results', 'plan for you'][i], F_SANS_M, int(W * .05)))
    (nr, na), (l1r, l1a), (l2r, l2a) = _NUM[i]
    rx = -90 * (1 - backOut(k, 1.4)) - 90 * kout          # stands up from flat, hinged on its base; falls back as the next comes
    M, _ = project(nr, na, W * .2, H * .30, rx=rx, ry=18, z=0)
    paste(out, nr, na, M, clamp(k * 3) * (1 - kout), shadow=.5)
    for j, (r, a) in enumerate([(l1r, l1a), (l2r, l2a)]):
        kk = clamp((t - T_IN[i] - .15 - .1 * j) / .35)
        M, _ = project(r, a, W * .36 + a.shape[1] / 2 + (1 - easeOut(kk)) * 60, H * (.27 + .05 * j), ry=0)
        paste(out, r, a, M, kk * (1 - kout))

# ---------- option 3: journey path drawn in 3D ----------
def opt_path(out, t):
    # a glowing purple line on a tilted plane across the wall, three stops pop up as it reaches them
    layer = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    pts = [(.12, .34), (.30, .22), (.12, .12)]
    stops = [(W * x, H * y) for x, y in pts]
    prog = clamp((t - .05) / 2.6)        # 0..1 along the path
    seg = [(stops[0], stops[1]), (stops[1], stops[2])]
    total = prog * 2
    canvas = np.zeros((H, W), np.uint8)
    curve = []
    for s_i, (p0, p1) in enumerate(seg):
        for u in np.linspace(0, 1, 40):
            if s_i + u > total: break
            mx = (p0[0] + p1[0]) / 2 + (W * .14 if s_i == 0 else W * .14); my = (p0[1] + p1[1]) / 2
            x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * mx + u * u * p1[0]; y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * my + u * u * p1[1]
            curve.append((int(x), int(y)))
    if len(curve) > 1:
        cv2.polylines(canvas, [np.int32(curve)], False, 255, int(W * .012), cv2.LINE_AA)
        glow = cv2.GaussianBlur(canvas.astype(np.float32) / 255, (0, 0), W * .012)
        line = canvas.astype(np.float32) / 255
        a = np.clip(line + glow * .9, 0, 1)
        col = PURPLE[None, None] * (1 - line[..., None]) + LILAC[None, None] * line[..., None]
        out[:] = out * (1 - a[..., None]) + col * a[..., None]
        head = curve[-1]
        cv2.circle(out, head, int(W * .014), (255, 255, 255), -1, cv2.LINE_AA)
    for i, (sx, sy) in enumerate(stops):
        k = (prog * 2 - i) / .25
        if k <= 0: continue
        r = int(W * .055 * backOut(k, 2.0))
        if r <= 0: continue
        disc = np.zeros((H, W), np.float32); cv2.circle(disc, (int(sx), int(sy)), r, 1., -1, cv2.LINE_AA)
        sh = cv2.GaussianBlur(np.roll(disc, 10, 0), (0, 0), 14) * .5; out *= (1 - sh)[..., None]
        out[:] = out * (1 - disc[..., None]) + PURPLE * disc[..., None]
        if r * 1.3 >= 40:
            ir, ia = icon(i, int(r * 1.3)); h, w = ia.shape
            M = np.float32([[1, 0, sx - w / 2], [0, 1, sy - h / 2], [0, 0, 1]]); paste(out, ir, ia, M)
        lab = [['Test', 'at home'], ['Doctor', 'review'], ['Your', 'plan']][i]
        kk = clamp((k - .6) / 1.5)
        soft_text(out, lab[0], F_SANS, int(W * .05), sx + W * .2, sy - W * .025, kk)
        soft_text(out, lab[1], F_SANS_M, int(W * .038), sx + W * .2, sy + W * .035, kk)

# ---------- option 4: phone notification banners ----------
def banner(i, w):
    h = int(w * .2); a = rounded(w, h, int(h * .3))
    rgb = np.full((h, w, 3), 245, np.float32)
    ic = rounded(int(h * .56), int(h * .56), int(h * .14)); s = ic.shape[0]; y0 = (h - s) // 2; x0 = int(h * .2)
    rgb[y0:y0 + s, x0:x0 + s] = rgb[y0:y0 + s, x0:x0 + s] * (1 - ic[..., None]) + PURPLE * ic[..., None]
    ir, ia = icon(i, int(s * .8)); yy, xx = y0 + (s - ia.shape[0]) // 2, x0 + (s - ia.shape[1]) // 2
    rgb[yy:yy + ia.shape[0], xx:xx + ia.shape[1]] = rgb[yy:yy + ia.shape[0], xx:xx + ia.shape[1]] * (1 - ia[..., None]) + ir * ia[..., None]
    rows = [('SugarFit', F_SANS, .17, (30, 30, 30)), (['Metabolic test booked  \u2713', 'Your report is reviewed  \u2713', 'Your plan is ready  \u2713'][i], F_SANS, .2, (20, 20, 20)),
            (['Sample collection at home, 7 AM', 'Doctor has decoded your results', 'Nutrition + fitness, made for you'][i], F_SANS_M, .16, (90, 90, 90))]
    ty = int(h * .14)
    for txt, fnt, sz, col in rows:
        tr, ta = text_rgba(txt, fnt, int(h * sz), col); hh, ww = ta.shape; ww = min(ww, w - int(h * 1.0) - 10); hh = min(hh, h - ty)
        tx = int(h * .92)
        rgb[ty:ty + hh, tx:tx + ww] = rgb[ty:ty + hh, tx:tx + ww] * (1 - ta[:hh, :ww, None]) + tr[:hh, :ww] * ta[:hh, :ww, None]
        ty += int(h * sz * 1.32)
    tr, ta = text_rgba('now', F_SANS_M, int(h * .14), (120, 120, 120)); hh, ww = ta.shape
    rgb[int(h * .12):int(h * .12) + hh, w - ww - int(h * .2):w - int(h * .2)] = rgb[int(h * .12):int(h * .12) + hh, w - ww - int(h * .2):w - int(h * .2)] * (1 - ta[..., None]) + tr * ta[..., None]
    return rgb, a

_BN = {}
def opt_banners(out, t):
    w = int(W * .84)
    for i, t0 in enumerate(T_IN):
        k = (t - t0) / .45
        if k <= 0: continue
        if i not in _BN: _BN[i] = banner(i, w)
        rgb, a = _BN[i]
        n_after = sum(1 for t1 in T_IN[i + 1:] if t >= t1)   # each new one pushes the older ones down
        push = sum(easeOut((t - t1) / .35) for t1 in T_IN[i + 1:] if t >= t1)
        y = H * .14 + a.shape[0] / 2 - (1 - backOut(k, 1.1)) * H * .14 + push * (a.shape[0] + W * .025)
        sc = 1 - .04 * push
        frosted = cv2.GaussianBlur(out, (0, 0), 18)
        M = np.float32([[sc, 0, W / 2 - a.shape[1] * sc / 2], [0, sc, y - a.shape[0] * sc / 2], [0, 0, 1]])
        al = cv2.warpPerspective(a, M, (W, H)) * clamp(k * 3)
        out[:] = out * (1 - al[..., None] * .5) + frosted * al[..., None] * .5
        paste(out, rgb, a * .93, M, clamp(k * 3), shadow=.35)

# ---------- option 5: big 3D words behind her head ----------
_SESS = None
def person_mask(img):
    global _SESS
    import onnxruntime as ort
    if _SESS is None: _SESS = ort.InferenceSession('../screen-time-talk/tools/u2netp.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img[..., ::-1], (320, 320)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _SESS.run(None, {_SESS.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = np.clip((m - .3) / .3, 0, 1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 2)[..., None]

_BW = {}
def opt_behind(out, t, base):
    i = max([j for j, t0 in enumerate(T_IN) if t >= t0] or [-1])
    if i < 0: return
    k = (t - T_IN[i]) / .45; kout = clamp((t - (T_IN[i + 1] - .18)) / .18) if i < 2 else 0
    if i not in _BW:
        big = extruded(SHORT[i][0], int(W * .36), face=(255, 255, 255), side=PURPLE * .85, depth=int(W * .022))
        tall = text_rgba(SHORT[i][0], F_TALL, int(W * .5)); _BW[i] = (big, text_rgba(SHORT[i][1], F_SANS, int(W * .06)))
    (br, ba), (sr, sa) = _BW[i]
    sc = min(1., W * .94 / ba.shape[1])
    M, _ = project(br, ba, W / 2, H * .25 + (1 - easeOut(k)) * H * .06, rx=70 * (1 - backOut(k, 1.3)) - 70 * kout, sc=sc)
    layer = out.copy(); paste(layer, br, ba, M, clamp(k * 3) * (1 - kout), shadow=.35)
    m = person_mask(base)                      # she stays in front of the word
    out[:] = layer * (1 - m) + out * m
    kk = clamp((t - T_IN[i] - .2) / .3)
    soft_text(out, SHORT[i][1], F_SANS, int(W * .06), W * .72, H * .43, kk * (1 - kout))

OPTIONS = [('1  3D glass cards', opt_cards), ('2  3D numbers flip up', opt_numbers), ('3  Journey path', opt_path),
           ('4  Phone notifications', opt_banners), ('5  Big 3D words behind her', opt_behind)]

def label(out, text):
    soft_text(out, 'Option ' + text, F_SANS, int(W * .045), W / 2, H * .92, 1.)

def main():
    os.makedirs('out', exist_ok=True)
    src = 'raw/couple-1080p.mp4'; ss = 57.4
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-t', str(DUR), '-i', src, '-vf', f'scale={W}:-2,crop={W}:{H},fps={FPS}',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    frames = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'out/points-video.mp4'], stdin=subprocess.PIPE)
    only = [int(x) for x in sys.argv[1:]]
    for n, (name, fn) in enumerate(OPTIONS):
        if only and n + 1 not in only: continue
        for f_i, fr in enumerate(frames):
            t = f_i / FPS; base = fr.copy(); o = fr.astype(np.float32)
            if fn is opt_behind: fn(o, t, base)
            else: fn(o, t)
            label(o, name)
            img = np.clip(o, 0, 255).astype(np.uint8); wr.stdin.write(img.tobytes())
            if f_i in (int(1.0 * FPS), int(3.0 * FPS)): cv2.imwrite(f'out/opt{n + 1}-{f_i}.jpg', img)
        print('done', name, flush=True)
    wr.stdin.close(); wr.wait()
    # her voice under each option
    n = len(only) if only else len(OPTIONS)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'out/points-video.mp4', '-ss', str(ss), '-t', str(DUR), '-i', src,
                    '-filter_complex', f'[1:a]aloop=loop={n - 1}:size={int(DUR * 48000)}[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
                    '-shortest', 'out/points-options.mp4'])
    print('wrote out/points-options.mp4')

if __name__ == '__main__': main()
