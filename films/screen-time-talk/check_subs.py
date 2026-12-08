# Contact sheet: every subtitle drawn at its place on a frame without subtitles (out/plain), to check by eye.
import os, sys, numpy as np, cv2
sys.argv = ['render.py']
import render as R
tiles = []
for i, (a, b, l1, l2) in enumerate(R.SUBS):
    if i not in R.SUB_POS: continue
    for t in (a + .2, b - .2):
        f = int(round(t * R.FPS))
        if not os.path.exists(f'out/plain/{f}.jpg'): continue
        img = cv2.resize(cv2.imread(f'out/plain/{f}.jpg'), (R.W, R.H))
        img = R.draw_subs(img, t + 0.15 if t == a + .2 else t - .15, False)
        sm = cv2.resize(img, (270, 480)); cv2.putText(sm, str(i), (6, 30), 0, 1, (0, 0, 255), 2); tiles.append(sm)
while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[k:k + 8]) for k in range(0, len(tiles), 8)]
for n in range(0, len(rows), 3): cv2.imwrite(f'out/subs-check-{n // 3}.jpg', np.vstack(rows[n:n + 3]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(len(tiles))
