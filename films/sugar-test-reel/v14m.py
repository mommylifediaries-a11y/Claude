"""Monday line (27.3-29.8 s): her three picks from the 3D board, as video to compare. 1 clipboard, 2 desk calendar, 3 sticky notes.
Blender renders in out/chart (blender/chart.py, blender/monday5.py). Run: python v14m.py -> monday-3d-123.mp4"""
import subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, caps12, v14a, v9fx
from gfx import W, H, clamp, easeOut, easeIn, backOut
FPS = 30; A, B = 27.3, 29.8; CH = 'out/chart/'
_c = {}
def img(p):
    if p not in _c: _c[p] = np.asarray(Image.open(CH + p).convert('RGBA')).astype(np.float32)
    return _c[p]
def place(o, im, s, cx, cy, ref_box, anchor, vis=1., rot=0., dy=0.):
    """draw render 'im' scaled by s so that ref_box (x0,y0,x1,y1 in render px) top-centre sits at anchor"""
    x0, y0, x1, y1 = ref_box
    M = np.float32([[s, 0, anchor[0] - s * (x0 + x1) / 2], [0, s, anchor[1] - s * y0 + dy]])
    if rot:
        R = cv2.getRotationMatrix2D((anchor[0], anchor[1] + s * (y1 - y0) / 2 + dy), rot, 1.); M = (np.vstack([R, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
    w = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    a = w[..., 3:4] / 255 * vis
    # soft shadow
    sh = cv2.GaussianBlur(a, (0, 0), 14)[..., None] if a.ndim == 3 else a
    sh = np.roll(sh, (14, 8), (0, 1)) * .35
    o[:] = o * (1 - sh) + np.float32([60, 30, 40]) * sh
    o[:] = o * (1 - a) + w[..., 2::-1] * a
def bbox(p):
    a = img(p)[..., 3]; ys, xs = np.where(a > 8); return xs.min(), ys.min(), xs.max(), ys.max()
def scale_pop(t, t0, d=.35): return .25 + .75 * backOut(clamp((t - t0) / d), 1.8)

def clip(o, t):    # 1 clipboard
    fb = bbox('clip_p0.png'); s = 330 / (fb[2] - fb[0]); anc = (W * .17, H * .115)
    ko = easeIn(clamp((t - 29.55) / .22)); vis = clamp((t - 27.75) / .1) * (1 - ko)
    if t < 27.75 or vis <= 0: return
    sw = ['clip_s-90.png', 'clip_s-76.png', 'clip_s-62.png', 'clip_s-50.png', 'clip_s-42.png', 'clip_s-37.png']
    k = (t - 27.75) / .3
    if k < 1: p = sw[min(5, int(k * 6))]
    else: p = 'clip_p%d.png' % (0 + (t >= 28.05) + (t >= 28.3) + (t >= 28.55) + (t >= 28.95))
    place(o, img(p), s * (1 - .25 * ko), 0, 0, fb, anc, vis, dy=60 * ko)
def cal(o, t):     # 2 desk calendar
    fb = bbox('cal_F.png'); s = 330 / (fb[2] - fb[0]); anc = (W * .17, H * .15)
    ko = easeIn(clamp((t - 29.55) / .22)); vis = clamp((t - 27.75) / .1) * (1 - ko)
    if t < 27.75 or vis <= 0: return
    pages = [(27.75, 'F'), (28.1, 'S'), (28.4, 'U'), (28.95, 'M')]
    cur = [p for tt, p in pages if t >= tt][-1]; tf = [tt for tt, p in pages if t >= tt][-1]
    flip = clamp((t - tf) / .12) if tf > 27.75 else 1
    sc = s * scale_pop(t, 27.75) * (1 + .05 * np.sin(np.pi * flip) if tf > 27.75 else 1) * (1 - .25 * ko)
    place(o, img('cal_%s.png' % cur), sc, 0, 0, fb, anc, vis, dy=60 * ko)
def notes(o, t):   # 3 sticky notes
    fb = bbox('note_3_0.png'); fb0 = bbox('note_0.png'); full = (min(fb0[0], fb[0]), min(fb0[1], fb[1]), max(fb0[2], fb[2]), max(fb0[3], fb[3]))
    s = 320 / (full[2] - full[0]); anc = (W * .17, H * .125)
    end = clamp((t - 29.6) / .18)
    for i, t0 in enumerate([27.8, 28.05, 28.3]):
        if t >= t0: place(o, img('note_%d.png' % i), s * (1 + .3 * (1 - easeOut(clamp((t - t0) / .14)))), 0, 0, full, anc, clamp((t - t0) / .08) * (1 - end))
    if t >= 28.6:
        u = t - 28.95
        if u < 0: p, dy, rot = 'note_3_0.png', 0, 0
        else:
            p = 'note_3_%d.png' % min(75, 15 * int(u / .06)); fall = easeIn(clamp((u - .3) / .45)); dy, rot = 700 * fall, -25 * fall
        place(o, img(p), s * (1 + .3 * (1 - easeOut(clamp((t - 28.6) / .14)))), 0, 0, full, anc, clamp((t - 28.6) / .08) * (1 - (end if t < 28.95 else 0)), rot=rot, dy=dy)
DESIGNS = [('1', clip, [('whoosh-short', 27.72, .3), ('click-soft', 28.05, .35), ('click-soft', 28.3, .35), ('click-soft', 28.55, .35), ('impact-bass-1', 28.95, .3)]),
           ('2', cal, [('pop', 27.75, .3), ('page', 28.1, .4), ('page', 28.4, .4), ('stamp', 28.95, .45)]),
           ('3', notes, [('pop', 27.8, .25), ('pop', 28.05, .25), ('pop', 28.3, .25), ('pop', 28.6, .25), ('paper-fast', 28.95, .4)])]
def badge(o, n):
    im = Image.new('RGBA', (90, 90)); d = ImageDraw.Draw(im); d.ellipse((0, 0, 89, 89), fill=(124, 92, 214, 255))
    d.text((45, 45), n, font=ImageFont.truetype('fonts/Inter.ttf', 52), fill=(255, 255, 255), anchor='mm')
    a = np.asarray(im).astype(np.float32); x, y = int(W * .82), int(H * .13); al = a[..., 3:4] / 255
    o[y:y + 90, x:x + 90] = o[y:y + 90, x:x + 90] * (1 - al) + a[..., 2::-1] * al
if __name__ == '__main__':
    outs = []
    for n, fn, sfx in DESIGNS:
        vid = f'out/v14m-{n}.mp4'; rd = edit.src_frames('raw/couple-1080p.mp4', A)
        wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
        for i in range(int((B - A) * FPS)):
            t = A + i / FPS; fr = np.frombuffer(rd.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy()
            o = edit.push(fr, t).astype(np.float32); fn(o, t); caps12.draw(o, t); badge(o, n)
            wr.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
        wr.stdin.close(); wr.wait(); rd.kill()
        v14a.SFX = sfx; v14a.mix_audio(A, B, vid, f'out/v14m-{n}-a.mp4'); outs.append(f'out/v14m-{n}-a.mp4')
    open('out/v14m.txt', 'w').write(''.join(f"file '{p.split('/')[-1]}'\n" for p in outs))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'out/v14m.txt', '-c', 'copy', 'monday-3d-123.mp4'], check=True)
    print('wrote monday-3d-123.mp4')

# ---------- her note (22 Dec): the notes sat on the very edge and their grey did not match the theme.
# Same idea, redrawn in the reel's own look (white cards, lilac, Poppins, the same soft shadow as the other cards),
# moved in from the edge into a 2 x 2 grid, and drawn behind Gagan (person mask) so nothing sits on his head ----------
from gfx import project, paste
from themefx import behind, rgba, cached
_INK, _MID, _DEEP, _LIL = (60, 52, 70), (150, 110, 235), (110, 70, 200), (236, 230, 248)
def _note(day, tick):
    s, q = 140, 3; S = 150 * q; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S - 1, S - 1), 22 * q, fill=(255, 255, 255, 255))
    d.rounded_rectangle((0, 0, S - 1, 44 * q), 22 * q, fill=_LIL + (255,)); d.rectangle((0, 22 * q, S - 1, 44 * q), fill=_LIL + (255,))
    d.text((S / 2, 23 * q), day, font=ImageFont.truetype('fonts/Poppins-SemiBold.ttf', 30 * q), fill=_DEEP + (255,), anchor='mm')
    cx, cy, r = S / 2, 97 * q, 29 * q
    if tick:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=_MID + (255,))
        d.line([(cx - 13 * q, cy + 1 * q), (cx - 4 * q, cy + 10 * q), (cx + 14 * q, cy - 10 * q)], fill=(255, 255, 255, 255), width=7 * q, joint='curve')
    else:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(200, 176, 255, 255), width=4 * q)
    return rgba(im.resize((s, s), Image.LANCZOS))
