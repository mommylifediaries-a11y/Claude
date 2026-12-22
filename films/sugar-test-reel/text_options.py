"""Six text styles for the big words (her note: tall font, only slightly behind the head; show 5-6 ideas, she picks).
Builds text-options.jpg: each style on the '-25 kg' shot (22.5 s) and the '1 LAKH+' shot (34.6 s)."""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit
W, H = edit.W, edit.H
ANTON, LEAGUE, SANS = 'fonts/Anton-Regular.ttf', 'fonts/LeagueGothic.ttf', '../screen-time-talk/fonts/GoogleSans-700.ttf'
LP, WHITE, DEEP = (150, 110, 235), (255, 255, 255), (120, 80, 210)

def base(t):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return edit.push(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t)

FIT = {}
def put(d, xy, text, font, size, fill, **kw):
    if not text.strip(): return
    """baseline-centred; shrinks to fit 88 % of the width. Remembers the top of the big word so the small line sits above it"""
    fo = ImageFont.truetype(font, int(size))
    while d.textlength(text, font=fo) > W * .88: size *= .95; fo = ImageFont.truetype(font, int(size))
    d.text(xy, text, font=fo, fill=fill, anchor='ms', **kw)
    FIT['top'] = d.textbbox(xy, text, font=fo, anchor='ms')[1]

def layer(style, big, small, base_y, small_y):
    """draw one style on a transparent W x H layer; base_y: where the big word's baseline sits"""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if style == 1:    # T1 tall Anton, solid light purple
        put(d, (W / 2, base_y), big, ANTON, W * .3, LP + (255,))
        put(d, (W / 2, FIT['top'] - W * .025), small, ANTON, W * .075, LP + (255,))
    elif style == 2:  # T2 League Gothic, extra tall and narrow
        put(d, (W / 2, base_y), big, LEAGUE, W * .42, LP + (255,))
        put(d, (W / 2, FIT['top'] - W * .025), small.upper(), LEAGUE, W * .1, LP + (255,))
    elif style == 3:  # T3 filled + hollow: the number solid, the unit as an outline
        f = ImageFont.truetype(ANTON, int(W * .3)); parts = big.split(' ', 1)
        w0 = d.textlength(parts[0] + ' ', font=f); w1 = d.textlength(parts[1], font=f); x = W / 2 - (w0 + w1) / 2
        d.text((x, base_y), parts[0] + ' ', font=f, fill=LP + (255,), anchor='ls')
        d.text((x + w0, base_y), parts[1], font=f, fill=(0, 0, 0, 0), stroke_width=7, stroke_fill=LP + (255,), anchor='ls')
        top = d.textbbox((x, base_y), big, font=f, anchor='ls')[1]
        put(d, (W / 2, top - W * .025), small, ANTON, W * .075, LP + (255,))
    elif style == 4:  # T4 white letters lifted by a soft purple glow
        g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
        put(gd, (W / 2, base_y), big, ANTON, W * .3, LP + (255,)); small_y = FIT['top'] - W * .025; put(gd, (W / 2, small_y), small, ANTON, W * .075, LP + (255,))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(W * .018))); im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(W * .006)))
        d = ImageDraw.Draw(im)
        put(d, (W / 2, base_y), big, ANTON, W * .3, WHITE + (255,)); put(d, (W / 2, small_y), small, ANTON, W * .075, WHITE + (255,))
    elif style == 5:  # T5 a frosted white strip on the wall, purple tall letters on it
        f = ImageFont.truetype(ANTON, int(W * .3)); bb = d.textbbox((W / 2, base_y), big, font=f, anchor='ms')
        strip = Image.new('RGBA', (W, H)); ImageDraw.Draw(strip).rounded_rectangle((W * .04, bb[1] - W * .14, W * .96, bb[3] + W * .03), 40, fill=WHITE + (150,))
        im = Image.alpha_composite(im, strip); d = ImageDraw.Draw(im)
        put(d, (W / 2, base_y), big, ANTON, W * .3, LP + (255,))
        put(d, (W / 2, FIT['top'] - W * .025), small, ANTON, W * .075, LP + (255,))
    elif style == 6:  # T6 magazine: huge narrow number, a thin line, small spaced caps
        put(d, (W / 2, base_y), big, LEAGUE, W * .42, LP + (255,)); top = FIT['top']
        sm = ' '.join(small.upper()); small_y = top - W * .045
        if not small: sm = ''
        put(d, (W / 2, small_y), sm, SANS, W * .05, LP + (255,))
        if small: d.line((W * .32, top - W * .022, W * .68, top - W * .022), fill=LP + (255,), width=5)
    a = np.asarray(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255

SHOTS = [(22.5, '-25 KG', 'in 4 months', .27, 0), (34.6, '1 LAKH+', '', .19, 0)]   # baselines just below the head top: slightly behind
NAMES = ['T1  tall font', 'T2  extra tall', 'T3  filled + outline', 'T4  white + purple glow', 'T5  frosted strip', 'T6  magazine']
if __name__ == '__main__':
    cols = []
    for s in range(1, 7):
        cells = []
        for t, big, small, by, sy in SHOTS:
            b = base(t); m = edit.person_mask(b); rgb, a = layer(s, big, small, H * by, H * sy)
            o = b.astype(np.float32); lay = o * (1 - a) + rgb * a; o = lay * (1 - m) + o * m
            cells.append(cv2.resize(o.astype(np.uint8), (360, 640)))
        col = np.vstack(cells); bar = np.full((60, 360, 3), 255, np.uint8)
        cv2.putText(bar, NAMES[s - 1], (12, 42), cv2.FONT_HERSHEY_SIMPLEX, .85, (120, 60, 90), 2, cv2.LINE_AA)
        cols.append(np.vstack([bar, col]))
    cv2.imwrite('text-options.jpg', np.hstack(cols), [cv2.IMWRITE_JPEG_QUALITY, 88])
