# Renders the user's own edit with the text callouts (callouts.py: words, timings, places), the light grade, the push-ins,
# Gagan's calmer hoodie and the fixed audio.
# Usage: python render_callouts.py preview short  -> preview-short-720p.mp4   (the user's 75 s cut, low-res, to approve)
#        python render_callouts.py final short    -> screen-time-talk-short-4k.mp4 (2160x3840, never lower)
#        python render_callouts.py hd short       -> screen-time-talk-short-1080p.mp4 (the user asked for 1080p to share fast)
#        python render_callouts.py preview|final long -> the full 90 s edit (kept in case the brand wants it)
# The short cut follows the user's own trim (raw/user-cut-short-480p.mp4), matched to the edit frame by frame: two parts cut
# out (33.8-40.5 s and 77.7-82.5 s) and three stretches sped up (1.1x, 1.05x, 1.09x, voice pitch kept). At the two new cuts the
# transitions the edit already had there are put back (the user: the same ones, no new ones):
#   33.8 s: the horizontal blur dissolve the edit had at 34.0 s;  68.1 s: the blur-in onto her shot the edit had at 77.8 s.
# v6 (the user): all text white in Google Sans; the laptop stock shot (29.7-32.9 s) replaced by the user's clip.
# Animation: each callout pops in (a quick grow with a tiny overshoot and a fade, 0.25 s) and fades out (0.15 s).
import json, os, subprocess, sys, numpy as np, cv2
args = sys.argv[1:]; sys.argv = ['callouts.py']
import callouts as C
mode = args[0] if args else 'preview'
cut = args[1] if len(args) > 1 else 'short'
W, H = {'preview': (720, 1280), 'hd': (1080, 1920)}.get(mode, (C.W, C.H))
S = W / C.W
FPS = 30
C.BIG, C.BIGMAX, C.SMALL = C.FONTS['Google Sans']     # v6 (the user): Google Sans, all white, soft shadow to read on white
C.KEY = C.COLOURS['White']; C.EDGE, C.BIG_SHADOW = False, True

# ---- the edit: which source frame each output frame shows -------------------------------------------------------------
NSRC = 2711
PIECES = {'long': [(0, 0.0, 1.0)],
          # (first output frame, source frame there, speed): from the user's cut, matched frame by frame
          'short': [(0, 0.0, 1.0), (1015, 1214.6, 1.1), (1768, 2042.9, 1.05), (2043, 2476.0, 1.09)]}[cut]
NOUT = {'long': NSRC, 'short': 2257}[cut]
TRANS = {'long': {}, 'short': {1015: ('blurslide', 10), 2043: ('blurin', 7)}}[cut]
def piece_src(k, j):
    j0, s0, v = PIECES[k]; return s0 + v * (j - j0)
def piece_of(j):
    return max(k for k in range(len(PIECES)) if PIECES[k][0] <= j)
