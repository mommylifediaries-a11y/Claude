"""Glass, mirror and floating ideas for the award and 2027 moments (round 2).
Built in code after the HyperFrames registry blocks liquid-glass-widgets, drift-hold, camera-rig-depth-stack,
yt-vertical-fill (mirror), number-wheel and caption-parallax-layers. Writes out/glass-*.jpg and glass-ideas-sheet.jpg."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import ideas
from ideas import grab, person_mask, caption, spaced, put, F_SERIF, F_THIN, F_TALL, F_SANS_M, F_HINDI
from gfx import W, H, paste, flat, project, rounded, text_rgba
import gfx

PLUM = (70, 22, 78)            # RGB, dark text on light glass
AWARD = cv2.imread('raw/award-photo.jpg').astype(np.float32)

def canvas(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def to_np(im):
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3] / 255
def font(f, s): return ImageFont.truetype(f, s)

def photo_into(im, x, y, w, h, r):
    p = cv2.resize(AWARD, (w, h), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.uint8)
    m = Image.fromarray((rounded(w, h, r) * 255).astype(np.uint8))
    im.paste(Image.fromarray(p), (x, y), m)

def glass(out, w, h, M, dark=False, r=None, shadow=.45, blur=.03):
    """frosted glass panel: the picture behind it blurred and tinted, a soft sheen and a bright rim"""
    r = r or int(min(w, h) * .14)
    shape = rounded(w, h, r)
    sw = cv2.warpPerspective(shape, M, (W, H))
    if shadow:
        sh = cv2.GaussianBlur(np.roll(sw, int(W * .014), 0), (0, 0), W * .022) * shadow
        out *= (1 - sh)[..., None]
    bl = cv2.GaussianBlur(out, (0, 0), W * blur)
    tint, ta = (np.float32([34, 14, 30]), .58) if dark else (np.float32([252, 248, 250]), .42)
    out[:] = out * (1 - sw[..., None]) + (bl * (1 - ta) + tint * ta) * sw[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sheen = np.clip(1 - (xx / w * .55 + yy / h * .95), 0, 1) ** 2 * (.16 if dark else .25)
    rim = np.clip(shape - cv2.erode(shape, np.ones((3, 3), np.uint8), iterations=2), 0, 1)
    paste(out, np.full((h, w, 3), 255, np.float32), np.clip(shape * sheen + rim * (.5 if dark else .8), 0, 1), M)

def dark_bg(img, k=.42):
    return cv2.GaussianBlur(img.astype(np.float32), (0, 0), 26) * k

# G1: a frosted glass slide floats on the wall above their heads: the real photo and the award name in dark text
def G1():
    o = grab(42.0).astype(np.float32)
    w, h = int(W * .76), int(H * .15)
    M = project(w, h, W * .45, H * .218, rx=5, ry=-11, rz=-1.5)
    glass(o, w, h, M)
    im = canvas(w, h); d = ImageDraw.Draw(im); pad = int(h * .09)
    ph, pw = h - 2 * pad, int((h - 2 * pad) * 1.5)
    photo_into(im, pad, pad, pw, ph, int(h * .08))
    x = pad * 2 + pw; cy = h / 2
    d.text((x, cy - h * .30), 'TIMES NETWORK', font=font(gfx.F_SANS, int(h * .075)), fill=PLUM + (255,), anchor='lm')
    d.text((x - 2, cy - h * .07), 'HealthVerse', font=font(F_SERIF, int(h * .22)), fill=PLUM + (255,), anchor='lm')
    d.text((x, cy + h * .14), 'Awards 2026', font=font(F_SERIF, int(h * .14)), fill=PLUM + (255,), anchor='lm')
    d.text((x, cy + h * .32), 'Presented by JP Nadda', font=font(F_SANS_M, int(h * .085)), fill=(110, 70, 115, 255), anchor='lm')
    c, a = to_np(im); paste(o, c, a, M)
    caption(o, 'Plus, they were awarded'); return o

def mirrored(c, a, gap, k=.32):
    """the card with its mirror image under it, fading out (a glass floor)"""
    h = a.shape[0]; rh = int(h * .55)
    rc, ra = c[::-1][:rh], a[::-1][:rh] * np.linspace(k, 0, rh)[:, None]
    rc = cv2.GaussianBlur(rc, (0, 0), 3)
    C = np.zeros((h + gap + rh, a.shape[1], 3), np.float32); A = np.zeros(C.shape[:2], np.float32)
    C[:h], A[:h] = c, a; C[h + gap:], A[h + gap:] = rc, ra
    return C, A

# G2: mirror: the shot goes soft and dark, the award photo floats turned in 3D over its own reflection
def G2():
    img = grab(42.0); o = dark_bg(img)
    w = int(W * .68); h = int(w / 1.5); b = int(W * .012)
    im = canvas(w + 2 * b, h + 2 * b); ImageDraw.Draw(im).rounded_rectangle((0, 0, w + 2 * b - 1, h + 2 * b - 1), int(W * .03), fill=(255, 255, 255, 235))
    photo_into(im, b, b, w, h, int(W * .022)); c, a = to_np(im)
    C, A = mirrored(c, a, int(W * .02))
    M = project(C.shape[1], C.shape[0], W * .45, H * .375, rx=4, ry=16, rz=0, anchor=(.5, a.shape[0] / C.shape[0] / 2))
    paste(o, C, A, M, shadow=.0)
    put(o, *spaced('TIMES NETWORK', gfx.F_SANS, int(W * .03), int(W * .012)), W * .45, H * .14)
    put(o, *text_rgba('HealthVerse Awards 2026', F_SERIF, int(W * .068)), W * .45, H * .178)
    put(o, *spaced('PRESENTED BY JP NADDA', F_SANS_M, int(W * .026), int(W * .008)), W * .45, H * .665)
    caption(o, 'Plus, they were awarded'); return o

# G3: transparent slides in depth: the photo at the back, a clear glass slide with the name, a smoked one with the minister
def G3():
    img = grab(42.0); o = dark_bg(img, .5)
    w = int(W * .62); h = int(w / 1.5)
    im = canvas(w, h); photo_into(im, 0, 0, w, h, int(W * .025)); c, a = to_np(im)
    paste(o, c, a, project(w, h, W * .36, H * .27, ry=18, rz=-3, sc=.95), shadow=.5)
    w2, h2 = int(W * .62), int(H * .13)
    M2 = project(w2, h2, W * .5, H * .405, ry=-14, rz=1.5)
    glass(o, w2, h2, M2)
    im = canvas(w2, h2); d = ImageDraw.Draw(im)
    d.text((w2 * .08, h2 * .27), 'TIMES NETWORK', font=font(gfx.F_SANS, int(h2 * .1)), fill=PLUM + (255,), anchor='lm')
    d.text((w2 * .075, h2 * .55), 'HealthVerse Awards', font=font(F_SERIF, int(h2 * .23)), fill=PLUM + (255,), anchor='lm')
    d.text((w2 * .08, h2 * .80), '2026', font=font(F_SERIF, int(h2 * .16)), fill=(120, 70, 125, 255), anchor='lm')
    paste(o, *to_np(im), M2)
    w3, h3 = int(W * .5), int(H * .07)
    M3 = project(w3, h3, W * .4, H * .515, ry=12, rz=-1)
    glass(o, w3, h3, M3, dark=True)
    im = canvas(w3, h3); d = ImageDraw.Draw(im)
    d.text((w3 / 2, h3 * .36), 'PRESENTED BY', font=font(F_SANS_M, int(h3 * .18)), fill=(225, 205, 230, 255), anchor='mm')
    d.text((w3 / 2, h3 * .66), 'Union Minister JP Nadda', font=font(gfx.F_SANS, int(h3 * .25)), fill=(255, 255, 255, 255), anchor='mm')
    paste(o, *to_np(im), M3)
    caption(o, 'Plus, they were awarded'); return o

# G4: a smoked glass pill on the wall; the last digit rolls 6 -> 7 like a counter
def G4():
    o = grab(84.6).astype(np.float32)
    w, h = int(W * .58), int(H * .115)
    M = project(w, h, W * .44, H * .215, rx=6, ry=-8)
    glass(o, w, h, M, dark=True, r=int(h * .3))
    size = int(h * .56)
    im = canvas(w, h); d = ImageDraw.Draw(im); f = font(F_THIN, size)
    tw = d.textlength('2027', font=f); x0 = w / 2 - tw / 2; y = h * .42
    d.text((x0, y), '202', font=f, fill=(255, 255, 255, 255), anchor='lm')
    xd = x0 + d.textlength('202', font=f)
    roll = canvas(w, h); dr = ImageDraw.Draw(roll)
    dr.text((xd, y), '7', font=f, fill=(255, 255, 255, 255), anchor='lm')
    dr.text((xd, y - size * 1.05), '6', font=f, fill=(255, 255, 255, 110), anchor='lm')
    rc, ra = to_np(roll); ra = cv2.blur(ra, (1, 9)) * .5 + ra * .5
    win = np.zeros_like(ra); win[int(y - size * .62):int(y + size * .62)] = 1; ra *= win
    c, a = to_np(im); a2 = np.maximum(a, ra); c = np.where(ra[..., None] > a[..., None], rc, c)
    paste(o, c, a2, M)
    im = canvas(w, h); ImageDraw.Draw(im).text((w / 2, h * .82), 'N E W   Y E A R  ·  N E W   M E', font=font(F_SANS_M, int(h * .11)), fill=(235, 222, 240, 255), anchor='mm')
    paste(o, *to_np(im), M)
    caption(o, '2027 resolution decided.'); return o

# G5: transparent slides swap: the 2026 slide slides away soft and small, the 2027 slide floats in front
def G5():
    o = grab(84.6).astype(np.float32)
    w, h = int(W * .44), int(H * .12)
    for txt, cx, cy, ry, sc, vis, dark in [('2026', W * .25, H * .2, 34, .78, .55, False), ('2027', W * .54, H * .215, -10, 1., 1., False)]:
        M = project(w, h, cx, cy, rx=5, ry=ry, sc=sc)
        before = o.copy(); glass(o, w, h, M, dark=dark)
        im = canvas(w, h); d = ImageDraw.Draw(im)
        d.text((w / 2, h * .43), txt, font=font(F_SERIF, int(h * .5)), fill=PLUM + (255,), anchor='mm')
        if txt == '2027': d.text((w / 2, h * .8), 'New Year, New Me', font=font(F_SANS_M, int(h * .12)), fill=(120, 70, 125, 255), anchor='mm')
        paste(o, *to_np(im), M)
        if vis < 1: o[:] = cv2.GaussianBlur(o, (0, 0), 2.5) * vis + before * (1 - vis)
    caption(o, '2027 resolution decided.'); return o

# G6: 2027 in smoked glass letters on the wall, behind their heads; the wall shows through, soft
def G6():
    img = grab(84.6); o = img.astype(np.float32); m = person_mask(img)
    _, ta = text_rgba('2027', F_TALL, int(W * .5)); sc = W * .62 / ta.shape[1]
    tw, th = int(ta.shape[1] * sc), int(ta.shape[0] * sc); ta = cv2.resize(ta, (tw, th))
    full = np.zeros((H, W), np.float32); x0, y0 = int(W * .45 - tw / 2), int(H * .245 - th / 2)
    full[y0:y0 + th, x0:x0 + tw] = ta
    layer = o.copy()
    sh = cv2.GaussianBlur(np.roll(full, int(W * .012), 0), (0, 0), W * .016) * .5
    layer *= (1 - sh)[..., None]
    bl = cv2.GaussianBlur(layer, (0, 0), W * .02)
    glassc = bl * .38 + np.float32([60, 22, 70]) * .62
    layer = layer * (1 - full[..., None]) + glassc * full[..., None]
    rim = np.clip(full - cv2.erode(full, np.ones((3, 3), np.uint8), iterations=2), 0, 1)
    yy = np.linspace(1, .35, H)[:, None]
    layer = layer * (1 - rim[..., None] * .7) + 255 * rim[..., None] * .7 * yy[..., None]
    o = layer * (1 - m) + o * m
    pw, ph = int(W * .4), int(H * .034)
    M = project(pw, ph, W * .45, H * .145)
    glass(o, pw, ph, M, dark=True, r=ph // 2, shadow=.3)
    im = canvas(pw, ph); ImageDraw.Draw(im).text((pw / 2, ph / 2), 'N E W   Y E A R ,  N E W   M E', font=font(F_SANS_M, int(ph * .42)), fill=(255, 255, 255, 255), anchor='mm')
    paste(o, *to_np(im), M)
    caption(o, '2027 resolution decided.'); return o

def main():
    items = [('G1', G1, 'G1  तैरती काँच की स्लाइड'), ('G2', G2, 'G2  मिरर, नीचे परछाईं'), ('G3', G3, 'G3  पारदर्शी स्लाइड्स, आगे-पीछे'),
             ('G4', G4, 'G4  काँच की पट्टी, अंक घूमे'), ('G5', G5, 'G5  काँच की स्लाइड बदले'), ('G6', G6, 'G6  काँच के अंक, सिर के पीछे')]
    tiles = []
    for k, fn, label in items:
        o = np.clip(fn(), 0, 255).astype(np.uint8); cv2.imwrite(f'out/glass-{k}.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 88])
        t = cv2.resize(o, (540, 960), interpolation=cv2.INTER_AREA)
        lab = Image.new('RGB', (540, 90), 'white'); ImageDraw.Draw(lab).text((270, 45), label, font=font(F_HINDI, 40), fill=(20, 20, 20), anchor='mm')
        tiles.append(np.vstack([t, np.asarray(lab)[..., ::-1]]))
    gap = np.full((1050, 18, 3), 255, np.uint8)
    row = lambda ts: np.hstack([ts[0], gap, ts[1], gap, ts[2]])
    head = Image.new('RGB', (1656, 110), 'white')
    ImageDraw.Draw(head).text((828, 55), 'अवॉर्ड के लिए: G1, G2, G3      2027 के लिए: G4, G5, G6', font=font(F_HINDI, 52), fill=(20, 20, 20), anchor='mm')
    sheet = np.vstack([np.asarray(head)[..., ::-1], row(tiles[:3]), np.full((30, 1656, 3), 255, np.uint8), row(tiles[3:])])
    cv2.imwrite('glass-ideas-sheet.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 85]); print('ok')

if __name__ == '__main__': main()
