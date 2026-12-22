"""'Batao, ek hum hain jinka Monday ka diet plan Monday tak nahi pahunchta' (26.3-29.78 s): six options for the days.
Gagan's head leaves two clear columns of wall: left (x .03-.28, down to y .36) and right (x .63-.86, down to y .40).
Each option is one big, readable object in one of them (her note: the tiles were squashed and the text could not be read).
  1 Desk flip calendar (left): FRI, SAT, SUN pages flip over; the MONDAY page comes, then tears off and falls
  2 Big flip tile (left, R18): one flip tile turns FRI -> SAT -> SUN; it tries MON, fails, and drops back to SUN
  3 Notes checklist (right, R17 'The To-Do'): Fri, Sat, Sun get ticked; Monday gets scribbled out
  4 Day tiles stacked (left): four wide tiles one under another, Monday falls off
  5 Sticky note (right): 'Diet from MONDAY' slaps on the wall, then peels off and falls
  6 Tear-off pad (left): FRI, SAT, SUN pages are torn off and fly away; MONDAY falls with the whole pad"""
import math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gfx import W, H, paste, project, flat, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind

FD = 'fonts/'
WHITE, LAV, MID, DEEP, INK, GREY = (255, 255, 255), (206, 186, 255), (150, 110, 235), (96, 60, 190), (70, 40, 140), (150, 145, 165)
T0, T1, FALL = 26.3, 29.78, 28.89
DAYS = [('FRI', 26.35), ('SAT', 26.74), ('SUN', 27.13), ('MONDAY', 27.6)]
LX, RX = W * .155, W * .745
_F = {}
def f(n, s, w=None):
    k = (n, int(s), w)
    if k not in _F:
        fo = ImageFont.truetype(FD + n, int(s))
        if w:
            try: fo.set_variation_by_axes([w])
            except Exception: pass
        _F[k] = fo
    return _F[k]
_C = {}
def cached(k, fn):
    if k not in _C: _C[k] = fn()
    return _C[k]
def day_at(t):
    i = -1
    for j, (_, ta) in enumerate(DAYS):
        if t >= ta: i = j
    return i
def kout(t): return 1 - easeIn(clamp((t - (T1 - .3)) / .3))
def tick(d, cx, cy, r, col=MID, k=1.):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,))
    if k > 0:
        pts = [(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)]
        n = k * 2
        seg = [pts[0], pts[1]] if n < 1 else pts
        if n < 1: seg = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * n, pts[0][1] + (pts[1][1] - pts[0][1]) * n)]
        elif n < 2: seg = [pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * (n - 1), pts[1][1] + (pts[2][1] - pts[1][1]) * (n - 1))]
        d.line(seg, fill=WHITE + (255,), width=max(3, int(r * .22)), joint='curve')

# ---------------- 1 desk flip calendar ----------------
CW, CH = 500, 560      # drawn at 2x
def cal_page(day, monday=False):
    im = Image.new('RGBA', (CW, CH)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 40, CW - 1, CH - 1), 34, fill=WHITE + (255,))
    d.rounded_rectangle((0, 40, CW - 1, 170), 34, fill=(MID if not monday else DEEP) + (255,)); d.rectangle((0, 130, CW - 1, 170), fill=(MID if not monday else DEEP) + (255,))
    d.text((CW / 2, 105), 'DIET PLAN' if monday else 'THIS WEEK', font=f('Inter.ttf', 44, 800), fill=WHITE + (255,), anchor='mm')
    fo = f('Anton-Regular.ttf', 230 if len(day) <= 3 else 150)
    d.text((CW / 2, 340), day, font=fo, fill=(DEEP if monday else INK) + (255,), anchor='mm')
    if monday: d.text((CW / 2, 480), 'diet starts!', font=f('Inter.ttf', 46, 700), fill=MID + (255,), anchor='mm')
    for x in (CW * .3, CW * .7):                                                     # the two rings
        d.rounded_rectangle((x - 14, 0, x + 14, 80), 14, fill=(200, 196, 214, 255))
    return rgba(im)

