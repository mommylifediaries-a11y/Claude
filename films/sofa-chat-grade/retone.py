# User: skin went white and cold. Keep each person's own camera skin tone (only half-way toward the common tone),
# brighten faces only half-way, and make the wall cream with a wall-only correction that does not touch skin.
import sys, json, numpy as np
sys.path.insert(0, '.')
import fixall as A, fixwide as W, grade as G
import skincheck as K
CAM_WARM, CAM_Y = 72.0, 48.0
def cam(s):
    O = []
    for f, b in zip(A.T.FR[s], A.T.BOX[s]):
        if b: x, y, w, h = [v // 2 for v in b[0]]; O.append(f[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4].reshape(-1, 3))
    return K.tone(np.concatenate(O))
def now(s, p):
    N = []
    for f, b in zip(A.T.FR[s], A.T.BOX[s]):
        if b: x, y, w, h = [v // 2 for v in b[0]]; N.append(np.clip(G.apply(f, p), 0, 1)[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4].reshape(-1, 3))
    return K.tone(np.concatenate(N))
def wall(s, p): return W.wall(s, p) if s in (1, 4, 6, 8) else A.wall(s, p)
for s in [1, 2, 3, 4, 5, 7, 8, 9, 10, 12, 13, 14]:
    c = cam(s); p = A.T.P[str(s)]
    p.update(wb=0.0, tint=0.0, sat=1.0, flift=0.0, wwb=0.0, wtint=0.0)
    tY, tW, tG, tS = c[0] + .5 * max(0, CAM_Y - c[0]), c[1] + .5 * (CAM_WARM - c[1]), c[2], max(c[3], 60)
    wW, wG = (14.5, 3.5) if s in (1, 4, 6, 8) else (15.0, 3.3) if s == 14 else (13.5, 3.3)
    for _ in range(2):
        A.bis(p, 'lift', -.05, .2, lambda p: now(s, p)[0], tY)
        A.bis(p, 'wb', -.3, .3, lambda p: now(s, p)[1], tW)
        A.bis(p, 'tint', -.15, .15, lambda p: -now(s, p)[2], -tG)
        A.bis(p, 'sat', .85, 1.2, lambda p: now(s, p)[3], tS)
        A.bis(p, 'wwb', -.4, .4, lambda p: wall(s, p)[0], wW)
        A.bis(p, 'wtint', -.2, .3, lambda p: -wall(s, p)[1], -wG)
    n = now(s, p); w = wall(s, p)
    print(f"retone {s:2}: camera Y {c[0]:4.1f} warm {c[1]:4.1f} green {c[2]:5.1f} sat {c[3]:4.1f} | now Y {n[0]:4.1f} warm {n[1]:4.1f} green {n[2]:5.1f} sat {n[3]:4.1f} | wall {w[0]:4.1f} {w[1]:4.1f}", flush=True)
    json.dump(A.T.P, open('params.json', 'w'), indent=1)
