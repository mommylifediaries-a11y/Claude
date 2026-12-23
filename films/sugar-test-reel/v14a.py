"""v14, part 1 (0-16.26 s): the edit rebuilt from her new references R21-R25 (22 Dec).
Her notes: she likes things coming behind them (a graphic wall), icons popping in, icons/pills at the bottom, and the
references' transitions (soft light leaks, a radial bloom, black-and-white beat + colour wipe, pixel break-up exit).
The wall behind them may change when it looks nice.
  1.26  light leak into his phone                      (R21 T51)
  2.35  a purple circle draws round the patch on Sachin's arm ('ke haath mein kya hai?')   (R24 box round the thing)
  3.50  radial bloom back to them                       (R24)
  4.75  light leak from the other corner into the phone
  4.85  the circle again, following the patch as the phone pushes in
  7.35  colour wipe back to them                        (R25)
  8.18  'suna': serif italic word with a small lead-in, on her body (R25/R21)
 10.34  'Insta pe bhi dekha hai': the wall behind them turns into a reels grid; the Instagram tile pops above their heads (R25, R21)
 11.90  'kaam karta bhi hai ya nahi?': black-and-white beat, ??? doodles by Gagan's head, colour wipes back (R25, R21)
 14.30  light leak over the cut to the next shot (replaces the parallax move she did not like)
 14.45  'Riya yaad hai? meri college friend': a glass contact pill at the bottom, breaks into pixels as it leaves (R25)"""
import json, math, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit, caps12, caps13, riya
from gfx import W, H, paste, project, flat, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind, lift

FD = 'fonts/'
WHITE, LAV, MID, DEEP, INK = (255, 255, 255), (206, 186, 255), (150, 110, 235), (96, 60, 190), (70, 40, 140)
FPS = 30
_F = {}
def f(n, s, w=None):
    k = (n, int(s), w)
    if k not in _F:
        fo = ImageFont.truetype(FD + n, int(s))
        if w:
            try: fo.set_variation_by_axes([w])
            except Exception: pass
        _F[k] = fo
    return _F[k]
_C = {}
def cached(k, fn):
    if k not in _C: _C[k] = fn()
    return _C[k]
def bgr(c): return np.float32(c[::-1])

# ---------------- transitions (on the whole picture) ----------------
def leak(img, d, corner=(1, 0), col=(236, 226, 255), dur=(.22, .3)):
    """soft lavender-white light leak blooming from a corner; it peaks on the cut (d = t - cut)"""
    if not -dur[0] <= d < dur[1]: return img
    k = (d + dur[0]) / (dur[0] + dur[1])
    peak = math.sin(math.pi * k) ** 1.4
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    cx, cy = corner[0] * W, corner[1] * H
    r = np.hypot((xx - cx) / W, (yy - cy) / H)
    reach = .25 + 1.6 * easeOut(min(1, k * 1.4))
    g = np.clip(1 - r / reach, 0, 1) ** .8 * peak
    warm = np.clip(1 - r / (reach * .6), 0, 1) * peak                    # a warmer pink core, like the references
    g = cv2.resize(g, (W, H))[..., None]; warm = cv2.resize(warm, (W, H))[..., None]
    out = img.astype(np.float32)
    out = out * (1 - g * .95) + bgr(col) * g * .95
    out = out * (1 - warm * .25) + bgr((255, 200, 235)) * warm * .25
    return np.clip(out, 0, 255).astype(np.uint8)

def bloom(img, d, dur=(.2, .28)):
    """a round lavender burst grows from the centre, covers the cut and opens onto the new shot"""
    if not -dur[0] <= d < dur[1]: return img
    k = (d + dur[0]) / (dur[0] + dur[1]); peak = math.sin(math.pi * k)
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    r = np.hypot((xx - W / 2) / W, (yy - H * .45) / W)
    R = .15 + 1.1 * k
    g = np.clip(1 - r / R, 0, 1) ** .6 * peak
    g = cv2.resize(g, (W, H))[..., None]
    core = bgr((240, 232, 255)) * (1 - np.clip(cv2.resize(r, (W, H))[..., None] / (R + 1e-3), 0, 1)) + bgr((196, 168, 250)) * np.clip(cv2.resize(r, (W, H))[..., None] / (R + 1e-3), 0, 1)
    return np.clip(img * (1 - g) + core * g, 0, 255).astype(np.uint8)

