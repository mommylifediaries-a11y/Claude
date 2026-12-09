# Scene 14: the full cream match turned the blue top electric and the wall grey. Use a lighter touch.
import sys, json
sys.path.insert(0, '.')
import fixall as A
p = A.T.P['14']; p['sat'] = 1.0
for _ in range(2):
    A.bis(p, 'tint', -.15, .25, lambda p: -A.wall(14, p)[1], -A.GREEN)
    A.bis(p, 'wb', p['wb'] - .2, p['wb'] + .2, lambda p: A.wall(14, p)[0], 20)
print('fix14', A.wall(14, p), A.skin(14, p), {k: round(p[k], 3) for k in ('wb', 'tint', 'sat')})
json.dump(A.T.P, open('params.json', 'w'), indent=1)
