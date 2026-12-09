import sys, json
sys.path.insert(0, '.')
import tune as T
p = T.P['9']
for key, lo, hi, idx, tgt in [('flift', 0, .15, 0, 50), ('sat', .9, 1.15, 1, 70)]:
    for _ in range(10):
        p[key] = (lo + hi) / 2
        if T.meas(9, p)[1][idx] < tgt: lo = p[key]
        else: hi = p[key]
print('scene 9', {k: round(p[k], 3) for k in ('flift', 'sat')}, T.meas(9, p))
print('scene 14', T.meas(14, T.P['14']))
json.dump(T.P, open('params.json', 'w'), indent=1)
