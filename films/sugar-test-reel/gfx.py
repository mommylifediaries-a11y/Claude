# Graphics for the SugarFit reel, all drawn in code (plus two Blender renders: the gold trophy and the 2027 digits).
# Every graphic is placed in the empty wall space of its shot (checked on a grid of each shot), never over a face,
# inside Instagram's safe area (13 % to 80 % of the height, left of the right 12 %).
import math, os, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F_SANS = '../screen-time-talk/fonts/GoogleSans-700.ttf'
F_SANS_M = '../screen-time-talk/fonts/GoogleSans-500.ttf'
F_POP = '../screen-time-talk/fonts/Poppins-800.ttf'
F_HAND = '../carmesi-razor/edit/fonts/Caveat.ttf'
PURPLE = np.float32([251, 76, 124]); LILAC = np.float32([255, 205, 228]); INK = np.float32([60, 40, 45])
RED = np.float32([60, 60, 230]); GREEN = np.float32([83, 168, 52]); GOLD = np.float32([70, 185, 245])

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(k): k = clamp(k); return 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
def easeOut(k): k = clamp(k); return 1 - (1 - k) ** 3
def easeIn(k): k = clamp(k); return k ** 3
def backOut(k, c=1.6): k = clamp(k); return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

# ---------------- basic drawing ----------------
_R = {}
def rounded(w, h, r):
    if (w, h, r) not in _R:
        m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), r * 3, fill=255)
        _R[(w, h, r)] = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    return _R[(w, h, r)]

def project(w, h, cx, cy, rx=0., ry=0., rz=0., sc=1., anchor=(.5, .5), f=1700.):
    """homography that puts a w x h picture in 3D: turned rx/ry/rz degrees about its anchor, anchor drawn at (cx, cy)"""
    ax, ay = anchor[0] * w, anchor[1] * h
    P = np.float32([[-ax, -ay, 0], [w - ax, -ay, 0], [w - ax, h - ay, 0], [-ax, h - ay, 0]]) * sc
    a1, a2, a3 = map(math.radians, (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a1), -math.sin(a1)], [0, math.sin(a1), math.cos(a1)]])
    Ry = np.array([[math.cos(a2), 0, math.sin(a2)], [0, 1, 0], [-math.sin(a2), 0, math.cos(a2)]])
    Rz = np.array([[math.cos(a3), -math.sin(a3), 0], [math.sin(a3), math.cos(a3), 0], [0, 0, 1]])
    Q = P @ (Rz @ Ry @ Rx).T; Q[:, 2] += f
    dst = np.float32([[cx + q[0] * f / q[2], cy + q[1] * f / q[2]] for q in Q])
    return cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)

def paste(out, rgb, a, M, vis=1., shadow=0., sh_off=.012, sh_blur=.014):
    """warp a picture (rgb float, alpha) with homography M onto out, in the box it covers only"""
    h, w = a.shape
    pts = cv2.perspectiveTransform(np.float32([[[0, 0], [w, 0], [w, h], [0, h]]]), M)[0]
    pad = int(W * .06)
    X0, Y0 = max(0, int(pts[:, 0].min()) - pad), max(0, int(pts[:, 1].min()) - pad)
    X1, Y1 = min(W, int(pts[:, 0].max()) + pad), min(H, int(pts[:, 1].max()) + pad)
    if X1 <= X0 or Y1 <= Y0 or vis <= 0: return
    T = np.float32([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1]]) @ M; sz = (X1 - X0, Y1 - Y0)
    c = cv2.warpPerspective(rgb, T, sz, flags=cv2.INTER_LINEAR)
    al = cv2.warpPerspective(a, T, sz, flags=cv2.INTER_LINEAR) * vis
    reg = out[Y0:Y1, X0:X1]
    if shadow:
        sh = cv2.GaussianBlur(np.roll(al, int(W * sh_off), 0), (0, 0), W * sh_blur) * shadow
        reg *= (1 - sh)[..., None]
    reg[:] = reg * (1 - al[..., None]) + c * al[..., None]

def flat(rgb, a, cx, cy, sc=1.):
    h, w = a.shape
    return np.float32([[sc, 0, cx - w * sc / 2], [0, sc, cy - h * sc / 2], [0, 0, 1]])