def colour_wipe(img, d, dur=.38):
    """a pink-to-lavender tinted band sweeps across the picture (R25 after the black-and-white beat)"""
    if not 0 <= d < dur: return img
    k = d / dur
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    pos = xx / W * .55 + (1 - yy / H) * .45 - (k * 1.5 - .25)
    band = np.exp(-pos * pos / (2 * .2 ** 2)) * math.sin(math.pi * k) * .85
    band = cv2.resize(band, (W, H))[..., None]
    tint = bgr((255, 190, 225)) * (1 - cv2.resize(xx / W, (W, H))[..., None]) + bgr((200, 175, 255)) * cv2.resize(xx / W, (W, H))[..., None]
    return np.clip(img * (1 - band) + (img * .35 + tint * .65) * band, 0, 255).astype(np.uint8)

def grey(img, amt):
    if amt <= 0: return img
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    g = cv2.convertScaleAbs(g, alpha=1.08, beta=-6)
    return (img * (1 - amt) + g * amt).astype(np.uint8)

# ---------------- 1. circle round the patch on Sachin's arm (tracked) ----------------
_TRK = {}
def _track():
    if not _TRK:
        for k, v in json.load(open('out/patch-track.json')).items():
            for t, p in v: _TRK[float(t)] = p
    return _TRK
CIRCLES = [(2.35, 3.48), (4.85, 6.0)]
def patch_circle(o, t):
    for t0, t1 in CIRCLES:
        if not t0 <= t < t1: continue
        P = _track(); tt = min(P, key=lambda x: abs(x - t)); X, Y, z, _ = P[tt]
        k = clamp((t - t0) / .35); ko = clamp((t - (t1 - .15)) / .15)
        r = 58 * z * (1 + .5 * (1 - easeOut(k)))
        lay = np.zeros((H, W), np.float32)
        ang = 360 * easeOut(k)
        cv2.ellipse(lay, (int(X), int(Y)), (int(r), int(r)), -90, 0, ang, 1., 9, cv2.LINE_AA)
        glow = cv2.GaussianBlur(lay, (0, 0), 10) * 1.6
        pulse = (t - t0 - .35) % 1.0
        if t - t0 > .35:
            cv2.circle(lay, (int(X), int(Y)), int(r * (1 + .6 * pulse)), 1. * (1 - pulse) * .6, 3, cv2.LINE_AA)
        v = 1 - ko
        a = np.clip(glow * .55, 0, 1)[..., None] * v; o[:] = o * (1 - a) + bgr(MID) * a
        a = np.clip(lay, 0, 1)[..., None] * v; o[:] = o * (1 - a) + bgr((235, 225, 255)) * a

# ---------------- 2. serif word with a small lead-in (R25 'Crazy Feature launch') ----------------
def serif_pair(lead, big, tail=None):
    def mk():
        fb = f('InstrumentSerif-Italic.ttf', W * .2); fl = f('Inter.ttf', W * .05, 800)
        d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
        bw = d0.textbbox((0, 0), big, font=fb); lw = d0.textbbox((0, 0), lead, font=fl)
        w = int(max(bw[2] - bw[0], lw[2] - lw[0]) + 80); h = int(bw[3] - bw[1] + lw[3] - lw[1] + 120)
        im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
        d.text((40 - lw[0], 20 - lw[1]), lead, font=fl, fill=INK + (255,))
        # big word: white to lavender, top to bottom
        m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((40 - bw[0] + 10, lw[3] - lw[1] + 10 - bw[1] + 10), big, font=fb, fill=255)
        grad = Image.new('RGBA', (w, h)); gd = ImageDraw.Draw(grad)
        for y in range(h):
            k = y / h; c = tuple(int(MID[i] * (1 - k) + DEEP[i] * k) for i in range(3)); gd.line((0, y, w, y), fill=c + (255,))
        im.paste(grad, (0, 0), m)
        return lift(*rgba(im), blur=14, op=.18, dy=6)
    return cached(('sp', lead, big), mk)
