# SugarFit reel: the user's sofa-chat video (Gagan and his wife, 98 s) edited in her Family Link style (Reel Moves):
# running white English captions low in the frame, a slow push on every shot, her phone clips full screen as B-roll,
# a few soft transitions (punch, whip, blur, flash, light leak), tick pills, "#Ad" in the corner and a SugarFit card at the end.
# Usage: python edit.py render raw/couple-1080p.mp4 out/video.mp4
#        python edit.py still T [T ...]        -> out/still-T.jpg
import math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FONTS = '../screen-time-talk/fonts/'
FONT_M, FONT_B = FONTS + 'GoogleSans-500.ttf', FONTS + 'GoogleSans-700.ttf'
FPS = 30
W, H = 1080, 1920
PURPLE = (251, 76, 124)   # BGR, SugarFit's button purple, sampled from her clip

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(k): k = clamp(k); return 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
def easeOut(k): k = clamp(k); return 1 - (1 - k) ** 3
def easeIn(k): k = clamp(k); return k ** 3
def backOut(k): k = clamp(k); c = 1.5; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

# ---------------- the shots in her video (camera cuts found in the picture) ----------------
CUTS = [0, 14.30, 24.60, 31.10, 38.30, 47.70, 51.03, 64.73, 69.93, 73.40, 80.10, 83.23, 86.03, 92.93, 98.2]
# where the faces are in each shot (for the slow push): (focus x, focus y)
FOCUS = [(.5, .36), (.45, .30), (.5, .30), (.5, .30), (.5, .36), (.5, .30), (.5, .30), (.5, .30), (.5, .36),
         (.5, .30), (.5, .30), (.5, .36), (.5, .28), (.5, .28)]
def shot_of(t): return max(i for i in range(len(CUTS) - 1) if CUTS[i] <= t + 1e-6)

# her phone clips, full screen: (file, start in clip, from, to)
BROLL = [('raw/IMG_1885.mov', 0.6, 0.00, 3.50),    # "what's on Sachin Tendulkar's arm?" - the Instagram post on the phone
         ('raw/IMG_1882.mp4', 0.0, 33.30, 38.30),  # "over 1 lakh people transformed their health"
         ('raw/IMG_1878.mp4', 0.0, 50.90, 54.74),  # "first, metabolic tests at home"
         ('raw/IMG_1880.mov', 0.0, 54.74, 58.10),  # "then doctors decode the results" - Here's How It Works
         ('raw/IMG_1882.mp4', 7.0, 71.00, 73.40)]  # "you get dedicated coaches" - Meet our Doctors

# transitions on the cuts (most cuts stay plain, as in her edit)
TRANS = {3.50: 'punch', 24.60: 'punch', 33.30: 'whip', 38.30: 'blur', 50.90: 'blur', 58.10: 'blur', 71.00: 'whip',
         73.40: 'blur', 83.23: 'flash', 86.03: 'leak', 92.93: 'blur'}

# ---------------- running English captions (timed to the words they say) ----------------
CAPS = [
    (0.00, 1.10, 'Hey, look at this!'), (1.10, 3.45, "What's that on Sachin Tendulkar's arm?"),
    (4.02, 4.65, 'Show me?'), (4.70, 7.35, 'Oh, this is SugarFit!'),
    (7.40, 8.15, 'SugarFit?'), (8.18, 10.30, "Yes, I've heard of it,"), (10.34, 12.05, 'seen it on Insta too.'),
    (12.10, 13.92, 'But does it actually work?'),
    (13.96, 16.20, 'Remember Riya, my college friend?'), (16.26, 19.25, 'Yes, yes, your best friend Riya.'),
    (19.30, 21.95, "She's lost 25 kgs in 4 months,"), (22.02, 24.45, 'literally with SugarFit.'),
    (24.50, 25.35, 'Seriously?'), (25.39, 26.25, 'And look at us,'), (26.29, 28.22, 'our Monday diet plan'),
    (28.26, 29.72, 'never even reaches Monday!'),
    (29.78, 31.32, 'But Gagan,'), (31.37, 33.28, "it's not just about Riya."),
    (33.32, 35.28, 'Over 1 lakh people'), (35.31, 38.00, 'have transformed their health with SugarFit.'),
    (38.04, 40.00, 'Plus, they were awarded'), (40.03, 43.64, 'at the Times Network Health Summit & Awards 2026,'),
    (43.68, 45.92, 'where Union Minister JP Nadda ji'), (45.95, 47.34, 'presented the award.'),
    (47.38, 48.90, 'So what do they actually do?'), (48.94, 50.70, 'Just hand you a PDF diet chart?'),
    (50.74, 51.45, 'Oh no!'), (51.48, 54.70, 'First, metabolic tests at your home,'),
    (54.74, 57.08, 'then doctors decode the results.'),
    (57.12, 58.54, 'After that, a nutritionist,'), (58.57, 61.28, 'as per your body, lifestyle and goals,'),
    (61.32, 64.72, 'makes personalised nutrition and fitness plans.'),
    (64.76, 66.46, 'But office, home, Udvir,'), (66.50, 69.70, "and now this, isn't it hard to manage?"),
    (69.96, 71.04, 'Actually, no.'), (71.07, 73.25, 'You get dedicated coaches,'),
    (73.28, 75.17, 'you get 24x7 support,'), (75.20, 77.70, 'guidance and accountability,'),
    (77.72, 79.88, 'with a plan that fits your needs.'),
    (79.92, 80.70, 'Wow!'), (80.74, 81.44, "Let's do it!"), (81.47, 83.02, 'No more Monday excuses.'),
    (83.06, 83.55, 'Done!'), (83.58, 85.72, '2027 resolution decided.'),
    (85.78, 86.88, 'Being parents,'), (86.91, 88.96, 'managing home, work and kids,'),
    (89.00, 90.38, "it's often hard"), (90.40, 92.76, 'to make our own health a priority.'),
    (92.80, 94.95, 'But with the right guidance and support by SugarFit,'),
    (94.98, 97.90, "you don't have to figure it all out on your own."),
]

