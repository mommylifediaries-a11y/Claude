"""Santa Land reel: voice-over edit with cut-out moves (Reel Moves T24, T25, E39, E36/E35, E37, E43).
Raw clips: the user's Drive folder (see README), downloaded into RAW. Cut-outs (rembg birefnet) in CUT.
Usage: python edit.py [preview]   -> writes OUT/video.mp4 (no sound)
"""
import os, sys, subprocess, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.environ.get('S', '/tmp/claude-0/s/682109485492/scratchpad')
RAW, CUT, OUT = f'{S}/raw', f'{S}/cut', f'{S}/out'
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = f'{HERE}/../fonts'
AIRIA = f'{HERE}/../../airia-3d-letters/closeup/airia-closeup-option-1.mp4'
W, H, FPS = 1080, 1920, 25
PREVIEW = 'preview' in sys.argv
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- edit list
# (reel start, source, in-point s, speed). A shot runs until the next one starts; short clips freeze on their last frame.
EDL = [
    (0.00, '686A1245.mp4', 0.5, 1), (0.45, '686A1039.mp4', 0.3, 1), (0.91, '686A1053.mp4', 0.3, 1), (1.36, '686A1026.mp4', 0.3, 1),
    (1.82, AIRIA, 0.0, 1),                                   # "our adventure starts right here at Aria Mall"
    (4.60, '686A1042.mp4', 0.2, 1),                          # "First stop, London"
    (6.20, '686A1066.mp4', 0.0, 1),                          # "we are taking a bus to London"
    (8.10, 'video-output-97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4', 0.0, 1),   # inside the bus
    (10.00, '686A1071.mp4', 0.0, 1),                         # Santa driving; toy factory rises in at 12.3
    (12.70, '686A1035.mp4', 0.2, 1),                         # "Santa's toy factory"
    (14.00, '686A1036.mp4', 0.2, 1), (15.00, '686A1030.mp4', 0.3, 1),
    (15.90, '686A1031.mp4', 0.6, 1),                         # boy amazed -> cut-out on white at 16.5
    (16.50, '686A1033.mp4', -0.4, 1),                        # (starts 0.4 s "early": hidden behind the white)
    (18.20, '686A1034.mp4', 0.0, 1), (19.40, '686A1080.mp4', 1.5, 1),
    (21.60, '686A1081.mp4', 0.2, 1),                         # donut factory sign flies in 21.2
    (22.90, 'video-output-9B66CAB0-50B4-4689-86EF-F54C3D81D0BC-1.mp4', 2.4, 1),
    (24.90, 'video-output-0F1B524E-E140-4698-AC11-92CF114DE20F-1.mp4', 0.5, 1),
    (26.40, '686A1016.mp4', 0.0, 1), (27.30, '686A1023.mp4', 0.0, 1), (28.20, '686A1022.mp4', 0.5, 1),
    (29.80, 'still:booth.png', 0, 1),                        # phone booth grows in 29.4
    (30.10, '686A1094.mp4', 0.3, 1), (33.60, 'IMG_4174.MOV', 0.5, 1),
    (36.60, '686A1048.mp4', 0.2, 1), (37.40, '686A1049.mp4', 0.2, 1), (38.20, '686A1054.mp4', 0.6, 1),
    (39.40, '686A1108.mp4', 0.3, 1),                         # Santa drops in 39.0
    (41.30, '686A1115.mp4', 0.5, 1), (42.30, '686A1097.mp4', 0.0, 1), (43.20, '686A1102.mp4', 0.5, 1),
    (44.60, '686A1088.mp4', 0.3, 1), (45.80, '686A1090.mp4', 1.0, 1), (47.60, '686A1076.mp4', 0.5, 1),
    (48.80, '686A1077.mp4', 0.3, 1), (49.90, '686A1064.mp4', 0.0, 1), (51.50, '686A1109.mp4', 0.3, 1),
    (53.00, '686A1096.mp4', 0.0, 1),                         # polaroid freeze 54.2
    (56.00, '686A1112.mp4', 0.5, 1), (58.30, '686A1122.mp4', 2.0, 1), (60.60, '686A1110.mp4', 2.0, 1),
    (63.40, '686A1123.mp4', 0.0, .5),                        # end card
]
END = 69.0

