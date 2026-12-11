# Family Link reel: the user's sofa-chat video (graded "Even Faces") edited in a premium Google-brand style.
# Input: the graded video from ../sofa-chat-grade (out/low.mp4 for previews, the 4K grade for the final).
# Everything is sized from the frame width, so the same code makes the 540p storyboard and the 4K film.
# Usage: python edit.py board            -> storyboard.jpg (key frames)
#        python edit.py render IN OUT    -> silent edited video (sound added by build.sh)
import math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
STT = '../screen-time-talk/'
GRADED = os.environ.get('GRADED', '../sofa-chat-grade/out/low.mp4')
REC = '../sofa-chat-grade/raw/family-link-recording.mp4'
FONT_M, FONT_B = STT + 'fonts/GoogleSans-500.ttf', STT + 'fonts/GoogleSans-700.ttf'
GLOGO = '../sofa-chat-grade/logos/google-g.png'
FPS = 30
W = H = None  # set from the input

# scene starts (s) in the graded video, and where each scene's faces are (for the slow push-in)
CUTS = [0, 159, 349, 423, 489, 696, 774, 873, 1045, 1131, 1266, 1431, 1483, 1653, 1806]
CT = [c / FPS for c in CUTS]
FOCUS = {1: (.55, .40), 2: (.55, .30), 3: (.55, .25), 4: (.55, .38), 5: (.55, .30), 6: (.55, .38), 7: (.55, .30),
         8: (.55, .38), 9: (.50, .35), 10: (.50, .38), 11: (.5, .5), 12: (.65, .35), 13: (.55, .25), 14: (.50, .50)}
# transitions at camera cuts (only five in the whole film; every other cut is a plain cut)
TRANS = {CT[1]: 'whip', CT[2]: 'whip', CT[6]: 'blur', CT[8]: 'flash', CT[9]: 'blur', CT[11]: 'blur', CT[12]: 'punch', CT[13]: 'leak'}

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(k): k = clamp(k); return 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
def easeOut(k): k = clamp(k); return 1 - (1 - k) ** 3
def easeIn(k): k = clamp(k); return k ** 3
def backOut(k): k = clamp(k); c = 1.5; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2
def scene_of(t): return max(i for i in range(1, 15) if CT[i - 1] <= t + 1e-6)

# ---------------- media ----------------
def read_frames(path, t0, t1, w, h, fps=None, crop=None):
    vf = (f'crop={crop},' if crop else '') + f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}' + (f',fps={fps}' if fps else '')
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vf', vf,
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return list(np.frombuffer(r, np.uint8).reshape(-1, h, w, 3))

_CACHE = {}
def clip(key, path, t0, t1, w, h, crop=None, fps=FPS):
    if key not in _CACHE: _CACHE[key] = read_frames(path, t0, t1, w, h, fps, crop)
    return _CACHE[key]
def at(frames, lt, speed=1.):
    return frames[min(len(frames) - 1, max(0, int(lt * speed * FPS)))]

