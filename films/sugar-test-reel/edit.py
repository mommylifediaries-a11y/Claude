# SugarFit reel: the user's sofa-chat video (Gagan and his wife, 98 s) edited in her Family Link style (Reel Moves):
# running white English captions low in the frame, a slow push on every shot, her phone clips full screen as B-roll,
# a few soft transitions (punch, blur, flash, light leak), "#Ad" in the corner; her screen recordings on a phone that rises in,
# and a graphic for each idea (gfx.py): scale dial, Monday calendar, gold trophy, PDF with a red cross, icons round him,
# 24x7 ring, 3D 2027 with confetti, the SugarFit card.
# Usage: python edit.py render raw/couple-1080p.mp4 out/video.mp4
#        python edit.py still T [T ...]        -> out/still-T.jpg
import math, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import gfx, fxref, capstyle, themefx, v9fx, v10fx, transfx, yearfx, v12fx, caps12

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FONTS = '../screen-time-talk/fonts/'
FONT_M, FONT_B = FONTS + 'GoogleSans-500.ttf', FONTS + 'GoogleSans-700.ttf'
FONT_M = FONT_B   # her note: one font for the whole reel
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
BROLL = [('raw/IMG_1885.mov', 0.6, 1.26, 3.50), ('raw/IMG_1885.mov', 2.9, 4.75, 7.35)]   # 2nd: "Oh, this is SugarFit!" - same phone shot, pushing in on Sachin's arm (her note)    # "what's on Sachin Tendulkar's arm?" - the Instagram post on the phone

# transitions on the cuts (most cuts stay plain, as in her edit)
TRANS = {80.10: 'glideL',   # (86.03 't3' gone: her note 23 Dec, the reel ends at 85.99)   # (the b-roll cuts 1.26-7.35 get tighten.PUSH; 80.10 is a part join, so a glide, not the truck)
         92.93: 'blur', 83.23: 't1',   # her note (23 Dec): every scene change has a transition, no light effect   # her rule: no flash (83.23 is a plain cut now)
         30.00: 'blur', 31.10: 'glideR', 51.03: 'glideR',                # glide = the camera moves across from Gagan to Avni                                   # her note: the push on Gagan is cut out (29.78-30.88), a light leak over the join
         # her pick (22 Dec): transitions 1, 2, 3 from transitions-sample.mp4 (4, 5, 6 not okay); the slow 9-frame whip is gone
         24.60: 't1', 38.30: 't3', 73.40: 't2'}
# her picks (22 Dec): camera moves M2-M6 and the C4 cut-out, done on the finished frame (graphics move with the camera)
CAM = {14.30: 'parallax',   # (47.70 'lean' out, her note 24 Dec: Avni goes straight to Gagan now)
       64.73: 'tilt', 69.93: 'vertigo'}   # her note: C4 at 69.9 doubled Gagan -> moved to 51.0 (Gagan alone -> her alone)
_CST = {}
def cam_transition(o, t, base):
    for c, kind in CAM.items():
        d = round(t - c, 4)
        if -.55 <= d < .5:
            st = _CST.setdefault(c, {})
            if d < 0: st['lastbase'] = base
            m = (lambda _img: person_mask(st['lastbase'])) if kind == 'cutfly' else (lambda _img: person_mask(base))
            if kind == 'cutfly': return transfx.apply3d(kind, o, d, st, m)
            return transfx.applycam(kind, o, d, st, m)
    return o
CUT_OUT = (30.00, 30.88)   # her note 23 Dec: 'pahunchta' was clipped at 29.78
PUNCH = [(22.02, .06), (49.18, .07), (70.64, .06), (80.74, .07), (90.40, .06)]   # v12 (her list): 'literally', 'PDF', 'nahi', 'let's do it', 'prioritize'