# tick pills (as in her Family Link reel): the three steps, then the support
STEPS = [(51.48, 'Metabolic tests at home'), (54.74, 'Doctors decode results'), (57.12, 'Personalised plan')]
SUPPORT = [(71.07, 'Dedicated coaches'), (73.28, '24x7 support'), (75.20, 'Guidance & accountability')]

# ---------------- media ----------------
def read_frames(path, t0, t1, w, h):
    vf = f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}'
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vf', vf,
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return list(np.frombuffer(r, np.uint8).reshape(-1, h, w, 3))

_CACHE = {}
def broll(t):
    for src, ss, t0, t1 in BROLL:
        if t0 <= t < t1:
            key = (src, ss)
            if key not in _CACHE: _CACHE[key] = read_frames(src, ss, ss + (t1 - t0) + .3, W, H)
            fr = _CACHE[key]; fr = fr[min(len(fr) - 1, int((t - t0) * FPS))]
            z = 1.02 + .05 * ease((t - t0) / (t1 - t0))     # slow push, as on every shot
            M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H * .45 - z * H * .45]])
            return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return None

# ---------------- drawing ----------------
_RR = {}
def rounded(w, h, r):
    if (w, h, r) not in _RR:
        m = np.zeros((h * 4, w * 4), np.uint8); R = r * 4
        cv2.rectangle(m, (R, 0), (w * 4 - R, h * 4), 255, -1); cv2.rectangle(m, (0, R), (w * 4, h * 4 - R), 255, -1)
        for cx, cy in [(R, R), (w * 4 - R, R), (R, h * 4 - R), (w * 4 - R, h * 4 - R)]: cv2.circle(m, (cx, cy), R, 255, -1)
        _RR[(w, h, r)] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return _RR[(w, h, r)]

def place(out, rgb, a, cx, cy, sc=1., vis=1., shadow=0., glass=False, fg=None):
    """paste rgb (alpha a) centred at (cx, cy), scaled; optional soft shadow and frosted-glass backdrop"""
    h, w = a.shape
    M = np.float32([[sc, 0, cx - w * sc / 2], [0, sc, cy - h * sc / 2]])
    pad = int(W * .05)
    x0, y0 = int(cx - w * sc / 2) - pad, int(cy - h * sc / 2) - pad; x1, y1 = int(cx + w * sc / 2) + pad, int(cy + h * sc / 2) + pad
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0 or vis <= 0: return
    M2 = M.copy(); M2[0, 2] -= X0; M2[1, 2] -= Y0; sz = (X1 - X0, Y1 - Y0)
    c = cv2.warpAffine(rgb, M2, sz, flags=cv2.INTER_LINEAR).astype(np.float32)
    al = cv2.warpAffine(a, M2, sz, flags=cv2.INTER_LINEAR)
    reg = out[Y0:Y1, X0:X1]
    if shadow:
        Ms = M2.copy(); Ms[1, 2] += W * .008
        sh = cv2.GaussianBlur(cv2.warpAffine(a, Ms, sz), (0, 0), W * .012) * shadow
        reg *= (1 - sh * vis)[..., None]
    if glass:
        fr = cv2.GaussianBlur(reg, (0, 0), W * .012) * .62
        ag = (al * vis)[..., None]; reg[:] = reg * (1 - ag) + fr * ag
    if fg is not None: al = cv2.warpAffine(fg, M2, sz, flags=cv2.INTER_LINEAR)
    al = (al * vis)[..., None]; reg[:] = reg * (1 - al) + c * al

