"""Santa Land reel v5: picture (no text; her R7 effects: T36 sparkle comet, T37 sparkle streak, T38 defocus, T39 glow, T40 glitch, E45 gold dust). Timeline in timeline.py. Moves from R4, R5 and R6 (Reel Moves):
T24 person on white, T25 next-shot cut-outs, T26 arch flies off, T27 band reveal, T28 ink splash, T30 big numbers,
T31 cross-zoom, T34 dip, T35 gold bokeh, T19 light leaks, whip pans, E34 three stacked screens, E35 word-by-word
captions, E36 bold block titles, E37 snow, E38 snowman sticker, E39 polaroid, E41 beat montage, E42 speed ramp, E43 end.
Usage: python edit.py [preview]  -> OUT/video.mp4 (no sound)"""
import os, json, sys, subprocess, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

S = os.environ.get('S', '/tmp/claude-0/s/682109485492/scratchpad')
RAW, CUT, OUT = f'{S}/raw', f'{S}/cut', f'{S}/out'
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = f'{HERE}/../fonts'
W, H, FPS = 1080, 1920, 25
PREVIEW = 'preview' in sys.argv
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
from timeline import EDL, END, MOVES, BOY, POLA, ARCH, TRANS, VOICE_PIECES, LIVE
import timeline as TL, goldfx as G, endslate as ES
STACKS = {}

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def back(x, s=1.4):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
clamp = lambda x: min(max(x, 0.0), 1.0)

# ---------------------------------------------------------------- sources
_SRCFPS = {}
def srcfps(path):
    if path not in _SRCFPS:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', path],
                           capture_output=True, text=True).stdout.strip().split(',')[0]
        a_, b_ = (r.split('/') + ['1'])[:2]; _SRCFPS[path] = float(a_) / float(b_ or 1) if float(b_ or 1) else 25.0
    return _SRCFPS[path]

def decode(path, tin, n, speed=1, w=W, h=H, rate=FPS):
    """every source frame is read (no timestamp-based fps filter, which skipped and repeated frames after a seek:
    her note "jerky"), then picked evenly by frame number; in-between positions are blended."""
    pre = max(0, -tin); tin = max(0, tin); sf_ = srcfps(path); step = speed * sf_ / rate
    need = int(np.ceil(n * step)) + 3
    vf = f'scale={w}:{h}:force_original_aspect_ratio=increase:flags=accurate_rnd+full_chroma_int,crop={w}:{h},setsar=1'   # exact colour round trip (her rule: zero colour change)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tin), '-i', path, '-an', '-fps_mode', 'passthrough', '-vf', vf,
                        '-frames:v', str(need), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    src = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
    fr = []
    for i in range(n):
        q = i * step; k = int(q); f_ = q - k
        if k >= len(src) - 1: fr.append(src[-1]); continue
        fr.append(src[k] if f_ < .5 else src[k + 1])                   # nearest real frame (blending two frames looked soft)
    return [fr[0]] * int(round(pre * rate)) + fr

