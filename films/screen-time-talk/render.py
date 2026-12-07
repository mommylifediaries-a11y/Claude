# Screen-time talk reel: edits the user's 4K two-person video in the Reel Moves style.
# Reads raw/<main>.mp4 frame by frame at full 2160x3838, adds the transitions, the B-roll
# overlays and the yellow captions, and writes out/frames.mp4 (silent) + out/events.json.
# Usage: python render.py            whole film
#        python render.py 60 70      only 60-70 s (to check a stretch)
#        python render.py still 27.5,63.6   single frames to out/still-*.jpg
import json, math, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 2160, 3838, 30
RAW = 'raw/'
MAIN = RAW + 'video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4'
SON = RAW + 'video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mov'   # watching the phone, then homework
SAFE = RAW + 'IMG_3791.MOV'                                          # Google settings -> SafeSearch
BLUR = RAW + 'IMG_3790.MOV'                                          # a blurred explicit result
YT = RAW + 'video-output-953CC135-7D9B-4444-9583-8E4F1DC87133-1.mp4'  # YouTube Family Centre -> Shorts feed limit
NFRAMES = 2925
PANEL_H = 1612  # bottom split panel, 42 % of the frame

# ---------- the edit ----------
# Transitions on the main video's own camera cuts (and on overlay edges).
# push = the screen slides to the other person (T9); land = whip landing (T10);
# crash = crash zoom (T11); burn = colour burn (T12); sil = silhouette flash (T13).
# dir +1: the new shot comes from the right (the man sits right of the woman).
TRANS = [
    (4.067, 'land', 1), (9.70, 'crash', 1), (15.60, 'land', -1), (18.50, 'crash', -1),
    (24.00, 'push', -1), (27.00, 'land', 1), (31.133, 'push', -1), (38.367, 'push', -1),
    (43.867, 'burn', 0), (52.167, 'land', 1), (57.667, 'push', 1), (62.567, 'crash', 1),
    (63.40, 'sil', 0), (66.50, 'push', 1), (69.733, 'land', -1), (73.467, 'push', 1),
    (74.30, 'sil', 0), (79.60, 'land', 1), (84.20, 'push', -1), (89.667, 'burn', 0),
]
# B-roll. full = covers the frame; split = panel rising at the bottom (E16) over the speaker.
# ss = source start, speed = playback speed, z/fx/fy = framing inside the slot.
OVER = [
    dict(kind='split', t0=20.20, t1=23.90, src=SON, ss=3.45, speed=.88, z=1.15, fx=.45, fy=.55),  # homework
    dict(kind='full', t0=27.00, t1=31.133, src=SON, ss=0.00, speed=.80),                          # watching, learning
    dict(kind='split', t0=34.00, t1=38.20, src=SON, ss=0.25, speed=.74, z=1.35, fx=.32, fy=.52),  # the video on his phone
    dict(kind='full', t0=63.40, t1=66.50, src=SAFE, ss=2.10, speed=1.0),                          # SafeSearch settings
    dict(kind='full', t0=66.50, t1=69.733, src=BLUR, ss=0.00, speed=.52),                         # a result blurred
    dict(kind='full', t0=74.30, t1=76.40, src=YT, ss=0.90, speed=2.14),                           # Family Centre, sped up
    dict(kind='full', t0=76.40, t1=79.60, src=YT, ss=5.40, speed=.58),                            # Shorts feed limit
]
# Yellow typed captions (E18): key words of what is said, not a transcript.
CAPS = [
    (0.10, 1.90, '“Mama, phone de do!”'),
    (18.10, 20.10, 'Phone = Necessity'),
    (20.20, 23.60, 'Homework. Research. Learning.'),
    (27.00, 31.00, 'A world of knowledge|at his fingertips'),
    (43.90, 47.60, 'Kids are naturally curious'),
    (57.50, 62.40, '2 tools we use'),
    (63.40, 66.40, '1. Google SafeSearch'),
    (66.50, 69.60, 'Filters explicit &|violent content'),
    (69.80, 73.00, 'Age-appropriate results'),
    (73.20, 76.30, '2. YouTube|Shorts Feed Limit'),
    (76.40, 78.60, 'Set to 3 minutes'),
    (81.40, 83.80, 'Even 0 minutes!'),
    (83.90, 87.00, 'Very easy to set up'),
    (87.10, 89.30, '& really important'),
    (89.70, 92.10, 'Comment “SAFE”'),
    (92.20, 95.80, 'I’ll DM you the|step-by-step guide'),
    (95.85, 97.40, 'Scan the QR code'),
]
PRE = {'push': 0, 'land': 0, 'crash': .2, 'burn': .2, 'sil': 0}
POST = {'push': .18, 'land': .28, 'crash': .3, 'burn': .32, 'sil': .22}

