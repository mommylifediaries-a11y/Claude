import sys, json
sys.path.insert(0, '.')
import tune as T
p = T.P['14']
for key, lo, hi, side, tgt in [('wb', p['wb'] - .2, p['wb'] + .2, 0, 27), ('sat', .95, 1.2, 1, 66)]:
    for _ in range(10):
        p[key] = (lo + hi) / 2
        if T.meas(14, p)[side][1] < tgt: lo = p[key]
        else: hi = p[key]
print('scene 14', round(p['wb'], 3), round(p['sat'], 3), T.meas(14, p))
json.dump(T.P, open('params.json', 'w'), indent=1)