# cut-out moves: (t0, t1, cut-out file, kind)
MOVES = [(12.30, 12.70, 'toy_cut.png', 'rise'), (21.20, 21.60, 'donut_cut.png', 'fly'),
         (29.40, 29.80, 'booth_birefnet-general.png', 'grow'), (39.00, 39.40, 'santa_cut.png', 'drop')]
BOY = (16.50, 17.10)          # T24 person on white
POLA = (54.20, 56.00)         # E39 polaroid freeze
FLASH = [(4.60, .9), (1.82, .5), (8.10, .5), (56.0, .6)]
LEAK = [(6.20, .5), (24.90, .5), (41.30, .5), (47.60, .5), (60.60, .6)]
# titles: (t0, t1, script word (gold), bold words (white), y)
TITLES = [(4.75, 6.15, 'First stop', 'LONDON', 380), (32.10, 35.40, 'calling', 'SANTA', 360),
          (39.50, 41.20, 'meet', 'SANTA', 330)]

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def back(x, s=1.4):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

# ---------------------------------------------------------------- sources
class Shot:
    def __init__(self, i):
        self.t0, self.src, self.tin, self.speed = EDL[i]
        self.t1 = EDL[i + 1][0] if i + 1 < len(EDL) else END
        self.n = int(round((self.t1 - self.t0) * FPS)) + 2
        self.frames = None
    def load(self):
        if self.src.startswith('still:'):
            im = cv2.imread(f'{CUT}/{self.src[6:]}'); self.frames = [im]; return
        path = self.src if self.src.startswith('/') else f'{RAW}/{self.src}'
        pre = max(0, -self.tin); tin = max(0, self.tin)
        vf = f'setpts={1/self.speed}*PTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tin), '-i', path, '-an', '-vf', vf, '-frames:v', str(self.n),
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
        a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
        fr = list(a); fr = [fr[0]] * int(round(pre * FPS)) + fr
        self.frames = fr
    def get(self, t):
        if self.frames is None: self.load()
        k = int(round((t - self.t0) * FPS)); return self.frames[min(max(k, 0), len(self.frames) - 1)].copy()
    def free(self): self.frames = None

SHOTS = [Shot(i) for i in range(len(EDL))]
def shot_at(t):
    for s in SHOTS:
        if s.t0 <= t < s.t1: return s
    return SHOTS[-1]

def rgba(name):
    a = cv2.imread(f'{CUT}/{name}', cv2.IMREAD_UNCHANGED); return a[:, :, :3].astype(np.float32), a[:, :, 3:].astype(np.float32) / 255
CUTS = {m[2]: rgba(m[2]) for m in MOVES}
boy_c, boy_a = rgba('boy_cut.png')
n, lab = cv2.connectedComponents((boy_a[:, :, 0] > .5).astype(np.uint8))      # keep only the boy (largest piece on the right half)
best = max(range(1, n), key=lambda k: ((lab == k) & (np.arange(W)[None] > W * .45)).sum())
boy_a = boy_a * cv2.GaussianBlur((lab == best).astype(np.float32), (0, 0), 2)[:, :, None]
_y, _x = np.where(boy_a[:, :, 0] > .5); BOY_X, BOY_Y = float(_x.mean()), float(_y.max()); BOY_S = 1.0
boy_bg = cv2.imread(f'{CUT}/boy.png').astype(np.float32)
pol_c, pol_a = rgba('bench_cut.png'); pol_bg = cv2.imread(f'{CUT}/bench.png').astype(np.float32)

def over(base, c, a, M=None, shadow=True):
    """base float32; c,a full-frame cut-out; M optional 2x3 affine."""
    if M is not None:
        c = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR); a = cv2.warpAffine(a, M, (W, H))[:, :, None] if a.ndim == 3 else cv2.warpAffine(a, M, (W, H))[:, :, None]
    if a.ndim == 2: a = a[:, :, None]
    if shadow:
        sh = cv2.GaussianBlur(a[:, :, 0], (0, 0), 18); sh = np.roll(sh, 14, 0)[:, :, None] * .35
        base = base * (1 - sh)
    return base * (1 - a) + c * a

