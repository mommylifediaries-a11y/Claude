"""six transitions from her reference reels (r17, r18, r19), built in code (22 Dec).
Each works on the finished frame stream around a cut c: apply(kind, img, d, st) with d = t - c.
st is a dict the caller keeps for the cut (holds the last frame before it)."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
LP = (235, 110, 150)     # light purple, BGR
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def easeOut(k): k = clamp(k); return 1 - (1 - k) ** 3
def easeIn(k): k = clamp(k); return k ** 3

def zoom(img, z, cx=W / 2, cy=H / 2, dx=0.):
    M = np.float32([[z, 0, cx - z * cx + dx], [0, z, cy - z * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def radial(img, amt, n=7):
    """zoom blur: average of copies scaled a little more each time"""
    if amt < .003: return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n): acc += zoom(img, 1 + amt * i / (n - 1)).astype(np.float32)
    return acc / n

_WORD = {}
def word_img(text, hgt):
    if (text, hgt) not in _WORD:
        f = ImageFont.truetype('fonts/Anton-Regular.ttf', int(hgt * 1.25))
        d = ImageDraw.Draw(Image.new('L', (1, 1))); l, t_, r, b = d.textbbox((0, 0), text, font=f)
        im = Image.new('L', (r - l + 40, b - t_ + 40)); ImageDraw.Draw(im).text((20 - l, 20 - t_), text, font=f, fill=255)
        a = np.asarray(im).astype(np.float32) / 255
        _WORD[(text, hgt)] = cv2.resize(a, (int(a.shape[1] * hgt / a.shape[0]), int(hgt)))
    return _WORD[(text, hgt)]

def phone_mask(w, h):
    m = np.zeros((h, w), np.float32); r = int(w * .13)
    cv2.rectangle(m, (r, 0), (w - r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h - r), 1, -1)
    for x, y in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]: cv2.circle(m, (x, y), r, 1, -1)
    return m

def apply(kind, img, d, st, word='SERIOUSLY?', spot=(.42, .32)):
    """img: uint8 frame at time c + d. returns uint8"""
    if d < 0: st['last'] = img
    if kind == 'punch':                      # 1: hard cut, next shot lands 10% in and settles in 6 frames
        if 0 <= d < .2: img = zoom(img, 1 + .10 * (1 - easeOut(d / .2)))
    elif kind == 'whip':                     # 2: fast whip, 2 frames out + 2 frames in
        if -.07 <= d < .07:
            k = (d + .07) / .14; sg = -1 if d < 0 else 1
            off = (k * W * .6) if d < 0 else (-(1 - k) * W * .6)
            img = np.roll(img, int(off), axis=1); L = int(W * .22) * 2 + 1
            img = cv2.blur(img, (L, 1))
    elif kind == 'zoomblur':                 # 3: push into the cut with zoom blur, 3 frames each side
        if -.1 <= d < 0: k = (d + .1) / .1; img = radial(zoom(img, 1 + .25 * easeIn(k)), .22 * k).astype(np.uint8)
        elif 0 <= d < .13: k = 1 - d / .13; img = radial(zoom(img, 1 + .2 * k), .2 * k).astype(np.uint8)
    elif kind == 'word':                     # 4: a huge purple word flies across and wipes to the next shot
        if -.25 <= d < .25:
            a = word_img(word, H * 1.05); k = (d + .25) / .5
            x = int(W - (a.shape[1] + W) * k); y = int(H / 2 - a.shape[0] / 2)
            lay = np.zeros((H, W), np.float32); x0, x1 = max(0, x), min(W, x + a.shape[1]); y0, y1 = max(0, y), min(H, y + a.shape[0])
            if x1 > x0: lay[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]
            lay = cv2.blur(lay, (int(W * .12) * 2 + 1, 1))
            col = np.zeros((H, W, 3), np.float32) + LP; shade = np.linspace(1.08, .82, H)[:, None, None]
            img = (img * (1 - lay[..., None]) + np.clip(col * shade, 0, 255) * lay[..., None]).astype(np.uint8)
    elif kind == 'phone':                    # 5: the next shot comes in on a phone screen and pushes to full
        if 0 <= d < .4 and 'last' in st:
            k = easeOut(d / .4); bg = st['last']
            w = int(W * (.42 + .58 * k)); h = int(H * (.42 + .58 * k))
            cx = W * (.62 - .12 * k); cy = H * (.6 - .1 * k)
            scr = cv2.resize(img, (w, h)); m = phone_mask(w, h) if k < .98 else np.ones((h, w), np.float32)
            bz = int(W * .018 * (1 - k)) + 1
            out = cv2.GaussianBlur(bg, (0, 0), 1 + 10 * k).astype(np.float32) * (1 - .25 * k)
            x0, y0 = int(cx - w / 2), int(cy - h / 2)
            def put(src, msk, x0, y0):
                hh, ww = msk.shape; X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + ww), min(H, y0 + hh)
                sub = msk[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None]
                out[Y0:Y1, X0:X1] = out[Y0:Y1, X0:X1] * (1 - sub) + src[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * sub
            frame = np.zeros((h + 2 * bz, w + 2 * bz, 3), np.float32) + (238, 228, 245)
            put(frame, phone_mask(w + 2 * bz, h + 2 * bz), x0 - bz, y0 - bz)
            put(scr.astype(np.float32), m, x0, y0)
            img = out.astype(np.uint8)
    elif kind == 'spot':                     # 6: lights down - a soft spotlight on the face that opens up
        if 0 <= d < .7:
            k = easeOut(d / .7); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r = W * (.32 + 1.1 * k); dist = np.hypot(xx - W * spot[0], (yy - H * spot[1]) * .8)
            light = np.clip(1 - (dist - r * .55) / (r * .45), 0, 1)
            lvl = .18 + .82 * (light * (1 - .3 * (1 - k)) + k * k * (1 - light))
            img = (img * np.clip(lvl, 0, 1)[..., None]).astype(np.uint8)
    return img

# ---------------- cut-out 3D transitions (her ask, 22 Dec: "I move away in 3D and the next one comes") ----------------
import gfx
BGC = (246, 236, 250)        # very light lavender behind the 3D moves
def easeIO(k): k = clamp(k); return 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2

def _P(out, img, M, vis=1., shadow=.35, a=None):
    rgb = img.astype(np.float32); a = np.ones(img.shape[:2], np.float32) if a is None else a
    gfx.paste(out, rgb, a, M, vis, shadow=shadow)

def apply3d(kind, img, d, st, mask_fn, dur=.35):
    """img: the frame at c + d (uint8). Before the cut nothing changes; after it the last frame before the cut is animated away."""
    if d < 0: st['last'] = img; return img
    if d >= dur or 'last' not in st: return img
    A = st['last']; k = d / dur; e = easeIO(k)
    if kind in ('cutfly', 'cutfall', 'cutpop') and 'm' not in st:
        st['m'] = cv2.GaussianBlur(mask_fn(A).astype(np.float32), (0, 0), 1.5)
    out = np.zeros((H, W, 3), np.float32) + BGC
    if kind == 'flip':                       # C1 the whole screen turns over like a card; the next shot is on its back
        if k < .5: _P(out, A, gfx.project(W, H, W / 2, H / 2, ry=-88 * easeIn(k * 2), sc=1 - .12 * math.sin(math.pi * k)))
        else: _P(out, img, gfx.project(W, H, W / 2, H / 2, ry=88 * (1 - easeOut((k - .5) * 2)), sc=1 - .12 * math.sin(math.pi * k)))
    elif kind == 'cube':                     # C2 the screen turns like a cube to the next face
        x = W * (1 - e)
        _P(out, img, gfx.project(W, H, x, H / 2, ry=-85 * (1 - e), anchor=(0, .5), sc=.96 + .04 * abs(2 * e - 1)), shadow=0)
        _P(out, A, gfx.project(W, H, x, H / 2, ry=85 * e, anchor=(1, .5), sc=.96 + .04 * abs(2 * e - 1)), shadow=0)
    elif kind == 'doors':                    # C3 the shot splits in the middle and opens like two doors
        out[:] = zoom(img, 1.08 - .08 * e)
        hw = W // 2; L, R = A[:, :hw], A[:, hw:]
        _P(out, L, gfx.project(hw, H, 0, H / 2, ry=-100 * e, anchor=(0, .5)), shadow=.4)
        _P(out, R, gfx.project(W - hw, H, W, H / 2, ry=100 * e, anchor=(1, .5)), shadow=.4)
    elif kind == 'cutfly':                   # C4 cut-out: the people lift off the frame and fly out sideways in 3D, the next shot is behind
        out[:] = zoom(img, 1.06 - .06 * e)
        M = gfx.project(W, H, W / 2 - W * 1.25 * easeIn(k), H / 2, ry=-55 * easeIn(k), rz=-6 * e, sc=1 + .08 * math.sin(math.pi * min(1, k * 1.6)))
        L = int(W * .06 * k) * 2 + 1   # motion blur as it flies
        _P(out, cv2.blur(A, (L, 1)), M, shadow=.5, a=cv2.blur(st['m'], (L, 1)))
    elif kind == 'cutfall':                  # C5 cut-out: the people tip back like a cardboard stand-up and fall flat
        out[:] = zoom(img, 1.06 - .06 * e)
        M = gfx.project(W, H, W / 2, H, rx=-86 * easeIn(k), anchor=(.5, 1))
        _P(out, A, M, shadow=.45, a=st['m'])
    elif kind == 'cutpop':                   # C6 cut-out: the people pop forward off the old room, the room changes behind, then they slide off
        out[:] = img
        if k < .55: M = gfx.project(W, H, W / 2, H / 2, sc=1 + .1 * easeOut(k / .55))
        else: kk = (k - .55) / .45; M = gfx.project(W, H, W / 2 + W * 1.2 * easeIn(kk), H / 2, ry=40 * easeIn(kk), sc=1.1)
        _P(out, A, M, shadow=.55, a=st['m'])
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------- camera-move transitions (her ask, 22 Dec) ----------------
def rot(img, ang, z=1.):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, z)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def clean_bg(img, m):
    """the room with the people painted out (so a zoomed or moved room shows no second copy of them)"""
    q = 4; sm = cv2.resize(img, (W // q, H // q)); mm = cv2.resize((m > .2).astype(np.uint8) * 255, (W // q, H // q))
    mm = cv2.dilate(mm, np.ones((15, 15), np.uint8)); fill = cv2.inpaint(sm, mm, 9, cv2.INPAINT_TELEA)
    fill = cv2.GaussianBlur(cv2.resize(fill, (W, H)), (0, 0), 6)
    md = cv2.GaussianBlur(cv2.resize(mm, (W, H)).astype(np.float32) / 255, (0, 0), 8)[..., None]
    return (img * (1 - md) + fill * md).astype(np.uint8)

def applycam(kind, img, d, st, mask_fn):
    """camera moves across the cut c (d = t - c); frames before the cut are the old shot, after it the new one"""
    if d < 0: st['last'] = img
    f = img
    if kind == 'roll' and -.15 <= d < .15:          # M1 the camera rolls (spins) through the cut
        k = (d + .15) / .3; ang = (-60 * easeIn(k * 2)) if d < 0 else (60 * (1 - easeOut((k - .5) * 2)))
        z = 1.5; acc = np.zeros(img.shape, np.float32)
        for i in range(6): acc += rot(img, ang + (i - 2.5) * 3 * (1 - abs(2 * k - 1) * .5), z).astype(np.float32)
        f = (acc / 6).astype(np.uint8)
    elif kind == 'tilt' and -.08 <= d < .08:        # M2 the camera whips up (vertical whip)
        k = (d + .08) / .16
        off = (-k * H * .5) if d < 0 else ((1 - k) * H * .5)
        f = cv2.blur(np.roll(img, int(off), axis=0), (1, int(H * .2) * 2 + 1))
    elif kind == 'vertigo' and -.5 <= d < 0:        # M3 dolly zoom: the room rushes in behind her, she stays the same
        k = easeIn((d + .5) / .5); m = cv2.GaussianBlur(mask_fn(img).astype(np.float32), (0, 0), 2)[..., None]
        bg = zoom(clean_bg(img, m[..., 0]), 1 + .9 * k); f = (img * m + bg * (1 - m)).astype(np.uint8)
    elif kind == 'parallax' and -.35 <= d < .3:     # M4 the camera arcs round: people and room move at different speeds
        m = cv2.GaussianBlur(mask_fn(img).astype(np.float32), (0, 0), 2)[..., None]
        if d < 0: k = easeIn((d + .35) / .35); fx, bx, fz = -W * .2 * k, W * .35 * k, 1 + .08 * k
        else: k = 1 - easeOut(d / .3); fx, bx, fz = W * .2 * k, -W * .35 * k, 1 + .08 * k
        L = int(W * .04 * k) * 2 + 1
        bg = cv2.blur(zoom(clean_bg(img, m[..., 0]), 1.12, dx=bx), (L, 1)); fg = zoom(img, fz, dx=fx); fm = zoom((m * 255).astype(np.uint8), fz, dx=fx)
        fm = (fm.astype(np.float32) / 255)[..., None] if fm.ndim == 3 else (fm.astype(np.float32) / 255)[..., None]
        f = (fg * fm + bg * (1 - fm)).astype(np.uint8)
    elif kind == 'lean' and -.4 <= d < .2:          # M5 the camera leans in on her and tilts, the next shot carries on the lean
        if d < 0: k = easeIn((d + .4) / .4); f = rot(img, -5 * k, 1 + .3 * k)
        else: k = 1 - easeOut(d / .2); f = rot(img, 5 * k, 1 + .15 * k)
        if abs(d) < .1: f = cv2.blur(f, (1, 1 + int(30 * (1 - abs(d) / .1)) * 2))
    elif kind == 'truck' and 0 <= d < .3 and 'last' in st:   # M6 the camera slides sideways: old shot goes out left as the new one comes in
        k = easeIO(d / .3); x = int(W * k); A = st['last']
        f = np.empty_like(img); f[:, :W - x] = A[:, x:]; f[:, W - x:] = img[:, :x]
        L = int(W * .1 * math.sin(math.pi * k)) * 2 + 1
        if L > 2: f = cv2.blur(f, (L, 1))
    return f
