# Per-person face stats (you / Mummy ji) for every scene after the grade. run() returns {scene: {who: (Y, warm, sat, shine)}}.
import sys, json, numpy as np
sys.argv = sys.argv[:1]
import grade as G
from facecheck import faces, skin
ONLY = {3: 'mom', 12: 'mom', 2: 'you', 5: 'you', 13: 'you', 14: 'you'}
SC = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14]
FR = {s: G.frames(s, n=4, w=1080, h=1920) for s in SC}
BX = {s: [faces(f) for f in FR[s]] for s in SC}
def run(P, scenes=SC):
    out = {}
    for s in scenes:
        acc = {'you': [], 'mom': []}
        for f, bs in zip(FR[s], BX[s]):
            a = np.clip(G.apply(f, P[str(s)]), 0, 1)
            for b in bs:
                who = ONLY.get(s) or ('you' if b[0] + b[2] / 2 < 540 else 'mom')
                acc[who].append(skin(a, b))
        r = {}
        for who, L in acc.items():
            if not L: continue
            c = np.concatenate(L); Y = G.lum(c); m = np.median(c, 0)
            r[who] = (float(np.median(Y)) * 100, float((m[0] - m[2]) / m.mean()) * 100,
                      float(((c.max(1) - c.min(1)) / np.maximum(c.max(1), 1e-6)).mean()) * 100, float((Y > .85).mean()) * 100)
        out[s] = r
    return out
if __name__ == '__main__':
    P = json.load(open('params.json'))
    for s, r in run(P).items():
        print(s, ' | '.join(f"{w}: Y {v[0]:.0f} warm {v[1]:.0f} sat {v[2]:.0f} shine {v[3]:.1f}" for w, v in r.items()))