_TXT = {}
def text_img(text, size, bold=True, colour=(255, 255, 255)):
    k = (text, size, bold, colour)
    if k not in _TXT:
        f = ImageFont.truetype(FONT_B if bold else FONT_M, size)
        tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f))
        w, h = tw + size, int(size * 1.9)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((size // 2, h / 2), text, font=f, fill=colour + (255,), anchor='lm')
        arr = np.asarray(im).astype(np.float32); _TXT[k] = (arr[..., 2::-1].copy(), arr[..., 3] / 255)
    return _TXT[k]

_PILL = {}
def pill_img(text, size):
    """frosted-glass pill with a green tick and white text (her Family Link reel)"""
    if (text, size) not in _PILL:
        f = ImageFont.truetype(FONT_B, size)
        tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f))
        ic = int(size * 1.25); w, h = tw + ic + int(size * 1.6), int(size * 2.2)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = int(size * .8); r = size * .52; cx, cy = x + r, h / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(52, 168, 83, 255))
        d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=(255, 255, 255, 255), width=max(2, int(size * .11)), joint='curve')
        d.text((x + ic, h / 2), text, font=f, fill=(255, 255, 255, 255), anchor='lm')
        arr = np.asarray(im).astype(np.float32); ta = arr[..., 3] / 255
        rgb = arr[..., 2::-1] * ta[..., None] + 255 * (1 - ta[..., None])
        _PILL[(text, size)] = (rgb, rounded(w, h, h // 2), ta)
    return _PILL[(text, size)]

_CARD = None
def sugarfit_card():
    """white rounded card with 'SugarFit' in the brand purple (like her Google Family Link card)"""
    global _CARD
    if _CARD is None:
        size = int(W * .085); f = ImageFont.truetype(FONT_B, size)
        tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength('SugarFit', font=f))
        w, h = tw + int(size * 1.3), int(size * 1.75)
        im = Image.new('RGBA', (w, h), (255, 255, 255, 255))
        ImageDraw.Draw(im).text((w / 2, h / 2), 'SugarFit', font=f, fill=PURPLE[::-1] + (255,), anchor='mm')
        arr = np.asarray(im).astype(np.float32); _CARD = (arr[..., 2::-1].copy(), rounded(w, h, int(h * .28)))
    return _CARD

def soft_text(out, rgb, a, x, y, vis, sc=1.):
    sh = cv2.GaussianBlur(a, (0, 0), W * .005)
    place(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), x, y + W * .003, sc=sc, vis=vis)
    place(out, rgb, a, x, y, sc=sc, vis=vis)

# ---------------- the edit ----------------
def push(img, t):
    """slow push-in through every shot (1.0 -> 1.05), centred on the faces"""
    s = shot_of(t); k = (t - CUTS[s]) / (CUTS[s + 1] - CUTS[s]); z = 1 + .05 * ease(k)
    fx, fy = FOCUS[s]; px, py = fx * W, fy * H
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
        elif kind == 'leak' and -.3 <= d < .35:          # warm peach-white band of light sweeps across
            k = (d + .3) / .65; yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
            pos = (xx / W * .7 + yy / H * .3) - (k * 1.6 - .3)
            band = np.exp(-pos * pos / (2 * .16 ** 2)) * math.sin(math.pi * k) * .5
            band = cv2.resize(band, (W, H))[..., None]
            img = (img * (1 - band) + np.float32([170, 205, 255]) * band).astype(np.uint8)
    return img

def pills(out, t, items, t_end, y0):
    size = int(W * .038)
    for j, (ts, txt) in enumerate(items):
        k = clamp((t - ts) / .4); kout = easeIn(clamp((t - (t_end - .35)) / .35))
        if k <= 0 or t >= t_end: continue
        rgb, a, fg = pill_img(txt, size)
        place(out, rgb, a, W * .06 + a.shape[1] / 2, H * (y0 + .066 * j) + (1 - easeOut(k)) * H * .02,
              vis=clamp(k * 2) * (1 - kout), glass=True, fg=fg, shadow=.3)