def serif_word(o, t, P, base, lead, big, t0, t1, cx, cy, sc=.62):
    if not t0 <= t < t1: return
    rgb, a = serif_pair(lead, big)
    k = clamp((t - t0) / .35); ko = clamp((t - (t1 - .25)) / .25)
    vis = easeOut(k) * (1 - ko)
    # the big word writes in from left to right (a soft wipe), the lead-in fades up first
    wipe = np.clip((np.arange(a.shape[1])[None, :] / a.shape[1] - (easeOut(clamp((t - t0 - .08) / .45)) * 1.3 - .15)) / -.15, 0, 1)
    a2 = a * wipe
    M = project(a.shape[1], a.shape[0], cx, cy - H * .01 * (1 - k) + H * .02 * easeIn(ko), sc=sc)
    paste(o, rgb, a2, M, vis)

# ---------------- 3. the wall turns into a reels grid (behind them) ----------------
def _post_thumb():
    fr = edit.read_frames('raw/IMG_1885.mov', 2.2, 2.25, W, H)[0]
    th = fr[int(H * .27):int(H * .62), int(W * .2):int(W * .72)]
    return cv2.resize(th, (300, 400))
def _thumbs():
    def mk():
        def fit(img):
            h, w = img.shape[:2]; s = max(300 / w, 400 / h); img = cv2.resize(img, (int(w * s) + 1, int(h * s) + 1))
            y = (img.shape[0] - 400) // 2; x = (img.shape[1] - 300) // 2; return img[y:y + 400, x:x + 300]
        def clip(p, t):
            r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', p, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
            return cv2.imdecode(np.frombuffer(r, np.uint8), 1)
        # her note: no Sachin thumbnails
        return [fit(cv2.imread('raw/insta/n1-girls-outdoor.jpg')), fit(cv2.imread('raw/insta/n2-atta.jpg')), fit(cv2.imread('raw/insta/n8-phone-man.jpg')),
                fit(cv2.imread('raw/insta/n5-atta-shravani.jpg')), fit(cv2.imread('raw/insta/n6-centre.jpg')), fit(cv2.imread('raw/insta/n7-patch.jpg'))]   # her pick: real SugarFit reels from her Instagram search
        return [fit(clip('raw/screen-site-doctors.mp4', 1.0)), _post_thumb(), fit(cv2.imread('raw/before-after/after-1.jpg')),
                fit(clip('raw/screen-site-test.mp4', 1.0)), fit(cv2.imread('raw/before-after/after-2.jpg')), fit(clip('raw/screen-app-signup.mp4', 1.0))]
    return cached('thumbs', mk)
def grid_panel():
    def mk():
        pw, ph = W, int(H * .5)
        im = Image.new('RGBA', (pw, ph)); d = ImageDraw.Draw(im)
        for y in range(ph):                                   # soft lavender wall
            k = y / ph; c = tuple(int((246, 240, 255)[i] * (1 - k) + (214, 196, 255)[i] * k) for i in range(3)); d.line((0, y, pw, y), fill=c + (255,))
        return im
    return cached('gp', mk)
def tile_img(i):
    def mk():
        tw, th = 300, 400
        im = Image.new('RGBA', (tw, th)); m = Image.new('L', (tw, th)); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, th - 1), 34, fill=255)
        th_ = _thumbs()[i % len(_thumbs())]
        if th_ is not None:
            im.paste(Image.fromarray(cv2.cvtColor(th_, cv2.COLOR_BGR2RGB)), (0, 0))
        else:
            cols = [(232, 220, 255), (200, 178, 250), (246, 238, 255), (176, 146, 246), (222, 206, 255)][i % 5]
            g = Image.new('RGBA', (tw, th)); gd = ImageDraw.Draw(g)
            for y in range(th):
                k = y / th; c = tuple(int(cols[j] * (1 - k) + (150, 110, 235)[j] * k * .6 + cols[j] * k * .4) for j in range(3)); gd.line((0, y, tw, y), fill=c + (255,))
            im.paste(g, (0, 0))
        d = ImageDraw.Draw(im)
        # reel marks: a play triangle and a view count, white
        if False: d.polygon([(22, th - 52), (22, th - 22), (46, th - 37)], fill=(255, 255, 255, 235))
        if False: d.text((56, th - 37), ['1.2M', '845K', '2.3M', '96K', '410K', '1.1M'][i % 6], font=f('Inter.ttf', 30, 700), fill=(255, 255, 255, 235), anchor='lm')
        out = Image.new('RGBA', (tw, th)); out.paste(im, (0, 0), m)
        return rgba(out)
    return cached(('tile', i), mk)
