# Match every scene's wall to one warm cream, and lift scene 9's face only. Writes params.json.
import sys, json, numpy as np
sys.path.insert(0, '.')
import grade as G, facecheck as F
P = json.load(open('params.json'))
TARGET = {s: 18.0 for s in range(1, 15)}; TARGET[14] = 24.5; TARGET[11] = 23.0
FR = {s: G.frames(s, n=2, w=540, h=960) for s in range(1, 15)}
BOX = {s: [F.faces(f.repeat(2, 0).repeat(2, 1)) for f in FR[s]] for s in range(1, 15)}
def st(px):
    m = np.median(px, 0); return float(m @ [.2126, .7152, .0722]) * 100, float((m[0] - m[2]) / m.mean()) * 100
def meas(s, pp):
    W, Fc = [], []
    for f, b in zip(FR[s], BOX[s]):
        a = np.clip(G.apply(f, pp), 0, 1); top = a[40:260].reshape(-1, 3); Y = top @ [.2126, .7152, .0722]
        W.append(top[(Y > .35) & (Y < .97) & (top.max(1) - top.min(1) < .25)])
        if b: x, y, w, h = [v // 2 for v in b[0]]; Fc.append(a[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4].reshape(-1, 3))
    return st(np.concatenate(W)), (st(np.concatenate(Fc)) if Fc else None)
def run():
  for s in range(1, 15):
    p = P[str(s)]; lo, hi = p['wb'] - .25, p['wb'] + .25
    for _ in range(12):
        p['wb'] = (lo + hi) / 2
        if meas(s, p)[0][1] < TARGET[s]: lo = p['wb']
        else: hi = p['wb']
    if s == 9:
        lo, hi = 0, .15
        for _ in range(10):
            p['flift'] = (lo + hi) / 2
            if meas(s, p)[1][0] < 50: lo = p['flift']
            else: hi = p['flift']
    w, f = meas(s, p)
    print(f"scene {s:2}: wall Y {w[0]:.1f} warm {w[1]:.1f} | " + (f"face Y {f[0]:.1f} warm {f[1]:.1f}" if f else "no face"))
  json.dump(P, open('params.json', 'w'), indent=1)
if __name__ == '__main__': run()
