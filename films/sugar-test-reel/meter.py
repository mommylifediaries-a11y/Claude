"""'25 kgs in 4 months' (20.36-23.55 s): her picks from the internet board (22 Dec): 3 = weight meter, 5 = BMI meter.
Both are thick 3D dials in her colours (light purple + white), standing on the wall in the gap between the two heads,
behind them (the ends of the arc go behind the heads). No people on them (her note).
  M3  weight meter: white face, ticks 60-110, the needle swings 95 -> 70, a read-out under the pivot counts 95 -> 70 kg
  M5  BMI meter: a turned 3D dial in purple zones (OBESE / OVER / HEALTHY), the needle swings from OBESE to HEALTHY
python meter.py   -> meter-options.jpg and meter-options.mp4 (both playing, with the sound)"""
import math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gfx import W, H, paste, project, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind

FD = 'fonts/'
WHITE, LAV, MID, DEEP, INK = (255, 255, 255), (206, 186, 255), (150, 110, 235), (96, 60, 190), (70, 40, 140)
T0, SW0, SW1, MONTHS, T1 = 20.36, 20.62, 21.62, 21.31, 23.55
S = 2                                   # draw at 2x, shown at about half
R = int(W * .24 * S)                    # dial radius in the drawing
f = lambda n, s, w=None: _font(n, s, w)
def _font(n, s, w):
    fo = ImageFont.truetype(FD + n, int(s))
    if w:
        try: fo.set_variation_by_axes([w])
        except Exception: pass
    return fo

def val(t): return 95 - 25 * easeOut(clamp((t - SW0) / (SW1 - SW0)))
def needle_shake(t):                    # a small springy settle when it lands
    k = clamp((t - SW1) / .6); return 2.2 * math.sin(k * math.pi * 3) * (1 - k)

def depth(im, d, col):
    """thickness: the shape repeated downwards in a darker colour, the face on top"""
    a = im.split()[3]; out = Image.new('RGBA', (im.width, im.height + d))
    side = Image.new('RGBA', im.size, col + (255,)); side.putalpha(a)
    for y in range(d, 0, -1): out.alpha_composite(side, (0, y))
    out.alpha_composite(im, (0, 0)); return out

_C = {}
def face3():
    if 'f3' in _C: return _C['f3']
    w, h = 2 * R + 80, R + 40; cx, cy = w // 2, R + 20
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.pieslice((cx - R - 20, cy - R - 20, cx + R + 20, cy + R + 20), 180, 360, fill=MID + (255,))   # rim
    d.pieslice((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=WHITE + (255,))
    d.rectangle((cx - R - 20, cy - 2, cx + R + 20, cy + 20), fill=MID + (255,))
    for v in range(60, 111):                                            # ticks
        a = math.radians(180 - (v - 60) / 50 * 180); big = v % 10 == 0; mid = v % 5 == 0
        r0 = R - (58 if big else 38 if mid else 24); r1 = R - 8
        d.line((cx + r0 * math.cos(a), cy - r0 * math.sin(a), cx + r1 * math.cos(a), cy - r1 * math.sin(a)),
               fill=(DEEP if big else MID) + (255,), width=10 if big else 6 if mid else 4)
        if big:
            rr = R - 120; d.text((cx + rr * math.cos(a), cy - rr * math.sin(a)), str(v), font=f('Inter.ttf', 64, 800), fill=INK + (255,), anchor='mm')
    a0, a1 = math.radians(180 - (70 - 60) / 50 * 180), math.radians(180 - (80 - 60) / 50 * 180)   # the healthy band 70-80, soft lavender
    band = Image.new('RGBA', im.size); bd = ImageDraw.Draw(band)
    bd.arc((cx - R + 4, cy - R + 4, cx + R - 4, cy + R - 4), 180 + (70 - 60) / 50 * 180 - 0, 180 + (80 - 60) / 50 * 180, fill=LAV + (255,), width=30)
    im.alpha_composite(band)
    _C['f3'] = (im, cx, cy); return _C['f3']

def zones5():
    if 'f5' in _C: return _C['f5']
    w, h = 2 * R + 80, R + 40; cx, cy = w // 2, R + 20
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); ri = int(R * .5)
    Z = [(180, 240, DEEP, 'OBESE'), (240, 300, MID, 'OVER'), (300, 360, LAV, 'HEALTHY')]   # PIL angles: 180 = left
    for a0, a1, col, lab in Z:                     # left = obese ... right = healthy
        d.pieslice((cx - R, cy - R, cx + R, cy + R), a0, a1, fill=col + (255,))
        d.line((cx, cy, cx + R * math.cos(math.radians(a1)), cy + R * math.sin(math.radians(a1))), fill=WHITE + (255,), width=10)
    d.pieslice((cx - ri, cy - ri, cx + ri, cy + ri), 180, 360, fill=WHITE + (255,))
    for a0, a1, col, lab in Z:                     # curved-ish labels: each word turned to its zone
        am = math.radians((a0 + a1) / 2); rr = (R + ri) / 2
        t_ = Image.new('RGBA', (360, 90)); ImageDraw.Draw(t_).text((180, 45), lab, font=f('Inter.ttf', 66, 800), fill=(WHITE if col != LAV else INK) + (255,), anchor='mm')
        t_ = t_.rotate(-(math.degrees(am) + 90), resample=Image.BICUBIC, expand=True)
        im.alpha_composite(t_, (int(cx + rr * math.cos(am) - t_.width / 2), int(cy + rr * math.sin(am) - t_.height / 2)))
    d.rectangle((cx - R, cy - 2, cx + R, cy + 20), fill=DEEP + (255,))
    _C['f5'] = (im, cx, cy); return _C['f5']

