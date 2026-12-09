# Same skin colour in every close shot: adjust saturation so face warmth is about 70.
import sys, json
sys.path.insert(0, '.')
import tune as T
for s in [2, 3, 5, 7, 9, 10, 12, 13, 14]:
    p = T.P[str(s)]; lo, hi = .8, 1.25
    for _ in range(10):
        p['sat'] = (lo + hi) / 2
        if T.meas(s, p)[1][1] < 70: lo = p['sat']
        else: hi = p['sat']
    w, f = T.meas(s, p); print(f"scene {s:2}: sat {p['sat']:.2f} wall warm {w[1]:.1f} | face Y {f[0]:.1f} warm {f[1]:.1f}")
json.dump(T.P, open('params.json', 'w'), indent=1)
