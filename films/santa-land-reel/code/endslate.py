"""End slate in the style of her reference (Hello December): a thin handwritten script word over a big bold serif word,
white letters, a Santa cap sitting on the first letter, gentle falling snow. Text: Airia Mall - Gurugram."""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = f'{HERE}/../fonts'
W, H = 1080, 1920
SS = 2   # draw at 2x, then shrink, for clean edges


def _font(name, size, wght=None):
    f = ImageFont.truetype(f'{FONTS}/{name}', size * SS)
    if wght: f.set_variation_by_axes([wght, 100, 72])
    return f


def _text(tx, font, fill=(255, 255, 255), stroke=0):
    bb = font.getbbox(tx); w, h = bb[2] - bb[0] + 40 * SS, bb[3] - bb[1] + 40 * SS
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((20 * SS - bb[0], 20 * SS - bb[1]), tx, font=font, fill=fill + (255,), stroke_width=stroke * SS, stroke_fill=fill + (255,))
    return im


def _cap(size):
    """A Santa cap: red body bending to one side, white fur band, white pom-pom (drawn, no image used)."""
    s = size * SS; im = Image.new('RGBA', (int(s * 1.25), int(s * 1.05)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # red body: a curved cone leaning right, its tip hanging down
    pts = []
    for k in range(41):
        u = k / 40; pts.append((s * (.12 + .5 * u + .45 * u ** 3), s * (.78 - .62 * math.sin(math.pi * u * .62) - .05 * u)))
    for k in range(41):
        u = 1 - k / 40; pts.append((s * (.95 * u + .05 + .18 * u ** 3 * 0), s * (.80 - .30 * math.sin(math.pi * u * .55))))
    d.polygon(pts, fill=(205, 28, 36, 255))
    # soft shading on the lower side
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).polygon(pts, fill=255)
    shade = Image.new('RGBA', im.size, (120, 8, 16, 0)); m = np.zeros((im.size[1], im.size[0]), np.uint8)
    yy = np.linspace(0, 1, im.size[1])[:, None]; m[:] = (np.clip((yy - .35) * 1.6, 0, 1) * 150).astype(np.uint8)
    m = np.minimum(m, np.asarray(sh)); shade.putalpha(Image.fromarray(m)); im = Image.alpha_composite(im, shade); d = ImageDraw.Draw(im)
    # fur band
    d.rounded_rectangle((s * .02, s * .68, s * 1.02, s * .92), radius=int(s * .12), fill=(250, 250, 248, 255))
    d.rounded_rectangle((s * .02, s * .80, s * 1.02, s * .92), radius=int(s * .12), fill=(226, 228, 232, 255))
    # pom-pom at the tip
    tx, ty = pts[40]; r = s * .13
    d.ellipse((tx - r, ty - r * .6, tx + r, ty + r * 1.4), fill=(250, 250, 248, 255))
    return im


def _np(im):
    im = im.resize((im.size[0] // SS, im.size[1] // SS), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255
    return a[:, :, 2::-1] * 255, a[:, :, 3:]


_L = None
CAPX, CAPY = 122, 82
def _layout():
    global _L
    if _L: return _L
    script = _np(_text('Airia Mall', _font('Sacramento-Regular.ttf', 180), stroke=3))
    bold = _np(_text('Gurugram', _font('Merriweather-VF.ttf', 96, wght=900)))
    small = _np(_text('Tickets live on BookMyShow & District', _font('GoogleSans-700.ttf', 42)))
    cap = _np(_cap(150))
    _L = dict(script=script, bold=bold, small=small, cap=cap); return _L


def _paste(fr, c, a, x, y, alpha=1.0, scale=1.0, ang=0.0, shadow=True):
    h, w = a.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale); M[0, 2] += x - w / 2; M[1, 2] += y - h / 2
    cc = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_CUBIC); aa = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)[:, :, None] * alpha
    if shadow:                                      # soft letter shadow only (her rule: no box or patch behind text)
        s_ = cv2.GaussianBlur(np.roll(np.roll(aa[:, :, 0], 6, 0), 3, 1), (0, 0), 8)[:, :, None] * .7
        fr = fr * (1 - s_)
    return fr * (1 - aa) + cc * aa


_rng = np.random.default_rng(31)
_SNOW = np.stack([_rng.random(140) * W, _rng.random(140) * H, 2 + _rng.random(140) * 5, 40 + _rng.random(140) * 90, _rng.random(140) * 6.28], 1)


def slate(fr, dt):
    e = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
    back = lambda x: (lambda u: 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2)(min(max(x, 0), 1))   # small overshoot
    L = _layout(); cy = 900
    # gentle snow over the whole frame
    sn = np.zeros((H, W), np.float32)
    for x0, y0, r, v, ph in _SNOW:
        y = (y0 + v * dt) % H; x = x0 + 18 * math.sin(ph + dt * 1.3)
        cv2.circle(sn, (int(x), int(y)), int(r), .85, -1, cv2.LINE_AA)
    sn = cv2.GaussianBlur(sn, (0, 0), 1.2)[:, :, None] * min(1, dt / .4)
    fr = fr * (1 - sn) + 255 * sn
    # bold word pops in, then the script writes over it, then the cap drops onto the G, then the small line
    u = back((dt - .15) / .45); al = e((dt - .15) / .25)
    # her note: Airia Mall big, Gurugram small; the cap sits on the A of Airia
    sx, sy = 510, cy - 40
    fr = _paste(fr, *L['script'], sx, sy, al, .85 + .15 * u)
    a2 = e((dt - .45) / .4); fr = _paste(fr, *L['bold'], 540, cy + 120 + 30 * (1 - a2), a2)
    sw = L['script'][1].shape[1]; gx = sx - sw / 2 + CAPX; gy = sy - CAPY
    dc = (dt - .8) / .5; a3 = e(dc * 2)
    fr = _paste(fr, *L['cap'], gx, gy - 160 * (1 - back(dc)), a3, 1.0, 14 - 6 * e(dc))
    a4 = e((dt - 1.15) / .4); fr = _paste(fr, *L['small'], 540, cy + 225 + 20 * (1 - a4), a4)
    return fr