def big_number(out, t):
    """'25 kg in 4 months' pops in over Riya's line, with a little overshoot"""
    t0, t1 = 20.30, 24.45
    if not t0 <= t < t1: return
    k = (t - t0) / .45; kout = easeIn(clamp((t - (t1 - .3)) / .3))
    sc = .6 + .4 * backOut(k)
    rgb, a = text_img('-25 kg', int(W * .15))
    soft_text(out, rgb, a, W / 2, H * .62, clamp(k * 3) * (1 - kout), sc)
    k2 = clamp((t - 21.19) / .35)
    rgb2, a2 = text_img('in 4 months', int(W * .06))
    soft_text(out, rgb2, a2, W / 2, H * .62 + W * .13, k2 * (1 - kout))

def award(out, t):
    """a frosted pill over the paintings while she talks about the award"""
    t0, t1 = 40.03, 47.34
    if not t0 <= t < t1: return
    k = clamp((t - t0) / .4); kout = easeIn(clamp((t - (t1 - .35)) / .35))
    rgb, a, fg = pill_img('Times Network Health Awards 2026', int(W * .036))
    place(out, rgb, a, W / 2, H * .15 + (1 - easeOut(k)) * H * .02, vis=clamp(k * 2) * (1 - kout), glass=True, fg=fg, shadow=.3)

def card(out, t):
    """the SugarFit card pops in on 'support by SugarFit' and stays to the end"""
    t0 = 94.44
    if t < t0: return
    k = (t - t0) / .45; sc = .7 + .3 * backOut(k)
    rgb, a = sugarfit_card()
    place(out, rgb, a, W / 2, H * .66, sc=sc, vis=clamp(k * 3), shadow=.5)

def ad_tag(out):
    rgb, a = text_img('#Ad', int(W * .03), bold=False)
    soft_text(out, rgb, a, W * .92, H * .035, .9)

def caption(out, t):
    for t0, t1, text in CAPS:
        if not t0 <= t < t1: continue
        k = clamp((t - t0) / .12); ko = clamp((t - (t1 - .08)) / .08)
        size = int(W * .052); rgb, a = text_img(text, size)
        if a.shape[1] <= W * .86:
            soft_text(out, rgb, a, W / 2, H * .80, k * (1 - ko)); continue
        words = text.split(); best = None   # too long for one line: two balanced lines, same size
        for i in range(1, len(words)):
            l1, l2 = ' '.join(words[:i]), ' '.join(words[i:])
            wmax = max(text_img(l1, size)[1].shape[1], text_img(l2, size)[1].shape[1])
            if best is None or wmax < best[0]: best = (wmax, l1, l2)
        for j, line in enumerate(best[1:]):
            r2, a2 = text_img(line, size); fit = min(1., W * .9 / a2.shape[1])
            soft_text(out, r2, a2, W / 2, H * .80 + (j - .5) * size * 1.25, k * (1 - ko), fit)

def frame(img, t):
    b = broll(t)
    img = b if b is not None else push(img, t)
    img = transition(img, t)
    o = img.astype(np.float32)
    big_number(o, t); award(o, t)
    pills(o, t, STEPS, 64.72, .145)
    pills(o, t, SUPPORT, 79.88, .145)
    card(o, t); caption(o, t); ad_tag(o)
    return np.clip(o, 0, 255).astype(np.uint8)

def src_frames(src):
    """her video, scaled to 1080 wide and centre-cropped to 1080x1920"""
    vf = f'scale={W}:-2,crop={W}:{H}'
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)

TAIL = .6
def render(src, dst):
    rd = src_frames(src)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    n = 0; last = None
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; n += 1
        last = frame(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(), t); wr.stdin.write(last.tobytes())
        if n % 300 == 0: print(f'{t:.0f}s', flush=True)
    for i in range(int(TAIL * FPS)):
        wr.stdin.write((last * (1 - ease((i + 1) / (TAIL * FPS)))).astype(np.uint8).tobytes())
    wr.stdin.close(); wr.wait(); print('wrote', dst)

def stills(src, ts):
    os.makedirs('out', exist_ok=True)
    for t in ts:
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}',
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        img = frame(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t)
        cv2.imwrite(f'out/still-{t}.jpg', img)

if __name__ == '__main__':
    if sys.argv[1] == 'still': stills('raw/couple-1080p.mp4', [float(x) for x in sys.argv[2:]])
    else: render(sys.argv[2], sys.argv[3])