NOTES = [('FRI', 27.80, .15, .13), ('SAT', 28.05, .285, .13), ('SUN', 28.30, .15, .213), ('MON', 28.60, .285, .213)]
FALL = 28.95; N_END = 29.62
def notes2(o, t, base):
    if not NOTES[0][1] <= t < N_END + .2: return
    end = easeIn(clamp((t - N_END) / .18))
    def draw(L):
        for day, t0, x, y in NOTES:
            k = clamp((t - t0) / .3)
            if k <= 0: continue
            rgb, a = cached(('note2', day), lambda: _note(day, day != 'MON'))
            cx, cy, rz = W * x, H * y + H * .015 * (1 - easeOut(k)), (-4, 3, 2, -3)[[n[0] for n in NOTES].index(day)]
            sc = (.55 + .45 * backOut(k, 1.6)) * (1 - .15 * end); vis = clamp(k / .2) * (1 - end)
            if day == 'MON' and t >= FALL:   # Monday never comes: it tips off and falls away
                u = clamp((t - FALL) / .5); cy += H * .35 * easeIn(u); rz += 38 * easeIn(u); vis *= 1 - clamp((u - .6) / .4)
            paste(L, rgb, a, project(a.shape[1], a.shape[0], cx, cy, ry=-25 * (1 - easeOut(k)), rz=rz, sc=sc), vis, shadow=.3)
    behind(o, base, edit.person_mask, draw)