G0, G1, TILES = 7.35, 12.6, 11.1   # real speech (faster-whisper): 'Insta pe bhi dekha hai' 11.22-12.02
PANEL_END = 10.3   # her note: SugarFit stays till 0:10
def reels_wall(o, t, P, base):
    if not G0 <= t < G1: return
    k = clamp((t - G0) / .3); ko = clamp((t - (G1 - .25)) / .25)
    def draw(L):
        prgb, pa = rgba(grid_panel())
        ph = pa.shape[0]
        # the panel drops in from the top with a soft bottom edge (fades into the sofa wall)
        fade = np.clip((ph - np.arange(ph)) / (ph * .25), 0, 1)[:, None]
        # her note: the purple wall only while 'SugarFit' is said - it drops in and goes back up
        kp = clamp((t - (PANEL_END - .3)) / .3)
        drop = int(-ph * (1 - easeOut(k)) - ph * 1.1 * easeIn(kp))
        vis = 1 - ko
        y0 = max(0, drop); src0 = y0 - drop
        if t < PANEL_END and src0 < ph:
            seg = slice(src0, ph)
            hh = ph - src0
            A = (pa[seg] * fade[seg])[..., None] * vis
            L[y0:y0 + hh] = L[y0:y0 + hh] * (1 - A) + prgb[seg] * A
        # three columns of reel tiles flip in one after another
        for j in range(6):   # her note: keep the full feed as before (2 rows of 3)
            col, row = j % 3, j // 3
            tj = TILES + .1 + .06 * j
            kj = clamp((t - tj) / .3)
            if kj <= 0: continue
            rgb, a = tile_img(j)
            cx = W * (.2 + .3 * col); cy = H * (.095 + .19 * row)
            M = project(300, 400, cx, cy, rx=-70 * (1 - backOut(kj)), sc=.82)
            paste(L, rgb, a, M, clamp(kj * 3) * vis, shadow=.3)
    behind(o, base, P, draw)

def insta_tile():
    def mk():
        s = 260; im = Image.new('RGBA', (s, s))
        g = Image.new('RGBA', (s, s)); gd = ImageDraw.Draw(g)
        c0, c1, c2 = (254, 218, 117), (214, 41, 118), (150, 47, 191)
        for y in range(s):
            for_x = None
        arr = np.zeros((s, s, 4), np.uint8)
        yy, xx = np.mgrid[0:s, 0:s] / s
        k = np.clip((xx * .4 + (1 - yy) * .6), 0, 1)[..., None]
        c = np.where(k < .5, np.float32(c0) * (1 - k * 2) + np.float32(c1) * k * 2, np.float32(c1) * (2 - k * 2) + np.float32(c2) * (k * 2 - 1))
        arr[..., :3] = c.astype(np.uint8); arr[..., 3] = 255
        g = Image.fromarray(arr, 'RGBA'); m = Image.new('L', (s, s)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s - 1, s - 1), 62, fill=255)
        im.paste(g, (0, 0), m); d = ImageDraw.Draw(im)
        d.rounded_rectangle((52, 52, s - 52, s - 52), 44, outline=(255, 255, 255, 255), width=17)
        d.ellipse((s / 2 - 44, s / 2 - 44, s / 2 + 44, s / 2 + 44), outline=(255, 255, 255, 255), width=17)
        d.ellipse((s - 92, 70, s - 70, 92), fill=(255, 255, 255, 255))
        return lift(*rgba(im), blur=16, op=.4, dy=10)
    return cached('insta', mk)
def insta_pop(o, t, t0=11.25, t1=12.6):
    if not t0 <= t < t1: return
    rgb, a = insta_tile(); k = clamp((t - t0) / .32); ko = clamp((t - (t1 - .2)) / .2)
    bob = math.sin((t - t0) * 3) * H * .004
    M = project(a.shape[1], a.shape[0], W * .5, H * .215 + bob, ry=-14, rx=8, rz=-6 + 6 * (1 - backOut(k)), sc=.62 * backOut(k, 2.2) * (1 - .3 * easeIn(ko)) + 1e-3)
    paste(o, rgb, a, M, clamp(k * 4) * (1 - ko))

