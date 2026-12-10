# Skin and wall: camera original vs current grade, every scene with a face.
import sys, json, numpy as np
sys.path.insert(0, '.')
import fixall as A, grade as G
L = np.array([.2126, .7152, .0722])
def tone(px):
    m = np.median(px, 0); c = (px.max(1) - px.min(1)).mean() / max(px.mean(), 1e-3)
    return m @ L * 100, (m[0] - m[2]) / m.mean() * 100, (m[1] - (m[0] + m[2]) / 2) / m.mean() * 100, c * 100
def run():
 for s in range(1, 15):
     O, N = [], []
     for f, b in zip(A.T.FR[s], A.T.BOX[s]):
         if not b: continue
         x, y, w, h = [v // 2 for v in b[0]]; sl = (slice(y + h // 4, y + 3 * h // 4), slice(x + w // 4, x + 3 * w // 4))
         O.append(f[sl].reshape(-1, 3)); N.append(np.clip(G.apply(f, A.T.P[str(s)]), 0, 1)[sl].reshape(-1, 3))
     if O:
         o, n = tone(np.concatenate(O)), tone(np.concatenate(N))
         print(f"skin {s:2}: camera Y {o[0]:4.1f} warm {o[1]:4.1f} green {o[2]:5.1f} sat {o[3]:4.1f} | now Y {n[0]:4.1f} warm {n[1]:4.1f} green {n[2]:5.1f} sat {n[3]:4.1f}", flush=True)

if __name__ == '__main__': run()
