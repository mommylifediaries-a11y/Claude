"""her note (22 Dec): the 2026 calendar is not impressive -> 6 options for '2027 resolution decided' (83.1-85.8 s), as one sample clip"""
import sys, subprocess, glob, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '.'); import edit, themefx, v9fx, v10fx
from gfx import paste, flat, project, clamp, ease, easeOut, easeIn, backOut
W, H = edit.W, edit.H
A, B = 83.0, 85.85; T7 = 83.58          # '2027' is said at 83.58
LP = (235, 110, 150); DEEP = (170, 52, 86)
ANTON = 'fonts/Anton-Regular.ttf'
themefx.year_flip = lambda *a, **k: None

def txt(s, size, col=LP, font=ANTON):
    fo = ImageFont.truetype(font, int(size)); d = ImageDraw.Draw(Image.new('L', (1, 1))); l, tp, r, b = d.textbbox((0, 0), s, font=fo)
    im = Image.new('L', (r - l + 20, b - tp + 20)); ImageDraw.Draw(im).text((10 - l, 10 - tp), s, font=fo, fill=255)
    a = np.asarray(im).astype(np.float32) / 255; rgb = np.zeros(a.shape + (3,), np.float32) + col
    return rgb, a
def vblur(rgb, a, px):
    px = int(px) * 2 + 1
    return (cv2.blur(rgb, (1, px)), cv2.blur(a, (1, px))) if px > 2 else (rgb, a)
CY = H * .215                          # free wall above both heads
DIG = txt('2', H * .14); WD = DIG[1].shape[1] * .93
def year_at(lay, x0, cy, digits, extra=None):
    x = x0
    for ch in digits:
        rgb, a = txt(ch, H * .14); paste(lay, rgb, a, flat(rgb, a, x + WD / 2, cy)); x += WD
def y1(lay, t):          # Y1 odometer: the last digit rolls 6 -> 7 like the 1 lakh counter
    k = clamp((t - A - .1) / .2); x0 = W * .5 - WD * 2
    for i, ch in enumerate('202'):
        rgb, a = txt(ch, H * .14); paste(lay, rgb, a, flat(rgb, a, x0 + WD * (i + .5), CY + (1 - easeOut(k)) * H * .03), k)
    r = easeOut(clamp((t - T7) / .3)); hh = H * .135
    for d, off in (('6', 0), ('7', 1)):
        y = CY + (off - r) * hh; rgb, a = txt(d, H * .14); rgb, a = vblur(rgb, a, 40 * math.sin(math.pi * r))
        vis = clamp(1 - abs(y - CY) / hh) * k
        paste(lay, rgb, a, flat(rgb, a, x0 + WD * 3.5, y), vis)
def y2(lay, t):          # Y2 the 6 falls off, the 7 drops in with a bounce
    k = clamp((t - A - .1) / .2); x0 = W * .5 - WD * 2
    for i, ch in enumerate('202'):
        rgb, a = txt(ch, H * .14); paste(lay, rgb, a, flat(rgb, a, x0 + WD * (i + .5), CY), k)
    f = clamp((t - T7 + .05) / .45)
    if f < 1:
        rgb, a = txt('6', H * .14); M = project(a.shape[1], a.shape[0], x0 + WD * 3.5 + f * W * .05, CY + easeIn(f) * H * .55, rz=70 * easeIn(f))
        paste(lay, rgb, a, M, k)
    d = clamp((t - T7 - .1) / .4)
    if d > 0:
        rgb, a = txt('7', H * .14); paste(lay, rgb, a, flat(rgb, a, x0 + WD * 3.5, CY - (1 - backOut(d, 2.2)) * H * .25), clamp(d * 4))
def y3(lay, t):          # Y3 big word style (like 'monday wale / excuses'): tiny 'resolution' + huge 2027 sliding in
    pass
def y4(lay, t):          # Y4 2026 gets a purple strike, 2027 slides up in its place
    k = clamp((t - A - .1) / .2); x0 = W * .5 - WD * 2; up = easeOut(clamp((t - T7 - .15) / .3))
    rgb, a = txt('2026', H * .14); paste(lay, rgb, a, flat(rgb, a, W * .5, CY - up * H * .09), k * (1 - up))
    s = easeOut(clamp((t - A - .25) / .3)); w = a.shape[1] * 1.05 * s
    if s > 0: cv2.rectangle(lay, (int(W * .5 - a.shape[1] * .525), int(CY - up * H * .09 - 9)), (int(W * .5 - a.shape[1] * .525 + w), int(CY - up * H * .09 + 9)), (255, 255, 255), -1)
    if up > 0:
        rgb, a = txt('2027', H * .17); paste(lay, rgb, a, flat(rgb, a, W * .5, CY + H * .03 + (1 - up) * H * .06), up)