def opt1(o, t, P, base):
    if not T0 <= t < T1: return
    i = day_at(t); k_in = backOut(clamp((t - T0) / .35)); vis = clamp((t - T0) / .1) * kout(t)
    def draw(L):
        cx, top = LX, H * .17
        under = DAYS[min(i + 1, 3)][0] if i < 3 else None
        cur = DAYS[max(i, 0)][0]
        # the page under (the next day), then the current page; a page flips up and over on its day
        if i >= 1:
            prev = DAYS[i - 1][0]; kf = clamp((t - DAYS[i][1]) / .3)
            rgb, a = cached(('cp', cur), lambda: cal_page(cur, cur == 'MONDAY'))
            M = project(CW, CH, cx, top, sc=.5 * (.85 + .15 * k_in), anchor=(.5, 0))
            if not (cur == 'MONDAY' and t >= FALL): paste(L, rgb, a, M, vis, shadow=.3)
            if kf < 1:
                rgb2, a2 = cached(('cp', prev), lambda: cal_page(prev))
                M2 = project(CW, CH, cx, top + 20, rx=-175 * easeIn(kf), sc=.5, anchor=(.5, 0))
                if kf < .5: paste(L, rgb2, a2, M2, vis)
            if cur == 'MONDAY' and t >= FALL:                                       # the Monday page tears off and falls
                kd = clamp((t - FALL) / .7); rgb3, a3 = cached(('cp', 'SUN'), lambda: cal_page('SUN'))
                paste(L, rgb3, a3, project(CW, CH, cx, top, sc=.5, anchor=(.5, 0)), vis, shadow=.3)
                M3 = project(CW, CH, cx + W * .05 * kd, top + H * .5 * easeIn(kd), rz=35 * easeIn(kd), rx=20 * kd, sc=.5, anchor=(.5, 0))
                paste(L, rgb, a, M3, vis * (1 - clamp((kd - .75) / .25)), shadow=.3)
        else:
            rgb, a = cached(('cp', cur), lambda: cal_page(cur))
            paste(L, rgb, a, project(CW, CH, cx, top, rx=-60 * (1 - k_in), sc=.5 * (.85 + .15 * k_in), anchor=(.5, 0)), vis, shadow=.3)
    behind(o, base, P, draw)