_SESS = None
def person_mask(img):
    """soft mask (h, w, 1) of the people (U2-Net small), so cards and words can pass behind them"""
    global _SESS
    import onnxruntime as ort
    if _SESS is None: _SESS = ort.InferenceSession(STT + 'tools/u2netp.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img[..., ::-1], (320, 320)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _SESS.run(None, {_SESS.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = np.clip((m - .3) / .3, 0, 1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m, (img.shape[1], img.shape[0])), (0, 0), W / 900)[..., None]

def screen_grade(img):
    """phone screen recording: the pink cast off the white UI, cleaner whites, crisper text (as in the last reel)"""
    sm = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    m = sm((a - 1) / 9) * sm((10 - b) / 10) * sm((L - 95) / 45)
    m = cv2.GaussianBlur(m, (0, 0), 3)
    w = sm((L - 105) / 55)
    L2 = 128 + (L + m * (w * (255 - L) * .55 - (1 - w) * 25) - 128) * 1.05
    out = cv2.cvtColor(np.dstack([np.clip(L2, 0, 255), a * (1 - .8 * m) + 128, b * (1 - .8 * m) + 128]).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return cv2.addWeighted(out, 1.25, cv2.GaussianBlur(out, (0, 0), 1.5), -.25, 0)

# ---------------- drawing helpers ----------------
_RR = {}
def rounded(w, h, r):
    if (w, h, r) not in _RR:
        m = np.zeros((h * 4, w * 4), np.uint8); R = r * 4
        cv2.rectangle(m, (R, 0), (w * 4 - R, h * 4), 255, -1); cv2.rectangle(m, (0, R), (w * 4, h * 4 - R), 255, -1)
        for cx, cy in [(R, R), (w * 4 - R, R), (R, h * 4 - R), (w * 4 - R, h * 4 - R)]: cv2.circle(m, (cx, cy), R, 255, -1)
        _RR[(w, h, r)] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return _RR[(w, h, r)]

def place(out, rgb, a, cx, cy, ang=0., sc=1., vis=1., shadow=.45, glass=False, fg=None):
    """paste rgb (with alpha a) at centre (cx, cy), rotated and scaled, soft shadow; glass = frosted backdrop"""
    h, w = a.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    pts = cv2.transform(np.array([[[0, 0], [w, 0], [0, h], [w, h]]], np.float32), M)[0]
    pad = int(W * .05)
    x0, y0 = np.floor(pts.min(0)).astype(int) - pad; x1, y1 = np.ceil(pts.max(0)).astype(int) + pad
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0 or vis <= 0: return
    M2 = M.copy(); M2[0, 2] -= X0; M2[1, 2] -= Y0; sz = (X1 - X0, Y1 - Y0)
    c = cv2.warpAffine(rgb, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    al = cv2.warpAffine(a, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    reg = out[Y0:Y1, X0:X1]
    if shadow:
        Ms = M2.copy(); Ms[1, 2] += W * .008
        sh = cv2.GaussianBlur(cv2.warpAffine(a, Ms, sz, borderMode=cv2.BORDER_CONSTANT), (0, 0), W * .012) * shadow
        reg *= (1 - sh * vis)[..., None]
    if glass:   # frosted glass: the picture behind, blurred and darkened, then the card on top
        fr = cv2.GaussianBlur(reg, (0, 0), W * .012) * .62
        ag = (al * vis)[..., None]; reg[:] = reg * (1 - ag) + fr * ag
    if fg is not None: al = cv2.warpAffine(fg, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    al = (al * vis)[..., None]; reg[:] = reg * (1 - al) + c * al

def text_img(text, size, bold=False, colour=(255, 255, 255), icon=None, isc=.95):
    """white Google Sans text (with an optional icon in front) as BGR + alpha, with a soft dark shadow baked in"""
    f = ImageFont.truetype(FONT_B if bold else FONT_M, size)
    tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f))
    iw = int(size * (isc + .2)) if icon is not None else 0
    w, h = tw + iw + size, int(size * max(1.9, isc + .5))
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if icon is not None:
        ic = Image.fromarray(cv2.cvtColor(icon, cv2.COLOR_BGRA2RGBA)).resize((int(size * isc), int(size * isc)), Image.LANCZOS)
        im.alpha_composite(ic, (size // 2, int((h - size * isc) / 2)))
    d.text((size // 2 + iw, h / 2), text, font=f, fill=colour + (255,), anchor='lm')
    arr = np.asarray(im).astype(np.float32)
    rgb = arr[..., 2::-1].copy(); a = arr[..., 3] / 255
    return rgb, a

def card_img(text, size, tick=False, icon=None, bold=False):
    """a small frosted-glass pill with white text; tick = a Google-green circle with a white check in front"""
    f = ImageFont.truetype(FONT_B if bold else FONT_M, size)
    tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f))
    ic = int(size * 1.25) if (tick or icon is not None) else 0
    w, h = tw + ic + int(size * 1.6), int(size * 2.2)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = int(size * .8)
    if tick:
        r = size * .52; cx, cy = x + r, h / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(52, 168, 83, 255))
        d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=(255, 255, 255, 255), width=max(2, int(size * .11)), joint='curve')
        x += ic
    if icon is not None:
        g = Image.fromarray(cv2.cvtColor(icon, cv2.COLOR_BGRA2RGBA)).resize((int(size * 1.0), int(size * 1.0)), Image.LANCZOS)
        im.alpha_composite(g, (x, int((h - size) / 2))); x += ic
    d.text((x, h / 2), text, font=f, fill=(255, 255, 255, 255), anchor='lm')
    arr = np.asarray(im).astype(np.float32)
    a_shape = rounded(w, h, h // 2)
    rgb = arr[..., 2::-1].copy(); ta = arr[..., 3] / 255
    # the pill is frosted glass (a_shape); a faint white edge and the text are drawn on it (fg)
    edge = np.clip(a_shape - cv2.erode(a_shape, np.ones((3, 3), np.uint8)), 0, 1) * .35
    rgb = rgb * ta[..., None] + 255 * (1 - ta[..., None])
    return rgb, a_shape, ta

# ---------------- the edit ----------------
WORRIES = ['Too much screen time?', 'Unsafe apps?', 'What is he watching?']
SOLVED = ['Screen time', 'App limits', 'Online activity']

# gentle reframes on the long single shots (the user's notes): at a new sentence the framing eases closer over 0.9 s,
# slow enough to feel like a camera move, never a jolt. (scene: (time, zoom, focus x, focus y))
START = {8: (1.08, .45, .38), 10: (1.14, .42, .36)}   # (zoom, focus x, focus y) held from the first frame of the scene
REFRAME = {1: (2.75, 1.12, .30, .42), 2: (7.8, 1.15, .55, .30), 8: (32.2, 1.07, .45, .40), 13: (51.8, 1.07, .55, .30)}
# silent gaps trimmed (the voice is already tight; only these two pauses are shortened, so the film keeps its breathing)
REMOVE = [(21.15, 21.40), (37.55, 37.75)]
TAIL = .5   # the last frame held and faded out softly

def push(img, t):
    """slow push-in through every shot (1.0 -> 1.04), plus the gentle reframes; centred on the faces; no jolts"""
    s = scene_of(t); k = (t - CT[s - 1]) / (CT[s] - CT[s - 1]); z = 1 + .04 * ease(k)
    fx, fy = FOCUS[s]
    if s in START: z0, fx, fy = START[s]; z *= z0
    if s in REFRAME:
        tr, z2, rx, ry = REFRAME[s]; e = ease((t - tr) / (1.8 if s == 1 else .9))   # scene 1: slow, no jerk
        z *= 1 + (z2 - 1) * e; fx += (rx - fx) * e; fy += (ry - fy) * e
    starts = [a for a, _, _ in SUBS if CT[s - 1] + .3 <= a <= t + 1e-6]
    if starts:
        n = len(starts); e = ease((t - starts[-1]) / .14)   # step by step: each new line goes a little closer
        tgt = lambda i: min(1.20, 1 + .065 * i)
        z *= tgt(n - 1) + (tgt(n) - tgt(n - 1)) * e
    px, py = fx * W, fy * H
    M = np.float32([[z, 0, px - z * px], [0, z, py - z * py]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def transition(img, t):
    for c, kind in TRANS.items():
        d = t - c
        if kind == 'whip' and -.15 <= d < .15:          # fast flicked pan, out then in
            k = (d + .15) / .3; off = (ease(k) - (0 if k < .5 else 1)) * W * .9
            px = int(W * .25 * math.sin(math.pi * k)) * 2 + 1
            img = np.roll(img, -int(off), axis=1); img = cv2.blur(img, (px, 1))
        elif kind == 'blur' and -.25 <= d < .3:         # soft defocus through the cut
            s = W * .02 * (1 - abs(d) / (.25 if d < 0 else .3)); img = cv2.GaussianBlur(img, (0, 0), max(.1, s))
        elif kind == 'flash' and -.07 <= d < .35:       # soft white camera flash
            a = .88 * (clamp((d + .07) / .07) if d < 0 else 1 - easeOut(d / .35))
            img = (img * (1 - a) + 255 * a).astype(np.uint8)
        elif kind == 'punch' and 0 <= d < .4:            # lands 18 % zoomed in, settles with a small bounce
            z = 1 + .18 * (1 - backOut(d / .4))
            M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        elif kind == 'leak' and -.3 <= d < .35:          # a warm band of light sweeps across
            k = (d + .3) / .65; yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
            pos = (xx / W * .7 + yy / H * .3) - (k * 1.6 - .3)
            band = np.exp(-pos * pos / (2 * .16 ** 2)) * math.sin(math.pi * k) * .42
            band = cv2.resize(band, (W, H))[..., None]
            col = np.float32([170, 205, 255])   # BGR warm peach-white
            img = (img * (1 - band) + col * band).astype(np.uint8)
    return img

def worry_cards(out, t, base):
    """scene 1: Mummy ji's worries float up over the paintings; scene 12: the same three come back solved (ticks)"""
    size = int(W * .036)
    if 0.5 <= t < 5.25:
        lt = t - .5; pos = [(.27, .11), (.70, .17), (.40, .245)]
        for j, (txt, (x, y)) in enumerate(zip(WORRIES, pos)):
            k = clamp((lt - .55 * j) / .5)
            if k <= 0: continue
            kout = easeIn(clamp((t - 4.85) / .4))
            rgb, a = text_img(txt, int(size * 1.1), bold=True)
            soft_text(out, rgb, a, x * W, y * H + (1 - easeOut(k)) * H * .02 - kout * H * .02, clamp(k * 2) * (1 - kout))
    if CT[11] <= t < CT[12]:
        lt = t - CT[11]; pos = [(.30, .06), (.30, .125), (.30, .19)]
        for j, (txt, (x, y)) in enumerate(zip(SOLVED, pos)):
            k = clamp((lt - .25 * j) / .4)
            if k <= 0: continue
            rgb, a, fg = card_img(txt, int(size * 1.1), tick=True, bold=True)
            soft_text(out, rgb * fg[..., None] + 0, fg, x * W, y * H + (1 - easeOut(k)) * H * .02, clamp(k * 2))

# Udvir's own clips in scene 5 (the user's notes): the phone clip and the TV clip in a top panel with a long feather
# (only here), and the most beautiful one, the homework shot, full screen as B-roll in between. No stock clips.
SON = STT + 'raw/video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mov'
TV = STT + 'raw/user-laptop-replacement.mp4'
PANEL = [(SON, 0.0, 16.8, 19.3)]      # (clip, start in clip, from, to); the TV clip was removed (the user)
FULL = [(SON, 3.45, 19.3, 21.2), ('raw/phone-class-stable.mp4', 0.0, 9.75, 11.0)]   # + the user's clip on "everything is online"                                 # full-screen B-roll
PANEL_H, PANEL_PUSH = .42, .20
def top_panel(t):
    """returns (panel frame, how far in 0..1) or None"""
    for src, ss, t0, t1 in PANEL:
        if t0 <= t < t1:
            fr = at(clip(('panel', src, ss), src, ss, ss + (t1 - t0) + .2, W, int(H * PANEL_H)), t - t0)
            p = easeOut((t - t0) / .45) * (1 - ease((t - (t1 - .35)) / .35))
            return fr, p
    return None

def full_broll(t):
    for src, ss, t0, t1 in FULL:
        if t0 <= t < t1:
            fr = at(clip(('full', src, ss), src, ss, ss + (t1 - t0) + .2, W, H), t - t0)
            z = 1 + .05 * ease((t - t0) / (t1 - t0))
            M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
            return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return None

def apply_panel(img, t):
    """push the picture down and lay the panel over the top with a long smooth feather; the person stays in front"""
    tp = top_panel(t)
    if tp is None: return img
    fr, p = tp; push = int(PANEL_PUSH * H * p)
    M = np.float32([[1, 0, 0], [0, 1, push]])
    moved = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    ph = fr.shape[0]; vis = int(ph * p)
    if vis <= 1: return moved
    out = moved.astype(np.float32); pan = fr[ph - vis:].astype(np.float32)
    al = np.ones((vis, 1, 1), np.float32); fe = min(vis, int(ph * .34))
    r = np.linspace(0, 1, fe); al[-fe:, 0, 0] = 1 - r * r * r * (r * (6 * r - 15) + 10)
    out[:vis] = out[:vis] * (1 - al) + pan * al
    m = person_mask(moved); out = out * (1 - m) + moved.astype(np.float32) * m
    return out.astype(np.uint8)

def soft_text(out, rgb, a, x, y, vis):
    """white text with a soft, wide shadow so it reads on light walls without a box"""
    sh = cv2.GaussianBlur(a, (0, 0), W * .006)
    place(out, np.zeros_like(rgb), np.clip(sh * .7, 0, 1), x, y + W * .002, vis=vis, shadow=0)
    place(out, rgb, a, x, y, vis=vis, shadow=0)

def callout(out, t, t0, t1, text, x, y, icon=None, size=.04, bold=False):
    """small white Google Sans words that rise in and fade out"""
    if not t0 <= t < t1: return
    k = easeOut(clamp((t - t0) / .35)); ko = easeIn(clamp((t - (t1 - .3)) / .3))
    rgb, a = text_img(text, int(W * size), bold, icon=icon)
    soft_text(out, rgb, a, x * W, y * H + (1 - k) * H * .012, k * (1 - ko))

# the same callouts as the Google reel with Gagan (the user's style): a small Google Sans line over a bold Google Sans
# line, all white with a soft shadow, no box; pops in with a quick grow and a tiny overshoot (0.25 s), fades out (0.15 s).
# Smaller than last time (the user).
LOCKUPS = [  # (from, to, small line, big line, x, y of the big line, Google G in front of the small line)
    (35.4, CT[9], 'Google', 'Family Link', .5, .78, True),
]
# the user's own text lines, timed to the words she says (white Google Sans, one line, no box); over the phone they sit on top
SUBS = [
    (0.2, 2.6, 'Giving phone to kids?'), (5.3, 7.6, 'Phone: A Necessity'), (7.6, 8.95, 'Online Classes'),
    (8.95, 9.65, 'Research'), (9.65, 11.3, 'Everything on Phone'), (13.7, 15.9, 'Time has Changed Now'),
    (17.1, 21.2, 'Learns New Things'), (23.2, 25.4, 'Gain More Knowledge'), (29.0, 31.8, 'Features and Tools'),
    (31.8, 34.6, 'Keep Kids Safe Online'), (CT[9] + .25, CT[10], 'Set screen time'), (CT[10] + .1, 44.55, 'Block Apps & Websites'),
    (44.7, CT[11] - .05, 'Check Overall Activity'), (50.3, 51.9, 'Use Google Family Link'), (52.0, 54.95, 'Safe Digital Experience'),
    (CT[13] + .1, 57.5, 'Comment SAFE'),
]
def sub(out, t):
    """the user's lines: word by word, each word stamps in (big -> settles) 0.07 s apart; white, no box"""
    for t0, t1, text in SUBS:
        if not t0 <= t < t1: continue
        y = .09 if CT[9] <= t < CT[11] else .78
        ko = clamp((t - (t1 - .12)) / .12); f = int(W * .075)
        words = [text_img(w, f, bold=True) for w in text.split()]
        gap = -f * .72; lw = sum(a.shape[1] for _, a in words) + gap * (len(words) - 1)
        fit = min(1., W * .88 / lw); x = W / 2 - lw * fit / 2
        for i, (rgb, a) in enumerate(words):
            cx = x + a.shape[1] * fit / 2; x += (a.shape[1] + gap) * fit
            k = (t - t0 - .07 * i) / .16
            if k <= 0: continue
            sc = fit * stamp(k); vis = clamp(k * 3) * (1 - ko)
            sh = cv2.GaussianBlur(a, (0, 0), W * .006)
            place(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), cx, H * y + W * .003, sc=sc, vis=vis, shadow=0)
            place(out, rgb, a, cx, H * y, sc=sc, vis=vis, shadow=0)


def lockup(out, t, t0, t1, small, big, x, y, icon=False, newlogo=True):
    if not t0 <= t < t1: return
    k = clamp((t - t0) / .25); ko = clamp((t - (t1 - .15)) / .15)
    sc = .85 + .15 * backOut(k); vis = clamp(k * 2) * (1 - ko)
    rb, ab = text_img(big, int(W * .085), bold=True)
    if icon and newlogo:   # the user (2026-12-11): the Google logo above 'Family Link', its letters exactly as tall as 'Family Link'
        lg = glogo(); fa = text_img('F', int(W * .085), bold=True)[1]; fr_ = np.nonzero((fa > .5).any(1))[0]
        cap = fr_.max() - fr_.min() + 1
        by = np.nonzero((ab > .5).any(1))[0]; s_ = (by.max() - by.min() + 1) / lg.shape[0]   # the user: Google exactly as tall as 'Family Link' (top of F to bottom of y = top of G to bottom of g)
        rs = cv2.resize(lg[..., :3], None, fx=s_, fy=s_, interpolation=cv2.INTER_AREA).astype(np.float32)
        as_ = cv2.resize(lg[..., 3], None, fx=s_, fy=s_, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        cap_top = y * H - fa.shape[0] / 2 + fr_.min(); g_bottom = cap_top - (lg.shape[0] - GW_G) * s_ - cap * .12   # just clear of the g tail (the user: a little less space)
        ys = g_bottom - GW_G * s_ + as_.shape[0] / 2
    else:   # newlogo=False: the old 'G Google' line exactly as her video had it (used to find and remove it)
        rs, as_ = text_img(small, int(W * .042), bold=CAPTIONS, icon=gicon() if icon else None, isc=2.3); ys = y * H - W * (.095 if icon else .075)
    for n_, (rgb, a, yy) in enumerate(((rb, ab, y * H), (rs, as_, ys))):
        if not (n_ == 1 and icon and newlogo):   # the user: no shadow around the Google logo
            sh = cv2.GaussianBlur(a, (0, 0), W * .007)
            place(out, np.zeros_like(rgb), np.clip(sh * .75, 0, 1), x * W, yy + W * .003, sc=sc, vis=vis, shadow=0)
        place(out, rgb, a, x * W, yy, sc=sc, vis=vis, shadow=0)

GW_G = 811   # height of the 'G' in the cropped Google logo (pixels)
_GW = None
def glogo():
    global _GW
    if _GW is None: _GW = cv2.imread('../sofa-chat-grade/logos/google-wordmark.png', cv2.IMREAD_UNCHANGED)
    return _GW

_FL = None
def fllogo():
    global _FL
    if _FL is None:
        im = cv2.imread('../sofa-chat-grade/logos/family-link.png', cv2.IMREAD_UNCHANGED)
        ys, xs = np.nonzero(im[..., 3] > 8); _FL = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return _FL

_ICON = None
def gicon():
    global _ICON
    if _ICON is None: _ICON = cv2.imread(GLOGO, cv2.IMREAD_UNCHANGED)
    return _ICON

PHONE_W = .60
PHONE_BG = os.environ.get('PHONE_BG', 'room')
_BG = {}
def phone_bg(kind):
    if kind not in _BG:
        if kind == 'room':     # their own sofa room, deep out of focus
            r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '31.0', '-i', GRADED, '-frames:v', '1', '-vf', f'scale={W}:{H}',
                                '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
            img = np.frombuffer(r, np.uint8).reshape(H, W, 3).astype(np.float32)
            _BG[kind] = cv2.GaussianBlur(img, (0, 0), W * .045) * .92
        else:                  # studio: warm off-white with very soft Google-colour glows
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); yy /= H; xx /= W
            bg = np.zeros((H, W, 3), np.float32) + np.float32([236, 241, 245]) - 22 * yy[..., None]
            for (cx, cy, col, r) in [(.15, .18, (244, 133, 66), .35), (.88, .30, (53, 67, 234), .30), (.80, .85, (83, 168, 52), .32), (.12, .80, (5, 188, 251), .28)]:
                g = np.exp(-((xx - cx) ** 2 + ((yy - cy) * H / W) ** 2) / (2 * r * r))[..., None] * .16
                bg = bg * (1 - g) + np.float32(col) * g
            _BG[kind] = bg
    return _BG[kind].copy()   # phone width as a fraction of the frame in the curtain shot
# each phone part shows every step from the dashboard: which button is pressed, then the result.
# (recording from, to) pieces, played back to back; taps: (recording time, x, y) where a soft ring marks the press
STEPS = {
    'time': [(5.9, 6.9), (7.0, 7.8), (11.8, 12.9), (16.9, 18.3)],    # dashboard -> Time limits -> daily limit 1h ... 2h
    'apps': [(2.4, 3.3), (3.4, 4.95), (5.0, 6.35), (6.4, 7.75), (9.9, 11.0)],   # the user's new recording: Time limits -> App limits -> Candy Crush -> Blocked -> Done
    'act':  [(54.0, 54.75), (54.9, 57.0)],                             # dashboard -> tap "8 min" -> Activity
}
TAPS = [(6.75, .33, .61), (17.2, .87, .76), (26.45, .30, .645), (27.85, .40, .46), (30.45, .85, .66), (54.55, .25, .22)]
STEP_REC = {'apps': '../sofa-chat-grade/raw/family-link-candy-crush.mp4'}   # the user (2026-12-11): show Candy Crush being blocked
STEP_TAPS = {'apps': [(3.1, .69, .66), (4.85, .30, .35), (6.25, .84, .49), (7.6, .65, .94)]}
def steps(key, lt, dur):
    segs = STEPS[key]; total = sum(b - a for a, b in segs); rt = clamp(lt / dur) * total
    for i, (a, b) in enumerate(segs):
        if rt < b - a or i == len(segs) - 1: break
        rt -= b - a
    rt = min(rt, b - a - 1 / FPS); fr = at(clip((key, i), STEP_REC.get(key, REC), a, b, int(W * .8) // 2 * 2, int(W * .8 * 1920 / 864) // 2 * 2), rt).copy(); rec_t = a + rt
    for tt, x, y in STEP_TAPS.get(key, TAPS):  # soft press ring: grows and fades around the tap
        d = rec_t - tt
        if -.3 <= d <= .2:
            k = clamp((d + .3) / .5); r = int(fr.shape[1] * (.05 + .04 * k)); al = .45 * (1 - k * .7)
            ov = fr.copy(); c = (int(x * fr.shape[1]), int(y * fr.shape[0]))
            cv2.circle(ov, c, r, (200, 200, 200), -1, cv2.LINE_AA); fr = cv2.addWeighted(ov, al, fr, 1 - al, 0)
            cv2.circle(fr, c, r, (120, 120, 120), 2, cv2.LINE_AA)
    return fr

def tap_times():
    """film times (source clock) of every tap on the phone, for the click sounds"""
    win = {'time': (CT[9], CT[10]), 'apps': (CT[10], 44.6), 'act': (44.6, CT[11])}; res = []
    for key, segs in STEPS.items():
        t0, t1 = win[key]; total = sum(b - a for a, b in segs); acc = 0.
        for a, b in segs:
            for tt, _, _ in STEP_TAPS.get(key, TAPS):
                if a <= tt < b: res.append(t0 + (acc + tt - a) / total * (t1 - t0))
            acc += b - a
    return sorted(res)

def phone(out, t):
    """scenes 10-11: the phone fills the frame on the blurred room: Time limits (1h -> 2h), App limits (Instagram blocked), Activity"""
    t0, t1 = CT[9], CT[11]
    if not t0 <= t < t1: return False
    sw = int(W * PHONE_W); sh = int(sw * 1920 / 864)
    lt = t - t0; split = 44.6
    if t < CT[10]: fr = steps('time', t - CT[9], CT[10] - CT[9])
    elif t < split: fr = steps('apps', t - CT[10], split - CT[10])
    else: fr = steps('act', t - split, CT[11] - split)
    fr = cv2.resize(screen_grade(fr), (sw, sh), interpolation=cv2.INTER_AREA)   # full screen, no zoom
    bez = int(sw * .035); pw, ph_ = sw + 2 * bez, sh + 2 * bez
    rr = rounded(sw, sh, int(sw * .07))[..., None]
    body = np.full((ph_, pw, 3), 22., np.float32); body[bez:bez + sh, bez:bez + sw] = fr * rr + 22 * (1 - rr)
    kin = easeOut(clamp(lt / .3))   # a quick, calm fade in; it stays still, straight and centred
    place(out, body, rounded(pw, ph_, int(pw * .1)), W * .5, H * .57, sc=.97 + .03 * kin, vis=kin, shadow=.35)
    return True

DEPTH = 'SAFE'
def depth_word(out, t, base):
    """scene 13: a large soft word on the wall behind her (she stays in front)"""
    t0, t1 = CT[12] + .35, CT[13]
    if not t0 <= t < t1: return False
    k = easeOut(clamp((t - t0) / .9)); ko = easeIn(clamp((t - (t1 - .3)) / .3))
    rgb, a = text_img(DEPTH, int(W * .30), bold=True)
    place(out, rgb, a * .9, W * .5, H * (.20 - .01 * k), sc=.94 + .06 * k, vis=k * (1 - ko), shadow=.18)
    return True

def qr_card(path, label):
    w, h = int(W * .34), int(W * .395)
    q = cv2.resize(cv2.imread(path), (int(w * .875), int(w * .875)), interpolation=cv2.INTER_AREA)
    card = np.full((h, w, 3), 255, np.uint8); m = (w - q.shape[1]) // 2; card[m:m + q.shape[0], m:m + q.shape[1]] = q
    f = ImageFont.truetype(FONT_B, int(W * .032)); im = Image.fromarray(card[..., ::-1]); d = ImageDraw.Draw(im)
    d.text((w / 2, m + q.shape[0] + (h - m - q.shape[0]) / 2), label, font=f, fill=(60, 64, 67), anchor='mm')
    return np.asarray(im)[..., ::-1].astype(np.float32), rounded(w, h, int(W * .025))

def qr(out, t):
    t0 = 57.5
    if t < t0: return
    for j, (path, label, x, rot) in enumerate([(STT + 'raw/qr-hindi.jpg', 'HINDI', .25, -3), (STT + 'raw/qr-english.jpg', 'ENGLISH', .75, 3)]):
        k = clamp((t - t0 - .3 * j) / .6)
        if k <= 0: continue
        card, a = qr_card(path, label); e = backOut(k); ph = 2 * math.pi * ((t - t0) / 2.6 + j * .4)
        place(out, card, a, x * W + W * .004 * math.cos(ph), .215 * H - (1 - e) * H * .3 + H * .003 * math.sin(ph),
              ang=rot * (1 + 2 * (1 - e)), sc=.8 + .2 * e, vis=clamp(k * 4), shadow=.4)

WALL_T0, WALL_T1 = CT[8] + .15, CT[9]
_WS = None
def wall_screen_img():
    """an upright (vertical) screen showing the real Family Link dashboard, with the Google G + 'Family Link' on top"""
    global _WS
    if _WS is None:
        sw = int(W * .22); sh = int(sw * 1920 / 864)
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '0.5', '-i', REC, '-frames:v', '1', '-vf', f'scale={sw}:{sh}',
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        img = screen_grade(np.frombuffer(r, np.uint8).reshape(sh, sw, 3)).astype(np.float32)
        hb = int(sh * .085)                                   # cover the phone's own top bar with a clean title
        img[:hb] = np.float32([250, 243, 248])
        trgb, ta = text_img('Family Link', int(hb * .42), bold=True, colour=(60, 64, 67), icon=gicon())
        tw = min(ta.shape[1], sw); th = min(ta.shape[0], hb); tx = (sw - tw) // 2; ty = (hb - th) // 2 + int(hb * .1)
        a = ta[:th, :tw, None]; img[ty:ty + th, tx:tx + tw] = img[ty:ty + th, tx:tx + tw] * (1 - a) + trgb[:th, :tw] * a
        bez = max(2, int(sw * .035)); pw, ph = sw + 2 * bez, sh + 2 * bez
        body = np.full((ph, pw, 3), 22., np.float32)
        m = rounded(sw, sh, int(sw * .07))[..., None]; body[bez:bez + sh, bez:bez + sw] = img * m + 22 * (1 - m)
        _WS = (body, rounded(pw, ph, int(pw * .1)))
    return _WS

def wall_screen(out, t, base):
    """scene 9 ('this is Google Family Link'): the screen fades in on the wall behind them; they stay in front"""
    if not WALL_T0 <= t < WALL_T1: return
    k = easeOut(clamp((t - WALL_T0) / .5)); ko = easeIn(clamp((t - (WALL_T1 - .25)) / .25))
    if CAPTIONS: return   # the user: no phone on the wall there; the 'Google / Family Link' title is enough
    body, a = wall_screen_img()
    place(out, body, a, W * .565, H * (.155 + .01 * (1 - k)), sc=.97 + .03 * k, vis=k * (1 - ko), shadow=.3)
    m = person_mask(base); out[:] = out * (1 - m) + base.astype(np.float32) * m

def wall_title(img, t):
    """opening: 'Should Kids Have / A Phone?' large on the wall behind them; they stay in front"""
    t0, t1 = 0.6, 5.0
    if not t0 <= t < t1: return img
    k = clamp((t - t0) / .35); ko = clamp((t - (t1 - .3)) / .3)
    sc = .9 + .1 * easeOut(k); vis = clamp(k * 1.5) * (1 - ko)
    out = img.astype(np.float32)
    rb, ab = text_img('A Phone?', int(W * .145), bold=True)
    rs, as_ = text_img('Should Kids Have', int(W * .058))
    for rgb, a, yy in ((rs, as_, H * .283), (rb, ab, H * .335)):
        sh = cv2.GaussianBlur(a, (0, 0), W * .006)
        place(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), W * .45, yy + W * .003, sc=sc, vis=vis, shadow=0)
        place(out, rgb, a, W * .45, yy, sc=sc, vis=vis, shadow=0)
    m = person_mask(img); out = out * (1 - m) + img.astype(np.float32) * m
    return out.astype(np.uint8)

# opening hook: word by word, each one stamps in fast like an emboss (big -> settles with a press), top centre inside
# Instagram's safe area; "A Phone?" lands hardest with a tiny shake
HOOK = [('Should', .60, 0), ('Kids', .82, 0), ('Have', 1.04, 0), ('A Phone?', 1.30, 1)]
HOOK_END = 0.0   # the opening title was removed (the user)
def stamp(k):   # 0..1 -> scale: starts 1.8x, presses slightly under 1, settles at 1
    k = clamp(k)
    return 1.8 - .86 * (k / .55) if k < .55 else .94 + .06 * ease((k - .55) / .45)
def hook_title(out, t):
    if not HOOK[0][1] <= t < HOOK_END: return 0.
    ko = clamp((t - (HOOK_END - .25)) / .25)
    f0 = int(W * .075); f1 = int(W * .15)
    words = [text_img(w, f0 if big == 0 else f1, bold=True) for w, _, big in HOOK]
    gap = -f0 * .72; line = [wd for wd, (_, _, b) in zip(words, HOOK) if b == 0]
    lw = sum(a.shape[1] for _, a in line) + gap * (len(line) - 1); x = W / 2 - lw / 2; shake = 0.
    for (rgb, a), (w, t0, big) in zip(words, HOOK):
        if big == 0: cx = x + a.shape[1] / 2; x += a.shape[1] + gap; cy = H * .175
        else: cx, cy = W / 2, H * .245
        if t < t0: continue
        k = (t - t0) / .16; vis = clamp(k * 3) * (1 - ko)
        if big and k < 1.6: shake = (1 - clamp(k / 1.6)) * W * .006 * math.sin(k * 40)
        sh = cv2.GaussianBlur(a, (0, 0), W * .006)
        place(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), cx, cy + W * .004, sc=stamp(k), vis=vis, shadow=0)
        place(out, rgb, a, cx, cy, sc=stamp(k), vis=vis, shadow=0)
    return shake

def scan_word(out, t):
    """'Scan' pops in low in the frame when she says scan the QR code, then gently pulses (blows up) to stay highlighted"""
    t0 = 57.75
    if t < t0: return
    k = (t - t0) / .22; sc = (stamp(k) if k < 1 else 1 + .07 * (.5 - .5 * math.cos((t - t0 - .22) * 2 * math.pi / .9)))
    rgb, a = text_img('SCAN', int(W * .15), bold=True)
    sh = cv2.GaussianBlur(a, (0, 0), W * .006)
    place(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), W * .5, H * .80 + W * .004, sc=sc, vis=clamp(k * 3), shadow=0)
    place(out, rgb, a, W * .5, H * .80, sc=sc, vis=clamp(k * 3), shadow=0)

def tone_outfit(img):
    """the user: Mummy ji's orange-brown dupatta, suit and salwar calmer and lighter, still brown; skin untouched; no flicker.
    The area is judged on a strongly softened copy (so the dupatta's texture gives one even area, not blotches),
    by hue AND saturation (skin, neck and hands are less saturated), then softened again and eased over frames."""
    global _TO_PREV
    W_ = img.shape[1]
    sm = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
    hb = cv2.cvtColor(cv2.GaussianBlur(img, (0, 0), W_ * .012), cv2.COLOR_BGR2HSV).astype(np.float32)
    m = sm((hb[..., 0] - 10.5) / 2) * sm((24 - hb[..., 0]) / 3) * sm((hb[..., 1] - 135) / 35)
    m = cv2.GaussianBlur(m, (0, 0), W_ * .012)
    p = _TO_PREV
    if p is not None and p.shape == m.shape and float(np.abs(p - m).mean()) < .03: m = .6 * p + .4 * m   # same shot: ease over frames
    _TO_PREV = m
    # smooth float maths (no 8-bit colour steps, so no grain): a little less orange, and the folds lifted
    # (a gentle gamma lift, strongest in the shadows) so the calmer colour never turns into a grey "shadow"
    x = img.astype(np.float32) / 255; mm = m[..., None]
    Y = x @ np.array([.114, .587, .299], np.float32)
    ds, lift = .24, .16
    if any(a <= TONE_T < b for a, b in TONE_YELLOW): ds, lift = TONE_YELLOW_K   # scenes filmed more orange: calm them to match (the user)
    if any(a <= TONE_T < b for a, b in TONE_EDGE): ds, lift = TONE_EDGE_K
    if any(a <= TONE_T < b for a, b in TONE_EDGE2): ds, lift = TONE_EDGE2_K
    x = Y[..., None] + (x - Y[..., None]) * (1 - ds * mm)
    x = np.power(np.clip(x, 1e-4, 1), 1 - lift * mm)
    conv = x * 255
    w = np.clip(m / .05, 0, 1)[..., None]
    return (img * (1 - w) + conv * w + .5).astype(np.uint8)
_TO_PREV = None
_CMAP = None
TONE_T = -1.0   # her video's time of the frame being toned (set by compose.py)
TONE_YELLOW = [(11.36, 13.56), (22.84, 34.60), (44.52, 46.24)]   # her shots where the suit came out more yellow-orange
TONE_EDGE = [(2.80, 7.04)]   # her close-up where only the dupatta edge shows, deeper orange (0:04, 0:06)
TONE_EDGE2 = [(13.56, 14.08), (18.44, 20.24)]   # same, deeper still (0:13, 0:19)
TONE_EDGE2_K = (.34, .26)
TONE_EDGE_K = (.30, .16)
TONE_YELLOW_K = (.40, .10)

def her_colours(img):
    """the user's re-cut has her own colour correction (less yellow, brighter): match it with the mapping
    fitted from our render to her video (raw/her-colour-map.npy, RGB 0-1, quadratic)."""
    global _CMAP
    if _CMAP is None: _CMAP = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw/her-colour-map.npy')).astype(np.float32)
    x = img[..., ::-1].astype(np.float32) / 255
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    F = np.stack([r, g, b, r * r, g * g, b * b, r * g, g * b, r * b, np.ones_like(r)], -1)
    y = np.clip(F @ _CMAP, 0, 1)
    return (y[..., ::-1] * 255 + .5).astype(np.uint8)

def frame(img, t):
    if CAPTIONS: img = tone_outfit(img)
    fb = full_broll(t)
    base = fb if fb is not None else apply_panel(push(img, t), t)
    out = base.astype(np.float32)
    behind = False
    if CT[9] <= t < CT[11]:   # the curtain shot was only for the voice: the phone sits on its own backdrop
        out = phone_bg(PHONE_BG)
    phone(out, t)
    wall_screen(out, t, base)
    if STICKERS: stickers(out, t, base)
    for t0, t1, small, big, x, y, ic in LOCKUPS: lockup(out, t, t0, t1, small, big, x, y, ic and not CAPTIONS)
    qr(out, t)
    scan_word(out, t)
    if not CAPTIONS: sub(out, t)
    sx = hook_title(out, t)
    img = np.clip(out, 0, 255).astype(np.uint8)
    if sx: img = cv2.warpAffine(img, np.float32([[1, 0, sx], [0, 1, sx * .4]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    img = transition(img, t)
    if CAPTIONS:   # on top of the transitions, so a whip or blur never smears the words
        img = her_colours(img); o = img.astype(np.float32); caption(o, t); img = np.clip(o, 0, 255).astype(np.uint8)
    return img

# ---------------- running English captions (the user's re-cut, 2026-12-10) ----------------
# Times are in HER video's timeline: she cut our output 2.80-5.56 s, so her t = ours (t<2.8) or ours-2.76.
CAPTIONS = os.environ.get('CAPTIONS') == '1'
CUT_AT, CUT_LEN = 2.80, 2.76
CAPS = [  # timed to her voice (word timings from the speech model on her video's audio)
    (0.21, 1.35, 'Beta, is it necessary'), (1.35, 2.49, 'to give Udvir a phone?'),
    (2.49, 3.60, 'A phone has become'), (3.60, 4.81, 'a necessity nowadays.'),
    (4.81, 5.70, 'Online classes,'), (5.70, 6.55, 'research,'), (6.55, 8.63, 'everything is on the phone.'),
    (8.63, 9.80, 'We gave you a phone'), (9.80, 11.03, 'only in college.'),
    (11.03, 13.41, 'Mom, times have changed now.'),   # the user tried cutting this line, then kept it
    (13.41, 14.77, 'Did you notice one thing?'),
    (14.77, 16.69, 'Udvir, watching new videos,'), (16.69, 18.17, 'keeps learning something,'),
    (18.17, 20.13, 'and teaches us too.'),
    (20.13, 21.20, 'His knowledge'), (21.20, 22.47, 'has grown so much.'),
    (22.47, 24.19, 'Your worry is genuine.'), (24.19, 25.77, "But don't worry."),
    (25.77, 26.90, 'I recently found out'), (26.90, 28.00, 'about a few tools'), (28.00, 28.98, 'and features'),
    (28.98, 29.80, 'that actually'), (29.80, 31.60, 'keep kids safe online.'),
    (31.78, 32.84, 'For example, look at this.'), (32.84, 34.30, 'This is Google Family Link.'),
    (34.52, 35.38, 'With this, we can'), (35.38, 37.60, "set Udvir's screen time"), (37.60, 38.60, 'as we want.'),
    (38.80, 39.90, 'We can block any app'), (39.90, 41.10, 'or website.'),
    (41.30, 42.00, 'We can keep an eye'), (42.00, 44.00, 'on all his online activity.'),
    (44.56, 45.70, 'Beta, now I am relieved.'),   # only once the picture is on Mummy ji (cut at 44.52)
    (45.73, 46.98, 'So parents,'), (46.98, 48.65, 'use Google Family Link'),
    (48.65, 49.90, "and make your child's"), (49.90, 51.63, 'digital experience safer.'),
    (51.63, 53.00, 'Comment "SAFE"'), (53.00, 54.43, 'for more such info,'), (54.43, 56.59, 'or scan the QR code.'),
]
def her_time(t):
    o = t - sum(max(0., min(t, b) - a) for a, b in REMOVE)
    return o if o < CUT_AT else o - CUT_LEN

def caption(out, t):
    """running English captions: white Google Sans, small, soft letter shadow, no box"""
    if any(a <= t < b for a, b, *_ in LOCKUPS) or t >= 57.75: return   # the title and SCAN speak for themselves
    h = her_time(t)
    for t0, t1, text in CAPS:
        if not t0 <= h < t1: continue
        y = .09 if CT[9] <= t < CT[11] else .80
        k = clamp((h - t0) / .12); ko = clamp((h - (t1 - .08)) / .08)
        rgb, a = text_img(text, int(W * .052), bold=True)
        fit = min(1., W * .86 / a.shape[1]); vis = k * (1 - ko)
        sh = cv2.GaussianBlur(a, (0, 0), W * .005)
        place(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), W / 2, H * y + W * .003, sc=fit, vis=vis, shadow=0)
        place(out, rgb, a, W / 2, H * y, sc=fit, vis=vis, shadow=0)

# ---------------- 3D stickers on the wall (the user's reference reel): groups pop in one by one, float, leave one by one ----------------
from PIL import Image as _PImg
STICKERS = os.environ.get('STICKERS') == '1'
STK = [  # (her from, her to, [(sticker, x, y, width share, tilt)]): the user's sticker sheets; like her reference,
         # big and close around the head (partly behind her), hands come in from the frame edge
    (4.85, 6.72, [('u-hand-phone-read', 0, .2, .4, 0), ('u-hand-phone-pink', 1, .12, .3, 0), ('u-laptop-teacher', .76, .29, .34, 5)]),
    (20.25, 22.4, [('u-boy-laptop', .1, .355, .18, -4), ('u-brain-bulb', .86, .255, .25, 5)]),
]
_STK = {}
_PMH = None
def _sticker(name, w):
    k = (name, w)
    if k not in _STK:
        im = _PImg.open(f'raw/stickers/{name}.png'); im = im.resize((w, int(w * im.height / im.width)), _PImg.LANCZOS)
        a = np.asarray(im, np.float32)
        _STK[k] = (a[..., 2::-1].copy(), a[..., 3] / 255.)
    return _STK[k]

def stickers(out, t, base):
    h = her_time(t); hit = False
    for t0, t1, items in STK:
        if not t0 - .05 <= h < t1 + .4: continue
        n = len(items)
        for i, (name, x, y, ws, tilt) in enumerate(items):
            ki = (h - t0 - .22 * i) / .3                     # in: one by one, a pop with a little overshoot
            ko = (h - (t1 - .45 + .12 * i)) / .25            # out: one by one, shrink away
            if ki <= 0 or ko >= 1: continue
            sc = backOut(clamp(ki)) * (1 - easeIn(clamp(ko)))
            if sc <= .01: continue
            fl = math.sin((h - t0) * 2.2 + i * 1.7)          # gentle float
            rgb, a = _sticker(name, int(W * ws))
            if name == 'u-mom-kid-laptop':   # the user: comes up from behind the sofa, behind her
                r = easeOut(clamp(ki)) * (1 - easeIn(clamp(ko))); ys = int(H * y); hs = a.shape[0]
                tmp = out.copy()
                place(tmp, rgb, a, W * x, ys + hs * .5 - hs * .9 * r + W * .004 * fl * r, ang=0, sc=1, vis=1, shadow=.25)
                out[:ys] = tmp[:ys]; hit = True; continue
            if 'hand' in name:   # the user: a hand never floats in the air; its arm comes in from the frame edge and slides in/out
                sl = (1 - easeOut(clamp(ki))) + easeIn(clamp(ko)); half = a.shape[1] / 2
                cx = (half - W * .012 - sl * 2 * half) if x < .5 else (W - half + W * .012 + sl * 2 * half)
                place(out, rgb, a, cx, H * y + W * .004 * fl, ang=0, sc=1, vis=1, shadow=.35)
            else:
                place(out, rgb, a, W * x, H * y + W * .006 * fl, ang=tilt + 2 * fl, sc=sc, vis=clamp(ki * 2), shadow=.35)
            hit = True
    if hit:   # people stay in front; the cut-out is widened a little and held over a few frames,
              # so a fast-moving hand (motion blur) never blinks behind a sticker
        global _PMH
        m = person_mask(base)[..., 0]
        if _PMH is not None and _PMH[1].shape == m.shape and 0 < t - _PMH[0] < .1: m = np.maximum(m, _PMH[1] * .8)
        _PMH = (t, m); m = m[..., None]
        out[:] = out * (1 - m) + base.astype(np.float32) * m

# ---------------- storyboard ----------------
BOARD = [(1.2, 'Hook title pops in'), (3.8, 'Eases closer to you'), (5.25, 'Whip pan into your answer'),
         (9.0, 'Eases closer at new line'), (12.5, 'Mummy ji close-up'), (17.6, 'Top panel: Udvir on the phone'), (20.3, 'Full screen: homework'),
         (22.3, 'Back to you: "he teaches us"'), (25.8, 'Soft blur cut: "don\'t worry"'), (33.5, 'Two-shot eases closer'),
         (34.86, 'Flash cut into Family Link'), (36.3, 'Family Link screen behind you'), (39.5, 'Set screen time'),
         (44.1, 'Phone: Instagram blocked'), (46.0, 'Phone: online activity'), (48.6, 'Mummy ji, no text'),
         (49.55, 'Zoom-out punch'), (53.0, 'Medium to closer'), (55.15, 'Light-leak sweep'), (56.3, 'Comment "SAFE"'),
         (59.3, 'QR cards')]
def board():
    global W, H
    tiles = []
    for t, label in BOARD:
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', GRADED, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        if W is None:
            W, H = [int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', GRADED], capture_output=True, text=True).stdout.strip().split(',')]
        img = np.frombuffer(r, np.uint8).reshape(H, W, 3)
        f = frame(img.copy(), t)
        tile = np.full((H + 70, W, 3), 255, np.uint8); tile[:H] = f
        im = Image.fromarray(tile[..., ::-1]); d = ImageDraw.Draw(im)
        d.text((10, H + 8), f'{int(t // 60)}:{t % 60:04.1f}', font=ImageFont.truetype(FONT_B, 24), fill=(20, 20, 20))
        d.text((10, H + 38), label, font=ImageFont.truetype(FONT_M, 21), fill=(60, 60, 60))
        tiles.append(np.asarray(im)[..., ::-1]); print(f'{t:5.1f} {label}', flush=True)
    rows = [np.hstack(tiles[i:i + 5] + [np.full_like(tiles[0], 255)] * (5 - len(tiles[i:i + 5]))) for i in range(0, len(tiles), 5)]
    for i in range(0, len(rows), 2):
        cv2.imwrite(f'storyboard-{i // 2 + 1}.jpg', np.vstack(rows[i:i + 2]), [cv2.IMWRITE_JPEG_QUALITY, 88])

def render(src, dst):
    global W, H
    W, H = [int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')]
    rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    enc = ['-c:v', 'libx264', '-crf', '20', '-preset', 'medium'] if W <= 1080 else ['-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast']
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           *enc, '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    n = 0; last = None
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; n += 1
        if any(a <= t < b_ for a, b_ in REMOVE): continue          # the trimmed pauses
        last = frame(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(), t); wr.stdin.write(last.tobytes())
        if n % 150 == 0: print(f'{t:.0f}s', flush=True)
    for i in range(int(TAIL * FPS)):                                 # hold the last frame, soft fade to black
        wr.stdin.write((last * (1 - ease((i + 1) / (TAIL * FPS)))).astype(np.uint8).tobytes())
    wr.stdin.close(); wr.wait(); print('wrote', dst)

if __name__ == '__main__':
    if sys.argv[1] == 'board': board()
    else: render(sys.argv[2], sys.argv[3])