def y5(lay, t):          # Y5 a white tile turns over in 3D: 2026 on the front, 2027 on the back
    k = backOut(clamp((t - A) / .25)); fl = ease(clamp((t - T7) / .35)); ang = 180 * fl
    tw, th = int(W * .5), int(H * .13)
    def tile(s):
        im = Image.new('RGBA', (tw, th)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, tw - 1, th - 1), 34, fill=(255, 255, 255, 240))
        fo = ImageFont.truetype(ANTON, int(th * .78)); d.text((tw / 2, th / 2), s, font=fo, fill=(150, 110, 235, 255), anchor='mm')
        arr = np.asarray(im).astype(np.float32); return arr[..., 2::-1].copy(), arr[..., 3] / 255
    rgb, a = themefx.cached(('yt', '2026' if ang < 90 else '2027'), lambda: tile('2026' if ang < 90 else '2027'))
    ry = ang if ang < 90 else ang - 180
    paste(lay, rgb, a, project(tw, th, W * .5, CY, ry=ry, sc=.6 + .4 * k), clamp((t - A) / .15), shadow=.45)
def y6(lay, t):          # Y6 the calendar page tears off and falls away (no sparkle)
    k = backOut(clamp((t - A) / .25)); body = themefx.cached('yb', themefx._year_body)
    old = themefx.cached('y6', lambda: themefx._year_page('2026', '')); new = themefx.cached('y7n', lambda: themefx._year_page('2027', ''))
    cx, top, sc = W * .5, H * .1, .7 + .3 * k; py = top + 95 * sc
    paste(lay, *body, project(themefx.CW, themefx.CH, cx, top, rx=8, ry=-14, sc=sc, anchor=(.5, 0)), clamp((t - A) / .15), shadow=.5)
    paste(lay, *new, project(themefx.CW, themefx.CH - 90, cx, py, rx=8, ry=-14, sc=sc, anchor=(.5, 0)))
    f = clamp((t - T7) / .55)
    if f < 1:
        paste(lay, *old, project(themefx.CW, themefx.CH - 90, cx + f * W * .12, py + easeIn(f) * H * .7, rx=8 + 40 * f, ry=-14, rz=35 * easeIn(f), sc=sc, anchor=(.5, 0)), shadow=.3)

OPTS = [('Y1 number rolls 6 to 7', y1), ('Y2 6 falls, 7 drops in', y2), ('Y3 big word, like "excuses"', 'pair'),
        ('Y4 strike 2026, 2027 rises', y4), ('Y5 tile turns over', y5), ('Y6 calendar page tears off', y6)]
rd = edit.src_frames('raw/couple-1080p.mp4', A); frames = []
for i in range(int((B - A) * 30)):
    t = A + i / 30; img = np.frombuffer(rd.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy()
    b = edit.push(img, t); o = edit.frame(img, t).astype(np.float32); frames.append((t, o, b, edit.person_mask(b)))
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '540x960', '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', 'out/yr-v.mp4'], stdin=subprocess.PIPE)
for lab, fn in OPTS:
    for t, o, b, m in frames:
        out = o.copy()
        if fn == 'pair': v10fx.word_pair(out, t, lambda _: m, b, 'resolution', 83.3, '2027', T7, B, .5, H * .2, .62)
        else:
            lay = out.copy(); fn(lay, t); mm = m[..., None] if m.ndim == 2 else m; out = lay * (1 - mm) + out * mm
        f = cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (540, 960))
        cv2.rectangle(f, (0, 0), (540, 54), (255, 255, 255), -1); cv2.putText(f, lab, (14, 38), cv2.FONT_HERSHEY_SIMPLEX, .85, (120, 60, 90), 2, cv2.LINE_AA)
        wr.stdin.write(f.tobytes())
wr.stdin.close(); wr.wait()
FX = glob.glob('/root/.claude/plugins/**/media-use/audio/assets/sfx', recursive=True)[0]
SND = ['click', 'pop', 'whoosh', 'whoosh-short', 'whoosh', 'whoosh-short']
D = B - A; ins = []; fc = ''; mix = ''
for j, s in enumerate(SND):
    ins += ['-ss', str(A), '-t', str(D), '-i', 'raw/couple-1080p.mp4', '-i', f'{FX}/{s}.mp3']
    ms = int((j * D + T7 - A - .05) * 1000); fc += f'[{2*j+1}:a]adelay={ms}|{ms},volume=.3[s{j}];'; mix += f'[s{j}]'
fc = ''.join(f'[{2*j}:a]' for j in range(6)) + 'concat=n=6:v=0:a=1[v];' + fc + f'[v]{mix}amix=inputs=7:normalize=0[a]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-i', 'out/yr-v.mp4', '-filter_complex', fc, '-map', '12:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-shortest', 'year-options.mp4'], check=True)
print('ok')
