# Renders the user's own edit with the text callouts (callouts.py: words, timings, places) and the fixed audio
# (fix_phone_word.py: a clear "फ़ोन"; slow_line.py: her "ते जो सिखदा है" at 80 % speed).
# Usage: python render_callouts.py preview   -> preview-callouts-720p.mp4 (low-res, to approve)
#        python render_callouts.py final     -> screen-time-talk-callouts-4k.mp4 (2160x3840, never lower)
# Animation: each callout pops in (a quick grow with a tiny overshoot and a fade, 0.25 s) and fades out (0.15 s).
import json, subprocess, sys, numpy as np, cv2
sys_argv = sys.argv[1:]; sys.argv = ['callouts.py']
import callouts as C
SLOW_LINE = False   # the user tried her "ते जो सिखदा है" at 80 % speed (slow_line.py) and said leave it as it was
if SLOW_LINE: from slow_line import out_time, src_time
else: out_time = src_time = lambda t: t
mode = sys_argv[0] if sys_argv else 'preview'
W, H = (720, 1280) if mode == 'preview' else (C.W, C.H)
S = W / C.W
FPS = 30
C.KEY = C.COLOURS['Lighter orange']    # the user's pick (v2: lighter, B)
C.EDGE, C.BIG_SHADOW = True, False      # black edge round the word, no dark shadow behind it (the user)
pos = {int(k): v[0] for k, v in json.load(open('callouts-pos.json')).items()}
layers = []
for i, (t0, t1, top, big, bot) in enumerate(C.CALLOUTS):
    lay = np.asarray(C.block(top, big, bot)).astype(np.float32)           # RGBA, full 4K scale
    if S != 1: lay = cv2.resize(lay, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    layers.append((out_time(t0), out_time(t1), lay, pos[i]))   # callout times are in the edit's own time
def ease_back(x):                       # 0 -> 1 with a small overshoot
    c = 1.7; x = min(max(x, 0), 1); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def draw(img, t):
    for t0, t1, lay, y in layers:
        if not (t0 <= t < t1): continue
        k_in = (t - t0) / .25; a = min(1, (t - t0) / .12) * min(1, (t1 - t) / .15)
        sc = .82 + .18 * ease_back(k_in)
        L = cv2.resize(lay, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR) if sc != 1 else lay
        h, w = L.shape[:2]; x0 = W // 2 - w // 2; y0 = int(y * H) - h // 2
        ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w)
        if yb <= ya or xb <= xa: continue
        L = L[ya - y0:yb - y0, xa - x0:xb - x0]
        al = L[..., 3:] / 255 * a
        reg = img[ya:yb, xa:xb].astype(np.float32)
        img[ya:yb, xa:xb] = (reg * (1 - al) + L[..., 2::-1] * al).astype(np.uint8)   # layer is RGB(A), frame is BGR
    return img
# v-cinematic (the user): a light grade (grade.py -> grade.cube) and slow push-ins on the talking shots (shots.py -> shots.json)
GRADE, PUSH = True, True
# Gagan's tie-dye hoodie made lighter and calmer, only his (hoodie.py); the shots he's in (seconds), True = seen from behind
HOODIE = True
HOODIE_SHOTS = [(2.6, 7.30, False), (7.30, 12.80, True), (12.80, 16.55, False), (19.85, 22.70, True), (26.50, 29.75, False),
                (32.85, 34.05, False), (52.50, 54.85, False), (72.90, 77.85, False), (80.30, 91.0, False)]
if HOODIE: import hoodie
def calm_hoodie(img, f):
    t = f / FPS
    for a, b, back in HOODIE_SHOTS:
        if a <= t < b: return hoodie.process(img, f, back)
    return img
SHOTS = json.load(open('shots.json'))
PUSH_END = 88.8 * FPS                    # the last shot stops pushing before the QR codes come in, so "Scan" stays where it was checked
def push(img, f):
    for a, b, kind, cx, cy in SHOTS:
        if a <= f < b: break
    else: return img
    if kind != 'talk' or not PUSH: return img
    end = min(b, PUSH_END) if a < PUSH_END else b
    dur = (end - a) / FPS; amt = float(np.clip(.012 * dur, .02, .05))      # about 1 % a second, 2-5 % in all
    p = min(1, (f - a) / max(1, end - a - 1)); p = .5 * (p + p * p * (3 - 2 * p))   # a soft start and landing
    z = 1 + amt * p
    if z <= 1.0005: return img
    px, py = cx * W, cy * H                                                  # towards the face, so it stays put and grows
    M = np.float32([[z, 0, (1 - z) * px], [0, z, (1 - z) * py]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
out = 'preview-callouts-720p.mp4' if mode == 'preview' else 'screen-time-talk-callouts-4k.mp4'
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', C.VID, '-vf', f'scale={W}:{H}:flags=lanczos' + (',lut3d=grade.cube:interp=tetrahedral' if GRADE else ''), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=10 ** 8)
vopts = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '23'] if mode == 'preview' else \
        ['-c:v', 'libx264', '-preset', 'medium', '-b:v', '45M', '-maxrate', '60M', '-bufsize', '90M']
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', 'out/user-edit-master-audio.wav', '-map', '0:v', '-map', '1:a'] + vopts +
                       ['-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-c:a', 'aac', '-b:a', '320k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
f = 0; have = -1; cur = None                 # output frame f shows source frame round(src_time(f / FPS) * FPS): slowed stretch repeats frames
while True:
    want = int(round(src_time(f / FPS) * FPS)); end = False
    while have < want:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: end = True; break
        cur = b; have += 1
    if end: break
    img = np.frombuffer(cur, np.uint8).reshape(H, W, 3).copy()
    enc.stdin.write(draw(push(calm_hoodie(img, f) if HOODIE else img, f), f / FPS).tobytes()); f += 1
    if f % 300 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait(); print('built', out, f, 'frames')
