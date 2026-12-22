"""Her pick (22 Dec): option 5 of the caption board - small 'She's lost', big serif '25 kgs', small 'in 4 months' - with '25 kgs' a little smaller.
Six variations of it. Run: python caption_25kg_v2.py -> caption-25kg-variations.jpg"""
import sys; sys.path.insert(0, '.')
from caption_styles_25kg import *
K = 140   # '25 kgs' size (was 190)
def L(*parts): return [p for p in parts]
def stack(top, mid, bot, align='stagger', big=K, small=s, gap=.82):
    """top/bot: lists of (text, font, fill) for the small lines, mid: (text, font, fill) the big word"""
    wt = sum(f.getlength(t, features=['lnum']) for t, f, c in top) + 16 * (len(top) - 1)
    wm = mid[1].getlength(mid[0], features=['lnum']); wb = sum(f.getlength(t, features=['lnum']) for t, f, c in bot) + 16 * (len(bot) - 1)
    x0 = 200; y0 = 180; ym = y0 + int(big * 1.02); yb = ym + int(small * 1.4)
    if align == 'stagger': xt, xm, xb = x0 + 15, x0, x0 + wm - wb + 30
    elif align == 'left': xt, xm, xb = x0 + 8, x0, x0 + 8
    else: c = x0 + max(wt, wm, wb) / 2; xt, xm, xb = c - wt / 2, c - wm / 2, c - wb / 2
    return row(top, xt, y0, 16) + [(mid[0], mid[1], mid[2], xm, ym)] + row(bot, xb, yb, 16)
SL = ("She's lost", sans(s), WHITE); IN4 = [('in 4 months', sans(s), WHITE)]
v = [
    ('Aapka chuna hua,\n"25 kgs" thoda chhota', put(stack([SL], ('25 kgs', serif(K), KEY), IN4))),
    ('Wahi, purple gradient\nwala "25 kgs"', put(stack([SL], ('25 kgs', serif(K), ((176, 140, 255), (236, 226, 255))), IN4))),
    ('Teeno line baayein\nse seedhi', put(stack([SL], ('25 kgs', serif(K), KEY), IN4, 'left'))),
    ('Teeno line beech me', put(stack([SL], ('25 kgs', serif(K), KEY), IN4, 'centre'))),
    ('"4 months" bhi lilac', put(stack([SL], ('25 kgs', serif(K), KEY), [('in', sans(s), WHITE), ('4 months', sans(s), KEY)]))),
    ('"25 kgs" safed,\nchhote shabd lilac', put(stack([("She's lost", sans(s), KEY)], ('25 kgs', serif(K), WHITE), [('in 4 months', sans(s), KEY)]))),
]
tw, th = 530, 300; sheet = Image.new('RGB', (1080, 110 + 3 * (th + 70)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
d.text((30, 36), 'Option 5: 6 variations', font=sans(40), fill=(52, 30, 100))
for i, (lab, o) in enumerate(v):
    r, c = divmod(i, 2); x = 7 + c * (tw + 13); y = 100 + r * (th + 70)
    sheet.paste(o.crop((0, int(H * .56), W, int(H * .56) + int(W * th / tw))).resize((tw, th), Image.LANCZOS), (x, y))
    d.ellipse((x + 10, y + 10, x + 66, y + 66), fill=(124, 92, 214)); d.text((x + 38, y + 38), str(i + 1), font=sans(32), fill=WHITE, anchor='mm')
    d.text((x + 4, y + th + 12), lab.replace('\n', ' '), font=ImageFont.truetype('fonts/Inter.ttf', 25), fill=(40, 36, 52))
sheet.save('caption-25kg-variations.jpg', quality=90)