_T = {}
def text_rgba(text, font, size, colour=(255, 255, 255)):
    k = (text, font, size, tuple(colour))
    if k not in _T:
        f = ImageFont.truetype(font, size); d = ImageDraw.Draw(Image.new('L', (1, 1)))
        x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
        im = Image.new('RGBA', (x1 - x0 + size // 2, y1 - y0 + size // 2), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((size // 4 - x0, size // 4 - y0), text, font=f, fill=tuple(int(c) for c in colour) + (255,))
        arr = np.asarray(im).astype(np.float32); _T[k] = (arr[..., 2::-1].copy(), arr[..., 3] / 255)
    return _T[k]

def soft_text(out, text, font, size, cx, cy, vis=1., colour=(255, 255, 255), sc=1.):
    rgb, a = text_rgba(text, font, size, colour)
    sh = cv2.GaussianBlur(a, (0, 0), W * .005)
    paste(out, np.zeros_like(rgb), np.clip(sh * 1.1, 0, 1), flat(rgb, a, cx, cy + W * .003, sc), vis * .9)
    paste(out, rgb, a, flat(rgb, a, cx, cy, sc), vis)

def stamp_into(dst, rgb, a, x, y):
    """draw a small picture into a bigger rgb canvas at top-left (x, y) (for building cards)"""
    h, w = a.shape; x, y = int(x), int(y)
    dst[y:y + h, x:x + w] = dst[y:y + h, x:x + w] * (1 - a[..., None]) + rgb * a[..., None]

def centre_into(dst, rgb, a, cx, cy): stamp_into(dst, rgb, a, cx - a.shape[1] / 2, cy - a.shape[0] / 2)

# ---------------- 1. the phone: her screen recordings on a phone that rises in ----------------
SCREEN_H = int(H * .76); SCREEN_W = int(SCREEN_H * 588 / 1280); BEZEL = int(W * .016)   # her note: screens bigger, the focus is the screen
PH_W, PH_H = SCREEN_W + 2 * BEZEL, SCREEN_H + 2 * BEZEL
PH_Y = .5   # centre: the phone spans about 14.5 % to 76.5 % of the height, the captions sit below it at 80 %
A_, B_, C_ = 'raw/screen-app-signup.mp4', 'raw/screen-site-test.mp4', 'raw/screen-site-doctors.mp4'
# groups of screens: [(from, to, [(file, start in file, from, to), ...])]
PHONE = [
    # (6.18 sugar.fit screenshot removed - her note: the Sachin clip shows there instead)
    # (33.32 app screen removed - her note: it does not make sense there; a big '1 LAKH+' word instead)
    # v12 (her list): each screen ~1.5-2 s, her face comes back in between (was 13 s of phone)
    (52.70, 54.74, [(B_, 4.5, 52.70, 54.74)]),                                # "metabolic tests" - what the test includes
    (55.75, 61.32, [(B_, 18.0, 55.75, 57.12),                                 # "doctors decode" - Doctor reviews your history
                    (B_, 20.7, 57.12, 58.57),                                 # "after that, a nutritionist" - Get your personalised plan
                    (A_, 45.2, 58.57, 59.26),                                 # "body" - weight
                    (A_, 33.2, 59.26, 60.10),                                 # "lifestyle" - age
                    (A_, 20.6, 60.10, 61.32)]),                               # "goals" - lose weight
    (71.07, 73.40, [(C_, 40.3, 71.07, 73.40)]),                               # "dedicated coaches" - Doctors & Coaches on your side
    (77.72, 80.10, [(A_, 54.4, 77.72, 80.10)]),                               # "a plan that fits your needs" - your path to a healthier life
]
_SCR = {}
def screen_frame(src, ss, lt, dur):
    key = (src, ss)
    if key not in _SCR:
        vf = f'scale={SCREEN_W}:{SCREEN_H},fps={FPS}'
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-t', str(dur + .4), '-i', src, '-vf', vf,
                            '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        _SCR[key] = np.frombuffer(r, np.uint8).reshape(-1, SCREEN_H, SCREEN_W, 3)
    fr = _SCR[key]; return fr[min(len(fr) - 1, int(lt * FPS))]

_PH = {}
def phone_shell():
    if 'a' not in _PH:
        rr = int(PH_W * .13)
        _PH['a'] = rounded(PH_W, PH_H, rr); _PH['s'] = rounded(SCREEN_W, SCREEN_H, rr - BEZEL)
        # a soft diagonal glare over the glass
        yy, xx = np.mgrid[0:PH_H, 0:PH_W].astype(np.float32)
        _PH['g'] = np.clip(1 - np.abs((xx / PH_W) * .9 - (yy / PH_H) + .25) / .18, 0, 1) * .07
    return _PH['a'], _PH['s'], _PH['g']

def phone(out, t, base):
    """returns True while a phone group is on screen (the picture behind is blurred, the captions stay below)"""
    for g0, g1, segs in PHONE:
        if not g0 - .01 <= t < g1:
            if t >= g1:   # this group is over: let its frames go
                for src, ss, *_ in segs: _SCR.pop((src, ss), None)
            continue
        kin = (t - g0) / .28; kout = clamp((t - (g1 - .1)) / .1)   # her note: faster; the phone leaves with the cut's camera move
        # background: the shot behind goes soft and a little darker
        bgk = clamp(kin * 1.5) * (1 - kout)
        soft = cv2.GaussianBlur(out, (0, 0), W * .028) * .72
        out[:] = out * (1 - bgk) + soft * bgk
        # which screen, and a gentle 3D turn on each change of screen
        i = max([j for j, s in enumerate(segs) if s[2] <= t + 1e-6] or [0])
        src, ss, s0, s1 = segs[i]
        scr = screen_frame(src, ss, t - s0, s1 - s0).astype(np.float32)
        if i > 0 and t - s0 < .12:   # quick soft change from the last screen
            p = segs[i - 1]; prev = screen_frame(p[0], p[1], s0 - p[2] - .01, p[3] - p[2]).astype(np.float32)
            k = (t - s0) / .12; scr = prev * (1 - k) + scr * k
        swing = sum(math.sin(math.pi * clamp((t - s[2]) / .5)) * (7 if j % 2 else -7) for j, s in enumerate(segs) if j > 0 and s[2] <= t < s[2] + .5)
        a, sm, glare = phone_shell()
        img = np.zeros((PH_H, PH_W, 3), np.float32) + 18
        img[BEZEL:BEZEL + SCREEN_H, BEZEL:BEZEL + SCREEN_W] = img[BEZEL:BEZEL + SCREEN_H, BEZEL:BEZEL + SCREEN_W] * (1 - sm[..., None]) + scr * sm[..., None]
        img = img + 255 * glare[..., None]
        e = backOut(kin, 1.2); drop = easeIn(kout)
        cy = H * PH_Y + (1 - e) * H * .55 + drop * H * .6
        rx = 22 * (1 - easeOut(kin)) - 18 * drop
        # her note: no floating - the phone stands still, straight
        M = project(PH_W, PH_H, W / 2, cy, rx=rx, sc=1 + .04 * (1 - easeOut(clamp((t - s0) / .3))) * (i > 0))
        paste(out, img, a, M, clamp(kin * 4) * (1 - kout * .6), shadow=.55, sh_off=.02, sh_blur=.03)
        return True
    return False

# ---------------- 2. "She's lost 25 kgs in 4 months": a weighing-scale dial ----------------
def scale_dial(out, t):
    """a real bathroom scale: square platform, two foot pads, a window where the number tape rolls under a red needle"""
    t0, t1 = 20.25, 24.45
    if not t0 <= t < t1: return
    S = int(W * .25)
    kin = (t - t0) / .3; kout = easeIn(clamp((t - (t1 - .2)) / .2))
    n = 25 * easeOut(clamp((t - 20.36) / 1.3))       # 25 kg come off with the words "25 kgs"
    q = 3; s = S * q
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, s - 1, s - 1), int(s * .17), fill=(206, 206, 214, 255))                    # edge
    for i in range(40):                                                                                    # glass top, light to grey
        k = i / 39; c = int(252 - 26 * k)
        d.rounded_rectangle((s * .02, s * .02 + k * s * .0, s * .98, s * .975), int(s * .155), fill=(c, c, c + 3, 255)) if i == 0 else None
    top = Image.new('L', (s, s), 0); ImageDraw.Draw(top).rounded_rectangle((s * .025, s * .02, s * .975, s * .97), int(s * .155), fill=255)
    grad = Image.fromarray(np.uint8(np.linspace(252, 222, s)[:, None].repeat(s, 1)))
    im.paste(Image.merge('RGBA', (grad, grad, grad.point(lambda v: min(255, v + 4)), top)), (0, 0), top)
    d = ImageDraw.Draw(im)
    wx0, wy0, wx1, wy1 = s * .2, s * .1, s * .8, s * .36                                                   # the window
    d.rounded_rectangle((wx0, wy0, wx1, wy1), int(s * .05), fill=(34, 34, 42, 255))
    f = ImageFont.truetype(F_SANS, int(s * .085)); val = 95 - n; ppk = s * .045                           # pixels per kg on the tape
    cxw = (wx0 + wx1) / 2
    for v in range(int(val) - 9, int(val) + 10):
        x = cxw + (v - val) * ppk
        if not wx0 + s * .02 < x < wx1 - s * .02: continue
        tall = v % 5 == 0
        d.line([(x, wy1 - s * .02), (x, wy1 - s * (.09 if tall else .05))], fill=(235, 235, 240, 255), width=max(2, int(s * (.008 if tall else .004))))
        if v % 5 == 0: d.text((x, wy0 + s * .08), str(v), font=f, fill=(245, 245, 250, 255), anchor='mm')
    d.line([(cxw, wy0 + s * .015), (cxw, wy1 - s * .015)], fill=(235, 50, 70, 255), width=int(s * .012))     # red needle
    sh = Image.new('L', (s, s), 0); ImageDraw.Draw(sh).rounded_rectangle((wx0, wy0, wx1, wy1), int(s * .05), fill=255)
    for x0, x1 in [(.1, .46), (.54, .9)]:                                                                  # foot pads with ridges
        d.rounded_rectangle((s * x0, s * .45, s * x1, s * .9), int(s * .07), fill=(196, 196, 206, 255))
        for k in range(7):
            y = s * (.5 + k * .055); d.line([(s * (x0 + .04), y), (s * (x1 - .04), y)], fill=(176, 176, 188, 255), width=int(s * .008))
    im = im.resize((S, S), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32); rgb, a = arr[..., 2::-1].copy(), arr[..., 3] / 255
    sc = (.55 + .45 * backOut(kin)) * (1 - .3 * kout)
    M = project(S, S, W * .2, H * .19, rx=18, ry=-12, sc=sc * .9)          # on the empty wall above their heads (her note: never on the body)
    paste(out, rgb, a, M, clamp(kin * 3) * (1 - kout), shadow=.45)
    k1 = clamp((t - 20.36) / .3); k2 = clamp((t - 21.19) / .35)
    # her note (22 Dec): '25 kgs in 4 months' was not visible -> crisp deep-purple words on a white card
    cw, ch = int(W * .4), int(H * .1); card = np.zeros((ch, cw), np.float32); r = int(ch * .22)
    cv2.rectangle(card, (r, 0), (cw - r, ch), 1, -1); cv2.rectangle(card, (0, r), (cw, ch - r), 1, -1)
    for x, y in [(r, r), (cw - r, r), (r, ch - r), (cw - r, ch - r)]: cv2.circle(card, (x, y), r, 1, -1, cv2.LINE_AA)
    kc = backOut(clamp((t - 20.3) / .3), 1.5)
    paste(out, np.full((ch, cw, 3), 255, np.float32), card, flat(None, card, W * .58, H * .19, .6 + .4 * kc), clamp((t - 20.3) / .12) * (1 - kout), shadow=.35)
    for txt, fnt, sz, yy, kk in [(f'-{int(round(n))} kg', F_POP, int(W * .1), H * .175, k1), ('in 4 months', F_SANS, int(W * .048), H * .218, k2)]:
        rgb2, a2 = text_rgba(txt, fnt, sz, (86, 52, 170))
        paste(out, rgb2, a2, flat(rgb2, a2, W * .58, yy + (1 - easeOut(kk)) * H * .01, .6 + .4 * kc), kk * (1 - kout))

