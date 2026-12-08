# Pass 1 for the hoodie: the mask of Gagan's hoodie for every frame of the shots he's in, worked out once at 720x1280 from the
# graded picture (the same for the low-res preview and the 4K final), and kept in out/hoodie-raw.npy (540x960 per frame).
# Pass 2 (hoodie_smooth.py) steadies them over time, so the colour doesn't flicker.
#   python hoodie_masks.py
import subprocess, numpy as np, json, sys
import hoodie
FPS, W, H, MW, MH = 30, 720, 1280, 540, 960      # worked out at 720x1280 (quicker; the masks are kept at 540x960)
from hoodie import SHOTS as HOODIE_SHOTS
import cv2
frames = [f for a, b, back in HOODIE_SHOTS for f in range(int(round(a * FPS)), int(round(b * FPS)))]
back_of = {f: back for a, b, back in HOODIE_SHOTS for f in range(int(round(a * FPS)), int(round(b * FPS)))}
idx = {f: i for i, f in enumerate(frames)}
qr = cv2.QRCodeDetector(); cards = {}       # the QR cards at the end: their corners, per frame (kept clear in pass 2)
PARTS = 3                                 # run in 3 parts side by side (a part takes every 3rd frame)
if len(sys.argv) == 1:
    np.lib.format.open_memmap('out/hoodie-raw.npy', 'w+', np.uint8, (len(frames), MH, MW)).flush()
    np.lib.format.open_memmap('out/hoodie-grey.npy', 'w+', np.uint8, (len(frames), MH // 2, MW // 2)).flush()
    json.dump(frames, open('out/hoodie-frames.json', 'w'))
    ps = [subprocess.Popen([sys.executable, __file__, str(k)]) for k in range(PARTS)]
    assert all(p.wait() == 0 for p in ps)
    cards = {}
    for k in range(PARTS): cards.update(json.load(open(f'out/hoodie-cards-{k}.json')))
    json.dump(cards, open('out/hoodie-cards.json', 'w')); print('done', len(frames)); sys.exit()
part = int(sys.argv[1])
raw = np.load('out/hoodie-raw.npy', mmap_mode='r+'); grey = np.load('out/hoodie-grey.npy', mmap_mode='r+')
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'raw/user-edit-IMG_4096.mp4', '-vf',
                        f'scale={W}:{H}:flags=lanczos,lut3d=grade.cube:interp=tetrahedral', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=10 ** 8)
f = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3 or f > frames[-1]: break
    if f in idx and idx[f] % PARTS == part:
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        m = hoodie.mask(np.ascontiguousarray(img[..., ::-1]), back_of[f])
        i = idx[f]
        ok, pts = qr.detectMulti(img)
        if ok and pts is not None: cards[i] = (np.asarray(pts).reshape(-1, 4, 2) * (1080 / W)).round(1).tolist()   # in 1080x1920 terms
        raw[i] = 0 if m is None else (cv2.resize(m, (MW, MH), interpolation=cv2.INTER_AREA) * 255 + .5).astype(np.uint8)
        grey[i] = cv2.cvtColor(cv2.resize(img, (MW // 2, MH // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if i % 100 == 0: print('mask', i, '/', len(frames), flush=True)
    f += 1
json.dump(cards, open(f'out/hoodie-cards-{part}.json', 'w'))
raw.flush(); grey.flush(); print('part done', part)