# ---------------- 4. ??? doodles by Gagan's head ----------------
def qmarks():
    def mk():
        im = Image.new('RGBA', (360, 300)); d = ImageDraw.Draw(im)
        fo = f('Inter.ttf', 150, 800)   # her check (22 Dec): the same font as the captions
        for i, (x, y, r) in enumerate([(30, 70, -12), (130, 30, 4), (235, 80, 14)]):
            t = Image.new('RGBA', (140, 200)); ImageDraw.Draw(t).text((70, 100), '?', font=fo, fill=MID + (255,), anchor='mm')
            im.alpha_composite(t.rotate(r, resample=Image.BICUBIC), (x, y))
        d.line((40, 270, 75, 240), fill=MID + (255,), width=7); d.line((95, 285, 110, 248), fill=MID + (255,), width=7)   # little dashes
        return lift(*rgba(im), blur=10, op=.25, dy=5)
    return cached('qm', mk)
Q0, Q1 = 12.5, 14.2   # her note: the ??? come first, while the picture is still in colour
def doodles(o, t):
    if not Q0 <= t < Q1: return
    rgb, a = qmarks()
    for i, (cx, cy, dl) in enumerate([(.27, .215, 0)]):
        k = clamp((t - Q0 - dl) / .3); ko = clamp((t - (Q1 - .2)) / .2)
        wob = math.sin((t - Q0) * 7) * 4
        M = project(a.shape[1], a.shape[0], W * cx, H * cy, rz=wob, sc=.95 * backOut(k, 2) + 1e-3)
        paste(o, rgb, a, M, clamp(k * 4) * (1 - ko))

# ---------------- 5. glass contact pill at the bottom, breaks into pixels as it leaves ----------------
def contact_pill():
    def mk():
        pw, ph = 720, 168
        im = Image.new('RGBA', (pw, ph)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), ph // 2, fill=(255, 255, 255, 205), outline=(255, 255, 255, 255), width=3)
        d.ellipse((22, 22, ph - 22, ph - 22), fill=MID + (255,))
        d.text((ph / 2, ph / 2), 'R', font=f('Inter.ttf', 58, 800), fill=WHITE + (255,), anchor='mm')
        d.text((ph + 6, ph * .36), 'Riya', font=f('Inter.ttf', 54, 800), fill=INK + (255,), anchor='lm')
        d.text((ph + 6, ph * .7), 'college best friend', font=f('Inter.ttf', 36, 600), fill=MID + (255,), anchor='lm')
        d.text((pw - 40, ph * .36), 'now', font=f('Inter.ttf', 30, 600), fill=MID + (255,), anchor='rm')
        return rgba(im)
    return cached('cp', mk)
C0, C1 = 14.5, 16.2
def pixel_out(a, k, seed=3, cell=18):
    """R25: the pill breaks into square pixels that scatter and vanish"""
    h, w = a.shape; rng = np.random.default_rng(seed)
    gh, gw = h // cell + 1, w // cell + 1
    thr = rng.random((gh, gw)) * .8 + np.linspace(0, .2, gw)[None, :]
    keep = (thr > k).astype(np.float32)
    keep = cv2.resize(keep, (gw * cell, gh * cell), interpolation=cv2.INTER_NEAREST)[:h, :w]
    return a * keep
def contact(o, t, P, base, cx=.5, cy=.645):
    if not C0 <= t < C1: return
    rgb, a = contact_pill(); k = clamp((t - C0) / .3); ko = clamp((t - (C1 - .35)) / .35)
    x0, y0 = int(W * cx - a.shape[1] / 2), int(H * cy - a.shape[0] / 2 + H * .03 * (1 - easeOut(k)))
    # frosted glass: blur what is under the pill
    h, w = a.shape
    if ko > 0: a = pixel_out(a, ko)
    sub = o[y0:y0 + h, x0:x0 + w]
    fro = cv2.GaussianBlur(sub, (0, 0), 14) * .85 + 255 * .15
    av = a[..., None] * easeOut(k)
    body = (a > .01).astype(np.float32)[..., None] * easeOut(k)
    sub[:] = sub * (1 - body) + fro * body
    sub[:] = sub * (1 - av) + rgb * av
    # scattered pixels drift up-right as it breaks
    if 0 < ko < 1:
        rng = np.random.default_rng(int(t * 100))
        for _ in range(int(40 * (1 - ko))):
            px = x0 + rng.integers(0, w) + int(80 * ko); py = y0 + rng.integers(0, h) - int(120 * ko)
            s = rng.integers(8, 20)
            if 0 <= px < W - s and 0 <= py < H - s: o[py:py + s, px:px + s] = o[py:py + s, px:px + s] * .2 + 255 * .8