class Shot:
    def __init__(self, i):
        self.t0, self.src, self.tin, self.speed = EDL[i]
        self.t1 = EDL[i + 1][0] if i + 1 < len(EDL) else END
        self.n = int(round((self.t1 - self.t0) * FPS)) + 20          # extra frames for transitions
        self.frames = None
    def load(self):
        if self.src.startswith('still:'): self.frames = [cv2.imread(f'{CUT}/{self.src[6:]}')]; return
        if self.src in STACKS:
            self.frames = [decode(f'{RAW}/{c}', tin, self.n, 1, W, H // 3 + 1) for c, tin in STACKS[self.src]]; return
        path = self.src if self.src.startswith('/') else f'{RAW}/{self.src}'
        if self.speed in ('ramp', 'ramp2'):                     # R5 speed ramp: in fast, slow motion in the middle, speeding up into the next cut
            D = self.t1 - self.t0; tau = np.arange(self.n) / FPS / D
            sm = lambda x: 3 * np.clip(x, 0, 1) ** 2 - 2 * np.clip(x, 0, 1) ** 3
            # her note "jerky": softer speeds (1.8x -> 0.5x -> 1.8x, so slow motion never repeats a frame), in-between frames
            # blended by their exact position, and motion blur that grows smoothly with the speed (no on/off pop)
            hi, lo = (1.8, .5) if self.speed == 'ramp' else (1.35, .8)   # ramp2: her fix 5, gentler (less slow motion, less motion blur)
            v = hi + (lo - hi) * sm(tau / .3)
            v = v + (hi - lo) * sm((tau - .65) / .35)
            src = np.cumsum(v) / FPS
            raw = decode(path, self.tin, int(src[-1] * 50) + 8, 1, rate=50)
            fr = []
            for i, x in enumerate(src):
                p_ = x * 50; nb = 1.0                                     # her note: no blur -> sharp frames, no motion blur
                fr.append(raw[int(np.clip(round(p_), 0, len(raw) - 1))])    # her note: no blur -> one real, sharp frame each time
            self.frames = fr; return
        self.frames = decode(path, self.tin, self.n, self.speed)
    def get(self, t):
        if self.frames is None: self.load()
        k = int(math.floor((t - self.t0) * FPS + .5 + 1e-6))   # even rounding (Python's round() skipped and repeated frames: 'jerky')
        if self.src in STACKS: return stack_frame(self.frames, k, t - self.t0)
        fr = self.frames[min(max(k, 0), len(self.frames) - 1)].astype(np.float32)
        if self.src.startswith('still:'): return fr
        return fr                                    # her note: her shots exactly as filmed (no zoom, no sharpening, no grading)   # slow push-in on every shot (smooth, cinematic)
    def free(self): self.frames = None

def stack_frame(bands, k, u):
    """E34: three bands slide in one after another (from alternating sides), red and white lines between them."""
    fr = np.full((H, W, 3), 245, np.float32); bh = H // 3
    for j, b in enumerate(bands):
        im = b[min(max(k, 0), len(b) - 1)][:bh].astype(np.float32)
        x = int((1 - ease((u - .2 * j) / .3)) * W * (1 if j % 2 == 0 else -1))
        y0 = j * bh
        if abs(x) < W:
            xs, xe = max(0, x), min(W, W + x); fr[y0:y0 + bh, xs:xe] = im[:, xs - x:xe - x]
    for j in (1, 2):
        y = j * bh; cv2.rectangle(fr, (0, y - 9), (W, y + 9), (250, 250, 250), -1); cv2.rectangle(fr, (0, y - 5), (W, y + 5), (45, 35, 200), -1)
    return fr

SHOTS = [Shot(i) for i in range(len(EDL))]
def shot_index(t):
    for i, s in enumerate(SHOTS):
        if s.t0 <= t < s.t1: return i
    return len(SHOTS) - 1
def shot_starting(tc):
    return min(range(len(SHOTS)), key=lambda i: abs(SHOTS[i].t0 - tc))

def rgba(name):
    a = cv2.imread(f'{CUT}/{name}', cv2.IMREAD_UNCHANGED); return a[:, :, :3].astype(np.float32), a[:, :, 3:].astype(np.float32) / 255
CUTS = {m[2]: rgba(m[2]) for m in MOVES}
TREE_FRONT = rgba('tree_front.png')
boy_c, boy_a = rgba('boy_cut.png')
n_, lab = cv2.connectedComponents((boy_a[:, :, 0] > .5).astype(np.uint8))   # keep only the boy
best = max(range(1, n_), key=lambda k: ((lab == k) & (np.arange(W)[None] > W * .45)).sum())
boy_a = boy_a * cv2.GaussianBlur((lab == best).astype(np.float32), (0, 0), 2)[:, :, None]
_y, _x = np.where(boy_a[:, :, 0] > .5); BOY_X, BOY_Y = float(_x.mean()), float(_y.max())
boy_bg = cv2.imread(f'{CUT}/boy.png').astype(np.float32)
pol_c, pol_a = rgba('bench_cut.png'); pol_bg = cv2.imread(f'{CUT}/bench.png').astype(np.float32)
# T26: the arch's lower edge, found from its red colour in the frame where the arch flies off
_im = cv2.imread(f'{CUT}/arch.png').astype(int); _b, _g, _r = _im[..., 0], _im[..., 1], _im[..., 2]
_red = (_r > 150) & (_g < 120) & (_b < 120) & (_r - _g > 70); _red[int(H * .4):] = False
_ys = np.array([np.where(_red[:, x])[0].max() if _red[:, x].any() else 0 for x in range(W)], np.float32)
_ys = np.minimum(_ys, np.median(_ys) + 40); ARCH_Y = cv2.blur(_ys[None], (61, 1))[0] + 6
ARCH_MASK = (np.arange(H)[:, None] < ARCH_Y[None]).astype(np.float32)
ARCH_MASK = cv2.GaussianBlur(ARCH_MASK, (0, 0), 2)[:, :, None]

def over(base, c, a, M=None, shadow=True):
    if M is not None:
        c = cv2.warpAffine(c, M, (W, H)); a = cv2.warpAffine(a, M, (W, H))
    if a.ndim == 2: a = a[:, :, None]
    if shadow:
        sh = cv2.GaussianBlur(a[:, :, 0], (0, 0), 18); sh = np.roll(sh, 10, 0)[:, :, None] * .22
        base = base * (1 - sh)
    return base * (1 - a) + c * a

def zoom(fr, k):
    if abs(k - 1) < 1e-3: return fr
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, k); return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)   # cubic: keeps detail

# ---------------------------------------------------------------- text
_fc = {}
def font(name, size):
    if (name, size) not in _fc: _fc[name, size] = ImageFont.truetype(f'{FONTS}/{name}', size)
    return _fc[name, size]
F_SCRIPT, F_SANS, F_BOLD, F_BLOCK = 'GreatVibes-Regular.ttf', 'GoogleSans-500.ttf', 'GoogleSans-700.ttf', 'Anton-Regular.ttf'
GOLD, WHITE, RED = (245, 210, 122), (255, 255, 255), (222, 32, 44)

