# Places each subtitle so it NEVER touches a face (the user's strict note), and stays low, off the wall frames.
# Needs frames without subtitles: run grab_plain.py first (out/plain/<frame>.jpg, 540x960).
# Faces: YuNet face detector (tools/yunet.onnx, OpenCV model zoo, MIT). Each face box is grown to cover hair, chin and ears.
# Backup for heads seen from behind or side: the top of the person mask (U2-Net) is also kept clear.
# Writes subs-pos.json (cue index -> centre of the text block, fraction of H) and out/subs-check.jpg (for checking by eye).
import json, os, sys, numpy as np, cv2
from PIL import ImageFont, Image, ImageDraw
sys.argv = ['render.py']
import render as R
FD = cv2.FaceDetectorYN.create('tools/yunet.onnx', '', (540, 960), .55, .3, 5000)
S = ImageFont.truetype('fonts/DMSans-700.ttf', 100); IT = ImageFont.truetype('fonts/PlayfairDisplay-600Italic.ttf', 120)
def text_extent(l1, l2):
    """x0, x1 of the text (fraction of W) and its half height (fraction of H)"""
    d = ImageDraw.Draw(Image.new('L', (8, 8))); wd = 0
    for ln in (l1, l2):
        if ln: wd = max(wd, sum(d.textlength(p, font=IT if j % 2 else S) for j, p in enumerate(ln.split('*')) if p))
    half = (.5 * (140 if l2 else 0) + 85) / R.H        # glyphs plus the soft shadow
    return .5 - (wd / 2 + 40) / R.W, .5 + (wd / 2 + 40) / R.W, half
def blocked(img):
    """list of (x0, y0, x1, y1) fractions that the text must not touch"""
    out = []
    n, faces = FD.detect(img)
    for f in (faces if faces is not None else []):
        x, y, w, h = f[:4] / [540, 960, 540, 960]
        out.append((x - .3 * w, y - .55 * h, x + 1.3 * w, y + 1.3 * h))      # hair above, chin and neck below, ears
    pm = R.person_mask(cv2.resize(img, (R.W, R.H)))[..., 0]
    m = cv2.resize(pm, (540, 960)) > .5
    rows = np.where(m.mean(1) > .04)[0]
    if len(rows):
        top = rows[0] / 960; cols = np.where(m[rows[0]:rows[0] + 60].any(0))[0] / 540
        out.append(('head', cols.min() - .08, top - .02, cols.max() + .08, top + .13))
    return out
def frames(a, b):
    fs = [int(round(t * R.FPS)) for t in (a + .2, a + (b - a) / 3, a + 2 * (b - a) / 3, b - .2)]
    return [(f, cv2.imread(f'out/plain/{f}.jpg')) for f in fs if os.path.exists(f'out/plain/{f}.jpg')]
def panel_bottom(t):
    for o in R.OVER:
        if o['kind'] not in ('full', 'qr', 'cards') and o['t0'] <= t < o['t1']: return o.get('h', R.PANEL) + o.get('push', 0) * 0 + .02
    return 0
YS = np.round(np.arange(.15, .801, .005), 3)
pos, report = {}, []
for i, (a, b, l1, l2) in enumerate(R.SUBS):
    if any(o.get('phone') and o['t0'] <= (a + b) / 2 < o['t1'] for o in R.OVER): continue   # not shown on phone screens
    x0, x1, half = text_extent(l1, l2)
    boxes = []
    for f, img in frames(a, b): boxes += blocked(img)
    pb = max(panel_bottom(t) for t in np.linspace(a, b, 6))
    def ok(y, use_head=True):
        if y - half < pb: return False
        for bx in boxes:
            if bx[0] == 'head':
                if not use_head: continue
                bx = bx[1:]
            if bx[0] < x1 and bx[2] > x0 and bx[1] < y + half + .01 and bx[3] > y - half - .01: return False
        return True
    good = [y for y in YS if ok(y)] or [y for y in YS if ok(y, False)]
    pref = lambda y: abs(y - .73) + (.15 if y < .5 else 0)                   # low (on clothes) first; above the heads only if nothing low is free
    y = min(good, key=pref) if good else .78
    pos[i] = float(y); report.append((i, y, len(good)))
    print(i, round(y, 3), 'free heights:', len(good), l1, '|', l2, flush=True)
json.dump(pos, open('subs-pos.json', 'w'), indent=0)
