# Last outliers from verify.py: scene 1 wall a bit warm; scene 14 skin too warm, face too bright, wall slightly pink.
import sys, json
sys.path.insert(0, '.')
import fixall as A, fixwide as W
p = A.T.P['1']; A.bis(p, 'wb', p['wb'] - .1, p['wb'] + .05, lambda p: W.wall(1, p)[0], 13.8)
p = A.T.P['14']
A.bis(p, 'tint', -.05, p['tint'], lambda p: -A.wall(14, p)[1], -2.5)
A.bis(p, 'sat', .85, 1.05, lambda p: A.skin(14, p)[1], A.SKIN)
A.bis(p, 'lift', 0, p['lift'], lambda p: A.skin(14, p)[0], 54)
print('touch', W.wall(1, A.T.P['1']), A.wall(14, p), A.skin(14, p), flush=True)
json.dump(A.T.P, open('params.json', 'w'), indent=1)
