"""The folded rainbow dosa, worked on apart from the main reel (her note, v27).

Its green-yellow-orange rings are grown around one fixed point on the dosa, tracked with the camera, so the rings never
move on their own (her note: the dosa went up and down). The inner part of the yellow half-ring turns a clear natural
carrot orange, like the swirl; the yellow keeps its colour.

usage: python3 dosa_clip.py frames_in/ frames_out/ first last ref [start_full]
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
orb = cv2.ORB_create(3000)
g = lambda a: cv2.cvtColor(a, cv2.COLOR_BGR2GRAY)
def on_dosa(a):          # track the dosa itself (it slides and settles on the pan), not the pan or the spatula
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] > 70) & (hsv[..., 2] > 50)).astype(np.uint8) * 255
    return cv2.erode(m, np.ones((15, 15), np.uint8))
kr, dr = orb.detectAndCompute(g(A), on_dosa(A))
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

# camera move from the reference to every frame: a similarity (shift, scale, turn), outliers (the spatula) dropped
P = {}
for i in range(start, last + 1):
    b_ = rd(i); k, d = orb.detectAndCompute(g(b_), on_dosa(b_))
    if d is None: continue
    m = bf.match(dr, d)
    if len(m) < 30: continue
    s = np.float32([kr[x.queryIdx].pt for x in m]); t = np.float32([k[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(s, t, ransacReprojThreshold=4)
    if M is not None and inl.sum() > 25: P[i] = M
ks = sorted(P)
# smooth each number of the transform over time so the rings ride with the dosa without any shake of their own
arr = np.array([P[i].ravel() for i in ks])
full = np.array([np.array([np.interp(i, ks, arr[:, j]) for j in range(6)]) for i in range(start, last + 1)])
sm = np.array([np.convolve(np.pad(full[:, j], 3, mode='edge'), np.ones(7) / 7, 'valid') for j in range(6)]).T


def swirl_rings(a, c, R, green, pink, asp=0.8):
    """her note (v30): the folded dosa shows the same rings as the full swirl, in the same widths. Measured on the
    swirl (share of the radius, centre to edge): white 0-28%, orange 28-43%, yellow 43-59%, green 59-82%, pink to the
    rim. Folded, the dosa is a half circle around the middle of the fold, so the same widths are laid around that
    point. Colours are pulled on a soft base so the batter's own grain and light stay; edges wander a little."""
    h, w_ = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w_].astype(np.float32)
    dx, dy = xx - c[0], (yy - c[1]) / asp; th = np.arctan2(dy, dx)
    rn = np.hypot(dx, dy) / R * (1 + 0.025 * np.sin(3 * th + 0.7) + 0.015 * np.sin(8 * th + 2.1))
    sg = lambda x: 1 / (1 + np.exp(-x)); f = 0.012
    band = lambda lo, hi: sg((rn - lo) / f) * sg((hi - rn) / f) if lo > 0 else sg((hi - rn) / f)
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); low = cv2.GaussianBlur(lab, (0, 0), 7)
    zones = [(band(0, 0.28), (200, 131, 144), 0.7, 0.85),       # white centre
             (band(0.28, 0.43), ORANGE, 0.5, 1.0),               # orange
             (band(0.43, 0.59), (172, 131, 186), 0.6, 0.9),      # yellow
             (band(0.59, 0.82), green, 0.5, 0.9),                # green
             (band(0.82, 1.20), pink, 0.5, 0.8)]                 # pink to the rim
    out = lab.copy()
    for wz, t, pl, pab in zones:
        wz = wz.astype(np.float32)[..., None]; t = np.float32(t)
        tgt = lab.copy(); tgt[..., 0] += pl * (t[0] - low[..., 0]); tgt[..., 1:] += pab * (t[1:] - low[..., 1:])
        out = out * (1 - wz) + tgt * wz
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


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
os.makedirs(dst, exist_ok=True)
for i in range(first, last + 1):
    a = rd(i)
    if i >= start:
        M = sm[i - start].reshape(2, 3); sc = np.hypot(M[0, 0], M[1, 0])
        c = M @ np.r_[c_ref, 1]
        st = 1.0   # her note (v28: 'it spreads at once after the drop'): full from the landing, never growing on screen
        o = swirl_rings(a, c, R_ref * sc, GREEN, PINK)   # no stretching: the rings are laid on, widths as the swirl
        # her note ('see the grains'): the dosa's own grain stays at its own size and place; only the colours and
        # the soft light of the rings come from the grown picture
        lo, la = cv2.cvtColor(o, cv2.COLOR_BGR2LAB).astype(np.float32), cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
        lo[..., 0] = cv2.GaussianBlur(lo[..., 0], (0, 0), 4) + la[..., 0] - cv2.GaussianBlur(la[..., 0], (0, 0), 4)
        lo[..., 1:] = cv2.GaussianBlur(lo[..., 1:], (0, 0), 1.5)
        o = cv2.cvtColor(np.clip(lo, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        hsv0 = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)    # only on the dosa itself: the spatula and pan are never touched
        dm = ((hsv0[..., 1] > 60) & (hsv0[..., 2] > 45)).astype(np.uint8)
        dm = cv2.morphologyEx(dm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n_, lb_, st_, _ = cv2.connectedComponentsWithStats(dm)          # the dosa itself only: no specks on the pan
        if n_ > 1: dm = (lb_ == 1 + np.argmax(st_[1:, 4])).astype(np.uint8)
        dm = cv2.erode(dm, np.ones((5, 5), np.uint8))
        dm = cv2.GaussianBlur(dm.astype(np.float32), (0, 0), 2)[..., None]
        a = (o * dm + a * (1 - dm)).astype(np.uint8)
    cv2.imwrite(f'{dst}/{i:03d}.png', a)
print('tracked', len(P), 'of', last - start + 1, 'frames', file=sys.stderr)
