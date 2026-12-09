# Scene 7/10: wall back to the others' warmth. Scene 9: less green, face 47. Scene 14: no olive green, golden wall.
import sys, json, numpy as np
sys.path.insert(0, '.')
import tune as T, grade as G
def wall(s, p):
    W = []
    for f in T.FR[s]:
        a = np.clip(G.apply(f, p), 0, 1); top = a[40:260].reshape(-1, 3); Y = top @ [.2126, .7152, .0722]
        W.append(top[(Y > .35) & (Y < .97) & (top.max(1) - top.min(1) < .25)])
    m = np.median(np.concatenate(W), 0); return (m[0] - m[2]) * 100, (m[1] - (m[0] + m[2]) / 2) * 100
def bis(s, key, lo, hi, f, tgt):
    p = T.P[str(s)]
    for _ in range(10):
        p[key] = (lo + hi) / 2
        if f(p) < tgt: lo = p[key]
        else: hi = p[key]
for s in (7, 10):
    p = T.P[str(s)]; bis(s, 'wb', p['wb'], p['wb'] + .15, lambda p: wall(s, p)[0], 13.5)
for s, warm, green in ((9, 13.0, 3.4), (14, 18.0, 3.8)):
    for _ in range(2):
        p = T.P[str(s)]; bis(s, 'tint', -.1, .25, lambda p: -wall(s, p)[1], -green)
        bis(s, 'wb', p['wb'] - .15, p['wb'] + .2, lambda p: wall(s, p)[0], warm)
p = T.P['9']; bis(9, 'flift', 0, p['flift'], lambda p: T.meas(9, p)[1][0], 47)
for s in (7, 9, 10, 14):
    w = wall(s, T.P[str(s)]); f = T.meas(s, T.P[str(s)])[1]
    print(f"fix scene {s}: wall warm {w[0]:.1f} green {w[1]:.1f} | face Y {f[0]:.1f} skin warm {f[1]:.1f}")
json.dump(T.P, open('params.json', 'w'), indent=1)
