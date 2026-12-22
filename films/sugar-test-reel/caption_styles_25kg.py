import sys; sys.path.insert(0, '.')
import numpy as np, cv2, edit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920; WHITE = (255, 255, 255); KEY = (200, 176, 255)
def F(name, n, wt=None):
    fo = ImageFont.truetype('fonts/' + name, int(n))
    if wt:
        try: fo.set_variation_by_axes([24, wt] if 'Inter' in name else [wt])
        except Exception: pass
    return fo
p = edit.src_frames('raw/couple-1080p.mp4', 21.6); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
base = Image.fromarray(cv2.cvtColor(edit.push(fr, 21.6), cv2.COLOR_BGR2RGB)).convert('RGBA')
def lines_img(lines, gap=6):
    """lines: list of lists of (text, font, colour, dy). Each line centred; returns RGBA with soft shadow."""
    meas = []
    for ln in lines:
        wsum = 0; asc = 0; desc = 0
        for tx, fo, col, dy in ln:
            b = fo.getbbox(tx, anchor='ls'); wsum += b[2] - b[0] + fo.getlength(' ') * .9; asc = max(asc, -b[1] + dy * -1); desc = max(desc, b[3])
        meas.append((wsum, asc, desc))
    wd = int(max(m[0] for m in meas)) + 80; ht = int(sum(m[1] + m[2] for m in meas) + gap * len(lines)) + 80
    im = Image.new('RGBA', (wd, ht)); d = ImageDraw.Draw(im); y = 40
    for ln, (wsum, asc, desc) in zip(lines, meas):
        x = (wd - wsum) / 2; y += asc
        for tx, fo, col, dy in ln:
            d.text((x, y + dy), tx, font=fo, fill=col + (255,), anchor='ls'); b = fo.getbbox(tx, anchor='ls'); x += b[2] - b[0] + fo.getlength(' ') * .9
        y += desc + gap
    sh = Image.new('RGBA', im.size, (20, 8, 24, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 170 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    o = Image.new('RGBA', im.size); o.alpha_composite(sh, (0, 4)); o.alpha_composite(im); return o
def put(cap, cy=.76):
    im = base.copy(); im.alpha_composite(cap, (int(W / 2 - cap.width / 2), int(H * cy - cap.height / 2))); return im.convert('RGB')
S = 64   # today's caption size
opts = []
# 1 today's style, key words bigger
i8 = F('Inter.ttf', S, 800); i8b = F('Inter.ttf', S * 1.7, 800)
opts.append(('Aaj wala font,\nbade 25 kgs / 4 months', put(lines_img([[('25 kgs', i8b, KEY, 0), ('in', i8, WHITE, 0), ('4 months', i8b, KEY, 0)]]))))
# 2 hierarchy stack: small white sans + big italic serif key words (R16)
pf = F('PlayfairDisplay-Italic.ttf' if __import__('os').path.exists('fonts/PlayfairDisplay-Italic.ttf') else 'PlayfairDisplay.ttf', S * 2.1, 800)
opts.append(('Hierarchy: chhote safed\n+ bade serif shabd', put(lines_img([[('25 kgs', pf, KEY, 0)], [('in', F('Inter.ttf', S * .9, 800), WHITE, 0), ('4 months', pf, KEY, 0)]], gap=18))))
# 3 word-by-word: current word lights up + pops
opts.append(('Word-by-word: bolta\nhua shabd purple + bada', put(lines_img([[('25 kgs', i8, WHITE, 0), ('in', i8, WHITE, 0), ('4 months', i8b, KEY, 0)]]))))
# 4 editorial: Instrument Serif italic key words, Inter medium small
isf = F('InstrumentSerif-Italic.ttf', S * 2.4)
opts.append(('Editorial: patla italic\n+ saaf chhota font', put(lines_img([[('25 kgs', isf, WHITE, 0), ('in', F('Inter.ttf', S * .85, 600), WHITE, -12), ('4 months', isf, KEY, 0)]]))))
# 5 tall condensed caps
lg = F('LeagueGothic.ttf' if __import__('os').path.exists('fonts/LeagueGothic.ttf') else 'LeagueGothic-Regular.ttf', S * 2.6)
opts.append(('Lambe caps\n(League Gothic)', put(lines_img([[('25 KGS', lg, KEY, 0), ('IN', F('Inter.ttf', S * .8, 800), WHITE, -20), ('4 MONTHS', lg, KEY, 0)]]))))
# 6 soft lowercase, numbers in big italic serif
nm = F('PlayfairDisplay-Italic.ttf' if __import__('os').path.exists('fonts/PlayfairDisplay-Italic.ttf') else 'PlayfairDisplay.ttf', S * 2.2, 700)
sm = F('Inter.ttf', S * .95, 600)
opts.append(('Soft: chhote akshar,\nnumber bade serif', put(lines_img([[('25', nm, KEY, 0), ('kgs in', sm, WHITE, 0), ('4', nm, KEY, 0), ('months', sm, WHITE, 0)]]))))
cw, ch = 340, 604; sheet = Image.new('RGB', (1080, 120 + 2 * (ch + 100)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
d.text((30, 36), '"25 kgs in 4 months": 6 caption styles', font=F('Inter.ttf', 40, 700), fill=(52, 30, 100))
for i, (lab, o) in enumerate(opts):
    r, c = divmod(i, 3); x = 15 + c * (cw + 15); y = 110 + r * (ch + 100)
    sheet.paste(o.resize((cw, ch), Image.LANCZOS), (x, y)); d.ellipse((x + 10, y + 10, x + 74, y + 74), fill=(124, 92, 214)); d.text((x + 42, y + 42), str(i + 1), font=F('Inter.ttf', 36, 700), fill=WHITE, anchor='mm')
    d.multiline_text((x + 4, y + ch + 10), lab, font=F('Inter.ttf', 26, 500), fill=(40, 36, 52), spacing=4)
sheet.save('caption-styles-25kg.jpg', quality=90)
for i, (lab, o) in enumerate(opts): o.crop((0, int(H * .6), W, int(H * .92))).save(f'/tmp/claude-0/s/877951032138/scratchpad/cap/o{i+1}.jpg')