# ---------------- 2 big flip tile ----------------
TW2, TH2 = 500, 300
def flip_face(day):
    def mk():
        im = Image.new('RGBA', (TW2, TH2)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, TW2 - 1, TH2 - 1), 40, fill=MID + (255,))
        d.text((TW2 / 2, TH2 / 2), day, font=f('Anton-Regular.ttf', 220), fill=WHITE + (255,), anchor='mm')
        d.line((0, TH2 // 2, TW2, TH2 // 2), fill=DEEP + (255,), width=6); return im
    return cached(('ff', day), mk)
def flip_img(old, new, p):
    a, b = flip_face(old), flip_face(new); hh = TH2 // 2; im = Image.new('RGBA', (TW2, TH2))
    im.paste(b.crop((0, 0, TW2, hh)), (0, 0)); im.paste(a.crop((0, hh, TW2, TH2)), (0, hh))
    if p < .5:
        s = max(1, int(hh * (1 - 2 * p))); im.alpha_composite(a.crop((0, 0, TW2, hh)).resize((TW2, s)), (0, hh - s))
    else:
        s = max(1, int(hh * (2 * p - 1))); im.alpha_composite(b.crop((0, hh, TW2, TH2)).resize((TW2, s)), (0, hh))
    return im
def opt2(o, t, P, base):
    if not T0 <= t < T1: return
    names = ['FRI', 'SAT', 'SUN', 'MON']
    i = day_at(t); k_in = backOut(clamp((t - T0) / .35)); vis = clamp((t - T0) / .1) * kout(t)
    if i <= 0: im = flip_face('FRI')
    elif i < 3:
        p = clamp((t - DAYS[i][1]) / .25); im = flip_img(names[i - 1], names[i], p) if p < 1 else flip_face(names[i])
    else:                                                    # tries MON twice, falls back to SUN each time
        def attempt(t0):
            u = (t - t0) / .55
            if 0 <= u < 1: return .42 * math.sin(math.pi * u)
            return None
        p = attempt(DAYS[3][1]); p = p if p is not None else attempt(FALL - .2)
        im = flip_img('SUN', 'MON', p) if p is not None else flip_face('SUN')
    rgb, a = rgba(im)
    lab = cached('lab2', lambda: rgba(_text('diet from Monday', f('Inter.ttf', 50, 700), INK)))
    def draw(L):
        paste(L, rgb, a, project(TW2, TH2, LX, H * .22, rx=10 - 70 * (1 - k_in), sc=.5 * (.85 + .15 * k_in)), vis, shadow=.35)
        if t >= DAYS[3][1] - .1: paste(L, *lab, flat(*lab, LX, H * .292, .5), vis * clamp((t - DAYS[3][1] + .1) / .2))
    behind(o, base, P, draw)

def _text(s, fo, col):
    d = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = d.textbbox((0, 0), s, font=fo)
    im = Image.new('RGBA', (x1 - x0 + 20, y1 - y0 + 20)); ImageDraw.Draw(im).text((10 - x0, 10 - y0), s, font=fo, fill=col + (255,)); return im

# ---------------- 3 notes checklist ----------------
NW, NH = 520, 600
def notes(t):
    im = Image.new('RGBA', (NW, NH)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, NW - 1, NH - 1), 40, fill=(255, 255, 255, 240))
    d.ellipse((36, 48, 66, 78), fill=MID + (255,)); d.text((84, 64), 'Diet plan', font=f('Inter.ttf', 64, 800), fill=INK + (255,), anchor='lm')
    d.line((40, 118, NW - 40, 118), fill=(232, 226, 246, 255), width=3)
    rows = [('Friday', 26.35), ('Saturday', 26.74), ('Sunday', 27.13), ('Monday', 27.6)]
    for j, (nm, ta) in enumerate(rows):
        if t < ta: continue
        y = 180 + j * 112; ka = clamp((t - ta) / .2)
        if nm != 'Monday':
            tick(d, 70, y, 28, MID, clamp((t - ta - .1) / .25))
            d.text((116, y), nm, font=f('Inter.ttf', 64, 700), fill=INK + (int(255 * ka),), anchor='lm')
        else:
            d.ellipse((42, y - 28, 98, y + 28), outline=MID + (255,), width=6)
            d.text((116, y), nm, font=f('Inter.ttf', 64, 800), fill=DEEP + (int(255 * ka),), anchor='lm')
            if t >= FALL:                                    # scribbled out, a loose marker zig-zag
                ks = clamp((t - FALL) / .5); x0, x1 = 105, 105 + 330 * ks
                pts = [(x, y + 10 * math.sin(x / 9)) for x in np.arange(x0, max(x0 + 1, x1), 4)]
                if len(pts) > 1: d.line(pts, fill=MID + (255,), width=10, joint='curve')
    return rgba(im)
def opt3(o, t, P, base):
    if not T0 <= t < T1: return
    k_in = backOut(clamp((t - T0) / .35)); vis = clamp((t - T0) / .1) * kout(t)
    rgb, a = notes(t)
    def draw(L): paste(L, rgb, a, project(NW, NH, RX, H * .245, ry=-12, rx=-50 * (1 - k_in), sc=.48 * (.85 + .15 * k_in)), vis, shadow=.35)
    behind(o, base, P, draw)

# ---------------- 4 stacked day tiles ----------------
SW_, SH_ = 520, 140
def stile(day, done, kt=1.):
    im = Image.new('RGBA', (SW_, SH_)); d = ImageDraw.Draw(im)
    mon = day == 'MONDAY'
    d.rounded_rectangle((0, 0, SW_ - 1, SH_ - 1), 30, fill=((255, 255, 255) if not mon else LAV) + (255,))
    d.text((36, SH_ / 2), day, font=f('Anton-Regular.ttf', 96), fill=INK + (255,), anchor='lm')
    if done: tick(d, SW_ - 64, SH_ / 2, 34, MID, kt)
    else: d.ellipse((SW_ - 98, SH_ / 2 - 34, SW_ - 30, SH_ / 2 + 34), outline=MID + (255,), width=6)
    return rgba(im)
def opt4(o, t, P, base):
    if not T0 <= t < T1: return
    vis = kout(t)
    def draw(L):
        for j, (day, ta) in enumerate(DAYS):
            k = clamp((t - ta) / .35)
            if k <= 0: continue
            y = H * (.155 + .058 * j)
            if day != 'MONDAY':
                kt = clamp((t - ta - .15) / .25); rgb, a = cached(('st', day, round(kt, 2)), lambda: stile(day, True, kt))
                paste(L, rgb, a, project(SW_, SH_, LX, y, rx=-80 * (1 - backOut(k)), sc=.5), clamp(k * 3) * vis, shadow=.3)
            else:
                rgb, a = cached(('st', day), lambda: stile(day, False))
                kd = clamp((t - FALL) / .65) if t >= FALL else 0
                M = project(SW_, SH_, LX + W * .05 * kd, y + H * .5 * easeIn(kd), rz=40 * easeIn(kd), rx=-80 * (1 - backOut(k)), sc=.5)
                paste(L, rgb, a, M, clamp(k * 3) * vis * (1 - clamp((kd - .75) / .25)), shadow=.3)
    behind(o, base, P, draw)

# ---------------- 5 sticky note ----------------
PW = 440
def sticky():
    def mk():
        im = Image.new('RGBA', (PW, PW)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, PW - 1, PW - 1), fill=LAV + (255,)); d.rectangle((0, 0, PW - 1, 54), fill=(190, 166, 250, 255))
        d.text((PW / 2, 150), 'Diet from', font=f('InstrumentSerif-Italic.ttf', 92), fill=INK + (255,), anchor='mm')
        d.text((PW / 2, 280), 'MONDAY', font=f('Anton-Regular.ttf', 150), fill=DEEP + (255,), anchor='mm')
        d.line((70, 370, PW - 70, 362), fill=DEEP + (255,), width=8)
        return rgba(im)
    return cached('sticky', mk)