def draw_layer(items):
    """items: [(text, font, size, rgb, x_center, y_center, alpha)] -> RGBA float, plus soft letter shadow"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for tx, f, sz, col, xc, yc, al in items:
        if al <= 0.01: continue
        fo = font(f, sz); bb = d.textbbox((0, 0), tx, font=fo)
        d.text((xc - (bb[2] + bb[0]) / 2, yc - (bb[3] + bb[1]) / 2), tx, font=fo, fill=col + (int(255 * min(al, 1)),))
    a = np.asarray(im).astype(np.float32) / 255
    sh = cv2.GaussianBlur(a[:, :, 3], (0, 0), 7); sh = np.roll(np.roll(sh, 5, 0), 2, 1) * .5
    return a, sh

def put(fr, items):
    if not items: return fr
    a, sh = draw_layer(items)
    fr = fr * (1 - sh[:, :, None]); al = a[:, :, 3:]
    return fr * (1 - al) + a[:, :, 2::-1] * 255 * al

def text_w(tx, f, sz):
    bb = font(f, sz).getbbox(tx); return bb[2] - bb[0]

def block_title(t, t0, t1, words, y):
    """E36: ultra-bold words, red and white in turn, each slides in from a side and lands with a bounce"""
    items = []; out = clamp((t1 - t) / .25)
    for k, w in enumerate(words):
        u = (t - t0 - .14 * k) / .3
        if u <= 0: continue
        sz = 170 if len(w) <= 6 else 140
        x = W / 2 + (1 - back(u, 1.6)) * W * (1 if k % 2 else -1)
        items.append((w, F_BLOCK, sz, RED if k % 2 == 0 else WHITE, x, y + k * 190, out))
    return items

# E35 captions: word by word, small white sans, key words in gold script
WORDS = json.load(open(f'{HERE}/voice_words.json'))
KEY = {'christmas', 'london', 'santa', "santa's", 'toy', 'donut', 'magic', 'fun', 'special', 'adventure', 'kids', 'family'}
LINES = []; cur = []
for w in WORDS:
    cur.append(w)
    if w['t'].rstrip()[-1:] in '.?!,' or len(cur) >= 5: LINES.append(cur); cur = []
if cur: LINES.append(cur)
def piece_of(vt):
    for j, (v0, v1, at) in enumerate(VOICE_PIECES):
        if v0 <= vt < v1: return j
    return None
CAPS = []
for ln in LINES:                                     # split a line where the voice is cut, keep each part inside its piece
    groups = {}
    for w in ln:
        j = piece_of(w['s'] + .2)
        k = WORDS.index(w)
        if j is not None and w['s'] + .5 >= VOICE_PIECES[j][1] and k and WORDS[k - 1]['t'].rstrip()[-1:] in '.,!?' and j + 1 < len(VOICE_PIECES):
            j += 1                                   # whisper puts the first word after a cut a little early
        if j is not None: groups.setdefault(j, []).append(w)
    for j, ws_ in groups.items():
        v0, v1, at = VOICE_PIECES[j]; m = lambda vt: at + min(max(vt, v0), v1) - v0
        CAPS.append(([(w['t'].strip(), m(w['s'])) for w in ws_], min(m(ws_[-1]['e']) + .35, at + v1 - v0)))
CAPS.sort(key=lambda c: c[0][0][1])
for i in range(len(CAPS) - 1):                                         # a line leaves when the next one starts
    CAPS[i] = (CAPS[i][0], min(CAPS[i][1], CAPS[i + 1][0][0][1]))
def caption_items(t, y=1470):
    for ws, e in CAPS:
        if ws[0][1] - .02 <= t < e:
            parts = []
            for tx, ts in ws:
                key = tx.lower().strip('.,!?') in KEY
                f, sz, col = (F_SCRIPT, 92, GOLD) if key else (F_SANS, 58, WHITE)
                if BOY[0] <= t < BOY[0] + .72 * (BOY[1] - BOY[0]) and not key: col = RED      # readable on the white
                parts.append((tx, f, sz, col, ts))
            sp = 18; tot = sum(text_w(p[0], p[1], p[2]) for p in parts) + sp * (len(parts) - 1)
            x = (W - tot) / 2; items = []
            for tx, f, sz, col, ts in parts:
                wdt = text_w(tx, f, sz); a = clamp((t - ts) / .1) * clamp((e - t) / .12)
                items.append((tx, f, sz, col, x + wdt / 2, y + (4 if f == F_SCRIPT else 0) + 12 * (1 - clamp((t - ts) / .15)), a)); x += wdt + sp
            return items
    return []

# ---------------------------------------------------------------- overlays
rng = np.random.default_rng(3); NS = 90
snow = dict(x=rng.uniform(0, W, NS), y=rng.uniform(-H, H, NS), r=rng.uniform(2, 7, NS), v=rng.uniform(60, 170, NS), ph=rng.uniform(0, 6, NS))
flakes = set(rng.integers(0, NS, 14).tolist())
def add_snow(fr, t, amt):
    L = np.zeros((H, W), np.float32)
    ys = (snow['y'] + snow['v'] * t) % (H + 40) - 20; xs = snow['x'] + 25 * np.sin(t * .8 + snow['ph'])
    for j, (x, y, r) in enumerate(zip(xs, ys, snow['r'])):
        if j in flakes:                                                  # a few flat snowflake shapes
            R_ = int(r * 2.6); a0 = t * .6 + j
            for q in range(3):
                dx, dy = R_ * math.cos(a0 + q * math.pi / 3), R_ * math.sin(a0 + q * math.pi / 3)
                cv2.line(L, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), 1, 2, cv2.LINE_AA)
        else: cv2.circle(L, (int(x), int(y)), int(r), 1, -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 1.3) * .85 * amt
    return fr * (1 - L[:, :, None]) + 255 * L[:, :, None]

def leak(fr, u):
    g = np.exp(-((np.arange(W)[None] - (-300 + 1700 * u)) ** 2 / (2 * 260 ** 2) + (np.arange(H)[:, None] - 700) ** 2 / (2 * 900 ** 2)))
    g = (g * math.sin(math.pi * u))[:, :, None].astype(np.float32)
    col = np.array([110, 160, 255], np.float32)
    return 255 - (255 - fr) * (1 - g * col / 255 * .95)

bok = np.random.default_rng(5)
BOKEH = [(bok.uniform(0, W), bok.uniform(0, H), bok.uniform(25, 90)) for _ in range(40)]
def gold_bokeh(fr, a):
    L = np.zeros((H, W), np.float32)
    for x, y, r in BOKEH: cv2.circle(L, (int(x), int(y)), int(r), 1, -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 9)[:, :, None] * a
    glow = a * .35
    fr = 255 - (255 - fr) * (1 - glow * np.array([80, 180, 255], np.float32) / 255)
    return 255 - (255 - fr) * (1 - L * np.array([120, 210, 255], np.float32) / 255)

ink_rng = np.random.default_rng(9)
_n = cv2.resize(ink_rng.random((24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
_n2 = cv2.resize(ink_rng.random((96, 54)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
INK_FIELD = (np.arange(W)[None] / W) * .75 + _n * .35 + _n2 * .12        # lower = inked first (spreads from the left)
def ink(A, B, u):
    th = -0.05 + 1.35 * ease(u)
    inside = (INK_FIELD < th - .05).astype(np.float32); rim = ((INK_FIELD < th) & (INK_FIELD >= th - .05)).astype(np.float32)
    inside = cv2.GaussianBlur(inside, (0, 0), 1.2)[:, :, None]; rim = cv2.GaussianBlur(rim, (0, 0), 1.2)[:, :, None]
    fr = A * (1 - inside) + B * inside
    return fr * (1 - rim) + 12 * rim

def numbers(fr, t, tc):
    k = int((t - (tc - .2)) / .17)
    if not 0 <= k < 3: return fr
    fr = 255 - (255 - fr) * (1 - .25 * np.array([200, 170, 255], np.float32) / 255)
    return put(fr, [(str(k + 1), F_BLOCK, 900, WHITE, W / 2, H * .45, 1)])

def snowman(fr, t, t0, t1):
    """E38: a small cartoon snowman pops into the bottom-right corner and bobs"""
    u = clamp((t - t0) / .3); out = clamp((t1 - t) / .2); s = back(u, 2.0) * out
    if s <= .01: return fr
    L = np.zeros((H, W, 4), np.float32); cx, cy = 900, 1720 + 6 * math.sin(t * 5)
    def c(x, y, r, col): cv2.circle(L, (int(cx + x * s), int(cy + y * s)), max(1, int(r * s)), col, -1, cv2.LINE_AA)
    c(0, 40, 70, (250, 250, 255, 1)); c(0, -55, 50, (250, 250, 255, 1))
    cv2.rectangle(L, (int(cx - 42 * s), int(cy - 108 * s)), (int(cx + 42 * s), int(cy - 96 * s)), (30, 30, 40, 1), -1)
    cv2.rectangle(L, (int(cx - 28 * s), int(cy - 160 * s)), (int(cx + 28 * s), int(cy - 100 * s)), (30, 30, 40, 1), -1)
    cv2.rectangle(L, (int(cx - 28 * s), int(cy - 118 * s)), (int(cx + 28 * s), int(cy - 106 * s)), (40, 40, 210, 1), -1)
    c(-17, -62, 6, (30, 30, 30, 1)); c(17, -62, 6, (30, 30, 30, 1))
    pts = np.array([[cx, cy - 50 * s], [cx + 38 * s, cy - 44 * s], [cx, cy - 40 * s]], np.int32); cv2.fillPoly(L, [pts], (30, 120, 250, 1), cv2.LINE_AA)
    cv2.rectangle(L, (int(cx - 48 * s), int(cy - 18 * s)), (int(cx + 48 * s), int(cy - 5 * s)), (40, 40, 210, 1), -1)
    for yy in (15, 45): c(0, yy, 6, (30, 30, 30, 1))
    a = cv2.GaussianBlur(L[:, :, 3], (0, 0), .8)[:, :, None]
    sh = np.roll(cv2.GaussianBlur(a[:, :, 0], (0, 0), 8), 8, 0)[:, :, None] * .3
    return (fr * (1 - sh)) * (1 - a) + L[:, :, :3] * a

# ---------------------------------------------------------------- R7 effects (her own edit)
GOLD_BGR = np.array([90, 200, 255], np.float32)
def soft(fr, sig):
    if sig < .5: return fr
    sm = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(sm, (0, 0), sig / 4), (W, H), interpolation=cv2.INTER_LINEAR)
def screen(fr, L, col):
    return 255 - (255 - fr) * (1 - np.clip(L, 0, 1)[:, :, None] * col / 255)
spk = np.random.default_rng(11)
SPARK = spk.uniform(0, 1, (220, 4))                  # trail offsets for sparkles
def sparkles(L, pts, r0, t):
    """small twinkling sparkle dots and 4-point stars around the given points"""
    for j, (x, y) in enumerate(pts):
        a, b_, c, d = SPARK[j % len(SPARK)]
        xx, yy = int(x + (a - .5) * r0 * 2), int(y + (b_ - .5) * r0 * 2); tw = .5 + .5 * math.sin(t * 20 + j)
        if j % 5 == 0:
            R_ = int(6 + 10 * c); cv2.line(L, (xx - R_, yy), (xx + R_, yy), tw, 2, cv2.LINE_AA); cv2.line(L, (xx, yy - R_), (xx, yy + R_), tw, 2, cv2.LINE_AA)
        else: cv2.circle(L, (xx, yy), int(1 + 3 * d), tw, -1, cv2.LINE_AA)
def comet(B, u, t):
    """T36: black, a gold sparkle comet curls in; the shot is revealed through its glow"""
    path = lambda v: (W * (.85 - .55 * v + .25 * math.sin(v * 5.5)), H * (1.0 - .75 * v + .12 * math.cos(v * 5.5)))
    L = np.zeros((H, W), np.float32); pts = []
    for q in np.linspace(max(0, u - .4), u, 40):
        x, y = path(min(q / .75, 1)); w_ = (q - (u - .4)) / .4
        cv2.circle(L, (int(x), int(y)), int(18 + 120 * w_), w_, -1, cv2.LINE_AA); pts.append((x, y))
    L = cv2.GaussianBlur(L, (0, 0), 25) * 2.2
    S_ = np.zeros((H, W), np.float32); sparkles(S_, pts * 4, 140, t); S_ = cv2.GaussianBlur(S_, (0, 0), 1.2)
    rev = clamp((u - .45) / .55); rev = ease(rev)
    hx, hy = path(min(u / .75, 1))
    yy, xx = np.ogrid[:H, :W]; m = np.clip((rev * 1.5 * H - np.sqrt((xx - hx) ** 2 + (yy - hy) ** 2)) / 300, 0, 1).astype(np.float32)
    m = np.maximum(m, np.clip(L, 0, 1) * .8)
    fr = B * m[:, :, None]
    fr = screen(fr, L * (1 - .7 * rev), GOLD_BGR)
    return screen(fr, S_, np.array([200, 240, 255], np.float32))
def streak(A, B, u, t):
    """T37: a vertical gold streak of sparkles sweeps left to right; the next shot is behind it"""
    x0 = -250 + (W + 500) * ease(u); xs = np.arange(W, dtype=np.float32)
    m = np.clip((x0 - xs) / 160 + .5, 0, 1)[None, :, None]
    fr = A * (1 - m) + B * m
    g = np.exp(-((xs - x0) / 90) ** 2)[None, :] * np.ones((H, 1), np.float32)
    wob = (np.sin(np.arange(H) / 60 + t * 9) * 40).astype(np.float32)[:, None]
    g = np.exp(-((xs[None] - x0 - wob) / 70) ** 2)
    S_ = np.zeros((H, W), np.float32); sparkles(S_, [(x0 + 60 * math.sin(k_), H * k_ / 120) for k_ in range(120)], 120, t)
    fr = screen(fr, g * 1.1 * math.sin(math.pi * u), GOLD_BGR)
    return screen(fr, cv2.GaussianBlur(S_, (0, 0), 1.2) * math.sin(math.pi * u), np.array([210, 245, 255], np.float32))
BOK = [(bok.uniform(0, W), bok.uniform(0, H), bok.uniform(30, 80), bok.uniform(0, 1)) for _ in range(28)]
def defocus(A, B, u):
    """T38: the shot goes soft with round bokeh lights, the next comes in soft and sharpens"""
    k = math.sin(math.pi * u); X = A if u < .5 else B
    if .35 < u < .65: v = (u - .35) / .3; X = A * (1 - v) + B * v
    fr = soft(X, 40 * k)
    L = np.zeros((H, W), np.float32)
    for x, y, r, c in BOK: cv2.circle(L, (int(x), int(y)), int(r), .5 + .5 * c, -1, cv2.LINE_AA)
    return screen(fr, cv2.GaussianBlur(L, (0, 0), 4) * .55 * k, np.array([150, 210, 255], np.float32))
def glow(A, B, u):
    """T39: bloom to warm white with a soft flare, the next shot appears from the glow"""
    k = math.sin(math.pi * u) ** 1.5; X = A * (1 - ease(u)) + B * ease(u)
    fr = X + (soft(X, 30) * .4 + 60) * k
    fr = fr + (255 - fr) * (.45 * k)
    yy, xx = np.ogrid[:H, :W]; cx = W * (.2 + .6 * u)
    fl = np.exp(-(((xx - cx) / 500) ** 2 + ((yy - H * .3) / 500) ** 2)).astype(np.float32) * k
    return screen(fr, fl, np.array([120, 200, 255], np.float32))
glr = np.random.default_rng(21); _xs = np.cumsum(glr.integers(50, 170, 20)); COLS = [0] + [int(x) for x in _xs if x < W] + [W]
COL_T = glr.uniform(.15, .85, len(COLS)); COL_DY = glr.integers(-90, 90, len(COLS))
def glitch(A, B, u):
    """T40: the picture breaks into tall blocks that shift and swap to the next shot"""
    fr = np.empty_like(A)
    for j in range(len(COLS) - 1):
        a, b_ = COLS[j], COLS[j + 1]; src = B if u > COL_T[j] else A
        dy = int(COL_DY[j] * math.sin(math.pi * u)) if abs(u - COL_T[j]) < .3 else 0
        fr[:, a:b_] = np.roll(src[:, a:b_], dy, 0)
        if abs(u - COL_T[j]) < .12: fr[:, a:b_] = fr[:, a:b_] * .75 + 255 * .25
    return fr
gd = np.random.default_rng(31); ND = 160
dust = dict(x=gd.uniform(0, W, ND), y=gd.uniform(0, H, ND), r=gd.uniform(1, 3.2, ND), vx=gd.uniform(-15, 15, ND), vy=gd.uniform(-35, -8, ND), ph=gd.uniform(0, 6, ND), f=gd.uniform(2, 6, ND))
def gold_dust(fr, t):
    """E45: fine gold glitter drifting up and twinkling"""
    L = np.zeros((H, W), np.float32)
    xs = (dust['x'] + dust['vx'] * t) % W; ys = (dust['y'] + dust['vy'] * t) % H
    for x, y, r, ph, f in zip(xs, ys, dust['r'], dust['ph'], dust['f']):
        a = max(0, math.sin(t * f + ph)) ** 2
        if a > .05: cv2.circle(L, (int(x), int(y)), max(1, int(r)), a, -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 1.0) * .9 + cv2.GaussianBlur(L, (0, 0), 6) * .8
    return screen(fr, L, GOLD_BGR)

# ---------------------------------------------------------------- R5 entrance moves
_ARCH = None
def zblur(fr, k, amt):
    """zoom by k with a radial (zoom) motion blur of strength amt"""
    sm = cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA); acc = np.zeros_like(sm); n = 7
    for i in range(n):
        z = k * (1 + amt * i / n); M = cv2.getRotationMatrix2D((W / 4, H / 4), 0, z)
        acc += cv2.warpAffine(sm, M, (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(acc / n, (W, H), interpolation=cv2.INTER_LINEAR)
def sblur(fr, ang, k, amt):
    """rotate by ang degrees and zoom k, with a rotational motion blur of amt degrees"""
    if amt == 0:                                   # sharp: one full-size turn, no blur
        M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, k); return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    sm = cv2.resize(fr, (W // 2, H // 2), interpolation=cv2.INTER_AREA); acc = np.zeros_like(sm); n = 8
    for i in range(n):
        M = cv2.getRotationMatrix2D((W / 4, H / 4), ang - amt * i / n, k)
        acc += cv2.warpAffine(sm, M, (W // 2, H // 2), borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(acc / n, (W, H), interpolation=cv2.INTER_LINEAR)

# ---------------------------------------------------------------- frame
# her own edit's effects (reference 0b462c6f) on the entrance and train part
GFX = TL.GOLDFX
_COMET = G.Comet(GFX['comet'] - .25, .8, G.ring_path(520, 1230, 400, 560, 40, -360, 1010, 1960), seed=1)
_STREAK = G.Comet(GFX['streak'] - .3, .55, G.streak_path(120, 1950, 980, -120, -200), seed=2, n=1800, life=(.8, 1.7), drift=(0, 110), width=20)
_BOKEH = G.Bokeh(GFX['bokeh']); _SPECKS = G.Specks(); _BOKEH2 = G.Bokeh(GFX['bokeh2'], seed=5)
_COMET2 = G.Comet(GFX['comet2'] + .05, .8, G.ring_path(600, 880, 430, 250, 40, -360, 1100, 1750), seed=4)   # R8: comet circles the toy factory sign
_COMET3 = G.Comet(GFX['comet3'] + .05, .8, G.ring_path(540, 840, 330, 190, 40, -360, 1100, 1750), seed=8)   # her donut edit: gold comet round the Donut Factory sign
_BOKEH3 = G.Bokeh(GFX['bokeh3'], seed=9)   # approved bokeh burst into the decorating music
_BOKEH6 = G.Bokeh(GFX['bokeh6'], seed=16); _BOKEH7 = G.Bokeh(GFX['bokeh7'], seed=17)
_BOKEH4 = G.Bokeh(GFX['bokeh4'], seed=12); _BOKEH5 = G.Bokeh(GFX['bokeh5'], seed=13)
def _spiral(s_):                                     # gold spiral up the Christmas tree, base to star
    r = 380 * (1 - s_) + 10; return 560 + r * math.sin(2 * math.pi * 2.5 * s_), 1760 - 1580 * s_
_STREAK3 = G.Comet(GFX['streak3'] + .05, 1.1, _spiral, seed=14, n=2400, life=(.8, 1.7), drift=(0, 60), width=20)
_COMET4 = G.Comet(GFX['comet4'] + .05, .9, G.ring_path(540, 830, 440, 200, 40, -360, 1100, 1750), seed=15)   # round the Santa Land sign at dusk
_STREAK2 = G.Comet(GFX['streak2'] - .3, .55, G.streak_path(-120, 1500, 1200, 200, 260), seed=6, n=1800, life=(.8, 1.7), drift=(0, 110), width=20)   # R8: gold streak out of the toy factory
# her note: magic sparkle trail following the star on Udveer's wand (star tracked frame by frame, prep/wand_track.json)
_WT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prep', 'wand_track.json')))
_WAND_T0 = TL.start_of('686A1107.mov'); _WAND_T1 = _WAND_T0 + 2.05
_WAND_SP = [e for e in TL.EDL if e[1] == '686A1107.mov'][0]
def _wand_pos(t_):
    src = _WAND_SP[2] + (t_ - _WAND_T0) * _WAND_SP[3]
    q = (src - _WT['src0']) * _WT['fps']; P = _WT['pts']; q = min(max(q, 0), len(P) - 1.001)
    i_ = int(q); f_ = q - i_; return (P[i_][0] * (1 - f_) + P[i_ + 1][0] * f_, P[i_][1] * (1 - f_) + P[i_ + 1][1] * f_)
_WAND_A = _WAND_T0 + .45; _WAND_D = _WAND_T1 - .03 - _WAND_A
_WAND = G.Comet(_WAND_A, _WAND_D, lambda s_: _wand_pos(_WAND_A + s_ * _WAND_D), seed=21, n=2200, life=(.35, .9), drift=(0, -20), width=9)
_SLATE_T = TL.start_of('686A1245.mp4') if TL.TRIAL else 1e9
def gold_effects(fr, t):
    if GFX['blocks'] - .2 <= t <= GFX['blocks'] + .12:
        bi = shot_starting(GFX['blocks']); g = G.blocks(SHOTS[bi - 1].get(t), SHOTS[bi].get(t), t, GFX['blocks'])
        if g is not None: fr = g
    fr = _COMET.draw(fr, t)
    fr = G.bloom(fr, t, GFX['bloom'])
    fr = _STREAK.draw(fr, t)
    fr = _BOKEH.draw(fr, t)
    fr = _COMET2.draw(fr, t)
    fr = _STREAK2.draw(fr, t)
    fr = _COMET3.draw(fr, t)
    fr = _BOKEH3.draw(fr, t)
    fr = G.bloom(fr, t, GFX['bloom3'])
    fr = _BOKEH2.draw(fr, t)
    fr = G.bloom(fr, t, GFX['white'], col=G.WHITE, peak=1.0, a=.3, b=.35, flare=False)
    _np = not (TL.TRIAL and TL.start_of('still:pola.png') - .1 <= t)   # her note: no gold drops on the photo
    if _np and GFX['specks'][0] <= t <= GFX['specks'][1]: fr = _SPECKS.draw(fr, t, .8 * min(1, (t - GFX['specks'][0]) / .5))
    fr = _BOKEH6.draw(fr, t); fr = _BOKEH7.draw(fr, t); fr = G.bloom(fr, t, GFX['bloom5'])
    fr = _BOKEH4.draw(fr, t); fr = _STREAK3.draw(fr, t)
    fr = G.bloom(fr, t, GFX['bloom4']); fr = _COMET4.draw(fr, t); fr = _BOKEH5.draw(fr, t)
    if GFX['specks2'][0] <= t: fr = _SPECKS.draw(fr, t, .8 * min(1, (t - GFX['specks2'][0]) / .5))
    if _WAND_T0 <= t < _WAND_T1: fr = _WAND.draw(fr, t)
    return fr


# trial (her reference R6, 1:08): the photo click -> the frame freezes, the world turns black and white and you two stay in
# colour in a tilted photo card that pops out, settles and drifts a little
def polaroid(fr, dt):
    e = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
    u = e(dt / .7)
    g = cv2.cvtColor(fr.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    gb = cv2.GaussianBlur(g, (0, 0), 1 + 26 * u)   # the world behind goes black and white and soft, so the photo stands out
    bg = np.repeat(gb[:, :, None], 3, 2) * (1 - .3 * u)
    cx, cy, w, h, b, bb = 560, 1340, 980, 1160, 26, 100   # her note: the photo bigger and in the middle
    crop = fr[cy - h // 2:cy + h // 2, cx - w // 2:cx + w // 2]
    card = np.full((h + b + bb, w + 2 * b, 3), 250, np.float32); card[b:b + h, b:b + w] = crop
    ch, cw = card.shape[:2]
    k = 1 - .12 * u - .01 * max(dt - .7, 0); ang = 5 * u + .4 * max(dt - .7, 0)
    ox, oy = cx + (540 - cx) * u, cy + (960 - cy) * u
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), ang, k); M[0, 2] += ox - cw / 2; M[1, 2] += oy - ch / 2
    warped = cv2.warpAffine(card, M, (W, H), flags=cv2.INTER_CUBIC)
    a = cv2.warpAffine(np.ones((ch, cw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)[:, :, None]
    sh = cv2.GaussianBlur(np.roll(np.roll(a[:, :, 0], 22, 0), 14, 1), (0, 0), 18)[:, :, None] * .55 * u
    out = bg * (1 - sh)
    out = out * (1 - a) + warped * a
    return fr * (1 - u) * (dt < .7) * 0 + out if u > 0 else fr

def frame(i):
    t = i / FPS
    si = shot_index(t); s = SHOTS[si]
    for o in SHOTS:
        if o.frames is not None and (o.t1 < t - 1.2 or o.t0 > t + 2): o.free()
    fr = s.get(t)
    if s.src == 'still:pola.png': fr = polaroid(fr.astype(np.float32), t - s.t0)
    # T25 cut-out moves: the next shot's subject enters over the current shot, then the cut
    for t0, t1, name, kind in MOVES:
        if t0 <= t < t1:
            c, a = CUTS[name]; u = (t - t0) / (t1 - t0) if kind != 'drop' else min(1, (t - t0) / .32)   # drop: falls in 0.32 s, then stands
            if kind == 'rise': M = np.float32([[1, 0, 0], [0, 1, H * (1 - back(u, 1.1))]])
            elif kind == 'drop': M = np.float32([[1, 0, 0], [0, 1, -H * .4 * (1 - back(u, 1.2))]])   # fix 3: a shorter fall, so the empty spot behind the tree barely shows
            elif kind == 'fly':
                k = .4 + .6 * back(u, 1.3); M = cv2.getRotationMatrix2D((W / 2, H * .3), 25 * (1 - ease(u)), k); M[0, 2] += W * (1 - ease(u)) * .8
            elif kind == 'left': M = np.float32([[1, 0, -W * (1 - back(u, 1.1))], [0, 1, 0]])
            elif kind == 'corner':                   # slides in from the bottom-right corner (its cropped edges stay off screen)
                e_ = 1 - back(u, 1.15); M = cv2.getRotationMatrix2D((W, H), -8 * (1 - ease(u)), 1); M[0, 2] += W * .9 * e_; M[1, 2] += H * .6 * e_
            elif kind == 'pop':                      # R6 gift box: pops up from small at its own place in the next shot
                ys_, xs_ = np.where(a[:, :, 0] > .5); k = .05 + .95 * back(u, 1.6)
                M = cv2.getRotationMatrix2D((float(xs_.mean()), float(ys_.max())), 0, k)
            else:
                k = .15 + .85 * back(u, 1.2); M = cv2.getRotationMatrix2D((W / 2, H / 2), -14 * (1 - ease(u)), k)
            base_ = fr
            fr = over(fr, c, a, M)
            if name == 'tree_cut.png':               # the sofa, gifts and reindeer stay in front of the falling tree
                fc_, fa_ = TREE_FRONT; fr = fr * (1 - fa_) + fc_ * fa_
    # T26 the arch (and everything above its curve) flies up; the montage is underneath
    if ARCH and ARCH[0] <= t < ARCH[0] + ARCH[1]:
        u = (t - ARCH[0]) / ARCH[1]; A = SHOTS[shot_starting(ARCH[0]) - 1].get(ARCH[0] - .04)
        dy = -int(H * .45 * ease(u) ** 1.3); top = np.roll(A, dy, 0); m = np.roll(ARCH_MASK, dy, 0)
        if dy: m[dy:] = 0
        fr = fr * (1 - m) + top * m
    # T24 boy stays, world goes white, next shot appears behind him
    if BOY[0] <= t < BOY[1]:
        u = (t - BOY[0]) / (BOY[1] - BOY[0]); g_ = ease(u / .22); w = clamp((u - .1) / .12)
        bg = boy_bg * (1 - w) + 255 * w
        if u > .6: k = ease((u - .6) / .4); bg = bg * (1 - k) + fr * k
        sc = (1 + .8 * g_) * (1 + .06 * ease(u / .6)) * (1 + .5 * ease((u - .7) / .3))
        M = cv2.getRotationMatrix2D((BOY_X, BOY_Y), 0, sc); M[0, 2] += (W / 2 - BOY_X) * g_; M[1, 2] += (H + 170 - BOY_Y) * g_
        out = over(bg, boy_c, boy_a, M, shadow=False)
        if u > .7: k = ease((u - .7) / .2); out = out * (1 - k) + fr * k
        fr = out
    # E39 polaroid freeze
    if POLA[0] <= t < POLA[1]:
        u = t - POLA[0]
        gray = cv2.cvtColor(pol_bg.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None].repeat(3, 2)
        ys, xs = np.where(pol_a[:, :, 0] > .5); x0, x1, y0, y1 = max(xs.min() - 60, 0), min(xs.max() + 60, W), max(ys.min() - 60, 0), min(ys.max() + 60, H)
        card = np.full((y1 - y0 + 60 + 150, x1 - x0 + 60, 3), 250, np.float32); card[30:30 + y1 - y0, 30:30 + x1 - x0] = pol_bg[y0:y1, x0:x1]
        k = min(1, .85 * min(W * .86 / card.shape[1], H * .7 / card.shape[0]))
        M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), -6 * ease(u / .35), k * (1.08 - .08 * ease(u / .35)))
        M[0, 2] += W / 2 - card.shape[1] / 2; M[1, 2] += (y0 + y1) / 2 + 40 - card.shape[0] / 2
        fr = over(gray, cv2.warpAffine(card, M, (W, H)), cv2.warpAffine(np.ones(card.shape[:2], np.float32), M, (W, H)), None, True)
        if u < .12: fr = fr + (255 - fr) * (1 - u / .12)
    # transitions at cuts
    for tc, kind, d in TRANS:
        if kind == 'flash':
            if tc <= t < tc + d: fr = fr + (255 - fr) * (.85 * math.exp(-(t - tc) / (d / 4)))
            continue
        lo, hi = (tc, tc + d) if kind in ('band', 'ink', 'comet') else (tc - .2, tc + .3) if kind == 'numbers' else \
                 (tc - .32, tc + .55) if kind == 'archfly' else (tc - .2, tc + .1) if kind == 'dip' else (tc - d / 2, tc + d / 2)
        if not lo <= t < hi: continue
        bi = shot_starting(tc); A = SHOTS[bi - 1].get(t); B = SHOTS[bi].get(t); u = (t - lo) / (hi - lo)
        if kind == 'leak': fr = leak(A * (1 - ease(u)) + B * ease(u), u)
        elif kind == 'bokeh': fr = gold_bokeh(fr, math.sin(math.pi * u))
        elif kind == 'xzoom': k = ease(u); fr = zoom(A, 1 + .1 * k) * (1 - k) + zoom(B, 1.1 - .1 * k) * k
        elif kind == 'band':
            h = int(H * ease(u) / 2); fr = A.copy()
            if h > 0: fr[H // 2 - h:H // 2 + h] = B[H // 2 - h:H // 2 + h]
        elif kind == 'ink': fr = ink(A, B, u)
        elif kind == 'dip': fr = (A if t < tc else B) * (.3 + .7 * (clamp((tc - t) / .2) if t < tc else clamp((t - tc) / .1)))   # dips to 30%, never a dead black
        elif kind == 'whip':
            # her rule: nothing blurred -> a clean push: A slides out to the left, B slides in from the right, no blur
            e_ = ease(u); sh = int(round(W * e_)); fr = np.concatenate([A[:, sh:], B[:, :sh]], 1) if sh > 0 else A
        elif kind == 'numbers': fr = numbers(fr, t, tc)
        elif kind == 'archfly':                      # R6 (16 s): the "Santa Land" sign board is cut out and flies up, the next shot
            global _ARCH                             # shows through its hole, then the rest of the arch shot slides away
            if _ARCH is None:
                fz = SHOTS[bi - 1].get(lo).astype(np.float32); pm_ = cv2.imread(f'{CUT}/plaque_mask.png', 0).astype(np.float32) / 255
                _ARCH = (fz, pm_)
            fz, pm_ = _ARCH; cx, cy = 463, 412; te = t - lo
            z1 = ease(min(1, te / .3)); M1 = cv2.getRotationMatrix2D((cx, cy), -10 * z1, 1 + .25 * z1)
            F = cv2.warpAffine(fz, M1, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            Pm = cv2.warpAffine(pm_, M1, (W, H), flags=cv2.INTER_LINEAR)[:, :, None]
            v = clamp((te - .55) / .32) ** 2
            sh = 1 - ease(clamp((te - .45) / .42))                # next shot starts lifted, so the two of them show in the sign's hole
            out_ = cv2.warpAffine(B, np.float32([[1.15, 0, -W * .075], [0, 1.15, -H * .24 * sh - H * .075]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT) if sh > 1e-3 else B.copy()                       # rest of the arch shot slides away down-left
            M3 = np.float32([[1, 0, -W * .9 * v], [0, 1, H * .5 * v]])
            R_ = cv2.warpAffine(F * (1 - Pm), M3, (W, H)); Ra = cv2.warpAffine(1 - Pm, M3, (W, H))[:, :, None]
            out_ = out_ * (1 - Ra) + R_
            f_ = clamp((te - .25) / .35) ** 2                      # the sign board flies up and turns
            M2 = cv2.getRotationMatrix2D((cx, cy), 22 * f_, 1 + .15 * f_); M2[1, 2] -= H * .75 * f_
            P_ = cv2.warpAffine(F * Pm, M2, (W, H), flags=cv2.INTER_CUBIC); Pa = cv2.warpAffine(Pm, M2, (W, H))[:, :, None]
            fr = out_ * (1 - Pa) + P_
        elif kind == 'zoomthru':                     # smooth push through: zoom + light zoom blur, soft blend in the middle
            v = math.sin(math.pi * u); m = min(max((u - .35) / .3, 0), 1); m = m * m * (3 - 2 * m)
            fA = zoom(A, 1 + .35 * ease(u)); fB = zoom(B, 1 + .2 * (1 - ease(u)))          # her note: no blur
            fr = fA * (1 - m) + fB * m
        elif kind == 'spin':                         # gentle spin: small turn + zoom, light blur, soft blend in the middle
            v = math.sin(math.pi * u); m = min(max((u - .35) / .3, 0), 1); m = m * m * (3 - 2 * m)
            fA = sblur(A, 25 * ease(u), 1 + .15 * v, 0); fB = sblur(B, -25 * (1 - ease(u)), 1 + .15 * v, 0)   # no blur
            fr = fA * (1 - m) + fB * m
        elif kind == 'comet': fr = comet(B, u, t)
        elif kind == 'streak': fr = streak(A, B, u, t)
        elif kind == 'defocus': fr = defocus(A, B, u)
        elif kind == 'glow': fr = glow(A, B, u)
        elif kind == 'glitch': fr = glitch(A, B, u)
        elif kind in ('dissolve', 'mix'): k = ease(u); fr = A * (1 - k) + B * k
        elif kind == 'punch':                        # zoom punch: push into A, land on B pulling out, with a zoom blur
            X = A if t < tc else B; k = 1 + .28 * math.sin(math.pi * u); fr = zoom(X, k)
            fr = fr * .55 + zoom(fr, 1.04) * .45
    fr = gold_effects(fr, t)
    if TL.TRIAL and t >= _SLATE_T:   # trial: end slate in her reference's style; her note: the picture fades, the words stay clear to the end
        if t > END - .9: fr = fr * max(.25, (END - t) / .9)
        fr = ES.slate(fr, t - _SLATE_T)
    if t < 2.0: fr = add_snow(fr, t, .4 * clamp((2.0 - t) / .5))          # her note: snow only at the start, then gone
    if t > END - .9 and not TL.TRIAL: fr = fr * max(0, (END - t) / .9)
    return np.clip(fr, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = f"{OUT}/{os.environ.get('OUTNAME', 'video.mp4')}"; sz = '540x960' if PREVIEW else ('2160x3840:flags=lanczos' if os.environ.get('K4') else f'{W}x{H}')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', f'scale={sz}:out_color_matrix=bt709:out_range=pc:flags=accurate_rnd+full_chroma_int', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'pc',   # her note 'shots became dark': saved full-range BT.709, exactly like her camera files
                          '-c:v', 'libx264', '-crf', '26' if PREVIEW else ('14' if os.environ.get('K4') else '10'), '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(float(os.environ.get('FROM', 0)) * FPS), int(min(END, float(os.environ.get('UNTIL', END))) * FPS)):   # FROM: render only one part (faster)
        p.stdin.write(frame(i).tobytes())
        if i % 250 == 0: print(i, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
