# Screen-time talk reel, v2 (after the user's notes): edits the user's 4K two-person video
# frame by frame at full 2160x3838 and writes out/frames.mp4 (silent; build.sh adds the
# original sound untouched, no music).
# v2: B-roll of the son drops in at the TOP (people pushed down, never covered); smooth, varied
# transitions incl. person cut-out transitions; gentle reframes on every line for pace;
# titles in the "Bandra" lockup (bold + handwritten word), terracotta.
# Usage: python render.py | python render.py 60 70 | python render.py still 27.5,63.6
import json, math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 2160, 3838, 30
RAW = 'raw/'
MAIN = RAW + 'video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4'
SON = RAW + 'video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mov'   # watching the phone, then homework
SAFE = RAW + 'IMG_3791.MOV'                                          # Google settings -> SafeSearch
BLUR = RAW + 'IMG_3790.MOV'                                          # a blurred explicit result
YT = RAW + 'video-output-953CC135-7D9B-4444-9583-8E4F1DC87133-1.mp4'  # YouTube Family Centre -> Shorts feed limit
TITLES = False  # the old title lockups stay off
SUBTITLES = False  # the user: no text in the final video (subtitles tried in v9-v12, removed)
TITLE = (132, 30, 60)  # wine, with a white outline (the user's pick, option 3)

# ---------- the main video's own shots: (start, end, kind, face points (x, y) as fractions) ----------
SEGS = [
    (0.000, 4.067, 'single', [(.37, .36)]), (4.067, 9.700, 'wide', [(.27, .47), (.72, .42)]),
    (9.700, 15.60, 'single', [(.45, .34)]), (15.60, 18.50, 'wide', [(.30, .50), (.78, .47)]),
    (18.50, 24.00, 'single', [(.55, .38)]), (24.00, 31.133, 'single', [(.46, .33)]),
    (31.133, 38.367, 'wide', [(.29, .50), (.74, .47)]), (38.367, 43.867, 'single', [(.58, .36)]),
    (43.867, 52.167, 'single', [(.56, .33)]), (52.167, 57.667, 'single', [(.42, .33)]),
    (57.667, 62.567, 'wide', [(.26, .35), (.62, .35)]), (62.567, 69.733, 'single', [(.50, .37)]),
    (69.733, 73.467, 'single', [(.45, .33)]), (73.467, 78.633, 'single', [(.40, .33)]),
    (78.633, 84.200, 'single', [(.47, .32)]), (84.200, 89.667, 'single', [(.50, .33)]),
    (89.667, 97.600, 'wide', [(.38, .28), (.60, .30)]),
]
# ---------- transitions, all different neighbours, 0.35-0.65 s, eased ----------
# slide/slideup = smooth whip; blurdiss = defocus dissolve; zoom = zoom-through to a face;
# cutout = the speaker stays cut out while the next shot slides in behind, then leaves;
# whip = a very fast flicked pan; flash = a soft white camera flash; punch = the next shot lands zoomed in and settles;
# (the user disliked 'pop' with its white sticker outline, and 'spin')
# circle = the next shot opens from a circle on the face; leak = warm light-leak sweep.
TRANS = [  # the user's picks: whip pan, zoom-out punch, slide up, flash cut, plus light leaks and zooms
    # v5: no jolts in the two-shot (15.60 is a plain cut), no cut-outs (the trail looked like a ghost),
    # plain match cuts between the phone steps, and one single slide-up out of the top panel at 31.133
    (4.067, 'whip', {'d': 1}), (9.70, 'whip', {'d': 1}),   # 4.067: her head swings from Udvir to Gagan in one fast whip (the user's note)
    (18.50, 'zoom', {'f': (.72, .45)}), (24.00, 'whip', {'d': -1}), (31.133, 'slideup', {}),
    (38.367, 'whip', {'d': -1}), (43.867, 'leak', {}), (52.167, 'punch', {}), (57.667, 'flash', {}),
    (62.567, 'slideup', {}), (69.733, 'whip', {'d': 1}), (73.467, 'slideup', {}),   # v6: the phones play at natural speed, no freezes
    (78.93, 'whip', {'d': -1}), (84.20, 'punch', {}), (89.667, 'leak', {}),
]
PRE = {'zoom': .22, 'leak': .3}
POST = {'slide': .38, 'slideup': .4, 'blurdiss': .5, 'zoom': .32, 'cutout': .6, 'spin': .5, 'whip': .3, 'flash': .4, 'punch': .4, 'focus': .6, 'circle': .45, 'leak': .35}
# ---------- B-roll ----------
# top = a panel drops in over the empty wall at the top while the people are pushed down (never covered);
# full = whole frame (the phone screens). push = how far the people move down (fraction of H).
PANEL = .40
OVER = [
    # homework, FULL screen (v5: in the top panel his head was cut and the book squeezed): his back, the book, the lesson on the phone
    dict(kind='full', t0=20.20, t1=24.00, src=SON, ss=3.45, se=6.70),
    # watching, learning: top panel; it stays until the cut and goes up together with the picture in one slide-up (hold)
    dict(kind='top', t0=26.90, t1=31.133, src=SON, ss=0.00, speed=.85, z=1.0, fx=.40, fy=.50, push=.20, hold=True),
    # v8: the user's stock clips (raw/canva/) as full-screen B-roll on the lines about learning, plain cuts in and out
    dict(kind='full', t0=34.00, t1=37.30, src=RAW + 'canva/learn-1.mp4', ss=0.05, speed=1.0, stock=True),  # "...videos देखके नवियां ते interesting चीज़ां सिखदा": an online class
    dict(kind='full', t0=47.68, t1=50.10, src=RAW + 'canva/learn-2.mp4', ss=0.80, speed=1.0, stock=True),  # "इस age बिच हजे सिख रहे होंदे": a child learning on a video call
    dict(kind='full', t0=59.96, t1=62.567, src=RAW + 'canva/learn-4.mp4', ss=0.30, speed=1.0, stock=True), # "ताकि उधा digital experience safe रहे": children on a laptop
    # the closing "QR कोड स्कैन करो" (Gagan, standing next to her): the user's two QR codes spring up (Hindi left, English right)
    dict(kind='qr', t0=95.84, t1=99.0, cards=[dict(img=RAW + 'qr-hindi.jpg', label='HINDI', x=.27, delay=0, rot=-4),
                                             dict(img=RAW + 'qr-english.jpg', label='ENGLISH', x=.73, delay=.16, rot=4)]),
    # Phone screens at their normal distance (no zoom, v5), steadied and lined up so each step sits in the same place
    # (match cuts), screen colour-graded. se = the clip time reached at t1 (the speed follows from it).
    # v6 (the user: no freezes, not fast, the process must read): every phone clip plays continuously at about its
    # natural speed; dead moments (loading spinners) are skipped with match cuts; the very short blur sample is
    # slowed with real in-between frames (smooth=True: motion interpolation) instead of repeated frames.
    dict(kind='full', t0=62.567, t1=66.50, src=SAFE, ss=1.50, se=5.45, grade=True, phone=True,
         hide=[(0, 3.25, (540, 690, 1310, 840))]),   # the account email at the top of the menu, blurred (the user's note)   # account menu -> SafeSearch -> Filter / Blur / Off
    dict(kind='full', t0=66.50, t1=69.733, src=BLUR, ss=0.00, se=1.60, grade=True, phone=True),  # "SafeSearch blurring is on" -> blurred results (recorded at 60 fps, so half speed stays smooth)
    # YouTube at 1.15x: Family Centre -> Udvir -> Time management -> Shorts Feed limit -> the choice, tapped as Gagan says
    # "...ता टाइम सेट किता"; then back to Gagan (no hold on the last frame)
    dict(kind='full', t0=73.467, t1=74.467, src=YT, ss=1.25, se=2.40, grade=True, phone=True),
    dict(kind='full', t0=74.467, t1=76.55, src=YT, ss=2.75, se=4.80, grade=True, phone=True),
    dict(kind='full', t0=76.55, t1=78.93, src=YT, ss=5.00, se=7.13, grade=True, phone=True),
]
# the phone screen in each recording: its height as a fraction of the frame (measured), so all four line up the same size
SCREEN_H = {SAFE: .692, BLUR: .740, YT: .655}
SCREEN_TO = (.47, .49, .745 * 1.03)   # where the screen centre sits, and its height
# ---------- titles: (start, end, bold top line, handwritten word, bold bottom line, centre y as a fraction of H, size) ----------
# All in English, kept small and placed in empty space, never over a face:
# TOP = the wall above the heads; LOW = over the bodies (when the son's clip fills the top) or the empty lower phone screen.
TOP, LOW, SC = .11, .82, .62
CAPS = [
    (0.15, 2.75, 'Mom, phone!', 'for my', 'Homework', TOP, SC),
    (18.2, 20.1, 'Phone', 'is now a', 'Necessity', TOP, SC),
    (20.3, 23.6, 'Homework', '&', 'Research', LOW, SC),
    (27.1, 30.9, 'Knowledge', 'at his', 'Fingertips', LOW, SC),
    (43.95, 47.6, 'Kids are', 'naturally', 'Curious', TOP, SC),
    (57.8, 62.4, '2 Tools', 'for', 'Safe Screen Time', TOP, SC),
    (63.6, 66.4, 'Tool 1', 'Google', 'SafeSearch', LOW, SC),
    (66.6, 69.6, 'Filters', 'explicit &', 'Violent Content', LOW, SC),
    (69.95, 73.0, 'Age', 'appropriate', 'Results', TOP, SC),
    (74.45, 76.3, 'Tool 2', 'YouTube', 'Shorts Limit', LOW, SC),
    (76.5, 78.6, 'Set to', 'just', '3 Minutes', LOW, SC),
    (81.4, 83.8, 'Or even', 'set', '0 Minutes', TOP, SC),
    (83.9, 87.0, 'Super', 'easy to', 'Set Up', TOP, SC),
    (89.85, 92.1, 'Comment', 'the word', 'SAFE', LOW, SC),
    (92.2, 95.8, 'I’ll DM', 'you the', 'Full Guide', LOW, SC),
    (95.85, 97.5, 'Scan', 'the', 'QR Code', LOW, SC),
]

