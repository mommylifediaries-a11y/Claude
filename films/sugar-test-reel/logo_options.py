"""her sugar.fit logo (22 Dec): 6 places it could go, as stills. Run: python logo_options.py"""
import sys, subprocess, numpy as np, cv2
from PIL import Image
sys.path.insert(0, '.'); import edit, themefx
from gfx import paste, flat
W, H = edit.W, edit.H
LOGO = Image.open('assets/sugarfit-logo.png').convert('RGBA')

def logo(width, white=False):
    im = LOGO.resize((int(width), int(width * LOGO.height / LOGO.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); al = a[..., 3] / 255
    rgb = a[..., 2::-1].copy()
    if white: rgb[:] = 255
    return rgb, al

def pill(w, h, rgb, al, fill=(255, 255, 255), op=.92):
    box = np.zeros((h, w), np.float32); cv2.rectangle(box, (h // 2, 0), (w - h // 2, h), 1, -1)
    cv2.circle(box, (h // 2, h // 2), h // 2, 1, -1); cv2.circle(box, (w - h // 2, h // 2), h // 2, 1, -1)
    c = np.zeros((h, w, 3), np.float32) + fill
    y, x = (h - al.shape[0]) // 2, (w - al.shape[1]) // 2
    c[y:y + al.shape[0], x:x + al.shape[1]] = c[y:y + al.shape[0], x:x + al.shape[1]] * (1 - al[..., None]) + rgb * al[..., None]
    return c, np.maximum(box * op, 0) if True else box

def src(t):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1',
                        '-vf', f'scale={W}:-2,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3).copy()

def base_frame(t):
    img = src(t); o = edit.frame(img, t).astype(np.float32); return o, img

def L1():   # logo big on the wall behind both heads when she says 'शुगर फिट' (37.3 s)
    o, b = base_frame(37.6); rgb, a = logo(W * .7)
    themefx.behind(o, b, edit.person_mask, lambda lay: paste(lay, rgb, a, flat(rgb, a, W * .45, H * .145)))
    return o
def L2():   # small white pill with the logo at the top, at 6.2 s
    o, b = base_frame(6.6); rgb, a = logo(W * .42); c, ca = pill(int(W * .56), int(W * .17), rgb, a)
    paste(o, c, ca, flat(c, ca, W * .45, H * .16), shadow=.25); return o
def L3():   # end card: white, the video shrinks into a rounded card, the logo under it (94.5 s)
    o, b = base_frame(96.2); o2 = np.full_like(o, 255.)
    v = cv2.resize(o, (int(W * .62), int(H * .62))); va = np.zeros(v.shape[:2], np.float32)
    cv2.rectangle(va, (0, 0), (v.shape[1], v.shape[0]), 1, -1)
    paste(o2, v, va, flat(v, va, W * .5, H * .40), shadow=.35)
    rgb, a = logo(W * .62); paste(o2, rgb, a, flat(rgb, a, W * .5, H * .80 - W * .1)); return o2
def L4():   # logo on the wall behind them at the end (94.5 s), the video keeps playing
    o, b = base_frame(96.2); rgb, a = logo(W * .62)
    themefx.behind(o, b, edit.person_mask, lambda lay: paste(lay, rgb, a, flat(rgb, a, W * .45, H * .15)))
    return o
def L5():   # small logo in the top-left corner the whole reel
    o, b = base_frame(16.0); rgb, a = logo(W * .26); c, ca = pill(int(W * .32), int(W * .095), rgb, a)
    paste(o, c, ca, flat(c, ca, W * .74, H * .135), shadow=.2); return o
def L6():   # logo at the lower third in a white pill when she says 'SugarFit' at the end (94.5 s)
    o, b = base_frame(95.2); rgb, a = logo(W * .5); c, ca = pill(int(W * .66), int(W * .2), rgb, a)
    paste(o, c, ca, flat(c, ca, W * .45, H * .76), shadow=.3); return o

names = ['L1 wall, 37 s ("sugar fit")', 'L2 top pill, 6 s', 'L3 end card', 'L4 wall, at the end', 'L5 small corner, whole reel', 'L6 lower third, at the end']
cells = []
for n, f in zip(names, [L1, L2, L3, L4, L5, L6]):
    im = cv2.resize(np.clip(f(), 0, 255).astype(np.uint8), (360, 640))
    bar = np.full((48, 360, 3), 255, np.uint8); cv2.putText(bar, n, (8, 32), cv2.FONT_HERSHEY_SIMPLEX, .62, (90, 30, 70), 2, cv2.LINE_AA)
    cells.append(np.vstack([bar, im]))
cv2.imwrite('logo-options.jpg', np.vstack([np.hstack(cells[:3]), np.hstack(cells[3:])]), [cv2.IMWRITE_JPEG_QUALITY, 88])
print('ok')