# ---------- her note (22 Dec): keep the idea, but it is about the diet plan - one card in the look of the PDF diet chart card:
# 'Diet plan  starts Monday', a strip Fri Sat Sun ticked off one by one, Monday waiting; on 'Monday tak nahi pahunchta'
# 'starts Monday' is struck through and the Monday chip drops off. Drawn behind Gagan, in from the edge ----------
_LP = (200, 176, 255)
CW, CH_ = 300, 190
CARD0, TICKS, MON0, FALL2, CEND = 27.62, [27.80, 28.05, 28.30], 28.60, 28.95, 29.62
_PS = lambda n: ImageFont.truetype(v9fx.F_SANS, n)   # her note: follow the template - the PDF diet chart's font, paper, purples and X
_TP, _TL, _TI = v9fx.LP, (222, 214, 240), (60, 50, 80)
CY0 = 82   # top of the day chips in the card
def _chip(d, x, y, q, day, state):    # state: 0 empty, 1 ticked, 2 Monday, 3 Monday highlighted
    w, h = 58 * q, 84 * q
    if state == 3: d.rounded_rectangle((x, y, x + w, y + h), 12 * q, fill=_TP + (255,))
    elif state == 2: d.rounded_rectangle((x, y, x + w, y + h), 12 * q, fill=(255, 255, 255, 255), outline=_TP + (255,), width=3 * q)
    else: d.rounded_rectangle((x, y, x + w, y + h), 12 * q, fill=_TL + (255,))
    d.text((x + w / 2, y + 21 * q), day, font=_PS(19 * q), fill=((255, 255, 255) if state == 3 else _TI) + (255,), anchor='mm')
    cx, cy, r = x + w / 2, y + 56 * q, 15 * q
    if state == 1:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=_TP + (255,))
        d.line([(cx - 7 * q, cy), (cx - 2 * q, cy + 5 * q), (cx + 8 * q, cy - 6 * q)], fill=(255, 255, 255, 255), width=4 * q, joint='curve')
    elif state == 2: d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=_TL + (255,), width=3 * q)
