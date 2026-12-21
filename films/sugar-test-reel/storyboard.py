"""Storyboard v6 (purple + white; her notes dropped frame break, phone mockup, cover, zoom-through and the caption style): where each effect goes and how it looks. Rough mock-ups on her real frames, maroon/pink/white only.
Usage: python storyboard.py  -> storyboard-v5.jpg"""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edit, capstyle
W, H = 1080, 1920
PURPLE, WHITE, INK = (104, 56, 214), (255, 255, 255), (35, 25, 30)
MAROON = PINK = PURPLE   # her note: only the SugarFit purple and white
F_ANTON, F_SANS, F_HAND = '../santa-land-reel/fonts/Anton-Regular.ttf', '../screen-time-talk/fonts/GoogleSans-700.ttf', '../carmesi-razor/edit/fonts/Caveat.ttf'
F_SER = '../screen-time-talk/fonts/PlayfairDisplay-800Italic.ttf'
f = lambda p, s: ImageFont.truetype(p, int(s))
capstyle.GOLD = WHITE; capstyle._T.clear()   # pink key words were hard to read on the jacket and wall

def grab(src, t):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3).copy()
def base(t): return grab('raw/couple-1080p.mp4', t)
def pil(bgr): return Image.fromarray(cv2.cvtColor(bgr.astype(np.uint8), cv2.COLOR_BGR2RGB)).convert('RGBA')
def behind(bgr, layer):
    """layer (RGBA, full frame) drawn on the wall, people stay in front"""
    m = edit.person_mask(bgr)
    comp = np.asarray(Image.alpha_composite(pil(bgr), layer).convert('RGB'))[..., ::-1].astype(np.float32)
    return comp * (1 - m) + bgr * m
def front(bgr, layer): return np.asarray(Image.alpha_composite(pil(bgr), layer).convert('RGB'))[..., ::-1].astype(np.float32)
def card(w, h, fill=WHITE, r=26, shadow=True):
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.rounded_rectangle((34, 40, w + 34, h + 40), r, fill=(0, 0, 0, 90)); im = im.filter(ImageFilter.GaussianBlur(12)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, w + 30, h + 30), r, fill=fill + (255,)); return im, d
def paste_rot(layer, im, cx, cy, ang):
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC); layer.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def cap(bgr, t):
    return bgr.astype(np.float32)   # no captions in this board (caption style still to decide)
    o = bgr.astype(np.float32)
    for t0, t1, text in edit.CAPS:
        if t0 <= t < t1: capstyle.draw(o, t1 - .05, t0, t1, text)
    return o
def pink_ground():
    g = np.linspace(0, 1, H)[:, None, None]
    return (np.float32([235, 225, 250]) * (1 - g) + np.float32([200, 170, 232]) * g + np.zeros((H, W, 3))).astype(np.float32)

P = []   # (image BGR, time, line, effect, how)

# 1 frame break: Sachin clip in a white photo frame on a soft pink ground, his arm breaks out over the edge
s = grab('raw/IMG_1885.mov', 1.2); g = pink_ground()
fw, fh = int(W * .78), int(H * .5); x0, y0 = (W - fw) // 2, int(H * .3)
cv2.rectangle(g, (x0 - 26, y0 - 26), (x0 + fw + 26, y0 + fh + 60), (255, 255, 255), -1)
g[y0:y0 + fh, x0:x0 + fw] = cv2.resize(s, (fw, int(fw * H / W)))[:fh]
lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay); d.text((W / 2, H * .2), "SACHIN'S ARM?", font=f(F_ANTON, 110), fill=MAROON, anchor='mm')
P.append((cap(front(g, lay), 2.0), '1.3 - 3.5 s', "What's that on Sachin's arm?", 'FRAME BREAK',
          'The Sachin clip plays inside a white photo frame on a pink ground and pops out of it.'))

# 2 phone mockup: every screen recording in one 3D phone
sc = grab('raw/screen-site-doctors.mp4', 10.0); g = pink_ground()
pw, ph = int(W * .58), int(W * .58 * 2.05); px, py = (W - pw) // 2, int(H * .17)
cv2.rectangle(g, (px - 18, py - 18), (px + pw + 18, py + ph + 18), (30, 20, 28), -1)
g[py:py + ph, px:px + pw] = cv2.resize(sc, (pw, ph))
lay = Image.new('RGBA', (W, H))
P.append((cap(front(g, lay), 6.8), '6.2 s, 33.3 s, 51 - 64.7 s, 71 s, 77.7 s', "Oh, this is SugarFit! (and every app screen)", 'PHONE MOCKUP',
          'All screen recordings inside the same phone, tilting in on pink. Same look every time.'))

