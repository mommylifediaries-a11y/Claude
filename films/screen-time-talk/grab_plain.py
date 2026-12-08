# Saves frames of the finished picture WITHOUT subtitles, a few per subtitle cue, for place_subs.py (face check).
# Usage: python grab_plain.py <part> <parts>   (runs one slice of the film; frames go to out/plain/)
import sys, os, cv2
part, parts = int(sys.argv[1]), int(sys.argv[2]); sys.argv = ['render.py']
import render as R
R.SUBTITLES = False
os.makedirs('out/plain', exist_ok=True)
want = set()
for a, b, l1, l2 in R.SUBS:
    for t in (a + .2, a + (b - a) / 3, a + 2 * (b - a) / 3, b - .2): want.add(int(round(t * R.FPS)))
want = sorted(want); lo = part * R.NFRAMES // parts; hi = (part + 1) * R.NFRAMES // parts
mine = {f for f in want if lo <= f < hi}
if mine:
    _imw = cv2.imwrite
    def imw(name, img, *a):   # write small copies under out/plain/<frame>.jpg
        f = int(round(float(name.split('still-')[1][:-4]) * R.FPS)); return _imw(f'out/plain/{f}.jpg', cv2.resize(img, (540, 960)))
    R.cv2.imwrite = imw
    R.run(max(0, min(mine) - 1), max(mine) + 1, mine)
print('done', part, len(mine))
