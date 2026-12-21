"""The folded rainbow dosa, worked on apart from the main reel (her note, v27).

Its green-yellow-orange rings are grown around one fixed point on the dosa, tracked with the camera, so the rings never
move on their own (her note: the dosa went up and down). The inner part of the yellow half-ring turns a clear natural
carrot orange, like the swirl; the yellow keeps its colour.

usage: python3 dosa_clip.py frames_in/ frames_out/ first last ref [start]
  frames numbered %03d.png; first..last is one shot; ref is a still frame of it where the rings show;
  frames before start_full (the dosa in the air) are left as they are, and it eases in over 4 frames.
"""
import sys, os, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dosa_symmetry import ring_centre, grow, cooked_ring

src, dst, first, last, ref = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
start = int(sys.argv[6]) if len(sys.argv) > 6 else first
ORANGE = (140, 150, 178)       # carrot orange (Lab), the hue of the swirl ring, a little darker as the batter cooks
rd = lambda i: cv2.imread(f'{src}/{i:03d}.png')
A = rd(ref); h, w = A.shape[:2]
c_ref, _ = ring_centre(A)
g = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
def spatula(a):          # the steel spatula: pale and bright; a soft 0..1 cover, also where it is motion-blurred
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32)
    m = np.clip((75 - hsv[..., 1]) / 30, 0, 1) * np.clip((hsv[..., 2] - 115) / 30, 0, 1)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    return np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 2), 0, 1)
def track_mask(a):       # her note (v31: the rings moved in and out): track the dosa and pan, never the spatula
    m = ((spatula(a) < 0.05) * 255).astype(np.uint8)
    m = cv2.erode(m, np.ones((41, 41), np.uint8)); m[:300] = 0
    return m

