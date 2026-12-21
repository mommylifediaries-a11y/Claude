"""Idea B (her note v32): the round raw swirl melts into the round cooked dosa.

The two shots are lined up on their rings: the swirl drifts in until its centre and size sit on the cooked dosa's
rings, while the cooked dosa starts lined up on the swirl and settles back to its own framing; a soft dissolve joins
them. No wipe, no shape: only the rings carry over.

usage: python3 match_melt.py frames/ cut half  sx sy sr  dx dy dr
  frames/%03d.png, cut = first frame of the cooked dosa, half = frames each side of the cut;
  (sx, sy, sr) the swirl's ring centre and radius in the frame before the cut, (dx, dy, dr) the dosa's in the cut frame.
  Frames are rewritten in place.
"""
import sys, cv2, numpy as np

d, cut, half = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sx, sy, sr, dx, dy, dr = map(float, sys.argv[4:10])
rd = lambda i: cv2.imread(f'{d}/{i:03d}.png')
S, D = rd(cut - 1), rd(cut)
h, w = S.shape[:2]
src = {i: rd(i) for i in range(cut - half, cut + half)}


def sim(cx, cy, k, tx, ty):
    """scale by k about (cx, cy), then move that point to (tx, ty)"""
    return np.float32([[k, 0, tx - k * cx], [0, k, ty - k * cy]])


def ease(u): return u * u * (3 - 2 * u)


for j, i in enumerate(range(cut - half, cut + half)):
    u = (j + 0.5) / (2 * half)           # 0 -> 1 across the join
    e = ease(u)
    sw = src[i] if i < cut else S        # the swirl: its own frames, then its last one
    do = src[i] if i >= cut else D       # the dosa: its first frame early, then its own frames
    # swirl: from its own framing to sitting on the dosa's rings
    k1 = 1 + (dr / sr - 1) * e
    A = sim(sx, sy, k1, sx + (dx - sx) * e, sy + (dy - sy) * e)
    # dosa: from sitting on the swirl's rings to its own framing
    k2 = (sr / dr) + (1 - sr / dr) * e
    B = sim(dx, dy, k2, dx + (sx - dx) * (1 - e), dy + (sy - dy) * (1 - e))
    a = cv2.warpAffine(sw, A, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    b = cv2.warpAffine(do, B, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    al = ease(np.clip((u - 0.2) / 0.6, 0, 1))
    out = a.astype(np.float32) * (1 - al) + b.astype(np.float32) * al
    cv2.imwrite(f'{d}/{i:03d}.png', np.clip(out, 0, 255).astype(np.uint8))
