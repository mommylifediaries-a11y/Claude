"""Six caption styles for '25 kgs in 4 months', all in the text style of her reference reels R21/R24/R25:
a small white bold sans word (Poppins SemiBold) with a big bold italic serif key word (Playfair Display Black Italic), no box, soft shadow only.
Run from films/sugar-test-reel: python caption_styles_25kg.py -> caption-styles-25kg.jpg"""
import sys; sys.path.insert(0, '.')
import numpy as np, cv2, edit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920; WHITE = (255, 255, 255); KEY = (200, 176, 255); DEEP = (150, 110, 235)
def serif(n, wt=900):
    fo = ImageFont.truetype('fonts/PlayfairDisplay-Italic.ttf', int(n)); fo.set_variation_by_axes([wt]); return fo
def sans(n): return ImageFont.truetype('fonts/Poppins-SemiBold.ttf', int(n))
p = edit.src_frames('raw/couple-1080p.mp4', 21.6); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
base = Image.fromarray(cv2.cvtColor(edit.push(fr, 21.6), cv2.COLOR_BGR2RGB)).convert('RGBA')
def grad_fill(size, c0, c1):
    w, h = size; g = np.linspace(0, 1, h)[:, None, None]; a = np.array(c0)[None, None] * (1 - g) + np.array(c1)[None, None] * g
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8)).convert('RGBA')
def block(items):
    """items: (text, font, fill, x, y) with x,y the left baseline in a 1080-wide canvas; fill = colour or (c0, c1) gradient"""
    im = Image.new('RGBA', (W, 700))
    for tx, fo, fill, x, y in items:
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text((x, y), tx, font=fo, fill=255, anchor='ls', features=['lnum'])   # straight-standing numbers, like her reels
        col = grad_fill(im.size, *fill) if isinstance(fill[0], tuple) else Image.new('RGBA', im.size, fill + (255,))
        layer = Image.new('RGBA', im.size); layer.paste(col, (0, 0), m); im.alpha_composite(layer)
    bb = im.getbbox(); cx = (bb[0] + bb[2]) / 2
    sh = Image.new('RGBA', im.size, (20, 8, 24, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 150 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(10))
    o = Image.new('RGBA', im.size); o.alpha_composite(sh, (0, 5)); o.alpha_composite(im)
    return o, cx, bb
def put(items, bottom=.79):
    o, cx, bb = block(items); im = base.copy()
    im.alpha_composite(o, (int(W / 2 - cx), int(H * bottom - bb[3]))); return im.convert('RGB')
B = 165; s = 58
def row(parts, x, y, gap=22):
    """words placed one after another on one baseline, spaced by their real widths"""
    out = []
    for i, (tx, fo, fill) in enumerate(parts):
        if i and 'Playfair' in fo.path: x += fo.size * .12          # italic serif leans left: give it room
        out.append((tx, fo, fill, x, y)); x += fo.getlength(tx, features=['lnum']) + gap
    return out
def stack(fill_big, fill_small):
    return row([('25 kgs', serif(B), fill_big)], 200, 260) + row([('in', sans(s), fill_small), ('4 months', serif(B), fill_big)], 300, 260 + int(B * .92))
opts = [
    ('Lilac: chhota safed "in",\nbade tedhe serif shabd', put(stack(KEY, WHITE))),
    ('Purple gradient\n(R25 ke hare jaisa)', put(stack(((176, 140, 255), (236, 226, 255)), WHITE))),
    ('Safed bade shabd,\nlilac chhota "in"', put(stack(WHITE, KEY))),
    ('Ek line me', put(row([('25 kgs', serif(118), KEY), ('in', sans(48), WHITE), ('4 months', serif(118), KEY)], 40, 300))),
    ('R25 jaisa: chhota upar,\nbada beech, neeche chhota', put([("She's lost", sans(s), WHITE, 245, 175), ('25 kgs', serif(B * 1.15), KEY, 230, 340)] + row([('in', sans(s), WHITE), ('4 months', serif(B * .62), KEY)], 470, 478))),
    ('Sirf numbers bade:\n25 aur 4 tedhe serif', put(row([('25', serif(B * 1.2), KEY), ('kgs', sans(s * 1.2), WHITE), ('in', sans(s * .8), WHITE), ('4', serif(B * 1.2), KEY), ('months', sans(s * 1.2), WHITE)], 100, 300, 18))),
]
cw, ch = 340, 604; sheet = Image.new('RGB', (1080, 120 + 2 * (ch + 100)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
d.text((30, 36), 'Aapki reels jaisa text: 6 options', font=sans(40), fill=(52, 30, 100))
for i, (lab, o) in enumerate(opts):
    r, c = divmod(i, 3); x = 15 + c * (cw + 15); y = 110 + r * (ch + 100)
    sheet.paste(o.resize((cw, ch), Image.LANCZOS), (x, y)); d.ellipse((x + 10, y + 10, x + 74, y + 74), fill=(124, 92, 214)); d.text((x + 42, y + 42), str(i + 1), font=sans(36), fill=WHITE, anchor='mm')
    d.multiline_text((x + 4, y + ch + 10), lab, font=ImageFont.truetype('fonts/Inter.ttf', 26), fill=(40, 36, 52), spacing=4)
sheet.save('caption-styles-25kg.jpg', quality=90)
strip = Image.new('RGB', (W * 3, 640)); [strip.paste(o.crop((0, int(H * .55), W, int(H * .88))), (W * k, 0)) for k, (l, o) in enumerate(opts[:3])]
strip.resize((1620, 320)).save('/tmp/claude-0/s/877951032138/scratchpad/cap/s1.jpg')
strip = Image.new('RGB', (W * 3, 640)); [strip.paste(o.crop((0, int(H * .55), W, int(H * .88))), (W * k, 0)) for k, (l, o) in enumerate(opts[3:])]
strip.resize((1620, 320)).save('/tmp/claude-0/s/877951032138/scratchpad/cap/s2.jpg')
