# Wide shots 1 and 8: faces darker and more orange than the close shots. Lift faces only, match skin colour.
import sys, json
sys.path.insert(0, '.')
import fixall as A
for s in (1, 8):
    p = A.T.P[str(s)]
    print('before', s, [round(float(v), 1) for v in A.skin(s, p)], 'boxes', [len(b) for b in A.T.BOX[s]], flush=True)
    A.bis(p, 'sat', .85, 1.1, lambda p: A.skin(s, p)[1], A.SKIN)
    A.bis(p, 'flift', 0, .08, lambda p: A.skin(s, p)[0], 48)
    print('after', s, [round(float(v), 1) for v in A.skin(s, p)], [round(float(v), 1) for v in A.wall(s, p)], {k: round(p[k], 3) for k in ('sat', 'flift')}, flush=True)
json.dump(A.T.P, open('params.json', 'w'), indent=1)
