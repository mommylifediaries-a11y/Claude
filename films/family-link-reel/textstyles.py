# Mock-ups of three "cinematic home" text styles for the worries (0:03) and the payoff (0:48), to choose from.
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit
edit.W, edit.H = 540, 960; W, H = 540, 960
edit.worry_cards = lambda *a: None
F = '../screen-time-talk/fonts/'
def base(t):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', edit.GRADED, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return Image.fromarray(edit.frame(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t)[..., ::-1]).convert('RGBA')
def write(img, items):
    """items: (text, font, size, (x, y) centre, tracking px); white with a soft wide shadow"""
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for text, font, size, (x, y), track in items:
        f = ImageFont.truetype(F + font, size)
        if track:
            ws = [d.textlength(c, font=f) + track for c in text]; cx = x * W - sum(ws) / 2
            for c, w in zip(text, ws): d.text((cx, y * H), c, font=f, fill=(255, 255, 255, 255), anchor='lm'); cx += w
        else: d.text((x * W, y * H), text, font=f, fill=(255, 255, 255, 255), anchor='mm')
    a = lay.split()[3]; sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * .75)))
    out = Image.alpha_composite(img, sh); return Image.alpha_composite(out, lay)
def line(img, x0, x1, y):
    d = ImageDraw.Draw(img); d.line([(x0 * W, y * H), (x1 * W, y * H)], fill=(255, 255, 255, 200), width=1); return img
STYLES = {
 'A  Editorial serif (Playfair italic)': (
   lambda im: write(im, [('Too much screen time?', 'PlayfairDisplay-Italic.ttf', 30, (.5, .315), 0)]),
   lambda im: write(im, [('Peace of mind.', 'PlayfairDisplay-Italic.ttf', 32, (.32, .07), 0)])),
 'B  Serif + handwritten': (
   lambda im: write(im, [('worried about', 'Yellowtail-400.ttf', 26, (.5, .285), 0), ('Screen Time', 'PlayfairDisplay-500.ttf', 34, (.5, .325), 0)]),
   lambda im: write(im, [('finally,', 'Yellowtail-400.ttf', 26, (.32, .05), 0), ('Peace of Mind', 'PlayfairDisplay-500.ttf', 34, (.32, .09), 0)])),
 'C  Film credits (spaced caps)': (
   lambda im: line(write(im, [('SCREEN TIME  ·  APPS  ·  VIDEOS', 'Montserrat-500.ttf', 13, (.5, .318), 3)]), .2, .8, .345),
   lambda im: line(write(im, [('PEACE OF MIND', 'Montserrat-500.ttf', 16, (.32, .075), 5)]), .12, .52, .1)),
}
b1, b2 = base(3.8), base(48.6); tiles = []
for name, (f1, f2) in STYLES.items():
    for im in (f1(b1.copy()), f2(b2.copy())):
        t = Image.new('RGB', (W, H + 50), 'white'); t.paste(im.convert('RGB'), (0, 0))
        ImageDraw.Draw(t).text((10, H + 12), name, font=ImageFont.truetype(F + 'GoogleSans-700.ttf', 22), fill=(20, 20, 20)); tiles.append(np.asarray(t))
cv2.imwrite('text-style-options.jpg', np.hstack(tiles)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