LOGO_W = W * .62
def logo_parts():
    """the SugarFit logo split into its round drop icon and the name"""
    def mk():
        im = Image.open('assets/sugarfit-logo.png').convert('RGBA'); sc = LOGO_W / im.width
        im = im.resize((int(LOGO_W), int(im.height * sc)), Image.LANCZOS)
        cut = int(150 * sc)
        icon = im.crop((0, 0, cut, im.height)); name = im.crop((cut, 0, im.width, im.height))
        ic = rgba(icon); nm = lift(*rgba(name), blur=14, op=.14, dy=7)
        return ic, nm, cut, im.height
    return cached('logoparts', mk)
def logo_top(o, t, t0=7.45, t1=10.25, cy0=.19):
    """her note: the logo animated - the round icon spins in 3D and lands, then the name opens out beside it"""
    if not t0 <= t < t1: return
    (irgb, ia), (nrgb, na), cut, lh = logo_parts()
    u = t - t0; ko = clamp((t - (t1 - .22)) / .22); fade = 1 - ko
    cy = H * cy0 - H * .01 * easeIn(ko)
    x0 = W * .5 - LOGO_W / 2
    icx = x0 + cut / 2
    # the icon: drops in and spins two turns about its upright axis, with a little thickness, then floats
    k = clamp(u / .7)
    ry = 720 * (1 - easeOut(k)) + (10 * math.sin((u - .7) * 2.6) if u > .7 else 0)
    sc = (.4 + .6 * backOut(clamp(u / .45), 1.6)) * (1 - .15 * easeIn(ko))
    dy = -H * .06 * (1 - easeOut(clamp(u / .45)))
    thick = 7 * abs(math.sin(math.radians(ry)))
    dark = irgb * .55
    for j in range(5, 0, -1):                                  # the edge of the coin, darker, behind the face
        M = project(ia.shape[1], ia.shape[0], icx + thick * j / 5 * (1 if math.sin(math.radians(ry)) > 0 else -1), cy + dy, ry=ry, sc=sc)
        paste(o, dark, ia, M, clamp(u / .1) * fade)
    M = project(ia.shape[1], ia.shape[0], icx, cy + dy, ry=ry, sc=sc)
    paste(o, irgb, ia, M, clamp(u / .1) * fade, shadow=.25 if u > .5 else 0)
    # a soft glint across the icon after it lands
    g = clamp((u - .72) / .35)
    if 0 < g < 1:
        h, w = ia.shape; xx = np.arange(w)[None, :] / w; yy = np.arange(h)[:, None] / h
        band = np.exp(-((xx + yy * .5) - (g * 1.9 - .3)) ** 2 / .012) * ia * .55
        paste(o, np.zeros_like(irgb) + 255, band.astype(np.float32), M, fade)
    # the name opens out from behind the icon, left to right
    kn = clamp((u - .5) / .45)
    if kn > 0:
        w = na.shape[1]; reveal = np.clip((easeOut(kn) * 1.15 * w - np.arange(w)) / 30, 0, 1)[None, :]
        nx = x0 + cut + w / 2 - 35 - 40 * (1 - easeOut(kn))   # her note: the same gap as the real logo (35 = the shadow padding)
        M = project(w, na.shape[0], nx, cy, sc=1 - .15 * easeIn(ko))
        paste(o, nrgb, na * reveal, M, fade)