def plan(j):
    """[(source frame, weight/kind)] for output frame j: one frame, or two around a cut that gets a transition"""
    k = piece_of(j); s = min(NSRC - 1, int(round(piece_src(k, j))))
    for J, (kind, n) in TRANS.items():
        kj = piece_of(J)
        if kind == 'blurslide' and J - n // 2 <= j < J + n // 2:      # old shot carries on, new one comes in, both smeared
            old = int(round(piece_src(kj - 1, j))); new = int(round(piece_src(kj, j)))
            return [('blurslide', (j - (J - n // 2) + .5) / n, old, new)]
        if kind == 'blurin' and J <= j < J + n:
            return [('blurin', (j - J + .5) / n, s, None)]
    return [('plain', 0, s, None)]
PLANS = [plan(j)[0] for j in range(NOUT)]
SRC_OF = [p[2] for p in PLANS]

# ---- the laptop stock shot replaced by the user's clip (raw/user-laptop-replacement.mp4, 93 frames, onto 96) -------------
REPL0, REPL1, CLIP = 891, 987, 'raw/user-laptop-replacement.mp4'
def clip_index(s): return int(round((s - REPL0) * 92 / (REPL1 - REPL0 - 1)))

# ---- callouts: shown where their source time is on screen, animated in output time --------------------------------------
pos = {int(k): v[0] for k, v in json.load(open('callouts-pos.json')).items()}
layers = []
for i, (t0, t1, top, big, bot) in enumerate(C.CALLOUTS):
    on = [j for j in range(NOUT) if t0 * FPS <= piece_src(piece_of(j), j) < t1 * FPS]
    if not on: continue                                                    # cut out with its part of the film
    lay = np.asarray(C.block(top, big, bot)).astype(np.float32)           # RGBA, full 4K scale
    if S != 1: lay = cv2.resize(lay, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
    layers.append((on[0], on[-1] + 1, lay, pos[i]))
def ease_back(x):                       # 0 -> 1 with a small overshoot
    c = 1.7; x = min(max(x, 0), 1); return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def draw(img, j):
    for a, b, lay, y in layers:
        if not (a <= j < b): continue
        t, t0, t1 = j / FPS, a / FPS, b / FPS
        k_in = (t - t0) / .25; al_ = min(1, (t - t0 + 1 / FPS) / .12) * min(1, (t1 - t) / .15)
        sc = .82 + .18 * ease_back(k_in)
        L = cv2.resize(lay, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR) if sc != 1 else lay
        h, w = L.shape[:2]; x0 = W // 2 - w // 2; y0 = int(y * H) - h // 2
        ya, yb, xa, xb = max(0, y0), min(H, y0 + h), max(0, x0), min(W, x0 + w)
        if yb <= ya or xb <= xa: continue
        L = L[ya - y0:yb - y0, xa - x0:xb - x0]
        al = L[..., 3:] / 255 * al_
        reg = img[ya:yb, xa:xb].astype(np.float32)
        img[ya:yb, xa:xb] = (reg * (1 - al) + L[..., 2::-1] * al).astype(np.uint8)   # layer is RGB(A), frame is BGR
    return img

# ---- the look: grade (grade.cube), slow push-ins on talking shots (shots.json), Gagan's hoodie calmer (hoodie.py) ---------
GRADE, PUSH, HOODIE = False, True, True   # no grade: the user wants her video's own colours (warm grade B in grade.cube, off)
import hoodie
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

# PART=j0:j1 (environment): render only output frames j0..j1-1, picture only, to out/part-j0.mp4 (render_parts.sh runs 4 at once
# and joins them: the 4K takes a quarter of the time)
J0, J1 = (int(x) for x in os.environ['PART'].split(':')) if os.environ.get('PART') else (0, NOUT)
S0 = min(x for kind, p, s, s2 in PLANS[J0:J1] for x in (s, s2) if x is not None)
VF = f'scale={W}:{H}:flags=lanczos' + (',lut3d=grade.cube:interp=tetrahedral' if GRADE else '')
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', C.VID, '-vf', VF, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=10 ** 8)
cdec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', CLIP, '-vf', VF, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
need = {}                                                    # source frame -> last output frame that uses it
for j, (kind, p, s, s2) in enumerate(PLANS):
    for x in (s, s2):
        if x is not None: need[x] = j
cache, have, clip_cache, clip_have = {}, -1, {}, -1   # decoded from the start even for a part: the frame count must match the masks (a seek or trim shifts it)
def source(s, j):
    """the picture of source frame s, graded, hoodie calmed, pushed in (decoded in order, kept while still needed)"""
    global have, clip_have, clip_cache
    while have < s:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        have += 1
        if have in need and need[have] >= j: cache[have] = b
    if REPL0 <= s < REPL1:                                   # the user's clip in place of the laptop shot
        ci = clip_index(s)
        while clip_have < ci:
            b = cdec.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            clip_have += 1; clip_cache = {clip_have: b}
        img = np.frombuffer(clip_cache[max(clip_cache)], np.uint8).reshape(H, W, 3).copy()
        return img
    img = np.frombuffer(cache[s], np.uint8).reshape(H, W, 3).copy()
    if HOODIE: img = hoodie.process_cached(img, s)
    return push(img, s)
def smooth(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---- audio: the master voice (fix_phone_word.py, master_audio.py), cut and sped up like the picture, pitch kept ----------
if os.environ.get('PART'): AUD = None                      # a part is picture only; the sound goes on when the parts are joined
elif cut == 'long': AUD = 'out/user-edit-master-audio.wav'
else:
    import soundfile as sf
    parts = []
    for k, (j0, s0, v) in enumerate(PIECES):
        j1 = PIECES[k + 1][0] if k + 1 < len(PIECES) else NOUT
        a, b = s0 / FPS, (s0 + v * (j1 - j0)) / FPS
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/user-edit-master-audio.wav', '-af',
                        f'atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS' + (f',atempo={v}' if v != 1 else ''), '-ar', '48000', f'out/short-part{k}.wav'], check=True)
        x, sr = sf.read(f'out/short-part{k}.wav', always_2d=True)
        n = int(round((j1 - j0) / FPS * sr)); x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
        r = int(.008 * sr); ramp = np.linspace(0, 1, r)[:, None]
        if k > 0: x[:r] *= ramp                                  # tiny fades so the joins don't click
        if k + 1 < len(PIECES): x[-r:] *= ramp[::-1]
        parts.append(x)
    AUD = 'out/short-audio.wav'; sf.write(AUD, np.concatenate(parts), sr, subtype='PCM_24')

out = {('preview', 'short'): 'preview-short-720p.mp4', ('final', 'short'): 'screen-time-talk-short-4k.mp4',
       ('hd', 'short'): 'screen-time-talk-short-1080p.mp4', ('hd', 'long'): 'screen-time-talk-long-1080p.mp4',
       ('preview', 'long'): 'preview-long-720p.mp4', ('final', 'long'): 'screen-time-talk-long-4k.mp4'}[(mode, cut)]
vopts = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '23'] if mode == 'preview' else \
        ['-c:v', 'libx264', '-preset', 'slow', '-b:v', '9M', '-maxrate', '14M', '-bufsize', '20M'] if mode == 'hd' else \
        ['-c:v', 'libx264', '-preset', 'medium', '-b:v', '45M', '-maxrate', '60M', '-bufsize', '90M']
if os.environ.get('PART'):
    out = f'out/part-{J0:05d}.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + vopts +
                           ['-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
else: enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', AUD, '-map', '0:v', '-map', '1:a'] + vopts +
                       ['-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                        '-c:a', 'aac', '-b:a', '320k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for j, (kind, p, s, s2) in enumerate(PLANS):
    if not J0 <= j < J1: continue
    if kind == 'blurslide':                                  # the edit's own blur dissolve: both shots smear sideways, cross over
        r = int(.09 * W * np.sin(np.pi * p)) * 2 + 1
        a_, b_ = source(s, j), source(s2, j)
        if r > 1: a_, b_ = cv2.blur(a_, (r, 1)), cv2.blur(b_, (r, 1))
        al = smooth((p - .3) / .4)
        img = (a_.astype(np.float32) * (1 - al) + b_.astype(np.float32) * al).astype(np.uint8)
    elif kind == 'blurin':                                   # the edit's own blur-in: the new shot comes in soft and sharpens
        img = source(s, j); sg = .018 * W * (1 - p) ** 1.5
        if sg > .3: img = cv2.GaussianBlur(img, (0, 0), sg)
    else: img = source(s, j)
    for x in [x for x in cache if need[x] <= j]: del cache[x]
    enc.stdin.write(draw(img, j).tobytes())
    if (j + 1) % 300 == 0: print('frame', j + 1, '/', NOUT, flush=True)
enc.stdin.close(); enc.wait(); print('built', out, J1 - J0, 'frames')