def needle(im, cx, cy, ang, length, col, w):
    d = ImageDraw.Draw(im); a = math.radians(ang)
    tip = (cx + length * math.cos(a), cy - length * math.sin(a))
    p = (math.cos(a + math.pi / 2) * w, -math.sin(a + math.pi / 2) * w)
    back = (cx - 40 * math.cos(a), cy + 40 * math.sin(a))
    sh = Image.new('RGBA', im.size); ImageDraw.Draw(sh).polygon([(tip[0] + 8, tip[1] + 10), (cx + p[0] + 8, cy + p[1] + 10), (back[0] + 8, back[1] + 10), (cx - p[0] + 8, cy - p[1] + 10)], fill=(40, 20, 60, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.polygon([tip, (cx + p[0], cy + p[1]), back, (cx - p[0], cy - p[1])], fill=col + (255,))
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=col + (255,)); d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=WHITE + (255,))

def sprite3(t):
    base, cx, cy = face3(); im = base.copy()
    v = val(t); ang = 180 - (v - 60) / 50 * 180 + needle_shake(t)
    needle(im, cx, cy, ang, R - 70, DEEP, 22)
    return depth(im, 26, (110, 78, 200))

def sprite5(t):
    base, cx, cy = zones5(); im = base.copy()
    k = easeOut(clamp((t - SW0) / (SW1 - SW0))); ang = 150 - 120 * k + needle_shake(t)   # from OBESE (150 deg) to HEALTHY (30 deg)
    needle(im, cx, cy, ang, R - 40, INK, 24)
    return depth(im, 40, (70, 40, 140))

def readout(t):
    v = val(t); txt = f'-{95 - v:.0f} kg'
    return f('Inter.ttf', W * .068, 800), txt

def draw_opt(which):
    def fn(o, t, P, base):
        if not T0 <= t < T1: return
        k = backOut(clamp((t - T0) / .45), ) if t < T0 + .45 else 1.
        ko = easeIn(clamp((t - (T1 - .3)) / .3)); vis = clamp((t - T0) / .12) * (1 - ko)
        sp = sprite3(t) if which == 3 else sprite5(t)
        rgb, a = rgba(sp); sw, sh = sp.width, sp.height
        cx, by = W * .31, H * .305                       # the pivot sits in the gap between the heads
        if which == 3:
            M = project(sw, sh, cx, by - H * .006, rx=-14 + 64 * (1 - k), ry=0, sc=.5 * (.7 + .3 * k), anchor=(.5, (R + 20) / sh))
        else:
            M = project(sw, sh, cx, by, rx=-38 + 50 * (1 - k), ry=-18 * k + 40 * (1 - k), sc=.5 * (.7 + .3 * k), anchor=(.5, (R + 20) / sh))
        def lay(L):
            paste(L, rgb, a, M, vis, shadow=.3)
            if t >= SW0 - .05:                             # the read-out under the pivot, in the gap (no box)
                fo, txt = readout(t)
                im = Image.new('RGBA', (int(W * .5), int(W * .13))); ImageDraw.Draw(im).text((im.width / 2, im.height / 2), txt, font=fo, fill=DEEP + (255,), anchor='mm')
                r2, a2 = rgba(im); paste(L, r2, a2, np.float32([[1, 0, W * .31 - im.width / 2], [0, 1, H * .345 - im.height / 2], [0, 0, 1]]), vis * clamp((t - SW0 + .05) / .15), shadow=.12)
            if t >= MONTHS:
                im = Image.new('RGBA', (int(W * .42), int(W * .08))); ImageDraw.Draw(im).text((im.width / 2, im.height / 2), 'in 4 months', font=f('Inter.ttf', W * .042, 700), fill=INK + (255,), anchor='mm')
                r2, a2 = rgba(im); paste(L, r2, a2, np.float32([[1, 0, W * .31 - im.width / 2], [0, 1, H * .382 - im.height / 2], [0, 0, 1]]), vis * clamp((t - MONTHS) / .2), shadow=.12)
        behind(o, base, P, lay)
    return fn

OPTIONS = [('3  Weight meter', draw_opt(3)), ('5  BMI meter', draw_opt(5))]

if __name__ == '__main__':
    import edit, caps12
    A, B = 20.0, 23.9
    rd = edit.src_frames('raw/couple-1080p.mp4', A); n = int((B - A) * 30)
    cw, chh, bar = 540, 960, 50
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{cw * 2}x{chh + bar}', '-r', '30', '-i', '-',
                           '-ss', str(A), '-t', str(B - A), '-i', 'out/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '20',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', 'meter-options.mp4'], stdin=subprocess.PIPE)
    holds = {}
    for i in range(n):
        b = rd.stdout.read(W * H * 3); t = A + i / 30
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); mk = {}
        def P(x, _c=mk):
            if 'm' not in _c: _c['m'] = edit.person_mask(x)
            return _c['m']
        cells = []
        for nm, fn in OPTIONS:
            o = img.astype(np.float32); fn(o, t, P, img); caps12.draw(o, t); o = np.clip(o, 0, 255).astype(np.uint8)
            if abs(t - 22.4) < 1 / 60: holds[nm] = o.copy()
            lb = np.full((bar, cw, 3), 255, np.uint8); cv2.putText(lb, nm, (12, 35), cv2.FONT_HERSHEY_SIMPLEX, .95, (150, 70, 96), 2, cv2.LINE_AA)
            cells.append(np.vstack([lb, cv2.resize(o, (cw, chh), interpolation=cv2.INTER_AREA)]))
        wr.stdin.write(np.hstack(cells).tobytes())
    wr.stdin.close(); wr.wait()
    cv2.imwrite('meter-options.jpg', np.hstack([cv2.resize(holds[nm], (540, 960), interpolation=cv2.INTER_AREA) for nm, _ in OPTIONS]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print('done')
