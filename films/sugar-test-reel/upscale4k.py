"""4K version (her ask 23 Dec): the finished 1080 reel, with the real 4K detail of her new footage put back on top.
For every frame of the reel: which source frame it shows (parts + tighten.py cuts), how the edit moved it (zoom/push:
measured by matching the plain 1080 source frame to the reel frame), the same move applied to the 4K source, and its
fine detail (what 4K has beyond 1080) added to the reel scaled to 2160x3840 - only where the picture is the footage
itself (not on text, graphics or transition blur). Text and graphics are scaled up from the 1080 reel.
Run: python upscale4k.py sugarfit-v14-full.mp4 raw/couple-1080p.mp4 NEW_4K.mp4 OUT_4K.mp4"""
import sys, subprocess, collections, numpy as np, cv2
import tighten
reel, s1, s4, dst = sys.argv[1:5]
W, H, W4, H4, FPS = 1080, 1920, 2160, 3840, 30
PARTS = [(0, 16.26), (16.26, 30.00), (30.88, 47.40), (47.40, 64.72), (64.72, 80.10), (80.10, 86.03)]   # her note 23 Dec: the reel ends on 'decided'
# pre-tighten frame -> source frame
src_of = []
for a, b in PARTS: src_of += [int(round(a * FPS)) + k for k in range(int(round((b - a) * FPS)))]
# reel frame -> pre-tighten frame (as tighten.py builds it)
K = tighten.K; cuts = [(int(round(a * FPS)), int(round(b * FPS))) for a, b in tighten.CUT]; seq = []
for i in range(len(src_of)):
    o = i
    for a, b in cuts:
        if a == 0 and i < b: o = None; break
        if a - K <= i < a: o = None; break
        if b - K <= i < b: m = i - (b - K); o = (a - K + m) if m < K // 2 else i; break
        if a <= i < b - K: o = None; break
    if o is not None: seq.append(o)
def reader(p, w, h, crop):
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f'crop={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    n, cache = -1, collections.OrderedDict()
    def get(j):
        nonlocal n
        while n < j:
            b = pr.stdout.read(w * h * 3)
            if len(b) < w * h * 3: break
            n += 1; cache[n] = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            if len(cache) > 40: cache.popitem(last=False)
        return cache.get(j, cache[next(reversed(cache))])
    return get
g1, g4 = reader(s1, W, H, 1), reader(s4, W4, H4, 1)
rr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', reel, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W4}x{H4}', '-r', str(FPS), '-i', '-', '-i', reel,
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
small = lambda x: cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32)
import os; TEST = [int(float(x) * 30) for x in os.environ.get('TEST', '').split()]
crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 1e-4); warp = np.eye(2, 3, dtype=np.float32); used = 0; off = 2; lastok = True; LOG = open(dst + '.log', 'w')
for k, i in enumerate(seq):
    b = rr.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    j = src_of[min(i, len(src_of) - 1)]
    if TEST and k not in TEST: continue
    up = cv2.resize(f, (W4, H4), interpolation=cv2.INTER_CUBIC)
    sf = small(f)
    def try_off(o, inits=None):
        """best match of this reel frame against source frame j+o (the edit's frames sit 1-4 frames off the plain timeline)"""
        s1 = small(g1(max(0, j + o))); bb = None
        for init in (inits or [warp]):
            try:
                cc, w0 = cv2.findTransformECC(s1, sf, init.astype(np.float32).copy(), cv2.MOTION_AFFINE, crit, None, 1)
                if bb is None or cc > bb[0]: bb = (cc, w0, o)
                if cc > .85: break
            except cv2.error: pass
        return bb
    cands = [r for r in (try_off(o) for o in (off - 1, off, off + 1)) if r]
    if (not cands or max(c[0] for c in cands) < .9) and lastok:      # lost the match: look wider (only once per lost stretch)
        Z = [np.eye(2, 3, dtype=np.float32)] + [np.float32([[z, 0, 135 * (1 - z)], [0, z, 240 * (1 - z)]]) for z in (1.12, 1.3)]
        cands += [r for r in (try_off(o, Z) for o in range(-2, 7)) if r]
    elif not cands or max(c[0] for c in cands) < .6:
        cands += [r for r in (try_off(o, [np.eye(2, 3, dtype=np.float32)]) for o in (off,)) if r]
    best = max(cands, key=lambda c: c[0]) if cands else None
    ok = best is not None and best[0] > .6; lastok = ok
    if ok:
        w0, off = best[1], best[2]; a1, a4 = g1(max(0, j + off)), g4(max(0, j + off))
    if ok:
        warp = w0; M1 = warp.copy(); M1[:, 2] *= 4                   # 270-wide -> 1080-wide
        reg1 = cv2.warpAffine(a1, M1, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        res = cv2.GaussianBlur(np.abs(reg1.astype(np.float32) - f.astype(np.float32)).mean(2), (0, 0), 3)
        m = np.clip((12 - res) / 6, 0, 1)
        if m.mean() > .05 and abs(np.linalg.det(warp[:, :2])) > .6:   # footage shown smaller (split screens) needs no 4K detail
            M4 = M1.copy(); M4[:, 2] *= 2                                # 1080 -> 2160 wide
            reg4 = cv2.warpAffine(a4, M4, (W4, H4), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
            # everything the 4K picture has that the edit's 1080 picture lost (fine detail, and the softness of the edit's zooms)
            det = reg4 - cv2.resize(reg1, (W4, H4), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            # safety: real detail has no low-frequency part; where it does, the match is wrong (blotches) - leave those pixels alone
            lo = np.abs(cv2.GaussianBlur(cv2.resize(det, (W4 // 8, H4 // 8), interpolation=cv2.INTER_AREA), (0, 0), 1.5)).max(2)
            good = cv2.resize(np.clip((7 - lo) / 4, 0, 1), (W4, H4), interpolation=cv2.INTER_LINEAR)[..., None]
            det = np.clip(det, -40, 40) * good
            m4 = cv2.resize(m, (W4, H4), interpolation=cv2.INTER_LINEAR)[..., None]
            up = np.clip(up.astype(np.float32) + det * m4, 0, 255).astype(np.uint8); used += 1
    else:
        warp = np.eye(2, 3, dtype=np.float32)
    wr.stdin.write(up.tobytes())
    LOG.write(f"{k} {off} {best[0] if best else 0:.3f} {float(m.mean()) if ok else 0:.3f}\n")
    if TEST and os.environ.get('SAVE'): cv2.imwrite(f'out/test4k-{k}.png', up)
    if TEST: print('LOG', k, int(ok), round(float(best[0]) if best else 0, 3), round(float(m.mean()) if ok else 0, 3), flush=True)
    if k % 150 == 0: print(f'{k / FPS:.1f}s  detail on {used}/{k + 1}', flush=True)
wr.stdin.close(); wr.wait(); print('wrote', dst, 'frames', k + 1, 'detail on', used)