# her note (22 Dec): Friday ticks, Saturday ticks, and by Sunday the whole plan drops - it never reaches Monday.
# Monday is marked START so the idea reads at once; a purple progress line runs day to day towards it
CH_ = 205; DAYS_T = [27.90, 28.30, 28.70]; DROP = 28.95   # Fri tick, Sat tick, the line reaches Sun; the plan comes loose on 'Monday tak nahi'
def _card2(prog, nt):
    q = 3; w, h = CW * q, CH_ * q; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); fold = 40 * q
    d.polygon([(0, 0), (w - fold, 0), (w, fold), (w, h), (0, h)], fill=(255, 255, 255, 255))
    d.polygon([(w - fold, 0), (w - fold, fold), (w, fold)], fill=_TL + (255,))
    d.text((24 * q, 42 * q), 'Weekly Diet Plan', font=_PS(27 * q), fill=_TI + (255,), anchor='lm')
    for i, day in enumerate(['FRI', 'SAT', 'SUN']): _chip(d, (22 + i * 66) * q, CY0 * q, q, day, 1 if i < nt else 0)
    x, y = (22 + 3 * 66) * q, CY0 * q; cw, chh = 58 * q, 84 * q        # Monday: where the diet starts
    d.rounded_rectangle((x, y, x + cw, y + chh), 12 * q, fill=_TP + (255,))
    d.text((x + cw / 2, y + 26 * q), 'MON', font=_PS(19 * q), fill=(255, 255, 255, 255), anchor='mm')
    d.text((x + cw / 2, y + 58 * q), 'START', font=_PS(13 * q), fill=(255, 255, 255, 255), anchor='mm')
    yb = (CY0 + 100) * q; x0, x1 = 22 * q, (22 + 3 * 66 + 58) * q
    d.rounded_rectangle((x0, yb, x1, yb + 6 * q), 3 * q, fill=_TL + (255,))
    if prog > 0: d.rounded_rectangle((x0, yb, x0 + (x1 - x0) * prog, yb + 6 * q), 3 * q, fill=_TP + (255,))
    return rgba(im.resize((CW, CH_), Image.LANCZOS))
def diet_card(o, t, base):
    if not CARD0 <= t < CEND + .2: return
    k = clamp((t - CARD0) / .35)
    nt = sum(t >= x for x in DAYS_T[:2])
    # the line runs to the middle of each day as it comes: Fri .11, Sat .37, Sun .63 (Monday would be .89 - it never gets there)
    tg = [(CARD0, 0.), (DAYS_T[0], .11), (DAYS_T[1], .37), (DAYS_T[2], .63)]
    prog = 0.
    for (ta, pa), (tb, pb) in zip(tg, tg[1:]): prog = pa + (pb - pa) * easeOut(clamp((t - tb + .3) / .3)) if t >= tb - .3 else prog
    prog = round(prog * 40) / 40
    rgb, a = cached(('diet3', nt, prog), lambda: _card2(prog, nt))
    sc = 1.1 * (.6 + .4 * backOut(k, 1.5)); vis = clamp(k / .2)
    cx0, cy0 = W * .215, H * .175 + H * .015 * (1 - easeOut(k))
    # the drop: it comes loose at the right, swings down on its top-left corner, then falls away
    u1 = clamp((t - DROP) / .3); u2 = clamp((t - DROP - .3) / .45)
    ang = 28 * backOut(u1, 1.4) + 30 * easeIn(u2)
    px, py = cx0 - CW / 2 * sc, cy0 - CH_ / 2 * sc
    r = math.radians(ang); vx, vy = CW / 2 * sc, CH_ / 2 * sc
    cx = px + vx * math.cos(r) - vy * math.sin(r); cy = py + vx * math.sin(r) + vy * math.cos(r) + H * .45 * easeIn(u2)
    vis *= 1 - clamp((u2 - .55) / .45)
    def draw(L):
        paste(L, rgb, a, project(CW, CH_, cx, cy, ry=-25 * (1 - easeOut(k)), rz=ang, sc=sc), vis, shadow=.35)
    behind(o, base, edit.person_mask, draw)