# ---------------- the frame ----------------
LEAKS = {}   # her note (23 Dec): no white-pink light effect anywhere; 14.30 keeps its parallax move   # her note (22 Dec): no light effect before the Sachin phone shots
BLOOM = []   # her note: no haze at 3.5
WIPE = []   # her note: no haze; 7.35 is a plain cut, the purple wall is the move
BW = (13.0, 13.95)   # her note: grey on 'kaam karta bhi hai ya nahi' (said 12.95-13.95); colour comes back under the light leak at 14.3
def frame(img, t):
    b = edit.broll(t)
    img = b if b is not None else riya.split_video(edit.push(img, t), t)   # her note (23 Dec): Riya's photos
    base = img
    o = img.astype(np.float32)
    P = edit.person_mask
    if b is None:
        reels_wall(o, t, P, base)
        logo_top(o, t)   # her note: the SugarFit logo at the top of the purple wall when the name is said
        insta_pop(o, t)
        riya.panel(o, t, base)
        # (the ??? are drawn after the grey, so they keep their colour)
        # her note: the Riya pill is not needed
    if BW[0] <= t < BW[1] + .2:   # her note: only lightly grey; the captions and ??? keep their colour
        o = grey(np.clip(o, 0, 255).astype(np.uint8), .6 * clamp((t - BW[0]) / .15) * (1 - clamp((t - BW[1]) / .2))).astype(np.float32)
    if not 7.35 <= t < 8.9: caps13.draw(o, t)   # her note: SugarFit at the top only, not again at the bottom
    out = np.clip(o, 0, 255).astype(np.uint8)
    if b is None and Q0 <= t < Q1:
        oq = out.astype(np.float32); doodles(oq, t); out = np.clip(oq, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = leak(out, t - c, cor)
    out = edit.cam_transition(edit.transition(out, t), t, base)   # her note (23 Dec): every scene change has its transition (they were never applied in v14)
    for c in BLOOM: out = bloom(out, t - c)
    for c in WIPE: out = colour_wipe(out, t - c)
    return out

SFX = [('whoosh-short', 1.10, .35), ('whoosh-quick', 4.62, .35), 
       ('whoosh-quick', 7.42, .3), ('pop', 7.97, .3), ('whoosh-quick', 11.0, .25), ('pop-bubble', 11.27, .45),
       ('pop', 12.5, .35), ('impact-bass-1', 13.0, .25), ('whoosh', 14.15, .3), ('paper-slide', 14.50, .3)]   # the Riya photo panel slides in

def render(a, b, dst):
    vid = 'out/v14a-video.mp4'
    import os
    if os.environ.get('AUDIO_ONLY'): return mix_audio(a, b, vid, dst)
    rd = edit.src_frames('raw/couple-1080p.mp4', a)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    for i in range(int((b - a) * FPS)):
        fr = rd.stdout.read(W * H * 3)
        if len(fr) < W * H * 3: break
        wr.stdin.write(frame(np.frombuffer(fr, np.uint8).reshape(H, W, 3).copy(), a + i / FPS).tobytes())
        if i % 60 == 0: print(f'{a + i / FPS:.1f}s', flush=True)
    wr.stdin.close(); wr.wait(); rd.kill()
    mix_audio(a, b, vid, dst)

def mix_audio(a, b, vid, dst):
    import glob
    FX = glob.glob(__import__('os').path.expanduser('~/.claude/plugins/**/media-use/audio/assets/sfx'), recursive=True)[0]
    ins = ['-ss', str(a), '-t', str(b - a), '-i', 'raw/couple-1080p.mp4']
    fc = f"[1:a]volume={0 if __import__('os').environ.get('NOVOICE') else 1}[v0];"; mix = '[v0]'   # NOVOICE=1: effects only, her cleaned voice goes on later
    for j, (nm, tt, v) in enumerate(SFX, 1):
        p = f'sfx/{nm}.mp3'
        import os
        if not os.path.exists(p): p = f'{FX}/{nm}.mp3'
        ins += ['-i', p]; ms = int((tt - a) * 1000)
        fc += f'[{j + 1}]adelay={ms}|{ms},volume={v}[s{j}];'; mix += f'[s{j}]'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', vid] + ins + ['-filter_complex', f'{fc}{mix}amix=inputs={len(SFX) + 1}:normalize=0[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-ar', '44100', '-b:a', '192k', '-shortest', dst], check=True)
    print('wrote', dst)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [float(x) for x in sys.argv[2:]]; ims = []
        for t in ts:
            r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
            im = frame(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t); cv2.putText(im, str(t), (30, 80), 0, 2, (0, 0, 255), 4)
            ims.append(cv2.resize(im, (360, 640)))
        rows = [np.hstack(ims[i:i + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14a.jpg', np.vstack(rows))
    else: render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
