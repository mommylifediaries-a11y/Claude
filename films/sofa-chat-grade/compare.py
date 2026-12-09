# Wall tint (warm = R-B, green = G-(R+B)/2), contrast and face, after the grade, for every scene.
import sys, json, numpy as np
sys.path.insert(0, '.')
import tune as T, grade as G
for s in range(1, 15):
    W, A = [], []
    for f in T.FR[s][:1]:
        a = np.clip(G.apply(f, T.P[str(s)]), 0, 1); A.append(a); top = a[40:260].reshape(-1, 3); Y = top @ [.2126, .7152, .0722]
        W.append(top[(Y > .35) & (Y < .97) & (top.max(1) - top.min(1) < .25)])
    m = np.median(np.concatenate(W), 0); Ya = (A[0] @ [.2126, .7152, .0722]).ravel()
    print(f"scene {s:2}: wall warm {(m[0]-m[2])*100:5.1f} green {(m[1]-(m[0]+m[2])/2)*100:5.1f} | contrast {np.percentile(Ya,95)*100-np.percentile(Ya,5)*100:5.1f} mean {Ya.mean()*100:5.1f}")
