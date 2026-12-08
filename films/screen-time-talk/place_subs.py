# Finds an empty, calm place for each subtitle (the user's note: text in the empty spaces, never on faces).
# For every shot it looks at frames of the finished picture (screen-time-talk-4k.mp4, rendered without subtitles),
# scores each height by how busy the background is and how much of a person or phone it would cover, and keeps
# one height for the whole shot so the text does not jump around. Writes subs-pos.json (index -> centre, fraction of H).
import json, subprocess, sys, numpy as np, cv2
sys.argv = ['render.py']
import render as R
VID = sys.argv[1] if len(sys.argv) > 1 else 'screen-time-talk-4k.mp4'
def frame(t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', 'screen-time-talk-4k.mp4', '-frames:v', '1', '-vf', 'scale=540:960',
                          '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(960, 540, 3)
def shot_of(t):
    for i, o in enumerate(R.OVER):
        if o['kind'] == 'full' and o['t0'] <= t < o['t1']: return ('over', i)
    for i, (a, b, k, f) in enumerate(R.SEGS):
        if a <= t < b: return ('seg', i)
    return ('seg', len(R.SEGS) - 1)
YS = np.arange(.19, .785, .01)   # v2: lower start, clear of the picture frames on the wall
def costs(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    tex = cv2.GaussianBlur(np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1)), (0, 0), 3)
    pm = cv2.resize(R.person_mask(cv2.resize(img, (R.W, R.H)))[..., 0], (540, 960))
    out = []
    for y in YS:
        y0, y1 = int((y - .045) * 960), int((y + .045) * 960); x0, x1 = int(.09 * 540), int(.91 * 540)
        out.append(tex[y0:y1, x0:x1].mean() / 22 + 3 * pm[y0:y1, x0:x1].mean())   # busy things (frames, paintings) count more
    return np.array(out)
groups = {}
for i, (a, b, l1, l2) in enumerate(R.SUBS):
    groups.setdefault(shot_of((a + b) / 2), []).append(i)
pos = {}
for key, idx in groups.items():
    c = np.zeros(len(YS))
    for i in idx:
        a, b = R.SUBS[i][:2]
        for t in (a + .25, (a + b) / 2, b - .25): c += costs(frame(t))
    c = c / (3 * len(idx)) + .25 * np.abs(YS - .72)     # a gentle pull towards the usual subtitle height
    y = float(YS[int(np.argmin(c))])
    if key[0] == 'over' and R.OVER[key[1]].get('phone'): y = .78   # phone screens: low, over the least important part of the screen
    for i in idx: pos[i] = round(y, 3)
    print(key, 'cues', idx, '-> y', round(y, 2), flush=True)
# checked by eye on every shot: where the automatic pick touched a face or the top panel
OVERRIDE = {7: .19, 8: .78, 16: .19, 17: .76}   # 7: above her head before the panel; 8: under the panel; 16: above her head; 17: low (the shot zooms in)
pos.update(OVERRIDE)
json.dump(pos, open('subs-pos.json', 'w'), indent=0)