# ---------- silence cuts (made by audio.py, saved in edit.json) ----------
# Every time above is in the ORIGINAL video's time. The silent gaps are cut out, so each time is moved
# to the edited timeline with M(); S() gives the original time for a frame of the edit.
CUTS = [tuple(c) for c in json.load(open('edit.json'))['cuts']]
def M(ts):
    out = ts
    for a, b in CUTS:
        if ts >= b: out -= b - a
        elif ts > a: out -= ts - a
    return out
def F(ts):  # M() snapped to the frame where the change shows (camera cuts sit on frame starts)
    return round(M(ts) * FPS) / FPS - 1e-4
def S(to):
    ts = to
    for a, b in CUTS:
        if ts >= a - 1e-6: ts += b - a
        else: break
    return ts
CUT_SHOT = [F(a) for a, b in CUTS if not any(a - .02 <= sa <= b + .02 for sa, *_ in SEGS)]  # jump cuts inside one shot
SEGS = [(F(a), F(b), k, f) for a, b, k, f in SEGS]
TRANS = [(F(T), k, o) for T, k, o in TRANS]
for o in OVER:
    o['t0'], o['t1'] = F(o['t0']), F(o['t1'])
    if 'se' in o: o['speed'] = (o['se'] - o['ss']) / (o['t1'] - o['t0'])
CAPS = [(M(c[0]), M(c[1])) + tuple(c[2:]) for c in CAPS]
from subs import SUBS
SUBS = [(M(a), M(b), l1, l2) for a, b, l1, l2 in SUBS]
SUBS = [(a, (SUBS[i + 1][0] if i + 1 < len(SUBS) and SUBS[i + 1][0] - b < .45 else b), l1, l2) for i, (a, b, l1, l2) in enumerate(SUBS)]  # no flicker in short gaps
SPEED = 1.0   # the user's final choice: normal speed (1.1 and 1.08 were tried) (the sound is stretched to match, pitch kept, in build.sh)
HOLD = 3.0    # seconds: the last frame holds with the QR codes so people can scan them (music.py reads this)
END = M(97.45) / SPEED
NFRAMES = int((END + HOLD) * FPS)

