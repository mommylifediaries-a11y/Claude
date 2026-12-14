"""Assets for the ingredients shot: the Gritzo jar on its own (product shot, raw 109.0 s) with its cut-out mask,
and round close-ups of the four ingredients from the user's wide bowls picture (assets/bowls-still.png).
Writes assets/orbit/{frame.jpg, jar_mask.png, <name>.png}.
Usage: ~/.venv-reel/bin/python orbit_prep.py RAW.mp4"""
import sys, os, subprocess, cv2, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
out = f'{HERE}/assets/orbit'
os.makedirs(out, exist_ok=True)

# The jar shot at full size.
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '109.0', '-i', sys.argv[1], '-frames:v', '1', '-q:v', '2',
                f'{out}/frame.jpg'], check=True)
im = cv2.imread(f'{out}/frame.jpg')
H, W = im.shape[:2]

# Jar mask: rembg at 1080 wide (clean on this shot), thresholded and smoothed, at full size.
from rembg import remove, new_session
small = Image.fromarray(cv2.cvtColor(cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))
a = np.array(remove(small, session=new_session('isnet-general-use')))[..., 3]
a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 128).astype(np.uint8))
keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])          # the jar only
m = (lab == keep).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
m = cv2.GaussianBlur(m, (0, 0), 2.0)
cv2.imwrite(f'{out}/jar_mask.png', m)

# Ingredient close-ups (centre x, y and radius on the bowls picture). No brand marks visible in these crops.
src = cv2.imread(f'{HERE}/assets/bowls-still.png')
CROP = {'chocolate': (215, 1612, 105), 'hazelnut': (1045, 1245, 100), 'almond': (1070, 1520, 150), 'gud': (225, 1240, 140)}
S = 512
for nm, (x, y, r) in CROP.items():
    c = cv2.resize(src[y - r:y + r, x - r:x + r], (S, S), interpolation=cv2.INTER_CUBIC)
    c = cv2.detailEnhance(c, sigma_s=6, sigma_r=0.12)       # a little crisper after the upscale
    al = np.zeros((S, S), np.uint8)
    cv2.circle(al, (S // 2, S // 2), S // 2 - 2, 255, -1, cv2.LINE_AA)
    cv2.imwrite(f'{out}/{nm}.png', np.dstack([c, al]))
print('ok', W, H)