# 3 weighing scale (kept, recoloured)
st = cv2.imread('out/still-21.0.jpg')
P.append((st.astype(np.float32), '19.3 - 24.5 s', "She's lost 25 kgs in 4 months", 'WEIGHING SCALE (kept)',
          'Scale on the wall above you, numbers roll 95 to 70. "-25 kg" text in purple.'))

# 4 calendar + doodle boil
b = base(27.6); lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
c_, cd = card(330, 330); cd.rounded_rectangle((30, 30, 360, 120), 26, fill=MAROON); cd.rectangle((30, 90, 360, 120), fill=MAROON)
cd.text((195, 75), 'SATURDAY', font=f(F_SANS, 44), fill=WHITE, anchor='mm'); cd.text((195, 230), '4', font=f(F_ANTON, 150), fill=INK, anchor='mm')
cd.text((195, 330), 'Diet from Monday!', font=f(F_HAND, 40), fill=PINK, anchor='mm'); paste_rot(lay, c_, W * .22, H * .245, 4)
d.ellipse((W * .5, H * .15, W * .96, H * .3), outline=PINK, width=9)
d.text((W * .73, H * .225), 'never\nMonday', font=f(F_HAND, 70), fill=MAROON, anchor='mm', align='center')
for x, y in [(W * .47, H * .14), (W * .94, H * .32)]:
    r1, r2 = 34, 9; d.polygon([(x + (r1 if k % 2 == 0 else r2) * np.cos(k * np.pi / 4), y + (r1 if k % 2 == 0 else r2) * np.sin(k * np.pi / 4)) for k in range(8)], fill=PINK)
P.append((cap(behind(b, lay), 28.0), '26.3 - 29.7 s', 'Our Monday diet plan never reaches Monday!', 'CALENDAR + DOODLE BOIL',
          'Thu, Fri, Sat, Sun flip, then stop. Purple hand-drawn circle and "never Monday" wobble on the wall.'))

# 5 headline wall
b = base(41.0); lay = Image.new('RGBA', (W, H))
for (w_, h_, fill, txt, col, cx, cy, ang, fs) in [
        (560, 250, WHITE, 'HEALTHVERSE\nAWARDS 2026', MAROON, W * .66, H * .17, -3, 78),
        (400, 170, MAROON, 'TIMES\nNETWORK', WHITE, W * .22, H * .14, 4, 62),
        (360, 150, PINK, 'SUGARFIT\nWINS', WHITE, W * .2, H * .28, -5, 58)]:
    c_, cd = card(w_, h_, fill); cd.text((30 + w_ / 2, 30 + h_ / 2), txt, font=f(F_ANTON, fs), fill=col, anchor='mm', align='center', spacing=4)
    paste_rot(lay, c_, cx, cy, ang)
P.append((cap(behind(b, lay), 41.5), '38.4 - 43.6 s', 'Awarded at the Times Network HealthVerse Awards 2026', 'HEADLINE WALL',
          'Purple and white news clippings slap onto the wall behind you, one per word.'))

# 6 award photo clipping
b = base(45.0); lay = Image.new('RGBA', (W, H)); ph_ = cv2.resize(cv2.imread('raw/award-photo-x4.jpg'), (560, 373))
c_, cd = card(600, 470); c_.paste(pil(ph_), (50, 50)); cd.text((330, 460), 'JP Nadda ji presents the award', font=f(F_SANS, 30), fill=MAROON, anchor='mm')
paste_rot(lay, c_, W * .5, H * .19, -3)
P.append((cap(behind(b, lay), 45.0), '43.7 - 47.3 s', 'where Union Minister JP Nadda ji presented the award', 'HEADLINE WALL: PHOTO',
          'Your real award photo lands on top of the clippings as a white-bordered print.'))

# 7 checklist
b = base(67.2); lay = Image.new('RGBA', (W, H)); c_, cd = card(640, 330)
cd.text((70, 85), "GAGAN'S DAY", font=f(F_SANS, 40), fill=MAROON, anchor='lm'); cd.rounded_rectangle((520, 60, 640, 110), 25, fill=MAROON)
cd.text((580, 85), '3/3', font=f(F_SANS, 30), fill=WHITE, anchor='mm')
for i, it in enumerate(['Office', 'Home', 'Udvir']):
    y = 160 + i * 65; cd.rounded_rectangle((70, y - 22, 114, y + 22), 10, fill=PINK); cd.text((92, y), '✓', font=f(F_SANS, 34), fill=WHITE, anchor='mm')
    cd.text((140, y), it, font=f(F_SANS, 38), fill=INK, anchor='lm')
paste_rot(lay, c_, W * .5, H * .135, 0)
P.append((cap(front(b.astype(np.float32), lay), 66.0), '64.8 - 69.8 s', 'But office, home, Udvir, and now this...', 'CHECKLIST',
          'A white card above his head; each item gets a purple tick on its word.'))