# ---------- maths ----------
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def ease(k): k = clamp(k); return 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
easeOut = lambda k: 1 - (1 - clamp(k)) ** 3
easeIn = lambda k: clamp(k) ** 2.2
def backOut(k): k = clamp(k); c = 1.6; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

# ---------- sources ----------
def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                          '-of', 'json', path], capture_output=True, text=True).stdout
    s = json.loads(out)['streams'][0]; w, h = s['width'], s['height']
    rot = [d.get('rotation', 0) for d in s.get('side_data_list', []) if 'rotation' in d]
    return (h, w) if rot and abs(rot[0]) == 90 else (w, h)

class Reader:
    """Frames of a clip at 30 fps from ss at a given speed, cropped to cover tw x th."""
    def __init__(self, path, ss, n, speed, tw, th, z=1., fx=.5, fy=.5, smooth=False):
        sw, sh = probe(path)
        s = max(tw / sw, th / sh) * z
        SW, SH = int(math.ceil(sw * s / 2) * 2), int(math.ceil(sh * s / 2) * 2)
        x = int(clamp(fx * SW - tw / 2, 0, SW - tw)); y = int(clamp(fy * SH - th / 2, 0, SH - th))
        mi = f'minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1' if smooth else f'fps={FPS}'
        vf = f'setpts=(PTS-STARTPTS)/{speed},{mi},scale={SW}:{SH}:flags=lanczos,crop={tw}:{th}:{x}:{y}'
        self.size = tw * th * 3; self.shape = (th, tw, 3); self.last = None
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{ss:.4f}', '-i', path, '-vf', vf, '-frames:v', str(n + 2),
                                   '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    def read(self):
        b = self.p.stdout.read(self.size)
        if len(b) == self.size: self.last = np.frombuffer(b, np.uint8).reshape(self.shape).copy()
        return self.last
    def close(self): self.p.kill()

