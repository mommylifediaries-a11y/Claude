# Check every scene after the grade: face, skin, wall, paintings and the blue top. Prints one row per scene.
import sys, json, numpy as np
sys.path.insert(0, '.')
import fixall as A, grade as G
WIDE = (1, 4, 6, 8)
L = np.array([.2126, .7152, .0722])
def tone(px):
    m = np.median(px, 0); return m @ L * 100, (m[0] - m[2]) / m.mean() * 100, (m[1] - (m[0] + m[2]) / 2) / m.mean() * 100
print(f"{'sc':>3} | {'face Y':>6} {'skin':>5} | {'wall Y':>6} {'warm':>5} {'green':>5} | {'paint Y':>7} {'colour':>6} | {'top Y':>5} {'blue':>5}")
for s in range(1, 15):
    P = A.T.P[str(s)]; F, W, Pa, C = [], [], [], []
    for f, b in zip(A.T.FR[s], A.T.BOX[s]):
        a = np.clip(G.apply(f, P), 0, 1)
        band = (a[240:520] if s in WIDE else a[40:260]).reshape(-1, 3); Y = band @ L
        W.append(band[(Y > .55) & (Y < .97) & (band.max(1) - band.min(1) < .25)])
        if s in WIDE: Pa.append(a[20:200].reshape(-1, 3))
        if b:
            x, y, w, h = [v // 2 for v in b[0]]
            F.append(a[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4].reshape(-1, 3))
            c = a[min(959, y + int(1.8 * h)):min(960, y + 3 * h), max(0, x - w // 2):x + int(1.5 * w)].reshape(-1, 3)
            C.append(c[(c[:, 2] > c[:, 0]) & (c @ L > .1)])
    row = f"{s:3} | "
    row += (lambda t: f"{t[0]:6.1f} {t[1]:5.1f} | ")(tone(np.concatenate(F))) if F else f"{'-':>6} {'-':>5} | "
    t = tone(np.concatenate(W)); row += f"{t[0]:6.1f} {t[1]:5.1f} {t[2]:5.1f} | "
    if Pa:
        pa = np.concatenate(Pa); row += f"{(pa @ L).mean() * 100:7.1f} {((pa.max(1) - pa.min(1)).mean()) * 100:6.1f} | "
    else: row += f"{'-':>7} {'-':>6} | "
    C = [c for c in C if len(c) > 50]
    if C:
        c = np.concatenate(C); m = np.median(c, 0); row += f"{m @ L * 100:5.1f} {(m[2] - m[0]) / m.mean() * 100:5.1f}"
    print(row, flush=True)