# ---------------------------------------------------------------- text
def font(name, size): return ImageFont.truetype(f'{FONTS}/{name}', size)
F_SCRIPT, F_BOLD = 'GreatVibes-Regular.ttf', 'GoogleSans-700.ttf'
GOLD = (245, 210, 122)
_tcache = {}
def text_layer(lines):
    """lines: [(text, fontfile, size, colour, y_center, dy, alpha)] -> RGBA float (H,W,4)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for tx, f, sz, col, y, dy, al in lines:
        if al <= 0: continue
        fo = font(f, sz); bb = d.textbbox((0, 0), tx, font=fo); x = (W - (bb[2] - bb[0])) / 2 - bb[0]
        d.text((x, y + dy - (bb[3] + bb[1]) / 2), tx, font=fo, fill=col + (int(255 * al),))
    a = np.asarray(im).astype(np.float32) / 255
    # soft letter shadow only (no box, no patch)
    sh = cv2.GaussianBlur(a[:, :, 3], (0, 0), 6); sh = np.roll(np.roll(sh, 4, 0), 2, 1) * .45
    return a, sh

def put_text(fr, lines):
    a, sh = text_layer(lines)
    fr = fr * (1 - sh[:, :, None])
    al = a[:, :, 3:]; return fr * (1 - al) + a[:, :, 2::-1] * 255 * al

def title_lines(t, t0, t1, scr, bold, y):
    lines = []
    for k, (tx, f, sz, col, yy) in enumerate([(scr, F_SCRIPT, 120, GOLD, y), (bold, F_BOLD, 112 if len(bold) < 10 else 96, (255, 255, 255), y + 105)]):
        u = (t - t0 - .12 * k) / .3; al = min(ease(u), 1) * min(1, max(0, (t1 - t) / .25))
        lines.append((tx, f, sz, col, yy, 50 * (1 - ease(u)), al))
    return lines

# ---------------------------------------------------------------- snow
rng = np.random.default_rng(3); NS = 90
snow = dict(x=rng.uniform(0, W, NS), y=rng.uniform(-H, H, NS), r=rng.uniform(2, 7, NS), v=rng.uniform(60, 170, NS), ph=rng.uniform(0, 6, NS))
def add_snow(fr, t, amt):
    if amt <= 0: return fr
    L = np.zeros((H, W), np.float32)
    ys = (snow['y'] + snow['v'] * t) % (H + 40) - 20; xs = snow['x'] + 25 * np.sin(t * .8 + snow['ph'])
    for x, y, r in zip(xs, ys, snow['r']): cv2.circle(L, (int(x), int(y)), int(r), 1, -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 1.6) * .8 * amt
    return fr * (1 - L[:, :, None]) + 255 * L[:, :, None]

def leak(fr, u):
    """warm light leak sweeping across, u in 0..1"""
    g = np.exp(-((np.arange(W)[None] - (-300 + 1700 * u)) ** 2 / (2 * 260 ** 2) + (np.arange(H)[:, None] - 700) ** 2 / (2 * 900 ** 2)))
    g = (g * math.sin(math.pi * u))[:, :, None].astype(np.float32)
    col = np.array([90, 170, 255], np.float32)        # BGR warm orange-gold
    return 255 - (255 - fr) * (1 - g * col / 255 * .9)  # screen blend

# ---------------------------------------------------------------- frame
def frame(i):
    t = i / FPS
    s = shot_at(t)
    for o in SHOTS:                                         # free old shots
        if o.t1 < t - 1 and o.frames is not None: o.free()
    fr = s.get(t).astype(np.float32)
    # cut-out moves: previous shot continues underneath, cut-out enters, then hard cut to the shot it came from
    for t0, t1, name, kind in MOVES:
        if t0 <= t < t1:
            c, a = CUTS[name]; u = (t - t0) / (t1 - t0)
            if kind == 'rise': M = np.float32([[1, 0, 0], [0, 1, H * (1 - back(u, 1.1))]])
            elif kind == 'drop': M = np.float32([[1, 0, 0], [0, 1, -H * (1 - back(u, 1.2))]])
            elif kind == 'fly':
                k = .4 + .6 * back(u, 1.3); M = cv2.getRotationMatrix2D((W / 2, H * .3), 25 * (1 - ease(u)), k); M[0, 2] += W * (1 - ease(u)) * .8
            else:  # grow + tilt
                k = .15 + .85 * back(u, 1.2); M = cv2.getRotationMatrix2D((W / 2, H / 2), -14 * (1 - ease(u)), k)
            fr = over(fr, c, a, M)
    # T24 boy stays, world goes white, next shot appears behind him
    if BOY[0] <= t < BOY[1]:
        u = (t - BOY[0]) / (BOY[1] - BOY[0])
        w = min(1, u / .2)                                                    # 0..0.2: freeze -> white
        bg = boy_bg * (1 - w) + 255 * w
        if u > .6: k = ease((u - .6) / .4); bg = bg * (1 - k) + fr * k        # next shot shows through
        sc = (1 + .8 * ease(u / .2)) * (1 + .06 * ease(u / .6)) * (1 + .5 * ease((u - .7) / .3))
        M = cv2.getRotationMatrix2D((BOY_X, BOY_Y), 0, sc)
        M[0, 2] += (W / 2 - BOY_X) * ease(u / .2); M[1, 2] += (H + 70 - BOY_Y) * ease(u / .2)
        out = over(bg, boy_c, boy_a, M, shadow=False)
        if u > .7: k = ease((u - .7) / .2); out = out * (1 - k) + fr * k
        fr = out
    # E39 polaroid freeze
    if POLA[0] <= t < POLA[1]:
        u = t - POLA[0]
        gray = cv2.cvtColor(pol_bg.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None].repeat(3, 2)
        ys, xs = np.where(pol_a[:, :, 0] > .5); x0, x1, y0, y1 = xs.min() - 60, xs.max() + 60, ys.min() - 60, ys.max() + 60
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
        card = np.full((y1 - y0 + 60 + 150, x1 - x0 + 60, 3), 250, np.float32)       # white border, thicker at the bottom
        card[30:30 + y1 - y0, 30:30 + x1 - x0] = pol_bg[y0:y1, x0:x1]
        ca = np.ones(card.shape[:2], np.float32)
        big = np.zeros((H, W, 3), np.float32); bga = np.zeros((H, W), np.float32)
        cy, cx = (y0 + y1) / 2 + 40, (x0 + x1) / 2
        k = min(1, 0.85 * min(W * .86 / card.shape[1], H * .7 / card.shape[0]))
        ang = -6 * ease(u / .35); sc = k * (1.08 - .08 * ease(u / .35))
        M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), ang, sc); M[0, 2] += W / 2 - card.shape[1] / 2; M[1, 2] += cy - card.shape[0] / 2
        big = cv2.warpAffine(card, M, (W, H)); bga = cv2.warpAffine(ca, M, (W, H))[:, :, None]
        fr = over(gray, big, bga, None, shadow=True)
        if u < .12: fr = fr + (255 - fr) * (1 - u / .12)                              # flash
    for t0, d in FLASH:
        if t0 <= t < t0 + d: fr = fr + (255 - fr) * (.85 * math.exp(-(t - t0) / (d / 4)))
    for t0, d in LEAK:
        if t0 - d / 2 <= t < t0 + d / 2: fr = leak(fr, (t - t0 + d / 2) / d)
    # titles
    lines = []
    for t0, t1, scr, bold, y in TITLES:
        if t0 <= t < t1: lines += title_lines(t, t0, t1, scr, bold, y)
    if t >= 63.6:                                                                      # end card
        u = t - 63.6
        def ln(tx, f, sz, col, y, dl): k = ease((u - dl) / .4); return (tx, f, sz, col, y, 40 * (1 - k), k)
        lines += [ln('Santa Land', F_SCRIPT, 170, GOLD, 260, 0), ln('AIRIA MALL GURGAON', F_BOLD, 74, (255, 255, 255), 420, .25),
                  ln('Tickets live on BookMyShow & District', 'GoogleSans-500.ttf', 44, (255, 255, 255), 510, .6)]
    if lines: fr = put_text(fr, lines)
    snow_amt = 1.0 if t < 4.6 or t > 63.4 else .45
    fr = add_snow(fr, t, snow_amt)
    if t > END - .8: fr = fr * max(0, (END - t) / .8)
    return np.clip(fr, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = f'{OUT}/video.mp4'
    rng_ = range(0, int(END * FPS))
    sz = '540x960' if PREVIEW else f'{W}x{H}'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', f'scale={sz}', '-c:v', 'libx264', '-crf', '18' if not PREVIEW else '26', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in rng_:
        p.stdin.write(frame(i).tobytes())
        if i % 250 == 0: print(i, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
