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

os.makedirs(dst, exist_ok=True)
for i in range(first, last + 1):
    a = rd(i)
    if i >= start:
        M = sm[i - start].reshape(2, 3); sc = np.hypot(M[0, 0], M[1, 0])
        c = M @ np.r_[c_ref, 1]
        st = 1.0   # her note (v28: 'it spreads at once after the drop'): full from the landing, never growing on screen
        gg = grow(a, c, 400 * w / 1080 * sc, 0.55 * st)   # only the inner rings grow: the dosa's own edge never moves
        # her note (v27: 'what is changed?'): the yellow ring made clearly yellow, same hue, more vivid and lighter
        hsv = cv2.cvtColor(gg, cv2.COLOR_BGR2HSV).astype(np.float32)
        yel = (np.clip((hsv[..., 1] - 70) / 30, 0, 1) * np.clip(1 - np.abs(hsv[..., 0] - 21) / 10, 0, 1)
               * np.clip((hsv[..., 2] - 70) / 30, 0, 1))
        yel = cv2.GaussianBlur(yel, (0, 0), 3)[..., None] * st
        lab = cv2.cvtColor(gg, cv2.COLOR_BGR2LAB).astype(np.float32)
        lab[..., 0] += 22 * yel[..., 0]; lab[..., 1:] = 128 + (lab[..., 1:] - 128) * (1 + 0.45 * yel)
        gg = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        o = (cooked_ring(gg, c, t=ORANGE, inner=0.55, pull_L=0.5, pull_ab=1.0) * st + gg * (1 - st)).astype(np.uint8)
        # her note ('see the grains'): the dosa's own grain stays at its own size and place; only the colours and
        # the soft light of the rings come from the grown picture
        lo, la = cv2.cvtColor(o, cv2.COLOR_BGR2LAB).astype(np.float32), cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
        lo[..., 0] = cv2.GaussianBlur(lo[..., 0], (0, 0), 4) + la[..., 0] - cv2.GaussianBlur(la[..., 0], (0, 0), 4)
        lo[..., 1:] = cv2.GaussianBlur(lo[..., 1:], (0, 0), 1.5)
        o = cv2.cvtColor(np.clip(lo, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        hsv0 = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)    # only on the dosa itself: the spatula and pan are never touched
        dm = ((hsv0[..., 1] > 60) & (hsv0[..., 2] > 45)).astype(np.uint8)
        dm = cv2.morphologyEx(dm, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        dm = cv2.GaussianBlur(dm.astype(np.float32), (0, 0), 2)[..., None]
        a = (o * dm + a * (1 - dm)).astype(np.uint8)
    cv2.imwrite(f'{dst}/{i:03d}.png', a)
print('tracked', len(P), 'of', last - start + 1, 'frames', file=sys.stderr)
