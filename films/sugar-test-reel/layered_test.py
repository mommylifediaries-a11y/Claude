"""her reference (Giant captions): one huge bold word behind the head + a serif word in front of the body"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit, text_options2 as T
W, H = edit.W, edit.H
BOLD, SERIF = 'fonts/ArchivoBlack-Regular.ttf', 'fonts/InstrumentSerif-Italic.ttf'
LP = (150, 110, 235)
def word(text, font, maxw, col, size=600, sq=1.):
    maxw = maxw / sq
    fo = ImageFont.truetype(font, size)
    while ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=fo) > maxw: size = int(size * .95); fo = ImageFont.truetype(font, size)
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=fo)
    im = Image.new('RGBA', (x1 - x0 + 60, y1 - y0 + 60)); ImageDraw.Draw(im).text((30 - x0, 30 - y0), text, font=fo, fill=col + (255,))
    return im.resize((int(im.width * sq), im.height), Image.LANCZOS) if sq != 1 else im
def shadow(im, r=12, a=110):
    s = Image.new('RGBA', im.size, (40, 20, 50, 0)); s.putalpha(im.split()[3].point(lambda v: v * a // 255)); return s.filter(ImageFilter.GaussianBlur(r))
def make(t, big, small, big_bottom, small_y):
    b = T.base(t); m = edit.person_mask(b)
    back = Image.new('RGBA', (W, H)); g = word(big, BOLD, W * .94, LP, sq=.72 if len(big) > 4 else 1.)
    back.alpha_composite(g, (int(W / 2 - g.width / 2), int(H * big_bottom - g.height + 30)))
    front = Image.new('RGBA', (W, H)); s = word(small, SERIF, W * .62, (255, 255, 255), 260)
    p = (int(W / 2 - s.width / 2), int(H * small_y - s.height / 2)); front.alpha_composite(shadow(s), (p[0], p[1] + 6)); front.alpha_composite(s, p)
    o = b.astype(np.float32)
    a = np.asarray(back).astype(np.float32); lay = o * (1 - a[..., 3:] / 255) + a[..., 2::-1] * a[..., 3:] / 255; o = lay * (1 - m) + o * m
    a = np.asarray(front).astype(np.float32); o = o * (1 - a[..., 3:] / 255) + a[..., 2::-1] * a[..., 3:] / 255
    return cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (432, 768))
cv2.imwrite('layered-test.jpg', np.hstack([make(34.6, '1 LAKH+', 'people', .215, .45), make(75.5, '24/7', 'support', .255, .5)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