# ---------- maths ----------
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
ease = lambda k: (lambda k: 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2)(clamp(k))
easeOut = lambda k: 1 - (1 - clamp(k)) ** 3
easeIn = lambda k: clamp(k) ** 2.2

# ---------- sources ----------
def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                          '-of', 'json', path], capture_output=True, text=True).stdout
    s = json.loads(out)['streams'][0]; w, h = s['width'], s['height']
    rot = [d.get('rotation', 0) for d in s.get('side_data_list', []) if 'rotation' in d]
    return (h, w) if rot and abs(rot[0]) == 90 else (w, h)

class Reader:
    """Frames of a clip at 30 fps from ss at a given speed, cropped to cover tw x th."""
    def __init__(self, path, ss, n, speed, tw, th, z=1., fx=.5, fy=.5):
        sw, sh = probe(path)
        s = max(tw / sw, th / sh) * z
        SW, SH = int(math.ceil(sw * s / 2) * 2), int(math.ceil(sh * s / 2) * 2)
        x = int(clamp(fx * SW - tw / 2, 0, SW - tw)); y = int(clamp(fy * SH - th / 2, 0, SH - th))
        vf = f'setpts=(PTS-STARTPTS)/{speed},fps={FPS},scale={SW}:{SH}:flags=lanczos,crop={tw}:{th}:{x}:{y}'
        self.size = tw * th * 3; self.shape = (th, tw, 3); self.last = None
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path, '-vf', vf, '-frames:v', str(n + 2),
                                   '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    def read(self):
        b = self.p.stdout.read(self.size)
        if len(b) == self.size: self.last = np.frombuffer(b, np.uint8).reshape(self.shape).copy()
        return self.last
    def close(self): self.p.kill()

# ---------- effects ----------
def xform(img, z=1., rot=0., dx=0., dy=0.):
    z *= 1 + 1.8 * abs(math.radians(rot))  # keep the frame covered while it tilts
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def mix(a, b, k):
    return a if k <= 0 else b if k >= 1 else cv2.addWeighted(b, k, a, 1 - k, 0)

def smear(img, px):
    """horizontal motion blur, px long at 4K (done at quarter size: it is a blur anyway)"""
    if px < 8: return img
    sm = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    L = max(3, int(px / 4)) | 1
    b = cv2.filter2D(sm, -1, np.ones((1, L), np.float32) / L, borderType=cv2.BORDER_REPLICATE)
    return mix(img, cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR), px / 60)

def radial(img, amt):
    """zoom blur from the centre"""
    if amt < .01: return img
    w, h = W // 4, H // 4
    sm = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); acc = np.zeros_like(sm)
    for i in range(8):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), 0, 1 + amt * i / 7)
        acc += cv2.warpAffine(sm, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    return mix(img, cv2.resize((acc / 8).astype(np.uint8), (W, H)), amt / .05)

def tint(img, rgb, a, mode='screen'):
    f = img.astype(np.float32); c = np.array(rgb[::-1], np.float32)
    if mode == 'screen': o = 255 - (255 - f) * (255 - c * a) / 255
    else: o = f * (1 - a) + c * a
    return np.clip(o, 0, 255).astype(np.uint8)

GRAD = None
def burn_pre(img, k):  # k 0..1 over the last .2 s of the old shot: orange glow, then violet
    global GRAD
    if GRAD is None:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4]; d = np.hypot(xx - W / 4, yy) / (H / 4)
        GRAD = cv2.resize(np.clip(1.2 - d, 0, 1).astype(np.float32), (W, H))[..., None]
    f = img.astype(np.float32)
    if k < .5:
        a = k / .5 * .55; org = np.array([60, 150, 255], np.float32)
        o = 255 - (255 - f) * (255 - org * a * GRAD) / 255
    else:
        a = .45 + (k - .5) / .5 * .4
        g = f.mean(2, keepdims=True); vio = np.array([255, 70, 120], np.float32)  # BGR violet
        col = np.clip(g / 255 * vio * 1.25 + (g > 190) * 60, 0, 255)
        o = f * (1 - a) + col * a
    return np.clip(o, 0, 255).astype(np.uint8)