def opt5(o, t, P, base):
    if not T0 <= t < T1: return
    rgb, a = sticky(); k_in = clamp((t - T0) / .25); vis = kout(t)
    def draw(L):
        sc = .5 * (1.6 - .6 * easeOut(k_in)); rz = -4
        if t < FALL:
            M = project(PW, PW, RX - W * .02, H * .155, rz=rz, rx=0, sc=sc, anchor=(.5, 0))
            paste(L, rgb, a, M, clamp(k_in * 2) * vis, shadow=.35)
        else:                                                # peels from the bottom, then drops
            kp = clamp((t - FALL) / .3); kd = clamp((t - FALL - .25) / .65)
            M = project(PW, PW, RX - W * .02 + W * .04 * kd, H * .155 + H * .5 * easeIn(kd), rz=rz + 30 * easeIn(kd), rx=-55 * easeOut(kp), sc=sc, anchor=(.5, 0))
            paste(L, rgb, a, M, vis * (1 - clamp((kd - .75) / .25)), shadow=.35)
    behind(o, base, P, draw)

# ---------------- 6 tear-off pad ----------------
def pad_page(day):
    def mk():
        im = Image.new('RGBA', (CW, CH - 40)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, CW - 1, CH - 41), fill=WHITE + (255,))
        d.rectangle((0, 0, CW - 1, 120), fill=(DEEP if day == 'MONDAY' else MID) + (255,))
        d.text((CW / 2, 62), 'DIET STARTS' if day == 'MONDAY' else 'DAY', font=f('Inter.ttf', 44, 800), fill=WHITE + (255,), anchor='mm')
        d.text((CW / 2, 310), day, font=f('Anton-Regular.ttf', 230 if len(day) <= 3 else 150), fill=INK + (255,), anchor='mm')
        for x in range(10, CW, 26): d.ellipse((x, 128, x + 8, 136), fill=(225, 220, 238, 255))   # perforation
        return rgba(im)
    return cached(('pp', day), mk)