# ---------------- running English captions (timed to the words they say) ----------------
CAPS = [
    (0.00, 1.10, 'Avni, *look* at this!'), (1.10, 3.45, "What's that on *Sachin Tendulkar's* arm?"),
    (4.02, 4.65, 'Show *me?*'), (4.70, 7.35, 'Oh, this is *SugarFit!*'),
    (7.40, 8.15, '*SugarFit?*'), (8.18, 10.30, "Yes, I've *heard* of it,"), (10.34, 12.05, 'seen it on *Insta* too.'),
    (12.10, 13.92, 'But does it actually *work?*'),
    (13.96, 16.20, 'Remember *Riya,* my college friend?'), (16.26, 19.25, 'Yes, yes, your best friend *Riya.*'),
    (19.30, 21.95, "She's lost *25 kgs* in 4 months,"), (22.02, 24.45, 'literally with *SugarFit.*'),
    (24.50, 25.35, '*Seriously?*'), (25.39, 26.25, 'And look at *us,*'), (26.29, 28.22, 'our *Monday* diet plan'),
    (28.26, 29.72, 'never even reaches *Monday!*'),
    (29.78, 31.32, 'But *Gagan,*'), (31.37, 33.28, "it's not just about *Riya.*"),
    (33.32, 35.28, 'Over *1 lakh* people'), (35.31, 38.00, 'have *transformed* their health with SugarFit.'),
    (38.04, 40.00, 'Plus, they were *awarded*'), (40.03, 43.64, 'at the Times Network *HealthVerse* Awards 2026,'),
    (43.68, 45.92, 'where Union Minister *JP Nadda* ji'), (45.95, 47.34, 'presented the *award.*'),
    (47.38, 48.90, 'So what do they *actually* do?'), (48.94, 50.70, 'Just hand you a *PDF* diet chart?'),
    (50.74, 51.45, 'Oh *no!*'), (51.48, 54.70, 'First, *metabolic tests* at your home,'),
    (54.74, 57.08, 'then *doctors* decode the results.'),
    (57.12, 58.54, 'After that, a *nutritionist,*'), (58.57, 61.28, 'as per your body, lifestyle and *goals,*'),
    (61.32, 64.72, 'makes *personalised* nutrition and fitness plans.'),
    (64.76, 66.46, 'But office, home, *Udvir,*'), (66.50, 69.70, "and now this, isn't it *hard* to manage?"),
    (69.96, 71.04, 'Actually, *no.*'), (71.07, 73.25, 'You get dedicated *coaches,*'),
    (73.28, 75.17, 'you get *24x7* support,'), (75.20, 77.70, 'guidance and *accountability,*'),
    (77.72, 79.88, 'with a plan that *fits* your needs.'),
    (79.92, 80.70, '*Wow!*'), (80.74, 81.44, "Let's *do it!*"), (81.47, 83.02, 'No more *Monday* excuses.'),
    (83.06, 83.55, '*Done!*'), (83.58, 85.72, '*2027* resolution decided.'),
    (85.78, 86.88, 'Being *parents,*'), (86.91, 88.96, 'managing home, work and *kids,*'),
    (89.00, 90.38, "it's often *hard*"), (90.40, 92.76, 'to make our own *health* a priority.'),
    (92.80, 94.95, 'But with the right guidance and support by *SugarFit,*'),
    (94.98, 97.90, "you don't have to figure it all out on your *own.*"),
]

# ---------------- media ----------------
def read_frames(path, t0, t1, w, h):
    vf = f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}'
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vf', vf,
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return list(np.frombuffer(r, np.uint8).reshape(-1, h, w, 3))