# ---------- image helpers ----------
def affine(img, z=1., cx=W / 2, cy=H / 2, dx=0., dy=0., border=cv2.BORDER_REFLECT):
    M = np.float32([[z, 0, (1 - z) * cx + dx], [0, z, (1 - z) * cy + dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=border)

def mix(a, b, k):
    if not isinstance(k, np.ndarray):
        return a if k <= 0 else b if k >= 1 else cv2.addWeighted(b, float(k), a, 1 - float(k), 0)
    return (a * (1 - k) + b * k).astype(np.uint8)

def q(img):  return cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
def uq(img): return cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)

def smear(img, px, vertical=False):
    if px < 8: return img
    L = max(3, int(px / 4)) | 1
    k = np.ones((L, 1) if vertical else (1, L), np.float32) / L
    return mix(img, uq(cv2.filter2D(q(img), -1, k, borderType=cv2.BORDER_REPLICATE)), px / 60)

def defocus(img, s):
    """lens blur, s = sigma in px at 4K"""
    if s < 1.5: return img
    return mix(img, uq(cv2.GaussianBlur(q(img), (0, 0), s / 4)), s / 8)

def radial(img, amt, cx=W / 2, cy=H / 2):
    if amt < .01: return img
    sm = q(img).astype(np.float32); acc = np.zeros_like(sm)
    for i in range(8):
        acc += affine(sm, 1 + amt * i / 7, cx / 4, cy / 4)
    return mix(img, uq((acc / 8).astype(np.uint8)), amt / .05)

_SESS = None
def person_mask(img):
    """soft mask (H, W, 1) of the main subject: a person, or a phone in a hand (U2-Net small)"""
    global _SESS
    import onnxruntime as ort
    if _SESS is None: _SESS = ort.InferenceSession('tools/u2netp.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img[..., ::-1], (320, 320)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _SESS.run(None, {_SESS.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = np.clip((m - .3) / .3, 0, 1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 2.5)[..., None]

def screen_grade(img):
    """Phone screen recordings: take the pink cast off the white UI, brighten it, darken the text, a little crisper."""
    sm = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    m = sm((a - 2) / 9) * sm((8 - b) / 10) * sm((L - 95) / 45)   # the pinkish-white screen
    m = cv2.resize(cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25), (0, 0), 5), (img.shape[1], img.shape[0]))
    w = sm((L - 105) / 55)                                        # light background up, text down
    L2 = 128 + (L + m * (w * (255 - L) * .62 - (1 - w) * 30) - 128) * 1.07
    out = cv2.cvtColor(np.dstack([np.clip(L2, 0, 255), a * (1 - .85 * m) + 128, b * (1 - .85 * m) - 1.5 * m + 128]).astype(np.uint8), cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1 + .2 * (1 - m) + .25 * m
    out = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.addWeighted(out, 1.3, cv2.GaussianBlur(out, (0, 0), 2.2), -.3, 0)

def screen_box(img):
    """centre (x, y) and height of the phone screen (the light pinkish UI) as fractions of the frame, or None"""
    sm = cv2.resize(img, (270, int(270 * img.shape[0] / img.shape[1])), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    sm3 = lambda x: (lambda c: c * c * (3 - 2 * c))(np.clip(x, 0, 1))
    m = sm3((a - 2) / 9) * sm3((8 - b) / 10) * sm3((L - 95) / 45) > .5   # the same screen test as screen_grade
    if m.mean() < .1: return None
    ys, xs = np.nonzero(m); x0, x1 = np.percentile(xs, [2, 98]); y0, y1 = np.percentile(ys, [2, 98])
    return (x0 + x1) / 2 / sm.shape[1], (y0 + y1) / 2 / sm.shape[0]

def steady(img, o, src):
    """hold the phone screen still at SCREEN_TO, the same size in every recording"""
    c = screen_box(img)
    if c is not None:
        p = o.get('_c'); o['_c'] = c if p is None else (p[0] + .5 * (c[0] - p[0]), p[1] + .5 * (c[1] - p[1]))
    cx, cy = o.get('_c') or (.47, .49)
    tx, ty, th = SCREEN_TO; z = th / SCREEN_H[src]
    M = np.float32([[z, 0, W * tx - z * cx * W], [0, z, H * ty - z * cy * H]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def match_grade(img, ref):
    """v8 (the user's OK for point 6): bring a stock clip towards the colour of our own camera: the average
    warmth and brightness move most of the way to the main shot's, plus a little sharpening for the 1080p upscale"""
    a = cv2.cvtColor(cv2.resize(img, (270, 480)), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32).mean(0)
    b = cv2.cvtColor(cv2.resize(ref, (270, 480)), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32).mean(0)
    shift = (b - a) * np.float32([.3, .65, .65])
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32) + shift
    out = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return cv2.addWeighted(out, 1.35, cv2.GaussianBlur(out, (0, 0), 2.0), -.35, 0)

def keyed(keys, x):
    """(zoom, px, py) eased between keyframes (fraction, zoom, px, py)"""
    for (a, *p), (b, *q) in zip(keys, keys[1:]):
        if x <= b:
            k = ease((x - a) / max(1e-6, b - a)); return [u + (v - u) * k for u, v in zip(p, q)]
    return keys[-1][1:]

def focus(img, z, px, py):
    """zoom z onto the point (px, py) (fractions), bringing it to the centre but never past the frame edge"""
    px = clamp(px, .5 / z, 1 - .5 / z) * W; py = clamp(py, .5 / z, 1 - .5 / z) * H
    M = np.float32([[z, 0, W / 2 - z * px], [0, z, H / 2 - z * py]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

_RR = {}
def rounded(w, h, r=34):
    """anti-aliased rounded-rectangle alpha (h, w)"""
    if (w, h) not in _RR:
        m = np.zeros((h * 4, w * 4), np.uint8); R = r * 4
        cv2.rectangle(m, (R, 0), (w * 4 - R, h * 4), 255, -1); cv2.rectangle(m, (0, R), (w * 4, h * 4 - R), 255, -1)
        for cx, cy in [(R, R), (w * 4 - R, R), (R, h * 4 - R), (w * 4 - R, h * 4 - R)]: cv2.circle(m, (cx, cy), R, 255, -1)
        _RR[(w, h)] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return _RR[(w, h)]

def draw_cards(img, t, o, frames):
    """Floating video cards (rounded corners, soft shadow, no border) that fly in one after another, drift
    gently, and fly out; the people stay in front of them (U2-Net cut-out)."""
    base = img; out = img.astype(np.float32)
    lt, T = t - o['t0'], o['t1'] - o['t0']
    for j, (c, fr) in enumerate(zip(o['cards'], frames)):
        if fr is None: continue
        kin = backOut(clamp((lt - c['delay']) / .5)); kout = easeIn(clamp((lt - (T - .38 + .04 * j)) / .38))
        if kin <= 0: continue
        d = {'l': (-1, 0), 'r': (1, 0), 't': (0, -1), 'b': (0, 1)}[c['frm']]
        far = (1 - kin) + kout * 1.2
        ph = 2 * math.pi * (lt / 3.2 + j * .27)
        cx = c['x'] * W + d[0] * far * W * .55 + 16 * math.cos(ph)
        cy = c['y'] * H + d[1] * far * H * .22 + 12 * math.sin(ph)
        ang = c['rot'] + 1.4 * math.sin(ph * .8) + d[0] * 14 * (1 - kin)
        sc = (.7 + .3 * min(kin, 1.05)) * (1 - .25 * kout)
        w, h = c['w'], c['h']; a = rounded(w, h)
        M = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
        pts = cv2.transform(np.array([[[0, 0], [w, 0], [0, h], [w, h]]], np.float32), M)[0]
        x0, y0 = np.floor(pts.min(0)).astype(int) - 70; x1, y1 = np.ceil(pts.max(0)).astype(int) + 90
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if X1 <= X0 or Y1 <= Y0: continue
        M2 = M.copy(); M2[0, 2] -= X0; M2[1, 2] -= Y0; sz = (X1 - X0, Y1 - Y0)
        rgb = cv2.warpAffine(fr, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
        al = cv2.warpAffine(a, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        Ms = M2.copy(); Ms[1, 2] += 22
        sh = cv2.GaussianBlur(cv2.warpAffine(a, Ms, sz, borderMode=cv2.BORDER_CONSTANT), (0, 0), 22) * .45
        vis = clamp(kin * 3) * (1 - kout)
        reg = out[Y0:Y1, X0:X1]
        reg *= (1 - sh * vis)[..., None]
        al = (al * vis)[..., None]; reg[:] = reg * (1 - al) + rgb * al
    m = person_mask(base)
    return (out * (1 - m) + base.astype(np.float32) * m).astype(np.uint8)

_QR = {}
def qr_card(path, label):
    """a white rounded card: the QR code (crisp, with its quiet zone) and a small wine label under it"""
    if path not in _QR:
        w, h = 800, 930
        q = cv2.imread(path); q = cv2.resize(q, (700, 700), interpolation=cv2.INTER_AREA)
        card = np.full((h, w, 3), 255, np.uint8); card[50:750, 50:750] = q
        lab = Image.new('RGBA', (w, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(lab)
        f = ImageFont.truetype(FB, 76); tw = d.textlength(label, font=f)
        d.rounded_rectangle(((w - tw) / 2 - 44, 26, (w + tw) / 2 + 44, 142), 58, fill=(132, 30, 60, 255))
        d.text((w / 2, 84), label, font=f, fill=(255, 255, 255, 255), anchor='mm')
        la = np.asarray(lab).astype(np.float32); al = la[..., 3:] / 255
        reg = card[750:930].astype(np.float32); card[750:930] = (reg * (1 - al) + la[..., 2::-1] * al).astype(np.uint8)
        _QR[path] = (card, rounded(w, h, 56))
    return _QR[path]

def place(out, rgb, a, cx, cy, ang, sc, vis, shadow=.5):
    """paste an RGB card with alpha a onto out (float32) at centre (cx, cy), rotated and scaled, with a soft shadow"""
    h, w = a.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    pts = cv2.transform(np.array([[[0, 0], [w, 0], [0, h], [w, h]]], np.float32), M)[0]
    x0, y0 = np.floor(pts.min(0)).astype(int) - 80; x1, y1 = np.ceil(pts.max(0)).astype(int) + 100
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0: return
    M2 = M.copy(); M2[0, 2] -= X0; M2[1, 2] -= Y0; sz = (X1 - X0, Y1 - Y0)
    c = cv2.warpAffine(rgb, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    al = cv2.warpAffine(a, M2, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    Ms = M2.copy(); Ms[1, 2] += 26
    sh = cv2.GaussianBlur(cv2.warpAffine(a, Ms, sz, borderMode=cv2.BORDER_CONSTANT), (0, 0), 26) * shadow
    reg = out[Y0:Y1, X0:X1]; reg *= (1 - sh * vis)[..., None]
    al = (al * vis)[..., None]; reg[:] = reg * (1 - al) + c * al

def draw_qr(img, t, o):
    """the two QR cards spring up from below one after the other, a light shine sweeps across each, then they float"""
    out = img.astype(np.float32); lt = t - o['t0']
    for j, c in enumerate(o['cards']):
        k = clamp((lt - c['delay']) / .6)
        if k <= 0: continue
        card, a = qr_card(c['img'], c['label'])
        sw = clamp((lt - c['delay'] - .55) / .5)             # the shine
        if 0 < sw < 1:
            h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            d = (xx + yy * .55) / (w + h * .55) - (sw * 1.6 - .3)
            band = np.exp(-d * d / (2 * .05 ** 2)) * .55
            card = np.clip(card + (255 - card.astype(np.float32)) * band[..., None], 0, 255).astype(np.uint8)
        e = backOut(k); ph = 2 * math.pi * (lt / 2.6 + j * .4)
        cx = c['x'] * W + 8 * math.cos(ph); cy = .655 * H + (1 - e) * H * .42 + 12 * math.sin(ph)
        ang = c['rot'] * (1 + 2.5 * (1 - e)) + 1.2 * math.sin(ph)
        place(out, card, a, cx, cy, ang, (.78 + .22 * e) * 1.0, clamp(k * 4))
    return out.astype(np.uint8)

LEAK = None
def leak(img, pos, strength):
    """warm light leak: a soft diagonal band of orange-pink-white light at pos (-0.3..1.3)"""
    global LEAK
    if LEAK is None:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); LEAK = (xx / (W / 4) + .35 * yy / (H / 4)) / 1.35
    d = LEAK - pos; band = np.exp(-d * d / (2 * .16 ** 2)) * strength
    col = np.stack([90 + 60 * np.clip(-d * 4, 0, 1), 150 + 40 * np.exp(-d * d / .002), np.full_like(d, 255)], -1)  # BGR
    lay = uq((band[..., None] * col).astype(np.float32))
    f = img.astype(np.float32)
    return np.clip(255 - (255 - f) * (255 - lay) / 255, 0, 255).astype(np.uint8)

# ---------- framing: gentle push plus a reframe on every new line (single shots) ----------
LINES = [M(s['start']) for s in json.load(open('out/words-hi.json'))]
def zoom_plan():
    plan = []
    for a, b, kind, faces in SEGS:
        if kind != 'single': continue
        lvl, last = 0, a
        for s in LINES:
            if a + .8 < s < b - .9 and s - last > 1.6:
                lvl ^= 1; plan.append((s, a, lvl)); last = s
    return plan
ZPLAN = zoom_plan()
def framing(t):
    for a, b, kind, faces in SEGS:
        if a <= t < b: break
    fx = sum(f[0] for f in faces) / len(faces); fy = sum(f[1] for f in faces) / len(faces)
    z = 1 + .035 * ease((t - a) / max(1, b - a))  # slow push through the shot
    if kind == 'single':
        lvl, prev, at = 0, 0, a
        for s, sa, l in ZPLAN:
            if sa == a and s <= t: prev, lvl, at = lvl, l, s
        k = ease((t - at) / .3)
        z *= 1 + .17 * (prev + (lvl - prev) * k)
    if kind == 'single' and sum(1 for j in CUT_SHOT if a < j <= t) % 2: z *= 1.13  # a punch-in hides each jump cut (never in the two-shots: v5)
    z *= 1 + .1 * ease((t - 2.45) / .95) * (t < 3.45)  # the opening: a gentle push in as she hands Udvir the phone
    return z, fx * W, fy * H

# ---------- titles (the "Bandra" lockup) ----------
FB = 'fonts/Poppins-800.ttf'; FS = 'fonts/Yellowtail-400.ttf'
_TT = {}
def title_layers(top, script, bot, sc=1.0):
    key = (top, script, bot, sc)
    if key in _TT: return _TT[key]
    block = int(1320 * sc)
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    s3 = int(210 * sc)
    while d.textlength(bot, font=ImageFont.truetype(FB, s3)) > block: s3 -= 2
    s3 = min(s3, int(185 * sc))
    f3 = ImageFont.truetype(FB, s3); f1 = ImageFont.truetype(FB, int(s3 * 1.28)); fs = ImageFont.truetype(FS, int(s3 * 1.75))
    while d.textlength(top, font=f1) > block * 1.02: f1 = ImageFont.truetype(FB, f1.size - 4)
    w1, w3 = d.textlength(top, font=f1), d.textlength(bot, font=f3)
    cap1 = -f1.getbbox('B', anchor='ls')[1]; cap3 = -f3.getbbox('G', anchor='ls')[1]
    cw, ch = W, int(cap1 + cap3 * 3.0 + s3 * 1.3)
    cx = cw / 2; y1 = int(s3 * .45) + cap1; y3 = y1 + int(cap3 * 3.0)
    x1 = cx - w1 / 2 + w3 * .02; x3 = cx - w3 / 2
    st = max(6, int(s3 * .08))
    def layer(items):
        sh = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); fg = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        ds, df = ImageDraw.Draw(sh), ImageDraw.Draw(fg)
        for (x, y), t, f, fill, sw, sf in items:
            ds.text((x + int(7 * sc), y + int(13 * sc)), t, font=f, fill=(30, 14, 8, 235), stroke_width=sw + 3, stroke_fill=(30, 14, 8, 235), anchor='ls')
            df.text((x, y), t, font=f, fill=fill, stroke_width=sw, stroke_fill=sf, anchor='ls')
        from PIL import ImageFilter
        sh = sh.filter(ImageFilter.GaussianBlur(9 * sc)); sh.alpha_composite(fg)
        a = np.asarray(sh).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3:] / 255
    bold = layer([((x1, y1), top, f1, TITLE + (255,), st, (255, 255, 255, 255)), ((x3, y3), bot, f3, TITLE + (255,), st, (255, 255, 255, 255))])
    while script and d.textlength(script, font=fs) > block * .62: fs = ImageFont.truetype(FS, fs.size - 6)
    ws = d.textlength(script, font=fs) if script else 0
    xs = max(cx - ws * .2, x1 + w1 * .45)          # tucked in on the right, like "main" in the reference
    xs = min(xs, W - 140 - ws)
    scr = layer([((xs, y3 - int(cap3 * 1.5)), script, fs, (255, 255, 255, 255), max(3, int(5 * sc)), (50, 28, 20, 255))]) if script else None
    _TT.clear(); _TT[key] = (bold, scr, (int(xs - 20), int(xs + ws + 40))); return _TT[key]

def draw_title(img, t):
    for t0, t1, top, scr, bot, cy, sc in CAPS:
        if not (t0 <= t < t1): continue
        (brgb, bal), sl, (sx0, sx1) = title_layers(top, scr, bot, sc)
        ch = brgb.shape[0]
        lt = t - t0; kin = easeOut(lt / .28); kout = 1 - clamp((t - (t1 - .16)) / .16)
        s = .86 + .14 * backOut(lt / .32)
        al = bal * (kin * kout)
        rgb = brgb
        if sl is not None:  # the handwritten word writes on from left to right
            srgb, sal = sl; wipe = sx0 + (sx1 - sx0) * easeOut((lt - .12) / .4)
            sal = sal.copy(); sal[:, int(max(0, wipe)):] = 0; sal *= kout
            al = np.maximum(al, sal); rgb = np.where(sal > bal * (kin * kout), srgb, brgb)
        if abs(s - 1) > .002:
            rgb = affine(rgb, s, W / 2, ch / 2, border=cv2.BORDER_CONSTANT); al = affine(al, s, W / 2, ch / 2, border=cv2.BORDER_CONSTANT)[..., None]
        y0 = min(max(0, int(H * cy) - ch // 2), H - ch)
        reg = img[y0:y0 + ch].astype(np.float32)
        img[y0:y0 + ch] = (reg * (1 - al) + rgb * al).astype(np.uint8)
    return img

# ---------- subtitles ----------
SUB_Y = .7296          # baseline of the first line, as a fraction of H: just under the faces
SUB_Y_QR = .455        # while the QR cards are up, above them
SUB_KEY = (255, 150, 120)   # coral, the user's pick, for the highlight word (white text)
SUB_POS = {int(k): v for k, v in json.load(open('subs-pos.json')).items()} if os.path.exists('subs-pos.json') else {}  # place_subs.py: an empty spot per shot
_SB = {}
def sub_layer(l1, l2):
    """RGBA layer (band height x W) with the two lines; *word* in gold Playfair italic; soft shadow"""
    key = (l1, l2)
    if key in _SB: return _SB[key]
    from PIL import ImageFilter
    S = ImageFont.truetype('fonts/DMSans-700.ttf', 100); IT = ImageFont.truetype('fonts/PlayfairDisplay-600Italic.ttf', 120)
    GOLD = SUB_KEY + (255,); WH = (255, 255, 255, 255)
    bh = 640; y1 = 260; lay = Image.new('RGBA', (W, bh), (0, 0, 0, 0)); shd = Image.new('RGBA', (W, bh), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(shd)
    for i, ln in enumerate([l1, l2]):
        if not ln: continue
        parts = [(p, IT if j % 2 else S, GOLD if j % 2 else WH) for j, p in enumerate(ln.split('*')) if p]
        wd = sum(d.textlength(p, font=f) for p, f, c in parts); x = W / 2 - wd / 2; y = y1 + i * 140
        for p, f, c in parts:
            ds.text((x, y + 5), p, font=f, fill=(0, 0, 0, 235), anchor='ls', stroke_width=7, stroke_fill=(0, 0, 0, 235))
            d.text((x, y), p, font=f, fill=c, anchor='ls'); x += d.textlength(p, font=f)
    shd = shd.filter(ImageFilter.GaussianBlur(9)); shd.alpha_composite(lay)   # no shade box behind (the user: not greyish), only a soft dark edge
    a = np.asarray(shd).astype(np.float32)
    yy = np.arange(bh)[:, None].astype(np.float32); lines = 2 if l2 else 1
    top, bot = y1 - 150, y1 + (lines - 1) * 140 + 90                    # the light shade behind the lines
    band = (np.clip((yy - top) / 180, 0, 1) * np.clip((bot + 180 - yy) / 180, 0, 1)).astype(np.float32)[..., None]
    al = a[..., 3:] / 255; rgb = a[..., 2::-1]
    _SB[key] = (rgb, al, band, y1, top, bot); return _SB[key]

def draw_subs(img, t, qr_on):
    if any(o.get('phone') and o['t0'] <= t < o['t1'] for o in OVER): return img   # no text on the phone screens (the user's note)
    for i, (a, b, l1, l2) in enumerate(SUBS):
        if not (a <= t < b): continue
        rgb, al, band, y1, top, bot = sub_layer(l1, l2)
        k = min(clamp((t - a) / .12), clamp((b - t) / .12))
        lines = 2 if l2 else 1
        cy = SUB_Y_QR + .02 if qr_on else SUB_POS.get(i)
        y0 = (int(cy * H) - y1 - (lines - 1) * 70 + 35) if cy is not None else int(SUB_Y * H) - y1   # cy = the centre of the text block
        y0 = max(0, min(H - rgb.shape[0], y0))
        reg = img[y0:y0 + rgb.shape[0]].astype(np.float32)
        lum = reg[top:bot, W // 5:4 * W // 5].mean()                  # brighter background (a white phone screen) -> a deeper shade
        sh = (110 + 90 * clamp((lum - 130) / 90)) / 255
        A = al * k; img[y0:y0 + rgb.shape[0]] = (reg * (1 - A) + rgb * A).astype(np.uint8)
    return img

# ---------- transitions ----------
def T_slide(A, B, k, o):
    d = o['d']; e = ease(k); n = int(W * e); out = np.empty_like(B)
    if d > 0: out[:, :W - n] = A[:, n:]; out[:, W - n:] = B[:, :n]
    else: out[:, n:] = A[:, :W - n]; out[:, :n] = B[:, W - n:]
    return smear(out, 200 * math.sin(math.pi * k))

def T_slideup(A, B, k, o):
    e = ease(k); n = int(H * e); out = np.empty_like(B)
    out[:H - n] = A[n:]; out[H - n:] = B[:n]
    return smear(out, 260 * math.sin(math.pi * k), vertical=True)

def T_blurdiss(A, B, k, o):
    e = ease(k)
    a = defocus(affine(A, 1 + .06 * e), 40 * e)
    b = defocus(affine(B, 1.05 - .05 * e), 40 * (1 - e))
    return mix(a, b, e)

def T_circle(A, B, k, o):
    e = ease(k); cx, cy = o['f'][0] * W, o['f'][1] * H
    yy, xx = np.ogrid[0:H // 4, 0:W // 4]
    r = e * math.hypot(W, H) * 1.05
    dist = np.sqrt((xx * 4 - cx) ** 2 + (yy * 4 - cy) ** 2)
    m = uq(np.clip((r - dist) / 60, 0, 1).astype(np.float32))[..., None]
    edge = uq(np.exp(-((dist - r) / 18) ** 2).astype(np.float32))[..., None] * (1 - e) * .9
    a = (affine(A, 1 + .05 * e).astype(np.float32) * (1 - .25 * e))
    out = a * (1 - m) + affine(B, 1.06 - .06 * e).astype(np.float32) * m
    return np.clip(out * (1 - edge) + 255 * edge, 0, 255).astype(np.uint8)

def transition(kind, o, A, B, k, phase, ctx):
    if kind == 'zoom':
        fx, fy = o['f'][0] * W, o['f'][1] * H
        if phase == 'pre': return radial(affine(A, 1 + .45 * easeIn(k), fx, fy), .12 * k, fx, fy)
        e = easeOut(k); b = radial(affine(B, 1 + .3 * (1 - e)), .12 * (1 - k))
        return mix(A, b, clamp(k / .3))
    if kind == 'leak':
        pos = -.3 + 1.6 * ((k * PRE['leak']) if phase == 'pre' else (PRE['leak'] + k * POST['leak'])) / (PRE['leak'] + POST['leak'])
        stren = .85 * math.sin(math.pi * clamp((pos + .3) / 1.6))
        if phase == 'pre': return leak(A, pos, stren)
        return leak(mix(A, B, ease(k / .5)), pos, stren)
    if kind == 'cutout':
        d = o['d']
        if 'mA' not in ctx: ctx['mA'] = person_mask(A)
        mA = ctx['mA']; k1 = ease(k / .62); n = int(W * k1)
        out = A.copy()
        if n > 0:
            if d > 0: out[:, W - n:] = B[:, :n]
            else: out[:, :n] = B[:, W - n:]
            out = smear(out, 160 * math.sin(math.pi * clamp(k / .62)))
        k2 = easeIn((k - .38) / .62); px = -d * W * 1.15 * k2
        P = affine(A, 1 + .06 * k2, dx=px, border=cv2.BORDER_CONSTANT); m = affine(mA, 1 + .06 * k2, dx=px, border=cv2.BORDER_CONSTANT)[..., None]
        if k2 > .02: P = smear(P, 300 * k2); m = smear((m * 255).astype(np.uint8)[..., 0], 300 * k2)[..., None] / 255.
        return (out * (1 - m) + P * m).astype(np.uint8)
    if kind == 'whip':      # a very fast flicked pan, heavy motion blur, tiny overshoot
        d = o.get('d', 1); e = ease(k); n = int(W * e); out = np.empty_like(B)
        if d > 0: out[:, :W - n] = A[:, n:]; out[:, W - n:] = B[:, :n]
        else: out[:, n:] = A[:, :W - n]; out[:, :n] = B[:, W - n:]
        return smear(out, 700 * math.sin(math.pi * k))
    if kind == 'flash':     # a soft white camera flash on the cut
        if k < .18: f = (k / .18) ** 2; img = A
        else: f = (1 - (k - .18) / .82) ** 2.2; img = affine(B, 1 + .05 * f)
        x = img.astype(np.float32); return np.clip(x + (255 - x) * .88 * f, 0, 255).astype(np.uint8)
    if kind == 'punch':     # the next shot lands zoomed in and settles with a small bounce
        z = 1 + .2 * (1 - backOut(k)); out = affine(B, max(z, .985))
        return radial(out, .1 * (1 - k)) if k < .5 else out
    if kind == 'focus':     # lens focus pull: out of focus, then the next shot sharpens in
        if k < .5: return defocus(affine(A, 1 + .03 * k), 46 * ease(k / .5))
        return defocus(affine(B, 1.03 - .03 * k), 46 * (1 - ease((k - .5) / .5)))
    if kind == 'spin':
        if k < .5:
            e = (k / .5) ** 1.6; img, ang, z = A, 28 * e, 1 + .4 * e
        else:
            e = 1 - easeOut((k - .5) / .5); img, ang, z = B, -28 * e, 1 + .4 * e
        R = cv2.getRotationMatrix2D((W / 2, H / 2), ang, z)
        out = cv2.warpAffine(img, R, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return radial(out, .16 * e)
    return {'slide': T_slide, 'slideup': T_slideup, 'blurdiss': T_blurdiss, 'circle': T_circle}[kind](A, B, k, o)

# ---------- main loop ----------
def run(f0, f1, stills=None):
    cur = round(S(f0 / FPS) * FPS)
    main = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(cur / FPS), '-i', MAIN,
                             '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
    enc = None
    if stills is None:
        name = 'out/frames.mp4' if (f0, f1) == (0, NFRAMES) else f'out/part-{f0}-{f1}.mp4'
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-preset', 'medium', '-b:v', '24M', '-maxrate', '32M', '-bufsize', '48M', '-pix_fmt', 'yuv420p',
                                '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', name], stdin=subprocess.PIPE)
    readers, frozen, ctxs, prev = {}, {}, {}, None
    for f in range(f0, f1):
        t = f / FPS * SPEED
        want = round(S(t) * FPS)
        while cur < want: main.stdout.read(W * H * 3); cur += 1  # skip the cut silence
        b = main.stdout.read(W * H * 3) if t < END * SPEED else b''; cur += 1
        if len(b) == W * H * 3: src = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        elif f == f0: break
        # else: the video has ended; the last frame holds (HOLD) under the QR codes
        z, cx, cy = framing(t)
        # B-roll at the top pushes the people down
        push, panel, full = 0., None, None
        cards = None; qr = None
        for i, o in enumerate(OVER):
            if o['kind'] == 'qr':
                if o['t0'] - 1e-6 <= t: qr = o
                continue
            if o['kind'] == 'cards':
                if o['t0'] - 1e-6 <= t < o['t1'] - 1e-6:
                    cards = (o, [])
                    for j, c in enumerate(o['cards']):
                        if (i, j) not in readers:
                            n = int((o['t1'] - o['t0']) * FPS / SPEED) + 2; skip = max(0., t - o['t0']) * c['speed']
                            x0, y0, x1, y1 = c['box']; sw, sh = probe(SON)
                            zz = (c['w'] / (x1 - x0)) / max(c['w'] / sw, c['h'] / sh)
                            readers[(i, j)] = Reader(SON, c['ss'] + skip, n, c['speed'] * SPEED, c['w'], c['h'], zz, (x0 + x1) / 2 / sw, (y0 + y1) / 2 / sh)
                        cards[1].append(readers[(i, j)].read())
                else:
                    for j in range(len(o['cards'])):
                        if (i, j) in readers and t >= o['t1'] - 1e-6: readers.pop((i, j)).close()
                continue
            if o['t0'] - 1e-6 <= t < o['t1'] - 1e-6:
                if i not in readers:
                    n = int((o['t1'] - o['t0']) * FPS / SPEED) + 2; th = H if o['kind'] == 'full' else int(H * o.get('h', PANEL))
                    skip = max(0., t - o['t0']) * o['speed']
                    readers[i] = Reader(o['src'], o['ss'] + skip, n, o['speed'] * SPEED, W, th, o.get('z', 1), o.get('fx', .5), o.get('fy', .5), o.get('smooth', False))
                fr = readers[i].read()
                if fr is None: continue
                if o.get('phone'): fr = steady(fr, o, o['src'])
                if o.get('grade'): fr = screen_grade(fr)
                if o.get('stock'): fr = match_grade(fr, src)
                for c0, c1, (x0, y0, x1, y1) in o.get('hide', []):   # private details on a phone screen: a strong blur
                    c = o['ss'] + (t - o['t0']) * o['speed']
                    if c0 <= c < c1:
                        fr = fr.copy(); r = fr[y0:y1, x0:x1]
                        fr[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(cv2.resize(r, None, fx=.1, fy=.1), (x1 - x0, y1 - y0)), (0, 0), 6)
                if o['kind'] == 'full':
                    lt = (t - o['t0']) / (o['t1'] - o['t0'])
                    full = fr if o.get('phone') else affine(fr, 1 + .04 * lt)
                else:
                    p = easeOut((t - o['t0']) / .45) * (1 if o.get('hold') else 1 - ease((t - (o['t1'] - .4)) / .4))
                    push = o['push'] * p; panel = (fr, p)
            elif i in readers and t >= o['t1'] - 1e-6:
                readers.pop(i).close()
        if full is not None: img = full
        else:
            img = affine(src, z, cx, cy, 0, push * H)
            if panel is not None:
                fr, p = panel; ph = fr.shape[0]; off = int(-ph * (1 - p))  # drops in from above
                vis = ph + off
                if vis > 0:
                    pan = smear(fr, 0)[ph - vis:]
                    fe = min(vis, int(ph * .34)); al = np.ones((vis, 1, 1), np.float32)  # long, smooth feather into the scene below
                    if fe > 1: r = np.linspace(0, 1, fe); al[-fe:, 0, 0] = 1 - r * r * r * (r * (6 * r - 15) + 10)
                    img[:vis] = (img[:vis] * (1 - al) + pan * al).astype(np.uint8)
            if cards is not None: img = draw_cards(img, t, *cards)
            if qr is not None: img = draw_qr(img, t, qr)
        plain = img
        for T, kind, o in TRANS:
            pre = PRE.get(kind, 0)
            if pre and T - pre <= t < T:
                img = transition(kind, o, img, None, (t - (T - pre)) / pre, 'pre', ctxs.setdefault(T, {}))
            elif T <= t < T + POST[kind]:
                if T not in frozen: frozen[T] = prev if prev is not None else plain
                img = transition(kind, o, frozen[T], plain, (t - T) / POST[kind], 'post', ctxs.setdefault(T, {}))
        for T in [T for T in frozen if t > T + 1]: del frozen[T]; ctxs.pop(T, None)
        prev = img.copy()
        img = draw_title(img.copy(), t) if TITLES else img
        if SUBTITLES: img = draw_subs(img.copy(), t, qr is not None and t >= qr['t0'] + .2)
        if stills is not None:
            if f in stills: cv2.imwrite(f'out/still-{f / FPS:.2f}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 88])
        else:
            enc.stdin.write(img.tobytes())
        if f % 150 == 0: print('frame', f, flush=True)
    main.kill()
    for r in readers.values(): r.close()
    if enc: enc.stdin.close(); enc.wait()
    json.dump(dict(trans=[(T, k) for T, k, _ in TRANS], caps=CAPS), open('out/events.json', 'w'))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'still':
        fs = sorted(int(round(float(x) * FPS)) for x in a[1].split(','))
        for fr in fs: run(max(0, fr - 25), fr + 1, {fr})
    elif a: run(int(float(a[0]) * FPS), int(float(a[1]) * FPS))
    else: run(0, NFRAMES)
