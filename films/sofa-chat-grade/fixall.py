# Every scene: one light cream wall (no green, not yellow), same skin colour, scene 9 face 47. Writes params.json.
import sys, json, numpy as np
sys.path.insert(0, '.')
import tune as T, grade as G
WARM, GREEN, SKIN = 13.5, 3.3, 70
CLOSE = [2, 3, 5, 7, 9, 10, 12, 13, 14]
def wall(s, p):
    W = []
    for f in T.FR[s]:
        a = np.clip(G.apply(f, p), 0, 1); top = a[40:260].reshape(-1, 3); Y = top @ [.2126, .7152, .0722]
        W.append(top[(Y > .35) & (Y < .97) & (top.max(1) - top.min(1) < .25)])
    m = np.median(np.concatenate(W), 0); return (m[0] - m[2]) * 100, (m[1] - (m[0] + m[2]) / 2) * 100
def skin(s, p):
    C = []
    for f, b in zip(T.FR[s], T.BOX[s]):
        if b:
            a = np.clip(G.apply(f, p), 0, 1); x, y, w, h = [v // 2 for v in b[0]]
            C.append(a[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4].reshape(-1, 3))
    m = np.median(np.concatenate(C), 0)
    return m @ [.2126, .7152, .0722] * 100, (m[0] - m[2]) / m.mean() * 100, (m[1] - (m[0] + m[2]) / 2) / m.mean() * 100
def bis(p, key, lo, hi, f, tgt, n=9):
    for _ in range(n):
        p[key] = (lo + hi) / 2
        if f(p) < tgt: lo = p[key]
        else: hi = p[key]
def run():
 for s in range(1, 15):
      p = T.P[str(s)]; p.setdefault('tint', 0)
      for _ in range(2):
          bis(p, 'tint', -.15, .25, lambda p: -wall(s, p)[1], -GREEN)
          bis(p, 'wb', p['wb'] - .2, p['wb'] + .2, lambda p: wall(s, p)[0], WARM)
          if s in CLOSE: bis(p, 'sat', .9, 1.15, lambda p: skin(s, p)[1], SKIN)
      if s == 9: bis(p, 'flift', 0, .1, lambda p: skin(s, p)[0], 47)
      w = wall(s, p); k = skin(s, p) if s in CLOSE else None
      print(f"fix {s:2}: wall warm {w[0]:5.1f} green {w[1]:4.1f} | " + (f"face {k[0]:4.1f} skin warm {k[1]:4.1f} green {k[2]:5.1f} sat {p['sat']:.2f}" if k else "wide/no face"), flush=True)
      json.dump(T.P, open('params.json', 'w'), indent=1)

if __name__ == '__main__': run()
