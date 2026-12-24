"""4K of the before/after section with the exact edit geometry (push + split shift) instead of a searched match: steady detail on skin"""
import sys, subprocess, numpy as np, cv2
sys.argv = ['x']; import edit, v14c, tighten, v9fx
S = '/tmp/claude-0/s/877951032138/scratchpad'   
W, H, W4, H4, FPS = 1080, 1920, 2160, 3840, 30
PARTS = [(0, 16.26), (16.26, 30.00), (30.88, 47.40), (47.40, 64.72), (64.72, 80.10), (80.10, 86.03)]
src_of = []
for a, b in PARTS: src_of += [int(round(a * FPS)) + k for k in range(int(round((b - a) * FPS)))]
K = tighten.K; cuts = [(int(round(a * FPS)), int(round(b * FPS))) for a, b in tighten.CUT]; seq = []
for i in range(len(src_of)):
    o = i
    for a, b in cuts:
        if a == 0 and i < b: o = None; break
        if a - K <= i < a: o = None; break
        if b - K <= i < b: m = i - (b - K); o = (a - K + m) if m < K // 2 else i; break
        if a <= i < b - K: o = None; break
    if o is not None: seq.append(o)
OFF = {int(l.split()[0]): int(l.split()[1]) for l in open(S + '/sec4k-big.mp4.log')}
def affine(t):
    s = edit.shot_of(t); k = (t - edit.CUTS[s]) / (edit.CUTS[s + 1] - edit.CUTS[s]); z = (1 + .05 * edit.ease(k)) * (v9fx.step_zoom(t) if s == 9 else 1)
    z *= 1 + sum(p for pt, p in edit.PUNCH if pt <= t < edit.CUTS[s + 1] and pt >= edit.CUTS[s])
    fx, fy = edit.FOCUS[s]; px, py = fx * W, fy * H
    sh = H * v14c.SPLIT * v14c._split_k(t)
    return np.float32([[z, 0, px - z * px], [0, z, py - z * py + sh]]), z
def frame_at(p, w, h, n):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f'select=eq(n\\,{n})', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r[:w * h * 3], np.uint8).reshape(h, w, 3)
K0, K1 = 819, 945
rr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f'{K0/30:.4f}', '-i', 'sugarfit-v14-full.mp4', '-frames:v', str(K1 - K0), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
old = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', S + '/sec4k-big.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
j0 = src_of[seq[K0]] - 3; j1 = src_of[seq[K1 - 1]] + 7
def frames(p, w, h):
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f"crop={w}:{h},select='between(n\\,{j0}\\,{j1})'", '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    return {j0 + q: np.frombuffer(pr.stdout.read(w * h * 3), np.uint8).reshape(h, w, 3) for q in range(j1 - j0 + 1)}
F1 = frames('raw/couple-1080p.mp4', W, H); F4 = frames(S + '/new-4k.mp4', W4, H4)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W4}x{H4}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium', '-pix_fmt', 'yuv420p', S + '/sec4k-fix.mp4'], stdin=subprocess.PIPE)
for k in range(K0, K1):
    f = np.frombuffer(rr.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3); ob = np.frombuffer(old.stdout.read(W4 * H4 * 3), np.uint8).reshape(H4, W4, 3)
    j = src_of[seq[k]]; t = j / FPS
    best = None
    for o in range(-1, 5):        # the frame of the source the edit really used: the one whose exact warp matches best
        M, z = affine(t); a1 = F1[j + o]
        r1 = cv2.warpAffine(a1, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        if z > 1.04 or v14c._split_k(t) == 0 and False: pass
        if z > 1.04: r1 = cv2.addWeighted(r1, 1.5, cv2.GaussianBlur(r1, (0, 0), 1.2), -.5, 0)
        d = np.abs(r1.astype(np.float32) - f).mean(2); sc = np.median(d)
        if best is None or sc < best[0]: best = (sc, o, r1, d)
    sc, o, r1, d = best
    m = np.clip((10 - cv2.GaussianBlur(d, (0, 0), 2)) / 5, 0, 1)
    M4 = M.copy(); M4[:, 2] *= 2
    a4 = F4[j + o]                              # as upscale4k reads it: crop to 3840, centred
    r4 = cv2.warpAffine(a4, M4, (W4, H4), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    det = np.clip(r4 - cv2.resize(r1, (W4, H4), interpolation=cv2.INTER_CUBIC), -40, 40)
    up = cv2.resize(f, (W4, H4), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    out = np.clip(up + det * cv2.resize(m, (W4, H4))[..., None], 0, 255).astype(np.uint8)
    print('F', k, o, round(float(sc), 2), round(float(m.mean()), 3), flush=True)
    wr.stdin.write(out.tobytes())
wr.stdin.close(); wr.wait()
