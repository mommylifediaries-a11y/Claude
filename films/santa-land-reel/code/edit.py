"""Santa Land reel v3: picture. Timeline in timeline.py. Moves from R4, R5 and R6 (Reel Moves):
T24 person on white, T25 next-shot cut-outs, T26 arch flies off, T27 band reveal, T28 ink splash, T30 big numbers,
T31 cross-zoom, T34 dip, T35 gold bokeh, T19 light leaks, whip pans, E34 three stacked screens, E35 word-by-word
captions, E36 bold block titles, E37 snow, E38 snowman sticker, E39 polaroid, E41 beat montage, E42 speed ramp, E43 end.
Usage: python edit.py [preview]  -> OUT/video.mp4 (no sound)"""
import os, sys, subprocess, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

S = os.environ.get('S', '/tmp/claude-0/s/682109485492/scratchpad')
RAW, CUT, OUT = f'{S}/raw', f'{S}/cut', f'{S}/out'
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = f'{HERE}/../fonts'
W, H, FPS = 1080, 1920, 25
PREVIEW = 'preview' in sys.argv
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, HERE)
from timeline import (EDL, END, MOVES, BOY, POLA, ARCH, TRANS, TITLES, STICKER, END_CARD, SNOW_HEAVY, STACKS,
                      VOICE_PIECES, LIVE)

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def back(x, s=1.4):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
clamp = lambda x: min(max(x, 0.0), 1.0)

# ---------------------------------------------------------------- sources
def decode(path, tin, n, speed=1, w=W, h=H):
    pre = max(0, -tin); tin = max(0, tin)
    vf = f'setpts={1/speed}*PTS,fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(tin), '-i', path, '-an', '-vf', vf, '-frames:v', str(n),
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True)
    fr = list(np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3))
    return [fr[0]] * int(round(pre * FPS)) + fr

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
        self.frames = decode(path, self.tin, self.n, self.speed)
    def get(self, t):
        if self.frames is None: self.load()
        k = int(round((t - self.t0) * FPS))
        if self.src in STACKS: return stack_frame(self.frames, k, t - self.t0)
        return self.frames[min(max(k, 0), len(self.frames) - 1)].astype(np.float32)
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
        sh = cv2.GaussianBlur(a[:, :, 0], (0, 0), 18); sh = np.roll(sh, 14, 0)[:, :, None] * .35
        base = base * (1 - sh)
    return base * (1 - a) + c * a

def zoom(fr, k):
    if abs(k - 1) < 1e-3: return fr
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, k); return cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)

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

# ---------------------------------------------------------------- frame
def frame(i):
    t = i / FPS
    si = shot_index(t); s = SHOTS[si]
    for o in SHOTS:
        if o.frames is not None and (o.t1 < t - 1.2 or o.t0 > t + 2): o.free()
    fr = s.get(t)
    # T25 cut-out moves: the next shot's subject enters over the current shot, then the cut
    for t0, t1, name, kind in MOVES:
        if t0 <= t < t1:
            c, a = CUTS[name]; u = (t - t0) / (t1 - t0)
            if kind == 'rise': M = np.float32([[1, 0, 0], [0, 1, H * (1 - back(u, 1.1))]])
            elif kind == 'drop': M = np.float32([[1, 0, 0], [0, 1, -H * (1 - back(u, 1.2))]])
            elif kind == 'fly':
                k = .4 + .6 * back(u, 1.3); M = cv2.getRotationMatrix2D((W / 2, H * .3), 25 * (1 - ease(u)), k); M[0, 2] += W * (1 - ease(u)) * .8
            elif kind == 'corner':                   # slides in from the bottom-right corner (its cropped edges stay off screen)
                e_ = 1 - back(u, 1.15); M = cv2.getRotationMatrix2D((W, H), -8 * (1 - ease(u)), 1); M[0, 2] += W * .9 * e_; M[1, 2] += H * .6 * e_
            else:
                k = .15 + .85 * back(u, 1.2); M = cv2.getRotationMatrix2D((W / 2, H / 2), -14 * (1 - ease(u)), k)
            fr = over(fr, c, a, M)
    # T26 the arch (and everything above its curve) flies up; the montage is underneath
    if ARCH[0] <= t < ARCH[0] + ARCH[1]:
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
        lo, hi = (tc, tc + d) if kind in ('band', 'ink') else (tc - .2, tc + .3) if kind == 'numbers' else \
                 (tc - .15, tc + .25) if kind == 'dip' else (tc - d / 2, tc + d / 2)
        if not lo <= t < hi: continue
        bi = shot_starting(tc); A = SHOTS[bi - 1].get(t); B = SHOTS[bi].get(t); u = (t - lo) / (hi - lo)
        if kind == 'leak': fr = leak(A * (1 - ease(u)) + B * ease(u), u)
        elif kind == 'bokeh': fr = gold_bokeh(fr, math.sin(math.pi * u))
        elif kind == 'xzoom': k = ease(u); fr = zoom(A, 1 + .1 * k) * (1 - k) + zoom(B, 1.1 - .1 * k) * k
        elif kind == 'band':
            h = int(H * ease(u) / 2); fr = A.copy()
            if h > 0: fr[H // 2 - h:H // 2 + h] = B[H // 2 - h:H // 2 + h]
        elif kind == 'ink': fr = ink(A, B, u)
        elif kind == 'dip': fr = (A if t < tc else B) * (clamp((tc - t) / .15) if t < tc else clamp((t - tc) / .25))
        elif kind == 'whip':
            X = A if t < tc else B; sh = int((u - .5) * W * .9); kk = int(15 + 140 * math.sin(math.pi * u))
            fr = cv2.blur(np.roll(X, -sh, 1), (kk, 1))
        elif kind == 'numbers': fr = numbers(fr, t, tc)
    # text
    items = []
    for t0, t1, words, y in TITLES:
        if t0 <= t < t1: items += block_title(t, t0, t1, words, y)
    if t < END_CARD: items += caption_items(t, 330 if BOY[0] <= t < BOY[1] - .1 else 1470)
    else:
        u = t - END_CARD
        def ln(tx, f, sz, col, y, dl): k = ease((u - dl) / .4); return (tx, f, sz, col, W / 2, y + 40 * (1 - k), k)
        items += [ln('Santa Land', F_SCRIPT, 170, GOLD, 250, 0), ln('AIRIA MALL', F_BLOCK, 150, RED, 420, .2),
                  ln('GURGAON', F_BLOCK, 150, WHITE, 575, .35), ln('Tickets live on BookMyShow & District', F_SANS, 44, WHITE, 690, .6)]
    fr = put(fr, items)
    for t0, t1 in STICKER:
        if t0 <= t < t1: fr = snowman(fr, t, t0, t1)
    fr = add_snow(fr, t, 1.0 if any(a <= t < b for a, b in SNOW_HEAVY) else .45)
    if t > END - .9: fr = fr * max(0, (END - t) / .9)
    return np.clip(fr, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = f'{OUT}/video.mp4'; sz = '540x960' if PREVIEW else f'{W}x{H}'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-vf', f'scale={sz}', '-c:v', 'libx264', '-crf', '26' if PREVIEW else '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(int(END * FPS)):
        p.stdin.write(frame(i).tobytes())
        if i % 250 == 0: print(i, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