# 8 + 9 word behind head
for t, word, line, tm in [(75.0, '24X7', 'You get 24x7 support', '73.5 - 77.7 s'), (84.6, '2027', '2027 resolution decided', '83.5 - 85.8 s')]:
    b = base(t); lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
    d.text((W / 2, H * .2), word, font=f(F_ANTON, 360), fill=MAROON, anchor='mm')
    P.append((cap(behind(b, lay), t), tm, line, 'WORD BEHIND HEAD', f'A huge purple "{word}" rises up behind your head. Same style both times.'))

# 10 cover story
b = base(95.5); g = np.full((H, W, 3), 0, np.float32) + np.float32([45, 20, 70])[::-1] * 0 + np.float32([60, 30, 110])
cw, ch = int(W * .8), int(H * .68); cvr = cv2.resize(b, (cw, int(cw * H / W)))[:ch]
im = Image.new('RGBA', (cw + 40, ch + 40), WHITE + (255,)); im.paste(pil(cvr), (20, 20)); d = ImageDraw.Draw(im)
d.text((cw / 2 + 20, 140), 'SUGARFIT', font=f(F_ANTON, 210), fill=WHITE, anchor='mm')
for i, l in enumerate(['-25 kg in 4 months', '1 lakh+ transformed', 'HealthVerse 2026']):
    tl = d.textlength(l, font=f(F_ANTON, 52)); yy_ = ch - 230 + i * 70
    d.rectangle((40, yy_ - 34, 70 + tl, yy_ + 34), fill=MAROON); d.text((55, yy_), l, font=f(F_ANTON, 52), fill=WHITE, anchor='lm')
d.text((50, 260), 'Cover story', font=f(F_SER, 64), fill=PINK, anchor='lm')
lay = Image.new('RGBA', (W, H)); paste_rot(lay, im, W / 2, H * .46, -3)
gg = np.full((H, W, 3), (45, 15, 30), np.float32)
P.append((front(gg, lay), '94.4 - 98 s', "You don't have to figure it all out on your own.", 'COVER STORY',
          'You two shrink into a SugarFit magazine cover with cover lines. Ending shot.'))

# 11 zoom-through cut
b = base(24.6).astype(np.float32); z = np.zeros_like(b)
for k in range(12): s_ = 1 + k * .03; M = np.float32([[s_, 0, W / 2 * (1 - s_)], [0, s_, H * .4 * (1 - s_)]]); z += cv2.warpAffine(b, M, (W, H), borderMode=cv2.BORDER_REFLECT)
P.append((z / 12, '24.6, 38.3, 86.0, 92.9 s', '(between scenes)', 'ZOOM-THROUGH CUT', 'The only transition: a fast push with motion blur into the next shot.'))

# 12 captions
P.append((cap(base(21.0), 21.0), 'whole reel', "She's lost 25 kgs in 4 months", 'CAPTIONS', 'White words, one key word bigger in white italic, low in the frame. (Pink was hard to read on the jacket.)'))

# sheet
tw, th, capH, pad, cols = 405, 720, 230, 18, 4
P = P[2:9]
rows = (len(P) + cols - 1) // cols

sheet = Image.new('RGB', (cols * tw + (cols + 1) * pad, 150 + rows * (th + capH + pad)), WHITE); d = ImageDraw.Draw(sheet)
d.text((pad, 25), 'Storyboard v6: purple + white', font=f(F_SANS, 46), fill=MAROON)
d.text((pad, 90), 'Only SugarFit purple and white. Everything on the wall, never on faces or hands.', font=f(F_SANS, 28), fill=(70, 70, 70))
for i, (img, tm, line, fx, how) in enumerate(P):
    x = pad + (i % cols) * (tw + pad); y = 150 + (i // cols) * (th + capH + pad)
    sheet.paste(Image.fromarray(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).resize((tw, th)), (x, y))
    d.rounded_rectangle((x + 10, y + 10, x + 62, y + 58), 12, fill=MAROON); d.text((x + 36, y + 34), str(i + 1), font=f(F_SANS, 30), fill=WHITE, anchor='mm')
    yy = y + th + 10; d.text((x, yy), fx, font=f(F_SANS, 27), fill=MAROON); yy += 36
    d.text((x, yy), tm, font=f(F_SANS, 21), fill=PINK); yy += 30
    for txt, fo, col in [('"' + line + '"', f(F_SANS, 20), (60, 60, 60)), (how, f(F_SANS, 20), (30, 30, 30))]:
        ln = ''
        for w_ in txt.split():
            if d.textlength(ln + ' ' + w_, font=fo) > tw - 4: d.text((x, yy), ln, font=fo, fill=col); yy += 25; ln = w_
            else: ln = (ln + ' ' + w_).strip()
        d.text((x, yy), ln, font=fo, fill=col); yy += 32
sheet.save('storyboard-v6.jpg', quality=85); print('wrote storyboard-v5.jpg', sheet.size)