def burn_post(img, k):  # pink-white wash at the cut fading off the new shot
    if k < .25: return tint(img, (255, 214, 240), .9, 'over')
    a = .9 * (1 - easeOut((k - .25) / .75))
    return tint(img, (255, 246, 236), a, 'over')

_SESS = None
def subject_mask(img):
    """white-on-black mask of the main subject (phone in hand), U2-Net small"""
    global _SESS
    import onnxruntime as ort
    if _SESS is None: _SESS = ort.InferenceSession('tools/u2netp.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img[..., ::-1], (320, 320)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _SESS.run(None, {_SESS.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = np.clip((m - .35) / .3, 0, 1)
    return cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (W, H)), (0, 0), 3)[..., None]

def transition(kind, d, k, A, B, phase):
    """phase 'pre': only the old shot (live) is changed; 'post': A = old shot's last frame, B = new shot (live)"""
    if kind == 'push':
        e = ease(k); n = int(W * e); o = np.empty_like(B)
        if d > 0: o[:, :W - n] = A[:, n:]; o[:, W - n:] = B[:, :n]
        else: o[:, n:] = A[:, :W - n]; o[:, :n] = B[:, W - n:]
        return smear(o, 260 * math.sin(math.pi * k))
    if kind == 'land':
        e = easeOut(k); dx = d * .16 * W * (1 - e)
        o = xform(B, 1 + .12 * (1 - e) + 2 * abs(dx) / W, -d * 6 * (1 - e), dx)
        return smear(o, 420 * (1 - e) ** 1.5)
    if kind == 'crash':
        if phase == 'pre': return radial(xform(A, 1 + .6 * easeIn(k)), .16 * k)
        e = easeOut(k)
        return radial(xform(B, 1 + .7 * (1 - e), d * 4 * (1 - e)), .16 * (1 - k))
    if kind == 'burn':
        return burn_pre(A, k) if phase == 'pre' else burn_post(B, k)
    if kind == 'sil':
        return B  # drawn in the main loop (needs the overlay's mask)

