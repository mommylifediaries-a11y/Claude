"""'25 kg in 4 months' (20.36-24.45 s): three visual options, not plain text (her note). All on the wall in the gap
between the two heads (x .18-.46, y .15-.42), drawn behind them so nothing sits on a face.
K1 glass health widget: a weight line falls over 4 months.  K2 3D bar chart: one bar a month, each shorter.
K3 weight plates: five 5 kg plates stack up, then fly off one by one (5 x 5 = 25 kg gone)."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gfx import W, H, paste, flat, project, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind

SANS, ANTON = '../screen-time-talk/fonts/GoogleSans-700.ttf', 'fonts/Anton-Regular.ttf'
LP, LP_TOP, DEEP, WHITE, INK = (150, 110, 235), (196, 172, 255), (86, 52, 170), (255, 255, 255), (60, 40, 110)
f = lambda p, s: ImageFont.truetype(p, int(s))
T0, MONTHS, T1 = 20.36, 21.31, 24.45
CX = .26                                     # the empty wall above his head, left of hers
VALS = [95, 88, 82, 76, 70]

def chip(text, s=1.):
    fo = f(SANS, W * .05 * s); w = int(fo.getlength(text) + W * .06 * s); h = int(W * .085 * s)
    im = Image.new('RGBA', (w + 20, h + 20)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), h // 2, fill=LP + (255,))
    d.text((10 + w / 2, 10 + h / 2), text, font=fo, fill=WHITE + (255,), anchor='mm'); return rgba(im)

def out_k(t): return 1 - easeIn(clamp((t - (T1 - .3)) / .3))

# ---------------- K1 glass widget ----------------
def widget(k_line, kc=0., cw=int(W * .44), ch=int(W * .34)):
    im = Image.new('RGBA', (cw, ch)); d = ImageDraw.Draw(im); r = int(cw * .09)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), r, fill=(255, 255, 255, 215), outline=(255, 255, 255, 255), width=3)
    d.ellipse((cw * .07, ch * .1, cw * .07 + 18, ch * .1 + 18), fill=LP + (255,))
    d.text((cw * .07 + 28, ch * .1 + 9), 'Weight', font=f(SANS, cw * .07), fill=INK + (255,), anchor='lm')
    if kc > 0:                                               # the -25 kg chip pops in the corner on 'months'
        c = Image.new('RGBA', (int(cw * .36), int(ch * .17))); ImageDraw.Draw(c).rounded_rectangle((0, 0, c.width - 1, c.height - 1), c.height // 2, fill=LP + (255,))
        ImageDraw.Draw(c).text((c.width / 2, c.height / 2), '-25 kg', font=f(SANS, ch * .095), fill=WHITE + (255,), anchor='mm')
        sc_ = backOut(kc); c = c.resize((max(1, int(c.width * sc_)), max(1, int(c.height * sc_))))
        im.alpha_composite(c, (int(cw * .75 - c.width / 2), int(ch * .13 - c.height / 2)))
    x0, x1, y0, y1 = cw * .1, cw * .9, ch * .3, ch * .78
    pts = [(x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * (95 - v) / 25) for i, v in enumerate(VALS)]
    for i in range(5):                                       # month ticks
        d.text((pts[i][0], ch * .9), ['Start', 'M1', 'M2', 'M3', 'M4'][i], font=f(SANS, cw * .045), fill=(150, 140, 175, 255), anchor='mm')
    n = k_line * 4; full = int(n); part = n - full
    line = pts[:full + 1] + ([(pts[full][0] + (pts[full + 1][0] - pts[full][0]) * part, pts[full][1] + (pts[full + 1][1] - pts[full][1]) * part)] if full < 4 else [])
    if len(line) > 1:
        fill = Image.new('RGBA', im.size); fd = ImageDraw.Draw(fill)
        fd.polygon(line + [(line[-1][0], y1 + ch * .04), (line[0][0], y1 + ch * .04)], fill=LP_TOP + (110,)); im.alpha_composite(fill)
        d.line(line, fill=LP + (255,), width=int(cw * .022), joint='curve')
    for p in pts[:full + 1]: d.ellipse((p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7), fill=WHITE + (255,), outline=LP + (255,), width=4)
    return rgba(im), line[-1] if line else pts[0]

def k1(out, t, mask_fn, base):
    if not T0 <= t < T1: return
    k_in = clamp((t - T0) / .5); k_line = easeOut(clamp((t - (T0 + .25)) / 1.35))
    (rgb, a), end = widget(k_line, clamp((t - MONTHS - .1) / .3))
    ry = 70 * (1 - backOut(k_in)) + 12; bob = math.sin((t - T0) * 2.2) * H * .004
    cx, cy = W * CX, H * .215 + bob
    def draw(lay):
        M = project(a.shape[1], a.shape[0], cx, cy, rx=4, ry=ry, sc=1.)
        paste(lay, rgb, a, M, clamp(k_in * 2) * out_k(t), shadow=.35)
    behind(out, base, mask_fn, draw)

# ---------------- K2 3D bar chart ----------------
def bars(kb, bw=int(W * .064), gap=int(W * .02), dep=(int(W * .02), -int(W * .014))):
    hs = [int(W * (.06 + (v - 66) * .0065)) for v in VALS]
    cw = 5 * bw + 4 * gap + dep[0] + 20; ch = max(hs) - dep[1] + int(W * .09)
    im = Image.new('RGBA', (cw, ch)); d = ImageDraw.Draw(im); base_y = ch - int(W * .06)
    tops = []
    for i, hv in enumerate(hs):
        g = backOut(clamp(kb * 5 - i)) if kb * 5 > i else 0
        if g <= 0: continue
        h_ = max(2, int(hv * g)); x = 10 + i * (bw + gap); y = base_y - h_
        front = (LP_TOP if i == 0 else LP) + (255,)
        side = ((150, 130, 205) if i == 0 else DEEP) + (255,)
        top = ((226, 214, 255) if i == 0 else LP_TOP) + (255,)
        d.polygon([(x + bw, y), (x + bw + dep[0], y + dep[1]), (x + bw + dep[0], base_y + dep[1]), (x + bw, base_y)], fill=side)
        d.polygon([(x, y), (x + dep[0], y + dep[1]), (x + bw + dep[0], y + dep[1]), (x + bw, y)], fill=top)
        d.rectangle((x, y, x + bw, base_y), fill=front)
        d.text((x + bw / 2, y - W * .028), str(VALS[i]), font=f(SANS, W * .03), fill=INK + (255,), anchor='mm')
        d.text((x + bw / 2, base_y + W * .03), ['Start', 'M1', 'M2', 'M3', 'M4'][i], font=f(SANS, W * .026), fill=INK + (255,), anchor='mm')
        tops.append((x + bw / 2, y - W * .05))
    return rgba(im), tops

def k2(out, t, mask_fn, base):
    if not T0 <= t < T1: return
    kb = clamp((t - T0) / 1.0); (rgb, a), tops = bars(kb)
    def draw(lay):
        sc = 1 + .02 * clamp((t - T0) / (T1 - T0))
        M = project(a.shape[1], a.shape[0], W * CX, H * .325, ry=10, sc=sc, anchor=(.5, 1.))
        paste(lay, rgb, a, M, clamp((t - T0) / .15) * out_k(t), shadow=.25)
        if t >= MONTHS and len(tops) == 5:                    # a dashed arrow runs down the tops, then the chip
            ka = easeOut(clamp((t - MONTHS) / .45))
            p = cv2.perspectiveTransform(np.float32([tops]), M)[0]
            A, B = p[0] + (0, -12), p[-1] + (0, -12); E = A + (B - A) * ka
            n = int(14 * ka)
            for j in range(n):
                q0 = A + (B - A) * (j / 14); q1 = A + (B - A) * min(ka, (j + .55) / 14)
                cv2.line(lay, tuple(int(v) for v in q0), tuple(int(v) for v in q1), (235, 110, 150), 6, cv2.LINE_AA)
            if ka >= 1: cv2.arrowedLine(lay, tuple(int(v) for v in (B - (B - A) * .08)), tuple(int(v) for v in B + (B - A) * .02), (235, 110, 150), 6, cv2.LINE_AA, tipLength=.9)
            if t >= MONTHS + .45:
                kc = backOut(clamp((t - MONTHS - .45) / .3)); c, ca = chip('-25 kg')
                paste(lay, c, ca, flat(c, ca, B[0] - W * .05, B[1] - H * .05, .4 + .6 * kc), clamp(kc * 3) * out_k(t))
    behind(out, base, mask_fn, draw)

# ---------------- K3 weight plates fly off ----------------
def plate(d_=int(W * .3)):
    face = Image.new('RGBA', (d_, d_)); fd = ImageDraw.Draw(face)
    fd.ellipse((0, 0, d_ - 1, d_ - 1), fill=LP + (255,)); fd.ellipse((d_ * .07, d_ * .07, d_ * .93, d_ * .93), fill=(166, 128, 244, 255))
    fd.ellipse((d_ * .3, d_ * .3, d_ * .7, d_ * .7), fill=LP + (255,)); fd.ellipse((d_ * .42, d_ * .42, d_ * .58, d_ * .58), fill=(70, 50, 110, 255))
    fd.text((d_ / 2, d_ * .18), '5 KG', font=f(ANTON, d_ * .16), fill=WHITE + (255,), anchor='mm')
    fd.text((d_ / 2, d_ * .82), '5 KG', font=f(ANTON, d_ * .16), fill=WHITE + (255,), anchor='mm')
    sq = .5; th = int(d_ * .09); fh = int(d_ * sq)
    top = face.resize((d_, fh), Image.LANCZOS)
    im = Image.new('RGBA', (d_, fh + th)); rim = Image.new('RGBA', (d_, fh)); ImageDraw.Draw(rim).ellipse((0, 0, d_ - 1, fh - 1), fill=DEEP + (255,))
    for y in range(th, 0, -1): im.alpha_composite(rim, (0, y))
    im.alpha_composite(top, (0, 0)); return rgba(im)

_P = {}
def k3(out, t, mask_fn, base):
    if not T0 <= t < T1: return
    if 'p' not in _P: _P['p'] = plate()
    rgb, a = _P['p']; step = a.shape[0] * .32
    cx, base_y = W * CX, H * .3
    def draw(lay):
        for i in range(5):                                   # bottom plate first
            k_in = clamp((t - (T0 + .08 * i)) / .3)
            if k_in <= 0: continue
            y = base_y - a.shape[0] / 2 - i * step - (1 - backOut(k_in)) * H * .05
            fly = MONTHS - .05 + .22 * (4 - i)               # the top plate goes first
            if t < fly:
                paste(lay, rgb, a, flat(rgb, a, cx, y), clamp(k_in * 3) * out_k(t), shadow=.2)
            else:
                k = clamp((t - fly) / .55); dirn = -1                  # all fly off to the left, away from her face
                x = cx - W * (.45 + .1 * (i % 2)) * easeIn(k); yy = y - H * (.1 + .03 * i) * math.sin(k * math.pi * .9)
                M = project(a.shape[1], a.shape[0], x, yy, rx=-50 * k, rz=dirn * 260 * k, sc=1 + .25 * k)
                paste(lay, rgb, a, M, 1 - clamp((k - .7) / .3))
        gone = MONTHS - .05 + .88 + .45
        if t >= gone:                                        # where the stack was: -25 kg
            kc = backOut(clamp((t - gone) / .3)); c, ca = chip('-25 kg', 1.4)
            paste(lay, c, ca, flat(c, ca, cx, base_y - H * .05, .4 + .6 * kc), clamp(kc * 3) * out_k(t))
    behind(out, base, mask_fn, draw)

OPTIONS = {'K1 Glass widget': k1, 'K2 3D bar chart': k2, 'K3 Weight plates': k3}
import sys as _sys
if '--two' in _sys.argv:          # her ask (22 Dec): try 2 (the v7 machine + dial) and 7 (K1 glass card)
    import gfx as _g
    OPTIONS = {'2  v7 machine': lambda o, t, P, b: _g.scale_dial(o, t), '7  K1 glass card': k1}

if __name__ == '__main__':
    import sys, subprocess, edit, v9fx
    A, B = 20.1, 24.55
    mode = sys.argv[1] if len(sys.argv) > 1 else 'still'
    names = list(OPTIONS)
    if mode == 'still':
        rows = []
        for n in names:
            v9fx.scale_group = lambda o, t, P, b, fn=OPTIONS[n]: fn(o, t, P, b)
            cells = []
            for t in (20.9, 21.75, 22.3, 23.5):
                r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}',
                                    '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
                cells.append(cv2.resize(edit.frame(np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(), t), (270, 480)))
            rows.append(np.hstack(cells))
        cv2.imwrite('out/kg-stills.jpg', np.vstack(rows))
    else:   # her ask: show just this part - one side-by-side clip of the three options, with the sound
        rd = edit.src_frames('raw/couple-1080p.mp4', A); n = int((B - A) * edit.FPS); cw, chh = 540, 960
        wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{cw * len(names)}x{chh + 70}', '-r', '30', '-i', '-',
                               '-ss', str(A), '-t', str(B - A), '-i', 'raw/couple-1080p.mp4', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '20',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', 'kg-2-7.mp4' if '--two' in sys.argv else 'kg-options.mp4'], stdin=subprocess.PIPE)
        mask_cache = {}
        real_mask = edit.person_mask
        for i in range(n):
            b = rd.stdout.read(W * H * 3); t = A + i / edit.FPS; img = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
            mask_cache.clear()
            def pm(x, _c=mask_cache):
                if 'm' not in _c: _c['m'] = real_mask(x)
                return _c['m']
            edit.person_mask = pm
            cells = []
            for nm in names:
                v9fx.scale_group = lambda o, t, P, b_, fn=OPTIONS[nm]: fn(o, t, P, b_)
                c = cv2.resize(edit.frame(img.copy(), t), (cw, chh))
                bar = np.full((70, cw, 3), 255, np.uint8); cv2.putText(bar, nm, (14, 48), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (120, 60, 90), 2, cv2.LINE_AA)
                cells.append(np.vstack([bar, c]))
            wr.stdin.write(np.hstack(cells).tobytes())
        wr.stdin.close(); wr.wait(); print('wrote kg-options.mp4')
