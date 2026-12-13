"""Clean a rembg cut-out so its edges look right when it moves over another shot.
- drops stray specks (pieces smaller than --min, as a share of the biggest piece), optionally keeps only the biggest piece
- optional --fill: fills holes (e.g. a phone booth's glass panes keep what is seen through them)
- pulls the edge in by --erode px and softens it a little, so no background rim is left
- colour decontamination: edge pixels take the colour of the subject just inside, so no halo of the old background
Usage: python cleancut.py frame.png raw_cut.png out.png [--min 0.02] [--largest] [--fill] [--erode 1] [--box x0,y0,x1,y1]
(raw_cut can be a crop of the frame placed at --at x,y)"""
import sys, argparse
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument('frame'); ap.add_argument('raw'); ap.add_argument('out')
ap.add_argument('--min', type=float, default=.02); ap.add_argument('--largest', action='store_true')
ap.add_argument('--fill', action='store_true'); ap.add_argument('--erode', type=int, default=1)
ap.add_argument('--at', default='0,0'); ap.add_argument('--box', default=None)
a = ap.parse_args()
im = cv2.imread(a.frame); H, W = im.shape[:2]
raw = cv2.imread(a.raw, cv2.IMREAD_UNCHANGED)
al = np.zeros((H, W), np.float32); x, y = map(int, a.at.split(','))
al[y:y + raw.shape[0], x:x + raw.shape[1]] = raw[:, :, 3] / 255.
if a.box:
    x0, y0, x1, y1 = map(int, a.box.split(',')); keep = np.zeros_like(al); keep[y0:y1, x0:x1] = 1; al *= keep
m = (al > .5).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
if n > 1:
    big = st[1:, cv2.CC_STAT_AREA].max()
    ok = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= (big if a.largest else big * a.min)]
    keep = np.isin(lab, ok).astype(np.float32)
    keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))          # keep soft edges around kept pieces
    al *= keep
if a.fill:
    solid = (al > .5).astype(np.uint8); ff = solid.copy(); pad = np.zeros((H + 2, W + 2), np.uint8)
    cv2.floodFill(ff, pad, (0, 0), 1); holes = (ff == 0)
    al[holes] = 1
if a.erode > 0:
    al = cv2.erode(al, np.ones((2 * a.erode + 1, 2 * a.erode + 1), np.uint8))
al = cv2.GaussianBlur(al, (0, 0), .8)
al = np.clip((al - .08) / .84, 0, 1)                             # firm up the edge
# decontaminate: colours near the edge come from inside the subject
inside = (al > .97).astype(np.uint8)
fix = ((al > .01) & (inside == 0)).astype(np.uint8)
col = cv2.inpaint(im, cv2.dilate(fix, np.ones((3, 3), np.uint8)) & (1 - inside), 4, cv2.INPAINT_TELEA) if fix.any() else im
col = np.where(inside[:, :, None] > 0, im, col)
out = np.dstack([col, (al * 255).astype(np.uint8)])
cv2.imwrite(a.out, out); print('ok', a.out)
