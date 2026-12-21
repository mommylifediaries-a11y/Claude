"""The rainbow batter being poured in rings (her note, v30: 'make the round one as perfect as the folded one').

The batter on the pan is laid out in the same rings, in the same widths, as the finished swirl (share of the radius,
centre to edge): white 0-28%, orange 28-43%, yellow 43-59%, green 59-82%, pink to the rim. The batter circle is found
on every frame (an ellipse fitted to the batter) and smoothed over time, so the rings sit still on the pan. Her hand
and the steel bowl are never painted; the batter's own gloss and grain stay (colours pulled on a soft base).

usage: python3 swirl_clip.py frames_in/ frames_out/ first last
"""
import sys, os, cv2, numpy as np

src, dst, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
WHITE, ORANGE, YELLOW, GREEN, PINK = (222, 129, 138), (197, 145, 177), (197, 129, 187), (156, 117, 172), (99, 161, 140)
ZONES = [(0, 0.28, WHITE), (0.28, 0.43, ORANGE), (0.43, 0.59, YELLOW), (0.59, 0.82, GREEN), (0.82, 1.02, PINK)]
rd = lambda i: cv2.imread(f'{src}/{i:03d}.png')


def classes(a):
    hsv = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 2), cv2.COLOR_BGR2HSV).astype(np.int32)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    tex = cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 3)), (0, 0), 4)
    batter = ((((H >= 160) | (H < 6)) & (S > 90) & (V > 80)) | ((H >= 6) & (H < 45) & (S > 80) & (V > 110))
              | ((S < 60) & (V > 200) & (tex < 6)))
    steel = (S < 60) & ~((V > 200) & (tex < 6))                 # the bowl: grey, or bright with reflections
    skin = (H >= 3) & (H < 22) & (S > 50) & (S < 175) & (V > 70) & (V < 215)
    return batter, steel, skin


def protect(a, inside):
    """her hand and the bowl, inside the batter circle only: grey or shiny steel (the bowl, with the batter in it), and
    skin reaching in from the left edge of the frame; a margin around both"""
    hsv = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 1.5), cv2.COLOR_BGR2HSV).astype(np.int32)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    tex = cv2.GaussianBlur(np.abs(g - cv2.GaussianBlur(g, (0, 0), 3)), (0, 0), 4)
    h, w = a.shape[:2]
    steel = (((S < 50) & (V > 120) & (tex >= 5)) | ((S < 35) & (V > 80) & (V < 205))) & inside
    st_ = cv2.morphologyEx(steel.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, stt, _ = cv2.connectedComponentsWithStats(st_)
    bowl = np.zeros((h, w), np.uint8)
    for k in range(1, n):
        if stt[k, 4] > 2500: bowl |= (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(bowl, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = np.zeros((h, w), np.uint8)
    for cn in cnts: cv2.drawContours(hull, [cv2.convexHull(cn)], -1, 1, -1)     # the bowl with the batter inside it
    skin = ((H >= 3) & (H < 15) & (S > 85) & (S < 190) & (V > 60) & (V < 180)).astype(np.uint8)   # her hand: darker than the batter
    skin = cv2.morphologyEx(cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    n, lab, stt, _ = cv2.connectedComponentsWithStats(skin)
    hand = np.zeros((h, w), np.uint8)
    for k in range(1, n):
        x, y, bw, bh, ar = stt[k]
        if ar > 3000 and x <= 3: hand |= (lab == k).astype(np.uint8)
    m = cv2.dilate(hull | hand, np.ones((21, 21), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)


def circle(a):
    batter, _, _ = classes(a)
    m = cv2.morphologyEx(batter.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cnt = max(cnts, key=cv2.contourArea)
    hull = cv2.convexHull(cnt)
    (cx, cy), (ma, mi), ang = cv2.fitEllipse(hull)
    return np.array([cx, cy, ma / 2, mi / 2, ang])


E = {i: circle(rd(i)) for i in range(first, last + 1)}
arr = np.array([E[i] for i in range(first, last + 1)])
sm = np.array([np.convolve(np.pad(arr[:, j], 4, mode='edge'), np.ones(9) / 9, 'valid') for j in range(5)]).T
os.makedirs(dst, exist_ok=True)
sg = lambda x: 1 / (1 + np.exp(-x))
for i in range(first, last + 1):
    a = rd(i); h, w = a.shape[:2]
    cx, cy, ax, ay, ang = sm[i - first]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.radians(ang); dx, dy = xx - cx, yy - cy
    u = (dx * np.cos(t) + dy * np.sin(t)) / ax; v = (-dx * np.sin(t) + dy * np.cos(t)) / ay
    th = np.arctan2(v, u)
    rn = np.hypot(u, v) * (1 + 0.02 * np.sin(3 * th + 0.4) + 0.012 * np.sin(7 * th + 1.9))
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); low = cv2.GaussianBlur(lab, (0, 0), 6)
    out = lab.copy(); f = 0.01
    for lo, hi, col in ZONES:
        wz = (sg((rn - lo) / f) if lo > 0 else 1) * sg((hi - rn) / f)
        wz = wz.astype(np.float32)[..., None]; c = np.float32(col)
        tg = lab.copy(); tg[..., 0] += 0.8 * (c[0] - low[..., 0]); tg[..., 1:] += 0.95 * (c[1:] - low[..., 1:])
        out = out * (1 - wz) + tg * wz
    o = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    keep = protect(a, rn < 1.05)[..., None]
    inside = cv2.GaussianBlur((rn < 1.0).astype(np.float32), (0, 0), 2)[..., None]
    wgt = inside * (1 - keep)
    cv2.imwrite(f'{dst}/{i:03d}.png', (o * wgt + a * (1 - wgt)).astype(np.uint8))
print('done', last - first + 1, 'frames', file=sys.stderr)