# ---------- captions ----------
FONT = ImageFont.truetype('fonts/Inter-800.ttf', 118)
YEL = (255, 228, 20)
_CAP = {}
def caption_img(text, n):
    key = (text, n)
    if key in _CAP: return _CAP[key]
    if len(_CAP) > 3: _CAP.clear()  # keep memory flat: only the caption on screen now
    lines = text.split('|'); lh = 142; ph = lh * len(lines) + 120
    im = Image.new('RGBA', (W, ph), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh); used = 0
    for i, ln in enumerate(lines):
        wl = d.textlength(ln, font=FONT); x = (W - wl) / 2; y = 60 + i * lh
        part = ln[:max(0, min(len(ln), n - used))]; used += len(ln)
        if not part: continue
        ds.text((x, y + 8), part, font=FONT, fill=(0, 0, 0, 150), stroke_width=10, stroke_fill=(0, 0, 0, 150))
        d.text((x, y), part, font=FONT, fill=YEL + (255,), stroke_width=7, stroke_fill=(25, 22, 10, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im)
    a = np.asarray(sh).astype(np.float32)
    _CAP[key] = (a[..., 2::-1].copy(), a[..., 3:] / 255); return _CAP[key]

def draw_caption(img, t):
    for t0, t1, text in CAPS:
        if t0 <= t < t1:
            n = int((t - t0) * 32) + 1  # typed on, 32 letters a second
            rgb, al = caption_img(text, n)
            ph = rgb.shape[0]; y0 = int(H * .80) - ph // 2
            if text.count('|'): y0 -= 60
            reg = img[y0:y0 + ph].astype(np.float32)
            img[y0:y0 + ph] = (reg * (1 - al) + rgb * al).astype(np.uint8)
    return img

# ---------- main loop ----------
def run(f0, f1, stills=None):
    main = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(f0 / FPS), '-i', MAIN, '-frames:v', str(f1 - f0),
                             '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    enc = None
    if stills is None:
        name = 'out/frames.mp4' if (f0, f1) == (0, NFRAMES) else f'out/part-{f0}-{f1}.mp4'
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
                                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', name], stdin=subprocess.PIPE)
    readers, masks, frozen, prev = {}, {}, {}, None
    for f in range(f0, f1):
        t = f / FPS
        b = main.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        # B-roll
        for i, o in enumerate(OVER):
            if o['t0'] - 1e-6 <= t < o['t1'] - 1e-6:
                if i not in readers:
                    n = int((o['t1'] - o['t0']) * FPS) + 2; th = H if o['kind'] == 'full' else PANEL_H
                    skip = max(0., t - o['t0']) * o['speed']  # when rendering from the middle
                    readers[i] = Reader(o['src'], o['ss'] + skip, n, o['speed'], W, th, o.get('z', 1), o.get('fx', .5), o.get('fy', .5))
                fr = readers[i].read()
                if fr is None: continue
                if o['kind'] == 'full': img = fr.copy()
                else:
                    lt = t - o['t0']; p = easeOut(lt / .3) * (1 - easeIn((t - (o['t1'] - .25)) / .25))
                    top = int(H - PANEL_H * p); hh = H - top
                    if hh > 0:
                        pan = fr[:hh].astype(np.float32); al = np.clip(np.arange(hh) / 90., 0, 1)[:, None, None]
                        img[top:] = (img[top:] * (1 - al) + pan * al).astype(np.uint8)
            elif i in readers and t >= o['t1'] - 1e-6:
                readers.pop(i).close()
        plain = img
        # transitions
        for T, kind, d in TRANS:
            if T - PRE[kind] <= t < T:
                img = transition(kind, d, (t - (T - PRE[kind])) / PRE[kind], img, None, 'pre')
            elif T <= t < T + POST[kind]:
                if T not in frozen: frozen[T] = prev if prev is not None else plain
                k = (t - T) / POST[kind]
                if kind == 'sil':
                    if T not in masks: masks[T] = subject_mask(plain)
                    a = 1. if k < .4 else 1 - easeOut((k - .4) / .6)
                    img = (plain * (1 - masks[T] * a) + 255 * masks[T] * a).astype(np.uint8)
                    img = tint(img, (255, 255, 255), .25 * (1 - k), 'over')
                else:
                    img = transition(kind, d, k, frozen[T], plain, 'post')
        prev = plain
        for T in [T for T in frozen if t > T + 1]: del frozen[T]
        img = draw_caption(img, t)
        if stills is not None:
            if f in stills: cv2.imwrite(f'out/still-{f / FPS:.2f}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 90])
        else:
            enc.stdin.write(img.tobytes())
        if f % 150 == 0: print('frame', f, flush=True)
    main.kill()
    for r in readers.values(): r.close()
    if enc: enc.stdin.close(); enc.wait()
    json.dump(dict(trans=TRANS, over=[{k: v for k, v in o.items() if k != 'src'} for o in OVER], caps=CAPS), open('out/events.json', 'w'))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'still':
        ts = [float(x) for x in a[1].split(',')]; fs = sorted(int(round(x * FPS)) for x in ts)
        for fr in fs: run(max(0, fr - 12), fr + 1, {fr})   # start a little early so transitions have their previous frame
    elif a: run(int(float(a[0]) * FPS), int(float(a[1]) * FPS))
    else: run(0, NFRAMES)
