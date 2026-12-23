"""Her note (23 Dec): 'Arre Avni, yeh dekho' - the light on Gagan's and her face suddenly changes. The wall stays steady
(measured), so it is the phone's face tone-mapping pumping the faces (Gagan 117 -> 102 -> 114 in the first 9 s).
Shot by shot this measures the skin brightness of each person (person mask + skin colour; left / right person in the
two-shots, one person in Gagan's close-ups), follows it over ~0.5 s, and gives each person the gain that holds them at
the shot's own steady level. Writes out/facegain.json: [gain_left, gain_right] per source frame (30 fps).
Run: python exposure.py raw/couple-1080p.mp4"""
import sys, json, subprocess, numpy as np, cv2
import edit
W, H = 270, 481; edit.W, edit.H = W, H
SOLO = [(24.60, 31.10), (47.70, 51.033), (64.733, 69.933), (80.10, 83.233), (92.933, 99)]   # Gagan alone in frame
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', sys.argv[1], '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n = len(fr)
lv = np.full((n, 3), np.nan, np.float32)
for i, f in enumerate(fr):
    m = edit.person_mask(f)[..., 0] > .5
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); L = cv2.cvtColor(f, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32)
    sk = m & (hsv[..., 0] >= 4) & (hsv[..., 0] <= 22) & (hsv[..., 1] > 50) & (hsv[..., 1] < 200) & (hsv[..., 2] > 60)
    sk[int(H * .6):] = False
    for j, part in enumerate((sk, sk[:, :W // 2], sk[:, W // 2:])):
        Lp = (L, L[:, :W // 2], L[:, W // 2:])[j]
        if part.sum() > 60: lv[i, j] = Lp[part].mean()
bounds = [0] + [int(round(c * 30)) for c in edit.CUTS] + [n]
g = np.ones((n, 2), np.float32)
def steady(x, a, b):
    x = x.copy(); ok = ~np.isnan(x)
    if ok.sum() < 10: return None
    x[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), x[ok])
    k = 15; xs = np.convolve(np.pad(x, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'same')[k:-k]   # ~1 s
    return np.clip(np.median(x) / xs, .88, 1.14)
for a, b in zip(bounds[:-1], bounds[1:]):
    if b - a < 10: continue
    solo = any(s0 - .05 <= a / 30 < s1 for s0, s1 in SOLO)
    if solo:
        r = steady(lv[a:b, 0], a, b)
        if r is not None: g[a:b, 0] = g[a:b, 1] = r
    else:
        for j in (0, 1):
            r = steady(lv[a:b, j + 1], a, b)
            if r is not None: g[a:b, j] = r
    print(f'shot {a / 30:6.2f}-{b / 30:6.2f} {"solo" if solo else "two "}  gain L {g[a:b, 0].min():.2f}-{g[a:b, 0].max():.2f}  R {g[a:b, 1].min():.2f}-{g[a:b, 1].max():.2f}')
json.dump(np.round(g, 4).tolist(), open('out/facegain.json', 'w'))
