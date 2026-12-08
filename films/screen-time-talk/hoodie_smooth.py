# Pass 2 for the hoodie: steadies the masks of pass 1 (hoodie_masks.py) over time, so the calmer colour doesn't flicker.
# Each frame's mask becomes a weighted mix of its own and its neighbours' (up to R frames either side), each moved onto this
# frame by optical flow, so the mask follows him as he moves; a neighbour counts less where the picture doesn't match.
# Never across a cut.  -> out/hoodie-smooth.npy (same frames as out/hoodie-frames.json)
#   python hoodie_smooth.py
import numpy as np, cv2, json
R, SIG = 6, 3.0
raw = np.load('out/hoodie-raw.npy', mmap_mode='r'); grey = np.load('out/hoodie-grey.npy', mmap_mode='r')
frames = json.load(open('out/hoodie-frames.json')); N = len(frames)
cards = {int(k): v for k, v in json.load(open('out/hoodie-cards.json')).items()}
def card_quads(i):
    """the QR cards near frame i (the detector misses one now and then while they fade in): whole card round each code"""
    q = []
    for j in range(i - 3, i + 4):
        for p0, p1, p2, p3 in map(np.float32, cards.get(j, [])):
            u, v = p1 - p0, p3 - p0
            q.append(np.float32([p0 - .25 * u - .25 * v, p1 + .25 * u - .25 * v, p2 + .25 * u + .75 * v, p3 - .25 * u + .75 * v]) / 2)
    return q
MH, MW = raw.shape[1:]; GH, GW = grey.shape[1:]
cuts = {a for a, b, *_ in json.load(open('shots.json'))}
seg = np.zeros(N, int)                                 # segment id: a new one at a gap in the frames or at a cut
for i in range(1, N):
    d = np.abs(grey[i].astype(np.int16) - grey[i - 1]).mean()
    seg[i] = seg[i - 1] + (frames[i] != frames[i - 1] + 1 or frames[i] in cuts or d > 25)
# frames where pass 1 found nothing in a shot he's in (motion blur just after a whip, the model unsure): a miss, not his
# absence, so they take their mask from the nearest frames that have one (the user saw the sleeve bright for a moment at 0:27)
empty = np.array([raw[i].max() == 0 for i in range(N)])
R2 = 12
import sys, subprocess
PARTS = 4                                  # 4 parts side by side (a part takes every 4th frame)
if len(sys.argv) == 1:
    np.lib.format.open_memmap('out/hoodie-smooth.npy', 'w+', np.uint8, raw.shape).flush()
    ps = [subprocess.Popen([sys.executable, __file__, str(k)]) for k in range(PARTS)]
    assert all(p.wait() == 0 for p in ps); print('done', N, 'segments', seg.max() + 1); sys.exit()
part = int(sys.argv[1]); cv2.setNumThreads(1)
out = np.load('out/hoodie-smooth.npy', mmap_mode='r+')
gx, gy = np.meshgrid(np.arange(GW, dtype=np.float32), np.arange(GH, dtype=np.float32))
for i in range(part, N, PARTS):
    gi = np.asarray(grey[i]); acc = np.zeros((GH, GW), np.float32); wsum = np.zeros_like(acc)
    accf = np.zeros((MH, MW), np.float32); wsf = np.zeros_like(accf)
    rr = R2 if empty[i] else R
    for j in range(max(0, i - rr), min(N, i + rr + 1)):
        if seg[j] != seg[i] or (empty[j] and j != i): continue
        if empty[i] and j == i: continue
        w0 = np.exp(-.5 * ((j - i) / (SIG if not empty[i] else 2 * SIG)) ** 2)
        mj = np.asarray(raw[j]).astype(np.float32) / 255
        if j == i:
            wm, w = mj, np.full((MH, MW), w0, np.float32)
        else:
            fl = cv2.calcOpticalFlowFarneback(gi, np.asarray(grey[j]), None, .5, 4, 21, 3, 7, 1.5, 0)
            mx, my = gx + fl[..., 0], gy + fl[..., 1]
            gw = cv2.remap(np.asarray(grey[j]), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            err = cv2.GaussianBlur(np.abs(gw.astype(np.float32) - gi), (0, 0), 3)
            w = cv2.resize(w0 * np.exp(-(err / 12) ** 2), (MW, MH))
            mxb, myb = cv2.resize(mx * 2 + .5, (MW, MH)), cv2.resize(my * 2 + .5, (MW, MH))
            wm = cv2.remap(mj, mxb, myb, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        accf += wm * w; wsf += w
    m = np.clip(accf / np.maximum(wsf, 1e-6), 0, 1)
    q = card_quads(i)
    if q:
        clear = np.zeros((MH, MW), np.uint8); cv2.fillPoly(clear, [p.round().astype(np.int32) for p in q], 1)
        m = m * (1 - cv2.GaussianBlur(clear.astype(np.float32), (0, 0), 2))
    out[i] = (m * 255 + .5).astype(np.uint8)
    if i % 100 == 0: print('smooth', i, '/', N, flush=True)
out.flush()
