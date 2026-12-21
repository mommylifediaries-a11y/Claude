"""The dosa part on its own (her note v32: render only the dosa, not the whole reel).

Her order, only shots without her hands: pink (C0316.mov), green, yellow, white (C0316.mp4, made HD with Real-ESRGAN),
the swirl with its orange ring, the cooked dosa lying on the pan. Her note ('every shot looks like a new camera
angle'): the pan in shots 1-5 is lined up to one place and one size, under one slow push in, so the colours build up
as if in one shot; each join is a soft dissolve; the swirl melts into the cooked dosa. The pink shot loses its haze.
Then the reel's own grade and the 'Rainbow Dosa' title, and the frames go back into the reel preview.

usage: python3 dosa_part.py raw_dir/ out_dir/   (raw_dir: 000-145 at 1080x1920; see the shot table below)
"""
import os, sys, cv2, numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dosa_symmetry import build as sym_map, clean_core, soft_ring

src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
W, H, FPS = 1080, 1920, 30
SHOTS = [('pink', 0, 16), ('green', 16, 26), ('yellow', 26, 56), ('white', 56, 76), ('swirl', 76, 106),
         ('cooked', 106, 146)]
LIFT = {'green': 1 + 0.30 * 0.6, 'cooked': 1 + 0.45 * 0.6}     # the reel's background lift on these two shots
rd = lambda i: cv2.imread(f'{src}/{i:03d}.png')


def pan(a):
    """the batter on the tawa: centre and height of its outline (its width runs out of the frame)"""
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] > 70) & (hsv[..., 2] > 70)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m); j = 1 + np.argmax(st[1:, 4])
    x, y, w, h = st[j, :4]
    c = cv2.findContours((lb == j).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0]
    (ex, ey), _, _ = cv2.fitEllipse(c)
    return np.array([ex, y + h / 2]), float(h)


# one place and size for the tawa in shots 1-5: the green shot's (it is framed tightest, to keep her ladle out)
geo = {n: pan(rd((a + b) // 2)) for n, a, b in SHOTS if n != 'cooked'}
TC, TH = geo['green']
def align(n):
    if n == 'cooked': return np.float32([[1, 0, 0], [0, 1, 0]])
    c, h = geo[n]; z = max(1.0, TH / h)
    return np.float32([[z, 0, TC[0] - z * c[0]], [0, z, TC[1] - z * c[1]]])
for n, *_ in SHOTS: print(n, 'zoom', round(float(align(n)[0, 0]), 3), file=sys.stderr)


def dehaze(a):
    """her note: the pink shot looked hazy. Deeper contrast and fuller colour, its brightness kept"""
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]; m = L.mean()
    lab[..., 0] = np.clip(m + (L - m) * 1.45 - 6, 0, 255)
    lab[..., 1:] = 128 + (lab[..., 1:] - 128) * 1.18
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def lift(a, g):
    """the reel's background lift: the pan and dark areas cleaned and brightened, the food left as it is"""
    lut = np.clip(255 * ((np.arange(256) / 255) ** (1 / g)), 0, 255).astype(np.uint8)
    sm = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sat = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32) / 255
    w = cv2.resize(cv2.GaussianBlur(np.clip((sat - 0.22) / 0.18, 0, 1), (0, 0), 1.5), (W, H))[..., None]
    bg = cv2.bilateralFilter(cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA), 9, 18, 6)
    bg = cv2.resize(cv2.bilateralFilter(bg, 9, 14, 6), (W, H), interpolation=cv2.INTER_CUBIC)
    return (a * w + cv2.LUT(bg, lut) * (1 - w)).astype(np.uint8)


def warp(a, M, z=1.0):
    if z != 1.0:      # the slow push in, about the tawa's centre
        M = np.vstack([M, [0, 0, 1]]); P = np.float32([[z, 0, TC[0] * (1 - z)], [0, z, TC[1] * (1 - z)], [0, 0, 1]])
        M = (P @ M)[:2]
    if np.allclose(M, [[1, 0, 0], [0, 1, 0]]): return a
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


N = SHOTS[-1][2]; END5 = SHOTS[4][2]
def frame(i):
    n = next(s for s in SHOTS if s[1] <= i < s[2])[0]
    a = rd(i)
    if n == 'pink': a = dehaze(a)
    push = 1 + 0.05 * min(i, END5) / END5           # one slow push in over the five colour shots
    a = warp(a, align(n), push if n != 'cooked' else 1.0)
    if n == 'swirl':                                 # the orange ring, as approved (the reel's SYM pass)
        a = clean_core(a); mx, my, _, g = sym_map(a, 0.2)
        a = soft_ring(cv2.remap(a, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), g, (187, 151, 174))
    if n in LIFT: a = lift(a, LIFT[n])
    return a


F = [frame(i) for i in range(N)]
ease = lambda u: u * u * (3 - 2 * u)
def zoom(a, z):
    return a if abs(z - 1) < 1e-4 else cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H),
                                                       flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
out = list(F)
for k in range(1, len(SHOTS)):                       # soft joins; the last one melts the swirl into the cooked dosa
    K = SHOTS[k][1]; last = SHOTS[k][0] == 'cooked'; h = 9 if last else 6
    for j in range(K - h, K + h):
        e = ease((j - (K - h) + 0.5) / (2 * h))
        A, B = F[min(j, K - 1)], F[max(j, K)]
        if last: A, B = zoom(A, 1 + 0.08 * e), zoom(B, 1.08 - 0.08 * e)
        out[j] = (A.astype(np.float32) * (1 - e) + B.astype(np.float32) * e).astype(np.uint8)
for i, a in enumerate(out): cv2.imwrite(f'{dst}/g{i:03d}.png', a)

# the reel's grade ('Bright natural')
LOOK = ("curves=master='0/0.02 0.25/0.30 0.5/0.575 0.75/0.81 0.9/0.92 1/0.975',"
        "colorbalance=rm=0.015:bm=-0.012:rh=0.01:bh=-0.01,eq=saturation=1.05,hqdn3d=1.5:1.5:4:4")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{dst}/g%03d.png', '-vf', LOOK,
                '-start_number', '0', f'{dst}/l%03d.png'], check=True)

# the 'Rainbow Dosa' title, as the reel draws it (same font, size, shadow and pop), from the yellow shot to the swirl's end
WHITE, GREEN, SHADE = (255, 255, 255), (14, 92, 64), (4, 40, 28)
CAPF = os.path.join(HERE, 'fonts', 'PlayfairDisplay-VF.ttf')
src_ = open(os.path.join(HERE, 'edit.py')).read()
grab = lambda name: src_[src_.index(f'def {name}('):src_.index('\n\n\n', src_.index(f'def {name}('))]
exec('\n\n'.join(grab(n) for n in ('vfont', 'soft', 'cap_rgba', 'words_frame')))
C = int(H * 0.030)
WORDS = [((SHOTS[2][1] / FPS) + 0.1, SHOTS[4][2] / FPS, cap_rgba(['Rainbow Dosa'], C), 0.5, 0.88, 0.85, 4)]
for i in range(N):
    a = cv2.imread(f'{dst}/l{i:03d}.png'); cv = np.zeros((H, W, 4), np.uint8)
    if words_frame((i + 0.5) / FPS, cv):
        al = cv[..., 3:].astype(np.float32) / 255
        a = (cv[..., 2::-1].astype(np.float32) * al + a * (1 - al)).astype(np.uint8)
    cv2.imwrite(f'{dst}/{i:03d}.png', a)
print('done', N, 'frames', file=sys.stderr)
