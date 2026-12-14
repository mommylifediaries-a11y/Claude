"""Cut the four ingredient bowls out of the user's wide bowls picture (assets/bowls-still.png, 1320x2347)
and make a clean plate (table + jar, no bowls) so the bowls can drop in one by one.
Writes assets/bowls/{plate.png, jar_mask.png, <name>.png (RGBA cut-out), boxes.json}.
Usage: ~/.venv-reel/bin/python bowls_prep.py"""
import cv2, numpy as np, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(f'{HERE}/assets/bowls-still.png')
H, W = im.shape[:2]
out = f'{HERE}/assets/bowls'
os.makedirs(out, exist_ok=True)

# Jar: a rounded rectangle, measured on the picture.
JAR = (424, 990, 843, 1662)  # x0, y0, x1, y1
jar = np.zeros((H, W), np.uint8)
x0, y0, x1, y1 = JAR
cv2.rectangle(jar, (x0, y0 + 40), (x1, y1 - 30), 255, -1)
cv2.ellipse(jar, ((x0 + x1) // 2, y0 + 40), ((x1 - x0) // 2, 40), 0, 0, 360, 255, -1)
cv2.ellipse(jar, ((x0 + x1) // 2, y1 - 30), ((x1 - x0) // 2, 30), 0, 0, 360, 255, -1)
# The jar's sides are soft and blend into the white back bowls: the jar in front of them is 8 px narrower a side,
# so those blended pixels go with the bowls (and the bare plate shows table there, not a white sliver).
jar_in = cv2.erode(jar, np.ones((1, 17), np.uint8))

# Bowls: traced by hand (touching white bowls cannot be split by brightness), then the outer edge is snapped
# to the real bowl silhouette against the dark table.
POLY = {
 'chocolate': [(0,1420),(100,1385),(200,1370),(300,1372),(400,1390),(480,1430),(530,1480),(548,1530),(530,1600),
               (470,1680),(400,1760),(330,1805),(220,1815),(120,1800),(40,1760),(0,1730)],
 'gud':       [(0,1185),(40,1160),(100,1140),(200,1124),(300,1124),(380,1138),(430,1165),(432,1300),(430,1410),(0,1440)],
 'hazelnut':  [(840,1095),(900,1075),(1000,1070),(1100,1080),(1180,1110),(1230,1170),(1242,1220),(1215,1270),
               (1180,1310),(1150,1345),(840,1355)],
 'almond':    [(795,1490),(810,1440),(840,1390),(910,1350),(1010,1330),(1110,1335),(1210,1350),(1300,1375),(1319,1380),
               (1319,1690),(1210,1730),(1110,1747),(1010,1735),(910,1690),(860,1610),(820,1540)],
}
lum = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
bright = cv2.dilate((lum > 70).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
masks, boxes = {}, {}
for nm, poly in POLY.items():
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
    m = cv2.dilate(m, np.ones((25, 25), np.uint8))
    core = cv2.erode(m, np.ones((61, 61), np.uint8))
    m = (m > 0) & ((bright > 0) | (core > 0))
    m = m.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    if nm in ('gud', 'hazelnut'):
        m[jar_in > 0] = 0                  # hidden behind the jar
    else:                                  # in front of the jar: keep to the traced rim (the label is bright too)
        tight = np.zeros((H, W), np.uint8)
        cv2.fillPoly(tight, [np.array(poly, np.int32)], 255)
        tight = cv2.dilate(tight, np.ones((7, 7), np.uint8))
        m[(jar > 0) & (tight == 0)] = 0
    masks[nm] = m
for nm in ('gud', 'hazelnut'):           # back bowls stop where the front bowls start
    for f in ('chocolate', 'almond'):
        masks[nm][masks[f] > 0] = 0
for nm, m in masks.items():
    ys, xs = np.where(m > 0)
    boxes[nm] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

# Clean plate. Table: smooth colour inpainted at 1/8 size from the table around the bowls, plus fine texture taken
# from the bare table at the bottom. Jar: only the parts the front bowls really hide, inpainted from the jar itself.
hole = np.zeros((H, W), np.uint8)
for m in masks.values():
    hole |= cv2.dilate(m, np.ones((45, 45), np.uint8))
hole[jar_in > 0] = 0
jar_hole = np.zeros((H, W), np.uint8)
for f in ('chocolate', 'almond'):
    jar_hole |= cv2.dilate(masks[f], np.ones((5, 5), np.uint8))
jar_hole &= jar
s8 = (W // 8, H // 8)
small = cv2.resize(im, s8, interpolation=cv2.INTER_AREA)
h8 = cv2.resize(cv2.dilate(hole, np.ones((41, 41), np.uint8)), s8, interpolation=cv2.INTER_NEAREST)
j8 = cv2.resize(jar, s8, interpolation=cv2.INTER_NEAREST)
lf = cv2.inpaint(small, ((h8 > 0) | (j8 > 0)).astype(np.uint8) * 255, 6, cv2.INPAINT_TELEA)
lf = cv2.GaussianBlur(cv2.resize(lf, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32), (0, 0), 12)
bare = im[1900:2300].astype(np.float32)
tex = bare - cv2.GaussianBlur(bare, (0, 0), 20)
tex = np.tile(tex, (int(np.ceil(H / tex.shape[0])), 1, 1))[:H]
fill_t = np.clip(lf + tex, 0, 255)
s2 = (W // 2, H // 2)
small2 = cv2.resize(im, s2, interpolation=cv2.INTER_AREA)
jh2 = cv2.resize(jar_hole, s2, interpolation=cv2.INTER_NEAREST)
jo2 = cv2.resize(jar, s2, interpolation=cv2.INTER_NEAREST)
fill_j = cv2.inpaint(small2, ((jh2 > 0) | (jo2 == 0)).astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
fill_j = cv2.resize(fill_j, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
a_t = cv2.GaussianBlur(hole, (0, 0), 4).astype(np.float32)[..., None] / 255
a_j = cv2.GaussianBlur(jar_hole, (0, 0), 2).astype(np.float32)[..., None] / 255
plate = im.astype(np.float32)
plate = plate * (1 - a_t) + fill_t * a_t
plate = plate * (1 - a_j) + fill_j * a_j
plate = np.clip(plate, 0, 255).astype(np.uint8)
cv2.imwrite(f'{out}/plate.png', plate)
cv2.imwrite(f'{out}/jar_mask.png', jar_in)
for nm, m in masks.items():
    rgba = np.dstack([im, cv2.GaussianBlur(m, (0, 0), 1.5)])
    cv2.imwrite(f'{out}/{nm}.png', rgba)
json.dump({'size': [W, H], 'jar': JAR, 'bowls': boxes}, open(f'{out}/boxes.json', 'w'), indent=1)
print(boxes)