_CACHE = {}
BROLL_SKIP = [(1.62, 1.88), (5.08, 5.82)]   # pauses tighten.py cuts inside the phone b-roll: the clip and its zoom skip them too,
def _bt(t, t0): return t - sum(b - a for a, b in BROLL_SKIP if t0 <= a <= t)   # so the zoom runs on smoothly over the cut (her note: it broke at 0:04-0:05)
def broll(t):
    for src, ss, t0, t1 in BROLL:
        if t0 <= t < t1: t, t1 = _bt(t, t0), _bt(t1, t0)
        second = ss > 2
        if t >= t1: _CACHE.pop((src, ss), None)
        if t0 <= t < t1:
            key = (src, ss)
            if key not in _CACHE: _CACHE[key] = read_frames(src, ss, ss + (t1 - t0) + .3, W, H)
            fr = _CACHE[key]; fr = fr[min(len(fr) - 1, int((t - t0) * FPS))]
            z = 1.02 + (.55 if second else .05) * ease((t - t0) / (t1 - t0))     # slow push; the 2nd one pushes in on his arm
            fx, fy = (W * .4, H * .58) if second else (W / 2, H * .45)
            M = np.float32([[z, 0, fx - z * fx], [0, z, fy - z * fy]])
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
    s = shot_of(t); k = (t - CUTS[s]) / (CUTS[s + 1] - CUTS[s]); z = (1 + .05 * ease(k)) * (v9fx.step_zoom(t) if s == 9 else 1)
    z *= 1 + sum(p for pt, p in PUNCH if pt <= t < CUTS[s + 1] and pt >= CUTS[s])   # v12: quick punch-in on a key word, held to the end of the shot
    fx, fy = FOCUS[s]; px, py = fx * W, fy * H
    if 47.20 <= t < 47.70: z, px, py = 1.6, 0., 700.   # her note 24 Dec: the wide shot left after the award cut is on Gagan, as his close-up ('Achha' starts here)
    M = np.float32([[z, 0, px - z * px], [0, z, py - z * py]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if z > 1.04:   # her note: no soft or broken pixels when the camera comes in - a light sharpen
        out = cv2.addWeighted(out, 1.5, cv2.GaussianBlur(out, (0, 0), 1.2), -.5, 0)
    return out

_TST = {}
def transition(img, t):
    for c, kind in TRANS.items():
        d = t - c
        if kind in ('t1', 't2', 't3') and -.15 <= d < .25:    # 1 hard cut + punch-in, 2 fast whip, 3 zoom-blur push
            img = transfx.apply({'t1': 'punch', 't2': 'whip', 't3': 'zoomblur'}[kind], img, round(d, 4), _TST.setdefault(c, {}))
        if kind == 'whip' and -.15 <= d < .15:          # fast flicked pan, out then in
            k = (d + .15) / .3; off = (ease(k) - (0 if k < .5 else 1)) * W * .9
            px = int(W * .25 * math.sin(math.pi * k)) * 2 + 1
            img = np.roll(img, -int(off), axis=1); img = cv2.blur(img, (px, 1))
        elif kind == 'blur' and -.25 <= d < .3:         # soft defocus through the cut
            s = W * .02 * (1 - abs(d) / (.25 if d < 0 else .3)); img = cv2.GaussianBlur(img, (0, 0), max(.1, s))
        elif kind == 'flash' and -.07 <= d < .35:       # soft white camera flash
            a = .88 * (clamp((d + .07) / .07) if d < 0 else 1 - easeOut(d / .35))
            img = (img * (1 - a) + 255 * a).astype(np.uint8)
        elif kind in ('glideL', 'glideR') and -.24 <= d < .3:  # the camera moves across to the other person, with motion blur
            sg = 1 if kind == 'glideR' else -1
            if d < 0: k = (d + .24) / .24; off = -sg * W * .3 * k ** 2; sp = k
            else: k = d / .3; off = sg * W * .3 * (1 - k) ** 2; sp = 1 - k
            z = 1 + .07 * sp
            M = np.float32([[z, 0, W / 2 - z * W / 2 + off], [0, z, H / 2 - z * H / 2]])
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            L = int(W * .09 * sp) * 2 + 1
            if L > 2: img = cv2.blur(img, (L, 1))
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

_SESS = None
def person_mask(img):
    """soft mask (h, w, 1) of the people (U2-Net small), so things can pass behind them"""
    global _SESS
    import onnxruntime as ort
    if _SESS is None: _SESS = ort.InferenceSession('../screen-time-talk/tools/u2netp.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img[..., ::-1], (320, 320)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _SESS.run(None, {_SESS.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = np.clip((m - .3) / .3, 0, 1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 2)[..., None]

def ad_tag(out):
    rgb, a = text_img('#Ad', int(W * .03), bold=False)
    soft_text(out, rgb, a, W * .92, H * .035, .9)

def caption(out, t):
    for t0, t1, text in CAPS:
        if t0 <= t < t1: capstyle.draw(out, t, t0, t1, text)

def frame(img, t):
    b = broll(t)
    img = b if b is not None else push(img, t)
    img = transition(img, t)
    base = img
    o = img.astype(np.float32)
    if not gfx.phone(o, t, base):
        # v9 (her notes 22 Dec): effects with impact, nothing on faces
        P = person_mask
        v9fx.scale_group(o, t, P, base); v9fx.week(o, t, P, base); v9fx.lakh(o, t, P, base); v9fx.before_after(o, t, P, base)
        v9fx.award(o, t, P, base); v9fx.pdf(o, t, P, base); themefx.orbit(o, t, P, base); v9fx.support(o, t, P, base)
        v9fx.monday_today(o, t, P, base); yearfx.draw(o, t, P, base)   # her pick Y2 (22 Dec) in place of the 2026 calendar
        v10fx.all_(o, t, P, base)     # v10: her R19/R20 texting (big word + tiny lead-in, glass bars, counter cards)
        v12fx.gaps(o, t, P, base)     # v12: words in the empty parts (same big-word style)
    v12fx.logo(o, t)                  # v12: the logo only where 'SugarFit' is said
    caps12.draw(o, t)                 # her note (22 Dec): normal captions at the bottom, the whole video
    v9fx.white_flash(o, t)
    o = v9fx.shake(o, t)
    # her note (22 Dec): no #Ad tag; no captions until she picks a caption style
    return cam_transition(np.clip(o, 0, 255).astype(np.uint8), t, base)

def src_frames(src, ss=0.):
    """her video, scaled to 1080 wide and centre-cropped to 1080x1920"""
    vf = f'scale={W}:-2,crop={W}:{H}'
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', src, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)

TAIL = 1.6   # v12: the ending card
def render(src, dst, start=0):
    """start: first frame to make (to finish a render that stopped part way)"""
    rd = src_frames(src, start / FPS)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    n = start; last = None; held = 0
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = n / FPS; n += 1
        if CUT_OUT[0] <= t < CUT_OUT[1]: continue          # her note: this bit is cut out
        if CUT_OUT[1] <= t < CUTS[3]: held += 1; continue  # the rest of that shot: held on the next shot's first frame, under the light leak
        last = frame(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(), t)
        for _ in range(held): wr.stdin.write(last.tobytes())
        held = 0; wr.stdin.write(last.tobytes())
        if n % 300 == 0: print(f'{t:.0f}s', flush=True)
    for i in range(int(TAIL * FPS)):
        wr.stdin.write(v12fx.endcard(last, (i + 1) / (TAIL * FPS)).tobytes())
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
    else: render(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 0)
