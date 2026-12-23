"""Her caption style (22 Dec, her pick 1 of caption-25kg-variations.jpg), from her reference reels R21/R24/R25:
small white bold sans words (Poppins SemiBold) with the key word big in bold italic serif (Playfair Display Black Italic) in lilac.
Words before the key word sit on a small line above it (left), words after it on a small line below (right). No box, soft shadow only.
Same timings and same hidden spans (phone shots) as caps12; drop-in replacement for caps12.draw."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gfx import paste, flat, clamp, easeOut, backOut
from themefx import cached, rgba
import caps12
W, H = 1080, 1920; WHITE = (255, 255, 255); KEY = (200, 176, 255)
SMALL, BIG = 58, 108; BOTTOM = H * .855   # her notes (22 Dec): a little lower; the purple word smaller for a reel (was 140)
MAXW = W * .70   # her check (22 Dec): inside the safe sides (.15W-.85W; the right 12% has the like/comment buttons)
def _serif(n=BIG):
    fo = ImageFont.truetype('fonts/PlayfairDisplay-Italic.ttf', int(n)); fo.set_variation_by_axes([900]); return fo
def _sans(n=SMALL): return ImageFont.truetype('fonts/Poppins-SemiBold.ttf', int(n))
FEAT = ['lnum']   # straight numbers, like her reels

# 'She's lost' + '25 kgs in 4 months' are one block (her pick): the parts come in on their words
MERGE = (19.55, 23.35, [("She's lost", 19.55), ('in 4 months', 22.14)])   # her pick (23 Dec): '25 KG' is a big counter on the wall now

# lines that had no key word get one, so every caption has the same look
REKEY = {'Show *me?*': 'Show me?',   # her note: 'Show me' stays plain, one line
         'meri college friend?': 'meri *college* friend?', 'Haan haan, tumhari': 'Haan haan, *tumhari*', 'Batao, ek hum hain': 'Batao, ek *hum* hain',
         'Arre yeh hai, yeh toh': 'Arre yeh hai, *yeh toh*', 'ke haath mein kya hai?': 'ke haath mein *kya* hai?'}
COUNT = {'*1 lakh* se zyada logon ne': (33.58, 34.40, '1,00,000+')}
def _indian(n):
    s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]; parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    return ','.join([head] + parts + [tail]) if head else ','.join(parts + [tail])
def _split(text):
    text = REKEY.get(text, text)
    """-> (before, key, after); key '' when the line has no *key word*. Extra key words stay small, in lilac."""
    segs = text.split('*')
    if len(segs) < 3: return text.strip(), '', ''
    before = segs[0].strip(); key = segs[1].strip(); after = ''.join(segs[2:]).strip()
    if after[:1] in ',.!?' and after: key += after[0]; after = after[1:].strip()
    return before, key, after

def _wrap(text, fo):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if cur and fo.getlength(t) > MAXW: lines.append(cur); cur = w
        else: cur = t
    if cur: lines.append(cur)
    if len(lines) == 2:                                  # no lonely word on the second line: split as evenly as the words allow
        ws = text.split(); best = min(range(1, len(ws)), key=lambda i: max(fo.getlength(' '.join(ws[:i])), fo.getlength(' '.join(ws[i:]))))
        lines = [' '.join(ws[:best]), ' '.join(ws[best:])]
    return lines

def _layout(before, key, after):
    """list of (text, font, colour, x, baseline) in a 1080-wide canvas"""
    fs, fb = _sans(), _serif(); items = []
    top = _wrap(before, fs) if before else []; bot = _wrap(after, fs) if after else []
    gap = int(SMALL * 1.25)
    if not key:
        y = 0
        for ln in top: items.append((ln, fs, WHITE, (W - fs.getlength(ln)) / 2, y)); y += gap
        return items
    wk = fb.getlength(key, features=FEAT)
    if wk > MAXW:                                   # a long purple phrase ('Health Minister') is set a little smaller so it stays inside the safe sides
        fb = _serif(fb.size * MAXW / wk); wk = fb.getlength(key, features=FEAT)
    wt = max([fs.getlength(l) for l in top] or [0]); wb = max([fs.getlength(l) for l in bot] or [0])
    sp = 18
    one = (fs.getlength(before) + sp if before else 0) + wk + (sp + fs.getlength(after) if after else 0)
    if one <= MAXW:                                 # her note: a short line stays on one line - small words and the big word side by side
        x = (W - one) / 2; y = int(BIG * .8)
        if before: items.append((before, fs, WHITE, x, y)); x += fs.getlength(before) + sp
        items.append((key, fb, KEY, x, y)); x += wk + sp
        if after: items.append((after, fs, WHITE, x, y))
        return items
    kx = (W - wk) / 2; y = 0
    stagger = wt <= wk + 40 and wb <= wk + 40          # her pick: lead-in on the left, trailing words to the right
    for ln in top:
        items.append((ln, fs, WHITE, kx + 15 if stagger else (W - fs.getlength(ln)) / 2, y)); y += gap
    y += int(BIG * 1.02) - (gap if top else int(BIG * .25)); items.append((key, fb, KEY, kx, y)); y += int(SMALL * 1.4)
    for ln in bot:
        items.append((ln, fs, WHITE, kx + wk - fs.getlength(ln) + 30 if stagger else (W - fs.getlength(ln)) / 2, y)); y += gap
    return items

def _render(items, show=None):
    im = Image.new('RGBA', (W, 900)); d = ImageDraw.Draw(im); oy = 160
    for i, (tx, fo, col, x, y) in enumerate(items):
        if show is not None and i not in show: continue
        d.text((x, y + oy), tx, font=fo, fill=col + (255,), anchor='ls', features=FEAT if fo.size >= SMALL * 1.5 or 'Playfair' in fo.path else None)
    full = Image.new('L', im.size, 0); fd = ImageDraw.Draw(full)
    for tx, fo, col, x, y in items: fd.text((x, y + oy), tx, font=fo, fill=255, anchor='ls')
    bb = full.getbbox()   # the whole block's box, so a part-built block never moves
    sh = Image.new('RGBA', im.size, (20, 8, 24, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 150 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(10))
    o = Image.new('RGBA', im.size); o.alpha_composite(sh, (0, 5)); o.alpha_composite(im)
    o = o.crop((0, bb[1] - 30, W, bb[3] + 40)); return rgba(o)

def _merge_items():
    fs, fb = _sans(), _serif(); wk = fb.getlength('4 months', features=FEAT); kx = (W - wk) / 2
    yk = int(BIG * 1.02); return [("She's lost in", fs, WHITE, kx + 15, 0), ('4 months', fb, KEY, kx, yk)]

def _put(out, rgb, a, t0, t):
    h, w = a.shape; k = easeOut(clamp((t - t0) / .14))
    paste(out, rgb, a, flat(rgb, a, W * .5, BOTTOM - h / 2 + (1 - k) * H * .008, .96 + .04 * k), clamp((t - t0) / .08))

def draw(out, t):
    import gfx
    if 1.26 <= t < 3.50 or 4.75 <= t < 7.35 or any(g0 <= t < g1 for g0, g1, _ in gfx.PHONE): return   # no captions on the phone shots
    m0, m1, parts = MERGE
    if m0 <= t < m1:
        n = sum(t >= pt for _, pt in parts)
        if n > 1:                                        # the parts already there stay still, the new one fades up on its word
            rgb, a = cached(('cap13m', n - 1), lambda: _render(_merge_items(), set(range(n - 1)))); _put(out, rgb, a, m0, t)
        rgb, a = cached(('cap13m', n), lambda: _render(_merge_items(), set(range(n))))
        _put(out, rgb, a, parts[n - 1][1], t)
        return
    for t0, t1, text in caps12.LINES:
        if t0 <= t < t1 and text in COUNT:              # the number counts up on its word, then holds
            c0, c1, final = COUNT[text]; k = easeOut(clamp((t - c0) / (c1 - c0)))
            n = int(round(100000 * k / 1000)) * 1000
            shown = final if k >= 1 else _indian(n)
            txt = text.replace('*1 lakh*', '*' + shown + '*')
            rgb, a = cached(('cap13', txt), lambda: _render(_layout(*_split(txt))))
            _put(out, rgb, a, t0, t)
            return
        if t0 <= t < t1:
            if '@' in text: return                      # the SugarFit logo line: the logo is on screen instead
            rgb, a = cached(('cap13', text), lambda: _render(_layout(*_split(text))))
            _put(out, rgb, a, t0, t)
            return