def opt6(o, t, P, base):
    if not T0 <= t < T1: return
    i = day_at(t); k_in = backOut(clamp((t - T0) / .35)); vis = clamp((t - T0) / .1) * kout(t)
    def draw(L):
        top = H * .17; sc = .5 * (.85 + .15 * k_in)
        kd = clamp((t - FALL) / .7) if t >= FALL else 0                 # the whole pad falls at the end
        dy, rz = H * .5 * easeIn(kd), 25 * easeIn(kd); pv = vis * (1 - clamp((kd - .75) / .25))
        base_page = DAYS[max(i, 0)][0]
        for j in range(3, max(i, 0) - 1, -1):                           # pages under the current one (only the top shows)
            pass
        rgb, a = pad_page(base_page)
        for s in (2, 1):                                                 # the edge of the pad: two pages underneath
            paste(L, rgb * 0 + 236, a, project(CW, CH - 40, LX + 3 * s, top + 6 * s + dy, rz=rz, sc=sc, anchor=(.5, 0)), pv, shadow=.3 if s == 2 else 0)
        paste(L, rgb, a, project(CW, CH - 40, LX, top + dy, rz=rz, rx=-50 * (1 - k_in), sc=sc, anchor=(.5, 0)), pv)
        for j in range(max(i, 0)):                                       # torn pages fly away up and left
            kf = clamp((t - DAYS[j + 1][1]) / .5)
            if kf >= 1: continue
            r2, a2 = pad_page(DAYS[j][0])
            M = project(CW, CH - 40, LX - W * .25 * easeIn(kf), top - H * .12 * math.sin(kf * math.pi * .8), rz=60 * kf, rx=-30 * kf, sc=sc * (1 + .2 * kf), anchor=(.5, 0))
            paste(L, r2, a2, M, vis * (1 - clamp((kf - .6) / .4)), shadow=.25)
    behind(o, base, P, draw)

OPTIONS = [('1 Desk calendar', opt1), ('2 Flip tile', opt2), ('3 Notes list', opt3),
           ('4 Stacked tiles', opt4), ('5 Sticky note', opt5), ('6 Tear-off pad', opt6)]

if __name__ == '__main__':
    import edit, caps12, sys
    A, B = 26.0, 29.9
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        rows = []
        for tt in (26.9, 27.8, 29.2):
            r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(tt), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
            img = np.frombuffer(r, np.uint8).reshape(H, W, 3).copy(); m = edit.person_mask(img)
            row = []
            for nm, fn in OPTIONS:
                oo = img.astype(np.float32); fn(oo, tt, lambda x: m, img); row.append(cv2.resize(np.clip(oo, 0, 255).astype(np.uint8), (270, 480))[:240])
            rows.append(np.hstack(row))
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/wo.jpg', np.vstack(rows)); sys.exit()
    rd = edit.src_frames('raw/couple-1080p.mp4', A); n = int((B - A) * 30)
    cw, chh, bar = 360, 640, 44
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{cw * 3}x{(chh + bar) * 2}', '-r', '30', '-i', '-',
                           '-ss', str(A), '-t', str(B - A), '-i', 'out/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '21',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', 'week-options.mp4'], stdin=subprocess.PIPE)
    holds = {}
    for i in range(n):
        b = rd.stdout.read(W * H * 3); t = A + i / 30
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); mk = {}
        def P(x, _c=mk):
            if 'm' not in _c: _c['m'] = edit.person_mask(x)
            return _c['m']
        cells = []
        for nm, fn in OPTIONS:
            oo = img.astype(np.float32); fn(oo, t, P, img); caps12.draw(oo, t); oo = np.clip(oo, 0, 255).astype(np.uint8)
            if abs(t - 28.4) < 1 / 60: holds[nm] = oo.copy()
            lb = np.full((bar, cw, 3), 255, np.uint8); cv2.putText(lb, nm, (10, 31), cv2.FONT_HERSHEY_SIMPLEX, .8, (150, 70, 96), 2, cv2.LINE_AA)
            cells.append(np.vstack([lb, cv2.resize(oo, (cw, chh), interpolation=cv2.INTER_AREA)]))
        wr.stdin.write(np.vstack([np.hstack(cells[:3]), np.hstack(cells[3:])]).tobytes())
    wr.stdin.close(); wr.wait()
    sw, sh, sb = 540, 960, 64; rows = []
    for r_ in range(2):
        cs = []
        for nm, _ in OPTIONS[r_ * 3:r_ * 3 + 3]:
            lb = np.full((sb, sw, 3), (252, 243, 246), np.uint8); cv2.putText(lb, nm, (14, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (150, 70, 96), 2, cv2.LINE_AA)
            cs.append(np.vstack([lb, cv2.resize(holds[nm], (sw, sh), interpolation=cv2.INTER_AREA)]))
        rows.append(np.hstack(cs))
    cv2.imwrite('week-options.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85]); print('done')