# ---------------- 3. the Monday calendar (her diet plan never reaches Monday; later torn off) ----------------
CAL_W, CAL_H = int(W * .25), int(W * .30)
def cal_page(day, note, note_col=None, head='MONDAY'):
    note_col = RED if note_col is None else note_col
    w, h = CAL_W, int(CAL_H * .78)
    rgb = np.full((h, w, 3), 252, np.float32); a = np.ones((h, w), np.float32)
    g = np.linspace(1, .93, h)[:, None, None]; rgb *= g
    t1 = text_rgba(head if day != 'TODAY' else 'TODAY', F_SANS, int(w * .12 * min(1, 6.5 / len(head))), PURPLE[::-1] if day != 'TODAY' else GREEN)   # text_rgba takes RGB
    centre_into(rgb, *t1, w / 2, h * .16)
    t2 = text_rgba(day if day != 'TODAY' else '\u2713', F_POP if day != 'TODAY' else F_SANS, int(w * .36), INK if day != 'TODAY' else GREEN)
    centre_into(rgb, *t2, w / 2, h * .48)
    t3 = text_rgba(note, F_HAND, int(w * .15 * min(1, 11.5 / len(note))), note_col)
    centre_into(rgb, *t3, w / 2, h * .82)
    return rgb, a * rounded(w, h, int(w * .05))