# camera move, frame to frame (neighbours match far better than far frames), chained out from the reference frame,
# then smoothed over 15 frames so the rings ride with the dosa and never shake on their own
orb = cv2.ORB_create(4000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
KD = {i: orb.detectAndCompute(g(rd(i)), track_mask(rd(i))) for i in range(start, last + 1)}
def pair(x, y):
    (ka, da), (kb, db) = KD[x], KD[y]; m = bf.match(da, db)
    s_ = np.float32([ka[q.queryIdx].pt for q in m]); t_ = np.float32([kb[q.trainIdx].pt for q in m])
    M, _ = cv2.estimateAffinePartial2D(s_, t_, ransacReprojThreshold=2)
    return np.vstack([M, [0, 0, 1]])
T = {ref: np.eye(3)}
for i in range(ref + 1, last + 1): T[i] = pair(i - 1, i) @ T[i - 1]
for i in range(ref - 1, start - 1, -1): T[i] = pair(i + 1, i) @ T[i + 1]
full = np.array([T[i][:2].ravel() for i in range(start, last + 1)])
def smooth(v, n=15):     # local quadratic fit (Savitzky-Golay), edges held
    out = np.empty_like(v); k = n // 2; t_ = np.arange(len(v))
    for j in range(len(v)):
        lo, hi = max(0, j - k), min(len(v), j + k + 1)
        out[j] = np.polyval(np.polyfit(t_[lo:hi], v[lo:hi], 2), j)
    return out
sm = np.array([smooth(full[:, j]) for j in range(6)]).T

def swirl_rings(shape, c, R, green, pink, asp=0.8):
    """her note (v30): the folded dosa shows the same rings as the full swirl, in the same widths. Measured on the
    swirl (share of the radius, centre to edge): white 0-28%, orange 28-43%, yellow 43-59%, green 59-82%, pink to the
    rim. Folded, the dosa is a half circle around the middle of the fold, so the same widths are laid around that
    point. Returns the ring colour (Lab) of every pixel and how strongly its light is pulled; edges wander a little."""
    h, w_ = shape[:2]
    yy, xx = np.mgrid[0:h, 0:w_].astype(np.float32)
    dx, dy = xx - c[0], (yy - c[1]) / asp; th = np.arctan2(dy, dx)
    rn = np.hypot(dx, dy) / R * (1 + 0.025 * np.sin(3 * th + 0.7) + 0.015 * np.sin(8 * th + 2.1))
    sg = lambda x: 1 / (1 + np.exp(-x)); f = 0.010
    band = lambda lo, hi: sg((rn - lo) / f) * sg((hi - rn) / f) if lo > 0 else sg((hi - rn) / f)
    # her note (v31: 'white also has some yellow'): the white is a clean cream, no yellow in it
    zones = [(band(0, 0.28), (212, 129, 137), 0.75),        # white centre
             (band(0.28, 0.43), ORANGE, 0.55),                # orange
             (band(0.43, 0.59), (172, 131, 186), 0.6),        # yellow
             (band(0.59, 0.82), green, 0.5),                  # green
             (band(0.82, 1.20), pink, 0.5)]                   # pink to the rim
    wsum = sum(z[0] for z in zones) + 1e-6
    tgt = sum(z[0][..., None] * np.float32(z[1]) for z in zones) / wsum[..., None]
    pull = sum(z[0] * z[2] for z in zones) / wsum
    return tgt.astype(np.float32), pull.astype(np.float32)


def mblur(x, m, s):      # blur that only averages the dosa itself (never the spatula or pan next to it)
    num = cv2.GaussianBlur(x * m[..., None], (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)[..., None]
    return num / np.maximum(den, 1e-3)


def dosa_radius(a, c, asp=0.8):
    """the folded dosa's radius around the middle of its fold: the rim distance along rays that reach it in frame"""
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); h, w_ = a.shape[:2]
    m = cv2.morphologyEx(((hsv[..., 1] > 60) & (hsv[..., 2] > 45)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    out = []
    for ang in range(0, 360, 4):
        t = np.radians(ang); last = None
        for r in range(40, 1400, 4):
            x, y = int(c[0] + r * np.cos(t)), int(c[1] + r * np.sin(t) * asp)
            if not (0 <= x < w_ and 0 <= y < h): last = None; break
            if m[y, x]: last = r
            elif last is not None and r - last > 40: break
        if last and last > 150: out.append(last)
    return np.percentile(out, 50)


def colours(a, c, R, asp=0.8):
    """the dosa's own cooked green and pink, so the new rings look cooked like the rest of it"""
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(int)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    gm = (H >= 19) & (H <= 30) & (S > 150) & (V < 150) & (V > 60)
    pm = (H < 11) & (S > 120) & (V > 60)
    g = np.median(lab[gm], 0) if gm.sum() > 300 else np.float32([115, 122, 160])
    p = np.median(lab[pm], 0) if pm.sum() > 300 else np.float32([110, 160, 140])
    return g, p


R_ref = dosa_radius(A, c_ref); GREEN, PINK = colours(A, c_ref, R_ref)
print('centre', c_ref, 'radius', R_ref, 'green', GREEN, 'pink', PINK, file=sys.stderr)
def dosa_shape(a):        # the dosa itself, shadowed parts too; the pan (grey) never; holes filled
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
    H = hsv[..., 0]       # dosa hues only (red, orange, yellow, green); the pan is blue-grey
    m = ((hsv[..., 1] > 100) & (hsv[..., 2] > 20) & ((H <= 33) | (H >= 160))).astype(np.uint8)   # shadowed pan: H~40, S~75
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n_, lb_, st_, _ = cv2.connectedComponentsWithStats(m)
    keep = [j for j in range(1, n_) if st_[j, 4] > 20000]          # the spatula can cut the dosa in two
    m = np.isin(lb_, keep).astype(np.uint8)
    cs = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    cv2.drawContours(m, cs, -1, 1, cv2.FILLED)                      # fill holes (dark specks on the dosa)
    return cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32)
# her note (v31: the colour flickered at the edges): the shape is averaged with its neighbours in time
SH = {i: dosa_shape(rd(i)) for i in range(max(first, start) - 1, last + 2) if os.path.exists(f'{src}/{i:03d}.png')}

os.makedirs(dst, exist_ok=True)
for i in range(first, last + 1):
    a = rd(i)
    if i >= start:
        M = sm[i - start].reshape(2, 3); sc = np.hypot(M[0, 0], M[1, 0])
        c = M @ np.r_[c_ref, 1]
        nb = [SH[j] for j in (i - 1, i, i + 1) if j in SH and first <= j <= last]
        sp = spatula(a)
        dosa = (0.25 * nb[0] + 0.5 * SH[i] + 0.25 * nb[-1]) * (1 - sp)   # the dosa you see: shadow in, steel and pan out
        lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
        hard = (dosa > 0.5).astype(np.float32)
        low7, low60 = mblur(lab, hard, 7), mblur(lab, hard, 60)
        tgt, pull = swirl_rings(a.shape, c, R_ref * sc, GREEN, PINK)
        out = np.empty_like(lab)
        # light: the dosa's soft light, with shadows halved so no ring goes brown under the spatula, pulled to the
        # ring's own light; its grain kept exactly as filmed (her note: 'see the grains')
        base = low60[..., 0] + 0.5 * (low7[..., 0] - low60[..., 0])
        out[..., 0] = base + pull * (tgt[..., 0] - base) + (lab[..., 0] - low7[..., 0])
        # colour: wholly the ring's own (her note v31: the yellow flickered in and out), with a trace of the batter's
        # fine speckle so it still looks cooked
        out[..., 1:] = tgt[..., 1:] + 0.25 * (lab[..., 1:] - low7[..., 1:])
        out[..., 1:] = cv2.GaussianBlur(out[..., 1:], (0, 0), 1.2)
        o = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        m = cv2.GaussianBlur(dosa, (0, 0), 1.5)[..., None]
        a = (o * m + a * (1 - m)).astype(np.uint8)
    cv2.imwrite(f'{dst}/{i:03d}.png', a)
