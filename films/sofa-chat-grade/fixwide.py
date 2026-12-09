# Wide shots 1, 4, 6, 8: the earlier wall check looked at the paintings, not the wall, so the wall went yellow.
# Measure the real wall (between paintings and sofa), match it to the close shots; then faces in 1 and 8.
import sys, json, numpy as np
sys.path.insert(0, '.')
import fixall as A, grade as G
def wall(s, p):
    W = []
    for f in A.T.FR[s]:
        a = np.clip(G.apply(f, p), 0, 1); band = a[240:520].reshape(-1, 3); Y = band @ [.2126, .7152, .0722]
        W.append(band[(Y > .55) & (Y < .97) & (band.max(1) - band.min(1) < .25)])
    m = np.median(np.concatenate(W), 0); return (m[0] - m[2]) * 100, (m[1] - (m[0] + m[2]) / 2) * 100
def run():
 for s in (1, 4, 6, 8):
      p = A.T.P[str(s)]
      for _ in range(2):
          A.bis(p, 'tint', -.15, .25, lambda p: -wall(s, p)[1], -3.5)
          A.bis(p, 'wb', p['wb'] - .2, p['wb'] + .2, lambda p: wall(s, p)[0], 14.5)
      if s in (1, 8):
          A.bis(p, 'sat', .85, 1.1, lambda p: A.skin(s, p)[1], A.SKIN)
          A.bis(p, 'flift', 0, .08, lambda p: A.skin(s, p)[0], 48)
      w = wall(s, p); k = A.skin(s, p) if s in (1, 8) else ()
      print(f"wide {s}: wall warm {w[0]:.1f} green {w[1]:.1f} | face/skin {[round(float(v), 1) for v in k]}", flush=True)
      json.dump(A.T.P, open('params.json', 'w'), indent=1)

if __name__ == '__main__': run()
