"""Counter styles for "Over 1 lakh people" (her note: a counter that rolls up from 99,000; a better font).
Ideas from the installed libraries: HyperFrames number-wheel / slot-machine-roll / count-up / apple-money-count, and the effects pack's countdown-flip.
C1 odometer, C2 flip clock, C3 slot machine, C4 frosted stat pill, C5 tall serif count with a progress line."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import gfx
from gfx import W, H, paste, flat, project, clamp, easeOut, easeIn, backOut
from themefx import rgba, cached

SANS = '../screen-time-talk/fonts/GoogleSans-700.ttf'; DIDONE = 'fonts/PlayfairDisplay.ttf'
LP, LAV, WHITE, INK = (126, 82, 228), (205, 188, 255), (255, 255, 255), (60, 40, 110)
f = lambda p, s: ImageFont.truetype(p, int(s))

def value(t, t0, dur=.9): return 99000 + 1000 * easeOut(clamp((t - t0) / dur))      # 99,000 -> 1,00,000

ANTON = 'fonts/Anton-Regular.ttf'
SLOTS = '1,00,000+'                      # right-aligned fixed slots, so nothing jumps while it counts
def indian(n):
    t = str(n); head, tail = t[:-3], t[-3:]; parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ','.join(parts + [tail])
def slots(n, plus):
    t = indian(n) + ('+' if plus else ' '); return ' ' * (len(SLOTS) - len(t)) + t
def glyph(ch, font, size, col, w, h, wght=None):
    fo = f(font, size)
    if wght: fo.set_variation_by_axes([wght])
    im = Image.new('RGBA', (w, h)); ImageDraw.Draw(im).text((w / 2, h / 2), ch, font=fo, fill=col + (255,), anchor='mm'); return im
def widths(font, size, wght=None):
    fo = f(font, size)
    if wght: fo.set_variation_by_axes([wght])
    dw = int(max(fo.getlength(d) for d in '0123456789') * 1.04); return {c: (dw if c.isdigit() or c in '+ ' else int(fo.getlength(',') * 1.2)) for c in '0123456789,+ '}

def roll_number(t, t0, font, size, col=LP, wght=None, blur=True):
    """odometer: the digits that change roll up in their slots"""
    v = value(t, t0); n = int(v); fr = v - n; plus = t >= t0 + .95
    while True:                            # fit the full '1,00,000+' inside the safe width
        W_ = widths(font, size, wght)
        if sum(W_['0'] if c != ',' else W_[','] for c in SLOTS) <= W * .8: break
        size *= .95
    a, b = slots(n, plus), slots(min(n + 1, 100000), plus); h = int(size * 1.15)
    im = Image.new('RGBA', (sum(W_[c if c.isdigit() else (',' if c == ',' else '0')] for c in SLOTS), h)); x = 0
    for i, ref in enumerate(SLOTS):
        w = W_['0'] if ref != ',' else W_[',']; c0, c1 = a[i], b[i]
        if c0 == c1 or n >= 100000:
            if c0.strip(): im.alpha_composite(glyph(c0, font, size, col, w, h, wght), (x, 0))
        else:
            off = int(easeOut(fr) * h); cell = Image.new('RGBA', (w, h))
            if c0.strip(): cell.alpha_composite(glyph(c0, font, size, col, w, h, wght), (0, -off))
            if c1.strip(): cell.alpha_composite(glyph(c1, font, size, col, w, h, wght), (0, h - off))
            if blur and i >= len(SLOTS) - 3: cell = Image.fromarray(cv2.blur(np.asarray(cell), (1, 15)))
            im.alpha_composite(cell, (x, 0))
        x += w
    if plus:                               # the + pops in
        k = clamp((t - t0 - .95) / .2)
        g = glyph('+', font, size, col, W_['0'], h, wght); g = g.resize((max(1, int(g.width * backOut(k))), max(1, int(g.height * backOut(k)))))
        im.paste(Image.new('RGBA', (W_['0'], h)), (x - W_['0'], 0)); im.alpha_composite(g, (x - W_['0'] // 2 - g.width // 2, h // 2 - g.height // 2))
    return rgba(im)

# C1 odometer, Google Sans bold
def odometer(t, t0): return roll_number(t, t0, SANS, W * .2)
# C3 tall odometer, Anton (tall condensed)
def tall(t, t0):
    import themefx; return themefx.lift(*roll_number(t, t0, ANTON, W * .27))
# C5 tall serif odometer, Playfair heavy
def serif_count(t, t0): return roll_number(t, t0, DIDONE, W * .21, wght=800)

# C2 flip clock: white split-flap cards, purple digits
def flip_clock(t, t0, cw=int(W * .092), chh=int(W * .14)):
    v = value(t, t0); n = int(v); fr = v - n; plus = t >= t0 + .95
    a, b = slots(n, plus), slots(min(n + 1, 100000), plus); gap = int(cw * .1); cmw = int(cw * .3)
    im = Image.new('RGBA', (len(SLOTS) * (cw + gap), chh + 24)); x = 0
    for i, ref in enumerate(SLOTS):
        if ref == ',':
            if a[i] == ',': ImageDraw.Draw(im).text((x + cmw / 2, chh * .8), ',', font=f(SANS, chh * .45), fill=WHITE + (255,), anchor='mm')
            x += cmw + gap; continue
        if ref == '+':
            if plus: ImageDraw.Draw(im).text((x + cw / 2, chh / 2), '+', font=f(SANS, chh * .65), fill=LP + (255,), anchor='mm')
            continue
        c0, c1 = a[i], b[i]
        if not c0.strip() and not (c1.strip() and fr > .5): x += cw + gap; continue
        dig = c1 if (c0 != c1 and fr > .5) else c0
        card = Image.new('RGBA', (cw, chh)); d = ImageDraw.Draw(card)
        d.rounded_rectangle((0, 0, cw - 1, chh - 1), int(cw * .16), fill=WHITE + (255,))
        d.text((cw / 2, chh / 2), dig, font=f(SANS, chh * .66), fill=LP + (255,), anchor='mm')
        d.line((4, chh // 2, cw - 4, chh // 2), fill=(222, 214, 240, 255), width=3)
        if c0 != c1 and n < 100000:      # the falling flap squashes over the middle line
            s_ = abs(math.cos(math.pi * fr)); half = card.crop((0, 0, cw, chh // 2) if fr < .5 else (0, chh // 2, cw, chh))
            half = half.resize((cw, max(1, int(chh / 2 * s_)))); y = chh // 2 - half.height if fr < .5 else chh // 2
            card.alpha_composite(half, (0, y))
        sh = Image.new('RGBA', card.size, (40, 20, 60, 0)); sh.putalpha(card.split()[3].point(lambda q: q * 70 // 255))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (x, 12)); im.alpha_composite(card, (x, 0)); x += cw + gap
    return rgba(im.crop((0, 0, min(im.width, x + cw + gap), im.height)))

# C4 small frosted stat card at the side (clear of both heads)
def stat_pill(t, t0, w=int(W * .4), h=int(W * .25)):
    v = int(value(t, t0)); txt = indian(v) + ('+' if t >= t0 + .95 else '')
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(h * .2), fill=WHITE + (225,))
    fo = f(SANS, h * .3)
    while fo.getlength('1,00,000+') > w * .86: fo = f(SANS, fo.size * .95)
    d.text((w / 2, h * .42), txt, font=fo, fill=LP + (255,), anchor='mm')
    d.text((w / 2, h * .78), 'people', font=f(SANS, h * .14), fill=INK + (255,), anchor='mm')
    return rgba(im)

STYLES = {'C1': odometer, 'C2': flip_clock, 'C3': tall, 'C4': serif_count}   # the side card was dropped: his head hides it
POS = {'C4': (.22, .3)}
def draw(style, out, t, mask_fn, base, t0=33.45, t1=35.31, cy=.155):
    if not t0 <= t < t1: return
    rgb, a = STYLES[style](t, t0)
    lay = out.copy(); px, py = POS.get(style, (.5, cy)); paste(lay, rgb, a, flat(rgb, a, W * px, H * py), clamp((t - t0) / .15))
    m = mask_fn(base); out[:] = lay * (1 - m) + out * m

if __name__ == '__main__':
    import subprocess, edit, sys
    rows = []
    for st in STYLES:
        cells = []
        for t in (33.75, 34.3, 34.6):
            r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}',
                                '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
            b = edit.push(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t); o = b.astype(np.float32)
            draw(st, o, t, edit.person_mask, b)
            cells.append(cv2.resize(np.clip(o, 0, 255).astype(np.uint8)[:int(H * .45)], (400, 324)))
        lab = np.full((324, 90, 3), 255, np.uint8); cv2.putText(lab, st, (8, 170), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (120, 60, 90), 3, cv2.LINE_AA)
        rows.append(np.hstack([lab] + cells))
    cv2.imwrite('counter-options.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])

# her note (22 Dec): "a proper counter" - dark purple tiles, white digits spinning like a counter, big and centred
TDEEP = (70, 40, 150)
def tile_counter(t, t0, dur=1.3):
    tw, th, gap, cw = int(W * .062), int(W * .088), int(W * .009), int(W * .024)   # fits above her head with clear space (her head top is at .155H here)
    fo = f(ANTON, th * .74); v = 100000 * (1 - (1 - clamp((t - t0) / dur)) ** 3); done = t >= t0 + dur
    layout = ['d5', ',', 'd4', 'd3', ',', 'd2', 'd1', 'd0', '+']
    wid = sum(cw if c == ',' else tw + gap for c in layout)
    im = Image.new('RGBA', (wid + 20, th + 40)); x = 10
    for c in layout:
        if c == ',':
            ImageDraw.Draw(im).text((x + cw / 2, th * .85 + 20), ',', font=f(ANTON, th * .6), fill=TDEEP + (255,), anchor='mm'); x += cw; continue
        if c == '+':
            kp = clamp((t - t0 - dur - .05) / .2)
            if kp > 0:
                s = backOut(kp); g = Image.new('RGBA', (tw, th)); dg_ = ImageDraw.Draw(g); dg_.rounded_rectangle((0, 0, tw - 1, th - 1), int(tw * .18), fill=LP + (255,))
                dg_.text((tw / 2, th * .47), '+', font=f(ANTON, th * .95), fill=(255, 255, 255, 255), anchor='mm')
                g = g.resize((max(1, int(tw * s)), max(1, int(th * s)))); im.alpha_composite(g, (int(x + tw / 2 - g.width / 2), int(20 + th / 2 - g.height / 2)))
            continue
        p = int(c[1]); i = 5 - p
        kin = clamp((t - t0 + .3 - .05 * i) / .25)                     # tiles flip in left to right
        if kin <= 0: x += tw + gap; continue
        tile = Image.new('RGBA', (tw, th)); d = ImageDraw.Draw(tile)
        d.rounded_rectangle((0, 0, tw - 1, th - 1), int(tw * .18), fill=TDEEP + (255,))
        q = v / 10 ** p; dg = int(q) % 10; fr = 0. if done else q - int(q)
        if p == 5 and v < 100000: dg, fr = 0, (q if q > .9 else 0) * 0    # the leading 1 rolls in at the end
        if p == 5: dg = 1 if v >= 99999.5 else 0; fr = 0.
        strip = Image.new('RGBA', (tw, th * 2))
        for j, ch in enumerate((str(dg), str((dg + 1) % 10))): ImageDraw.Draw(strip).text((tw / 2, th * (j + .5)), ch, font=fo, fill=(255, 255, 255, 255), anchor='mm')
        off = int(fr * th); cell = strip.crop((0, off, tw, off + th))
        if not done and p <= 2: cell = Image.fromarray(cv2.blur(np.asarray(cell), (1, 9 + 6 * (2 - p))))   # fast digits blur
        tile.alpha_composite(cell)
        ImageDraw.Draw(tile).line((4, th / 2, tw - 4, th / 2), fill=(40, 20, 100, 255), width=3)          # split line, like a counter
        sq = max(1, int(th * easeOut(kin))); tile = tile.resize((tw, sq)); im.alpha_composite(tile, (x, int(20 + (th - sq) / 2)))
        x += tw + gap
    sh = Image.new('RGBA', im.size, (20, 10, 40, 0)); sh.putalpha(im.split()[3].point(lambda a: a * 90 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(10))
    o = Image.new('RGBA', im.size); o.alpha_composite(sh, (0, 8)); o.alpha_composite(im); return rgba(o)