_CAL = {}
def cal_body():
    if 'b' not in _CAL:
        w, h = CAL_W, CAL_H; hh = int(h * .26)
        rgb = np.zeros((h, w, 3), np.float32) + PURPLE * .82; a = rounded(w, h, int(w * .06))
        rgb[hh:] = 238                                    # the page stack under the top page
        for x in (.3, .7):                                # the two binder rings
            cv2.circle(rgb, (int(w * x), int(hh * .4)), int(w * .035), (40, 30, 35), -1, cv2.LINE_AA)
        _CAL['b'] = (rgb, a)
    return _CAL['b']

def calendar(out, t, t0, t1, pages, flips, tear=None, pos=(.71, .165), fail=None, mask=None, size=1.3):   # her note: beside his head, BEHIND him (masked), never over a face
    """pages: list of (day, note, colour); flips: times the page flips up to the next one; tear: time the page is torn off"""
    if not t0 <= t < t1: return
    kin = (t - t0) / .45; kout = easeIn(clamp((t - (t1 - .3)) / .3))
    cx, cy = W * pos[0], H * pos[1]
    if mask is not None: final = out; out = out.copy()
    sc = size * (.5 + .5 * backOut(kin)) * (1 - .3 * kout); vis = clamp(kin * 3) * (1 - kout)
    ry = (14 + 4 * math.sin(t * 1.4)) * (-1 if pos[0] > .5 else 1)   # turned towards the middle
    body, ba = cal_body()
    M = project(CAL_W, CAL_H, cx, cy, ry=ry, rx=-4, sc=sc)
    paste(out, body, ba, M, vis, shadow=.5)
    n_done = sum(1 for f in flips if t >= f + .35)
    hh = CAL_H * .26; top = cy - CAL_H * sc / 2 + hh * sc      # hinge line of the pages (where the purple header ends)
    # the page underneath (the next one) shows while the top page flips or tears away
    cur = min(n_done, len(pages) - 1)
    under = min(cur + 1, len(pages) - 1)
    flipping = [f for f in flips if f <= t < f + .35]
    if flipping or (tear and t >= tear):
        pr, pa = cal_page(*pages[under]); Mu = project(CAL_W, pr.shape[0], cx, top, ry=ry, rx=-4, sc=sc, anchor=(.5, 0))
        paste(out, pr, pa, Mu, vis)
    pr, pa = cal_page(*pages[cur])
    if flipping:                      # the page swings up and over its top edge
        k = (t - flipping[0]) / .35; rx = -4 + 180 * ease(k)
        if rx < 90:
            Mp = project(CAL_W, pr.shape[0], cx, top, ry=ry, rx=rx, sc=sc, anchor=(.5, 0))
            dark = 1 - .35 * math.sin(math.radians(min(rx, 90)))
            paste(out, pr * dark, pa, Mp, vis)
    elif tear and t >= tear:          # torn off: falls away, turning
        k = clamp((t - tear) / .7)
        Mp = project(CAL_W, pr.shape[0], cx + W * .35 * easeIn(k), top - H * .03 * math.sin(k * math.pi), ry=ry + 40 * k, rx=-4 + 50 * k, rz=-35 * k, sc=sc, anchor=(.5, 0))
        paste(out, pr, pa, Mp, vis * (1 - easeIn(clamp((k - .6) / .4))), shadow=.3)
    else:
        rx = -4
        if fail and t >= fail:        # the page tries to turn to Monday, lifts, and falls back: Monday never comes
            k = clamp((t - fail) / .7); rx = -4 + 75 * math.sin(math.pi * min(1, k / .45)) * (1 if k < .45 else 0) + (0 if k < .45 else 12 * math.sin((k - .45) / .55 * math.pi * 3) * (1 - (k - .45) / .55))
        Mp = project(CAL_W, pr.shape[0], cx, top, ry=ry, rx=rx, sc=sc, anchor=(.5, 0))
        paste(out, pr * (1 - .3 * math.sin(math.radians(max(0, min(rx, 90))))), pa, Mp, vis)
    if mask is not None: final[:] = out * (1 - mask) + final * mask

def calendars(out, t, mask_fn=None, base=None):
    if 26.29 <= t < 31.0:            # "our Monday diet plan never reaches Monday": Thu, Fri, Sat, Sun... and it stops on Sunday
        days = [('2', 'Diet from Monday!', RED, 'THURSDAY'), ('3', 'Diet from Monday!', RED, 'FRIDAY'),
                ('4', 'Diet from Monday!', RED, 'SATURDAY'), ('5', 'Diet from Monday!', RED, 'SUNDAY')]
        calendar(out, t, 26.29, 31.0, days, [26.74, 27.18, 27.72], fail=28.71, pos=(.69, .125), size=1.15,
                 mask=mask_fn(base) if mask_fn is not None else None)
    calendar(out, t, 80.74, 83.15, [('6', 'Diet starts!'), ('TODAY', 'Diet started!', GREEN)], [], tear=81.6,
             mask=mask_fn(base) if mask_fn is not None else None)

