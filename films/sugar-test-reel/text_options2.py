"""Text options from her reference reel (Backdrop Word 'moody', Spotlight 'CLAUDIT'): a big word just behind her head.
Builds text-options-2.jpg: each style on the '1 LAKH+' shot (34.6 s) and the '24/7' shot (75.5 s)."""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit
W, H = edit.W, edit.H
SERIF_I, DIDONE = 'fonts/InstrumentSerif-Italic.ttf', 'fonts/PlayfairDisplay.ttf'
LP, LAV, WHITE = (150, 110, 235), (205, 188, 255), (255, 255, 255)

def base(t):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return edit.push(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t)

def word_img(text, path, size, weight=None, squeeze=1.):
    fo = ImageFont.truetype(path, int(size))
    if weight: fo.set_variation_by_axes([weight])
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=fo)
    m = Image.new('L', (x1 - x0 + 40, y1 - y0 + 40)); ImageDraw.Draw(m).text((20 - x0, 20 - y0), text, font=fo, fill=255)
    if squeeze != 1: m = m.resize((int(m.width * squeeze), m.height), Image.LANCZOS)   # narrower letters = taller look
    return m

def fit(text, path, maxw, weight=None, squeeze=1.):
    size = 900
    while True:
        m = word_img(text, path, size, weight, squeeze)
        if m.width - 40 * squeeze <= maxw: return m
        size *= .94

def colour(mask, top, bottom=None, horiz=False):
    w, h = mask.size; arr = np.zeros((h, w, 4), np.uint8); bottom = bottom or top
    k = np.linspace(0, 1, w)[None, :, None] if horiz else np.linspace(0, 1, h)[:, None, None]
    arr[..., :3] = (np.float32(top) * (1 - k) + np.float32(bottom) * k).astype(np.uint8); arr[..., 3] = np.asarray(mask)
    return Image.fromarray(arr, 'RGBA')

def glow(im, col, r, a=.6):
    g = Image.new('RGBA', im.size, col + (0,)); g.putalpha(im.split()[3].point(lambda v: int(v * a)))
    return g.filter(ImageFilter.GaussianBlur(r))

def layer(style, text, base_y):
    """returns rgb (BGR float), alpha (h,w,1), dim (spotlight factor or None); base_y = where the word's bottom sits"""
    im = Image.new('RGBA', (W, H)); dim = None
    if style == 1:   # R1 'moody': huge serif italic, white, bleeding off the edges
        m = fit(text, SERIF_I, W * 1.15); w = colour(m, WHITE)
        sh = Image.new('RGBA', w.size, (60, 40, 90, 0)); sh.putalpha(m.point(lambda v: v * 70 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(14))
        x, y = int(W / 2 - w.width / 2), int(base_y - w.height + 20); im.alpha_composite(sh, (x, y + 8)); im.alpha_composite(w, (x, y))
    elif style == 2:  # R2 the same serif italic in light purple
        m = fit(text, SERIF_I, W * 1.15); w = colour(m, LP)
        x, y = int(W / 2 - w.width / 2), int(base_y - w.height + 20); im.alpha_composite(w, (x, y))
    elif style in (3, 4):  # R3 'CLAUDIT': tall narrow didone, lavender to purple, soft glow; R4 the same with the room dimmed round her
        m = fit(text, DIDONE, W * .92, 500, .7); w = colour(m, LAV, LP, horiz=True)
        x, y = int(W / 2 - w.width / 2), int(base_y - w.height + 20)
        im.alpha_composite(glow(w, LP, 22), (x, y)); im.alpha_composite(w, (x, y))
        if style == 4:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = ((xx - W * .52) / (W * .55)) ** 2 + ((yy - H * .4) / (H * .5)) ** 2
            dim = .35 + .65 * np.clip(1 - d, 0, 1) ** 1.2
    elif style == 5:  # R5 tall didone, solid light purple, bold
        m = fit(text, DIDONE, W * .92, 800, .72); w = colour(m, LP)
        x, y = int(W / 2 - w.width / 2), int(base_y - w.height + 20); im.alpha_composite(w, (x, y))
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255, dim

SHOTS = [(34.6, '1 LAKH+', .215), (75.5, '24/7', .245)]
NAMES = ['R1  serif, white', 'R2  serif, purple', 'R3  tall, glow', 'R4  tall + spotlight', 'R5  tall, solid']
if __name__ == '__main__':
    cols = []
    for s in range(1, 6):
        cells = []
        for t, text, by in SHOTS:
            b = base(t); m = edit.person_mask(b); rgb, a, dim = layer(s, text, H * by)
            o = b.astype(np.float32)
            if dim is not None: o = o * (dim[..., None] * (1 - m) + m)
            lay = o * (1 - a) + rgb * a; o = lay * (1 - m) + o * m
            cells.append(cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (360, 640)))
        bar = np.full((60, 360, 3), 255, np.uint8); cv2.putText(bar, NAMES[s - 1], (12, 42), cv2.FONT_HERSHEY_SIMPLEX, .85, (120, 60, 90), 2, cv2.LINE_AA)
        cols.append(np.vstack([bar] + cells))
    cv2.imwrite('text-options-2.jpg', np.hstack(cols), [cv2.IMWRITE_JPEG_QUALITY, 88])