# ---------------- 4. "Just hand you a PDF diet chart?": the PDF flies in, gets a red cross ----------------
_PDF = {}
def pdf_sheet():
    if 'p' not in _PDF:
        w, h = int(W * .24), int(W * .32)
        rgb = np.full((h, w, 3), 250, np.float32); a = rounded(w, h, int(w * .04))
        cv2.rectangle(rgb, (int(w * .08), int(h * .06)), (int(w * .3), int(h * .14)), (40, 40, 210), -1)
        centre_into(rgb, *text_rgba('PDF', F_SANS, int(w * .08)), w * .19, h * .1)
        centre_into(rgb, *text_rgba('Diet chart', F_SANS, int(w * .1), INK), w * .62, h * .1)
        for j, lab in enumerate(['Breakfast', 'Lunch', 'Dinner']):
            y = h * (.27 + .23 * j)
            stamp_into(rgb, *text_rgba(lab, F_SANS, int(w * .065), (90, 90, 90)), w * .07, y - w * .04)
            for q in range(2):
                cv2.rectangle(rgb, (int(w * .1), int(y + h * (.06 + .06 * q))), (int(w * (.85 - .2 * q)), int(y + h * (.085 + .06 * q))), (215, 215, 215), -1)
        _PDF['p'] = (rgb, a)
    return _PDF['p']

def pdf(out, t):
    t0, t1 = 48.94, 51.03
    if not t0 <= t < t1: return
    rgb, a = pdf_sheet(); h, w = a.shape
    k = (t - t0) / .5
    cx = W * .155 - (1 - easeOut(k)) * W * .4; cy = H * .27
    ry = 50 * (1 - easeOut(k)) + 6; rz = -7 + 3 * math.sin(t * 2)
    shake = math.sin((t - 50.74) * 60) * 6 * (1 - clamp((t - 50.74) / .25)) if t >= 50.74 else 0
    M = project(w, h, cx + shake, cy, ry=ry, rz=rz)
    paste(out, rgb, a, M, clamp(k * 3), shadow=.45)
    if t >= 50.74:   # the red cross is drawn on in two strokes
        layer = np.zeros((h, w), np.float32)
        for j, (p0, p1) in enumerate([((.15, .2), (.85, .85)), ((.85, .2), (.15, .85))]):
            kk = clamp((t - 50.74 - .1 * j) / .1)
            if kk <= 0: continue
            q = (p0[0] + (p1[0] - p0[0]) * kk, p0[1] + (p1[1] - p0[1]) * kk)
            cv2.line(layer, (int(p0[0] * w), int(p0[1] * h)), (int(q[0] * w), int(q[1] * h)), 1., int(w * .07), cv2.LINE_AA)
        paste(out, np.zeros((h, w, 3), np.float32) + np.float32([50, 40, 225]), layer * .95, M)

# ---------------- 5. "office, home, Udvir... and now this": icons circle round him ----------------
def icon_img(kind, s):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=(255, 255, 255, 255))
    c = (124, 76, 251, 255); lw = max(3, s // 16)
    if kind == 'office':
        d.rounded_rectangle((s * .22, s * .36, s * .78, s * .74), s * .06, fill=c)
        d.rounded_rectangle((s * .38, s * .26, s * .62, s * .4), s * .04, outline=c, width=lw)
        d.line((s * .22, s * .52, s * .78, s * .52), fill=(255, 255, 255, 255), width=lw // 2 + 1)
    elif kind == 'home':
        d.polygon([(s * .5, s * .2), (s * .2, s * .48), (s * .8, s * .48)], fill=c)
        d.rectangle((s * .28, s * .46, s * .72, s * .76), fill=c); d.rectangle((s * .44, s * .58, s * .56, s * .76), fill=(255, 255, 255, 255))
    elif kind == 'udvir':
        d.ellipse((s * .38, s * .2, s * .62, s * .44), fill=c)
        d.rounded_rectangle((s * .32, s * .46, s * .68, s * .78), s * .12, fill=c)
    else:  # SugarFit on a phone
        d.rounded_rectangle((s * .34, s * .18, s * .66, s * .82), s * .07, fill=(30, 30, 30, 255))
        d.rounded_rectangle((s * .37, s * .23, s * .63, s * .77), s * .05, fill=c)
        d.text((s * .5, s * .5), 'S', font=ImageFont.truetype(F_SANS, int(s * .22)), fill=(255, 255, 255, 255), anchor='mm')
    arr = np.asarray(im).astype(np.float32); return arr[..., 2::-1].copy(), arr[..., 3] / 255

ORBIT = [('office', 'Office', 64.94), ('home', 'Home', 65.55), ('udvir', 'Udvir', 65.81), ('this', 'And this?', 66.77)]
_IC = {}

_PT = {}
def pill_text(out, text, size, cx, cy, vis=1., sc=1.):
    """dark words on a frosted white pill (her notes: no purple pills, no white text on the light wall)"""
    k = (text, size)
    if k not in _PT:
        f = ImageFont.truetype(F_SANS, size); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)
        w, h = int(tw + size * 1.1), int(size * 1.75)
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 225), outline=(255, 255, 255, 255), width=2); d.text((w / 2, h / 2), text, font=f, fill=(34, 30, 40, 255), anchor='mm')
        a = np.asarray(im).astype(np.float32); _PT[k] = (a[..., 2::-1].copy(), a[..., 3] / 255)
    rgb, a = _PT[k]
    paste(out, rgb, a, flat(rgb, a, cx, cy, sc), vis, shadow=.3)

def orbit(out, t, mask_fn, base):
    t0, t1 = 64.85, 69.80
    if not t0 <= t < t1: return
    kout = easeIn(clamp((t - (t1 - .3)) / .3))
    cx, cy, rx, ry = W * .43, H * .165, W * .34, H * .03      # above his head, never across his face (her note)
    behind = out.copy(); front = out.copy(); any_behind = False
    items = []
    for j, (kind, label, ta) in enumerate(ORBIT):
        k = (t - ta) / .4
        if k <= 0: continue
        ang = math.radians(200 - 90 * j) + (t - t0) * .55      # they keep travelling round him
        depth = math.sin(ang)                                     # +1 in front of him, -1 behind
        items.append((depth, kind, label, ang, k))
    for depth, kind, label, ang, k in sorted(items):
        s = int(W * .11)
        if kind not in _IC: _IC[kind] = icon_img(kind, s)
        rgb, a = _IC[kind]
        sc = (.8 + .2 * depth) * backOut(k, 2.0) * (1 - .4 * kout)
        x, y = cx + rx * math.cos(ang), cy + ry * depth
        tgt = front if depth > -.15 else behind
        if depth <= -.15: any_behind = True
        paste(tgt, rgb, a, flat(rgb, a, x, y, sc), clamp(k * 3) * (1 - kout), shadow=.45)
        pill_text(tgt, label, int(W * .03), x, y + s * sc * .78, clamp(k * 2 - .3) * (1 - kout), sc=max(.7, sc))
    if any_behind:   # what is behind him is hidden by him
        m = mask_fn(base); behind = behind * (1 - m) + out * m
        # keep the front items drawn over the 'behind' result
        diff = np.abs(front - out).sum(-1, keepdims=True) > 1
        out[:] = np.where(diff, front, behind)
    else:
        out[:] = front

# ---------------- 6. "24x7 support, guidance and accountability": a clock ring ----------------
def ring247(out, t):
    t0, t1 = 73.45, 77.65
    if not t0 <= t < t1: return
    kin = (t - t0) / .45; kout = easeIn(clamp((t - (t1 - .3)) / .3))
    D = int(W * .27); cx, cy = W * .175, H * .265
    sweep = 360 * ease(clamp((t - 73.5) / 1.1))
    im = np.zeros((D, D), np.float32); arc = np.zeros((D, D), np.float32)
    lw = int(D * .085); c = (D // 2, D // 2); rr = D // 2 - lw
    cv2.circle(im, c, rr, 1., lw, cv2.LINE_AA)
    cv2.ellipse(arc, c, (rr, rr), -90, 0, sweep, 1., lw, cv2.LINE_AA)
    glow = cv2.GaussianBlur(arc, (0, 0), D * .03)
    rgb = np.zeros((D, D, 3), np.float32) + 255
    disc = np.zeros((D, D), np.float32); cv2.circle(disc, c, rr - lw // 2, 1., -1, cv2.LINE_AA)
    a = np.clip(im * .35 + disc * .88, 0, 1)
    rgb = rgb * (1 - disc[..., None]) + PURPLE * .9 * disc[..., None]
    rgb = rgb * (1 - arc[..., None]) + LILAC * arc[..., None]
    rgb = rgb * (1 - np.clip(glow * .8, 0, 1)[..., None]) + PURPLE * np.clip(glow * .8, 0, 1)[..., None]
    a = np.maximum(a, np.clip(arc + glow * .6, 0, 1))
    # the dot at the head of the sweep
    ang = math.radians(-90 + sweep)
    cv2.circle(a, (int(c[0] + rr * math.cos(ang)), int(c[1] + rr * math.sin(ang))), int(lw * .9), 1., -1, cv2.LINE_AA)
    sc = (.6 + .4 * backOut(kin)) * (1 - .3 * kout); vis = clamp(kin * 3) * (1 - kout)
    M = project(D, D, cx, cy, ry=16, sc=sc)
    paste(out, rgb, a, M, vis, shadow=.3)
    soft_text(out, '24x7', F_POP, int(W * .072), cx, cy, vis, sc=sc)
    for j, (w_, tw) in enumerate([('support', 73.9), ('guidance', 75.2), ('accountability', 76.31)]):
        k = clamp((t - tw) / .3)
        pill_text(out, w_, int(W * .034), cx + (1 - easeOut(k)) * -40, cy + D * .66 + j * W * .068, k * (1 - kout))

# ---------------- 7. the award: a 3D gold trophy (Blender) and the award's name ----------------
def crop_union(frames, pad=6):
    """crop a list of (rgb, alpha) renders to the box any of them covers (Blender leaves empty margins)"""
    m = np.max([a for _, a in frames], 0) > .02
    ys, xs = np.where(m); y0, y1, x0, x1 = max(0, ys.min() - pad), ys.max() + pad, max(0, xs.min() - pad), xs.max() + pad
    return [(r[y0:y1, x0:x1].copy(), a[y0:y1, x0:x1].copy()) for r, a in frames]

_TR = []
def trophy_frames():
    if not _TR:
        for p in sorted(glob.glob('out/blender/trophy_*.png')):
            im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
            _TR.append((im[..., :3].copy(), im[..., 3] / 255))
        _TR[:] = crop_union(_TR)
    return _TR

def award(out, t):
    t0, t1 = 38.55, 47.34
    if not t0 <= t < t1: return
    fr = trophy_frames()
    if not fr: return
    kin = (t - t0) / .6; kout = easeIn(clamp((t - (t1 - .3)) / .3)); vis = clamp(kin * 3) * (1 - kout)
    rgb, a = fr[int((t - t0) * 20) % len(fr)]          # one turn every 6 s
    sc = H * .17 / a.shape[0] * (.5 + .5 * backOut(kin))
    cx, cy = W * .155, H * .222 + (1 - easeOut(kin)) * H * .04
    paste(out, rgb, a, flat(rgb, a, cx, cy, sc), vis, shadow=.35)
    # sparkles round the cup as it lands
    for j in range(9):
        k = clamp((t - t0 - .3 - .07 * j) / .7)
        if 0 < k < 1:
            ang = j * 2.4; r = W * (.05 + .09 * easeOut(k))
            x, y = cx + r * math.cos(ang), cy - H * .03 + r * math.sin(ang) * .8
            s = int(W * .012 * math.sin(math.pi * k)) + 1
            cv2.line(out, (int(x - s * 2), int(y)), (int(x + s * 2), int(y)), (200, 240, 255), max(1, s // 2), cv2.LINE_AA)
            cv2.line(out, (int(x), int(y - s * 2)), (int(x), int(y + s * 2)), (200, 240, 255), max(1, s // 2), cv2.LINE_AA)
    # the name on a dark glass plate with a thin gold edge, to the right of the trophy
    pw, ph = int(W * .58), int(H * .105); px, py = W * .29, H * .17
    kp = clamp((t - t0 - .35) / .45); pv = kp * (1 - kout)
    if pv > 0:
        x0 = int(px + (1 - easeOut(kp)) * W * .05); y0 = int(py)
        reg = out[y0:y0 + ph, x0:x0 + pw]
        m = rounded(pw, ph, int(ph * .18))[..., None] * pv
        reg[:] = reg * (1 - m) + (cv2.GaussianBlur(reg, (0, 0), 12) * .45) * m
        edge = np.clip(rounded(pw, ph, int(ph * .18)) - cv2.erode(rounded(pw, ph, int(ph * .18)), np.ones((5, 5), np.uint8)), 0, 1)[..., None] * pv
        reg[:] = reg * (1 - edge) + GOLD * edge
        soft_text(out, 'Times Network', F_SANS, int(W * .046), x0 + pw / 2, y0 + ph * .27, pv)
        soft_text(out, 'Health Summit & Awards 2026', F_SANS_M, int(W * .036), x0 + pw / 2, y0 + ph * .53, pv)
        k3 = clamp((t - 43.68) / .35) * (1 - kout)
        soft_text(out, 'presented by Union Minister JP Nadda', F_SANS_M, int(W * .03), x0 + pw / 2, y0 + ph * .8, k3, colour=(150, 215, 245))

# ---------------- 8. "2027 resolution decided": 3D digits flip up, confetti ----------------
_DG = {}
def digit_frames(d):
    if d not in _DG:
        _DG[d] = []
        for p in sorted(glob.glob(f'out/blender/digit{d}_*.png')):
            im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); _DG[d].append((im[..., :3].copy(), im[..., 3] / 255))
        if _DG[d]: _DG[d] = crop_union(_DG[d])
    return _DG[d]

CONF = np.random.default_rng(7).random((70, 6))
def year2027(out, t):
    t0, t1 = 83.45, 85.95
    if not t0 <= t < t1: return
    kout = easeIn(clamp((t - (t1 - .3)) / .3))
    xs = [.335, .45, .565, .68]
    for j, d in enumerate('2027'):
        fr = digit_frames(d)
        if not fr: return
        lt = t - (t0 + .1 * j)
        if lt < 0: continue
        rgb, a = fr[min(len(fr) - 1, int(lt * FPS))]
        bob = math.sin((t - t0) * 3 + j) * H * .004
        sc = H * .125 / a.shape[0]
        paste(out, rgb * .72 + PURPLE * .28, a, flat(rgb, a, W * xs[j], H * .21 + bob, sc), 1 - kout, shadow=.75, sh_off=.01, sh_blur=.01)
    # confetti from the top
    cols = [PURPLE, LILAC, GOLD, np.float32([255, 255, 255]), np.float32([120, 200, 120])]
    for i, (u, v, s_, c_, sp, ph) in enumerate(CONF):
        lt = t - (83.58 + v * .3)
        if lt < 0: continue
        x = W * (.08 + .8 * u) + math.sin(lt * 3 + ph * 6) * W * .03
        y = H * .13 + lt * H * (.05 + .05 * sp)
        fade = 1 - clamp((y - H * .26) / (H * .04))
        if fade <= 0 or y < H * .13: continue
        w_ = W * (.008 + .008 * s_); hgt = w_ * 1.8 * abs(math.cos(lt * 6 + ph * 6))   # flips as it falls
        ang = (lt * 200 + ph * 360) % 360
        box = cv2.boxPoints(((x, y), (w_, max(1, hgt)), ang)).astype(np.int32)
        vis = (1 - kout) * fade; bg = out[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
        cv2.fillPoly(out, [box], tuple(float(z) for z in cols[i % 5] * vis + bg * (1 - vis)), cv2.LINE_AA)

# ---------------- 9. the SugarFit card at the end ----------------
_CARD = {}
def sugarfit_card(out, t):
    t0 = 94.44
    if t < t0: return
    if 'c' not in _CARD:
        size = int(W * .085); f = ImageFont.truetype(F_SANS, size)
        tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength('SugarFit', font=f))
        w, h = tw + int(size * 1.3), int(size * 1.75)
        im = Image.new('RGBA', (w, h), (255, 255, 255, 255))
        ImageDraw.Draw(im).text((w / 2, h / 2), 'SugarFit', font=f, fill=(124, 76, 251, 255), anchor='mm')
        arr = np.asarray(im).astype(np.float32); _CARD['c'] = (arr[..., 2::-1].copy(), rounded(w, h, int(h * .28)))
    rgb, a = _CARD['c']; k = (t - t0) / .45
    M = project(a.shape[1], a.shape[0], W / 2, H * .64, rx=12 * (1 - easeOut(k)), sc=.7 + .3 * backOut(k))
    paste(out, rgb, a, M, clamp(k * 3), shadow=.5)

# ---------------- the award (her note: the real photo, 3D, readable text on a solid panel, never on a face or hand) ----------------
_AW = {}
def award_assets():
    if not _AW:
        ph = cv2.imread('raw/award-photo.jpg').astype(np.float32)
        pw, phh, b = int(W * .40), int(W * .40 / 1.5), int(W * .012)
        card = np.full((phh + 2 * b, pw + 2 * b, 3), 250, np.float32); card[b:b + phh, b:b + pw] = cv2.resize(ph, (pw, phh), interpolation=cv2.INTER_AREA)
        _AW['card'] = (card, rounded(card.shape[1], card.shape[0], int(W * .014)))
        pwid, phgt = int(W * .375), int(H * .118)
        def panel(lines):
            im = Image.new('RGBA', (pwid, phgt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, pwid - 1, phgt - 1), int(W * .022), fill=(96, 48, 196, 238))
            for txt, f, s, y, col in lines:
                d.text((pwid * .08, phgt * y), txt, font=ImageFont.truetype(f, int(W * s)), fill=col, anchor='lm')
            a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3] / 255
        L1 = [('TIMES NETWORK', F_SANS, .026, .2, (225, 210, 255, 255)), ('HealthVerse', F_POP, .05, .45, (255, 255, 255, 255)),
              ('Awards 2026', F_SANS, .04, .72, (255, 255, 255, 255))]
        _AW['p1'] = panel(L1)
        _AW['p2'] = panel([('PRESENTED BY', F_SANS, .024, .3, (225, 210, 255, 255)), ('Union Minister', F_SANS, .034, .55, (255, 255, 255, 255)),
                           ('JP Nadda', F_POP, .05, .8, (255, 255, 255, 255))])
    return _AW

def award3d(out, t, mask_fn=None, base=None):
    t0, t1 = 38.55, 47.4
    if not t0 <= t < t1: return
    A = award_assets(); layer = out.copy()
    kout = easeIn(clamp((t - (t1 - .35)) / .35))
    # the photo flips in on the wall in 3D, then floats gently; a light sweep crosses it
    card, ca = A['card']; k = clamp((t - t0) / .7)
    ry = 85 * (1 - backOut(k, 1.2)) - 12 + 3 * math.sin(t * 1.3) - 70 * kout
    M = project(card.shape[1], card.shape[0], W * .255, H * .215, rx=4 + 2 * math.sin(t * .9), ry=ry, rz=-2)
    c = card.copy(); sx = (t - t0 - .9) / .7
    if 0 < sx < 1:
        xx = np.arange(card.shape[1])[None, :, None] / card.shape[1]; yy = np.arange(card.shape[0])[:, None, None] / card.shape[0]
        c = np.clip(c + 120 * np.exp(-((xx + yy * .4 - sx * 1.6 + .2) / .07) ** 2), 0, 255)
    paste(layer, c, ca, M, clamp(k * 4) * (1 - kout), shadow=.5)
    # the text panel unfolds from its left edge on "awarded", the name panel swaps in on "JP Nadda"
    for key, a0, a1 in (('p1', 39.47, 45.0), ('p2', 45.11, t1)):
        if not a0 <= t < a1 + .3: continue
        rgb, a = A[key]; ki = backOut(clamp((t - a0) / .5), 1.2); ko = easeIn(clamp((t - a1) / .3)) if key == 'p1' else kout
        Mp = project(a.shape[1], a.shape[0], W * .49, H * .215, ry=-80 * (1 - ki) + 80 * ko - 8, anchor=(0, .5))
        paste(layer, rgb, a, Mp, clamp(ki * 3) * (1 - ko), shadow=.45)
    if mask_fn is not None:
        m = mask_fn(base); out[:] = layer * (1 - m) + out * m
    else: out[:] = layer

# ---------------- 2027 (her note: no confetti, nothing childish): a purple panel flips in on the wall, the last digit rolls 6 -> 7 ----------------
def year3d(out, t, mask_fn=None, base=None):
    t0, t1 = 83.45, 85.95
    if not t0 <= t < t1: return
    pw, ph = int(W * .46), int(H * .105)
    roll = easeOut(clamp((t - 83.58) / .5))                     # on the word "2027"
    im = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), int(W * .024), fill=(96, 48, 196, 238))
    f = ImageFont.truetype(F_POP, int(ph * .5)); tw = d.textlength('2027', font=f); x0 = pw / 2 - tw / 2; y = ph * .42
    d.text((x0, y), '202', font=f, fill=(255, 255, 255, 255), anchor='lm'); xd = x0 + d.textlength('202', font=f)
    dig = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); dd = ImageDraw.Draw(dig); step = ph * .55
    dd.text((xd, y - step * roll), '6', font=f, fill=(255, 255, 255, 255), anchor='lm')
    dd.text((xd, y + step * (1 - roll)), '7', font=f, fill=(255, 255, 255, 255), anchor='lm')
    win = Image.new('L', (pw, ph), 0); ImageDraw.Draw(win).rectangle((0, y - ph * .3, pw, y + ph * .3), fill=255)
    im.paste(dig, (0, 0), Image.fromarray(np.minimum(np.asarray(dig)[..., 3], np.asarray(win))))
    d.text((pw / 2, ph * .82), 'NEW YEAR, NEW ME', font=ImageFont.truetype(F_SANS, int(ph * .13)), fill=(225, 210, 255, 255), anchor='mm')
    a = np.asarray(im).astype(np.float32); rgb, a = a[..., 2::-1].copy(), a[..., 3] / 255
    ki = backOut(clamp((t - t0) / .55), 1.2); ko = easeIn(clamp((t - (t1 - .3)) / .3))
    layer = out.copy()
    M = project(pw, ph, W * .45, H * .2, rx=-75 * (1 - ki) + 70 * ko + 4, ry=-6 + 2 * math.sin(t * 1.3), anchor=(.5, .5))
    paste(layer, rgb, a, M, clamp(ki * 3) * (1 - ko), shadow=.45)
    if mask_fn is not None:
        m = mask_fn(base); out[:] = layer * (1 - m) + out * m
    else: out[:] = layer
