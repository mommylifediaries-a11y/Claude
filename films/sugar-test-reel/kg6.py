"""'25 kgs in 4 months' (20.36-23.55 s): six options, each copied from one of her reference reels (R15, R17, R18, R20),
made in her colours (light purple + white). Everything sits behind the heads or clear above them; no box behind any word.
  A  R20 dynamic word: huge lowercase word slides in sideways with motion blur, tiny lead-in words
  B  R20 counter: the number rolls 0 -> 25 with a thin progress line that fills month by month
  C  R15 giant caption: a huge tall word rises behind the heads, a thin script line crosses it
  D  R17 moody: a huge serif italic word fades up out of a blur behind the heads
  E  R17 spotlight: the room dims, a soft glow behind her head, a tall serif word glows in it
  F  R18 flip clock: two flip tiles count up to 25, 'kg' and 'in 4 months' beside them
python kg6.py          -> kg-6-options.jpg (style sheet) and kg-6-options.mp4 (all six playing, with the sound)"""
import math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from gfx import W, H, paste, flat, project, clamp, ease, easeOut, easeIn, backOut
from themefx import rgba, behind, lift

FD = 'fonts/'
LAV, LP, DEEP, WHITE = (206, 186, 255), (150, 110, 235), (96, 60, 190), (255, 255, 255)
MID, INK = (128, 84, 230), (78, 44, 160)   # readable on her light wall (her note: the purple words were not visible)
T0, MONTHS, T1 = 20.36, 21.31, 23.55          # '25 kgs' ... 'in 4 months' ... 'SugarFit' (the logo line)

def font(name, size, wght=None):
    f = ImageFont.truetype(FD + name, int(size))
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

_C = {}
def text_im(text, f, fill=WHITE, grad=None):
    k = (text, f.path, f.size, fill, grad, getattr(f, '_w', 0))
    if k in _C: return _C[k]
    d = ImageDraw.Draw(Image.new('L', (1, 1))); x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    pad = int(f.size * .15); w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((pad - x0, pad - y0), text, font=f, fill=255)
    if grad:                                   # vertical gradient fill (top colour, bottom colour)
        g = np.linspace(0, 1, h)[:, None, None]; col = np.float32(grad[0]) * (1 - g) + np.float32(grad[1]) * g
        col = np.repeat(col, w, axis=1)
    else: col = np.zeros((h, w, 3), np.float32) + fill
    a = np.asarray(m).astype(np.float32) / 255
    _C[k] = (col[..., ::-1].astype(np.float32).copy(), a); return _C[k]

def put(lay, im, cx, cy, sc=1., vis=1., shadow=0.):
    rgb, a = im; paste(lay, rgb, a, flat(rgb, a, cx, cy, sc), vis, shadow=shadow)

def out_k(t): return 1 - easeIn(clamp((t - (T1 - .3)) / .3))
def smear(lay_rgb, lay_a, px):
    """horizontal motion blur, px wide"""
    if px < 2: return lay_rgb, lay_a
    k = np.ones((1, int(px)), np.float32) / int(px)
    pm = cv2.filter2D(lay_rgb * lay_a[..., None], -1, k); am = cv2.filter2D(lay_a, -1, k)
    return pm / np.maximum(am, 1e-4)[..., None], am

# ---------- A  R20 dynamic word ----------
def opt_a(o, t, P, base):
    if not T0 <= t < T1: return
    big = text_im('25 kg', font('Inter.ttf', W * .23, 800), MID)
    lead = text_im('she lost', font('Inter.ttf', W * .058, 600), INK)
    tail = text_im('in 4 months', font('Inter.ttf', W * .058, 600), INK)
    k = easeOut(clamp((t - T0) / .38)); x = W * (.5 + .55 * (1 - k))
    drift = W * .015 * clamp((t - T0) / 3)                 # keeps sliding a touch, like R20
    def draw(lay):
        rgb, a = big; rgb2, a2 = smear(rgb, a, 160 * (1 - k) ** 1.5 * (1 - k > .02))
        paste(lay, rgb2, a2, flat(rgb2, a2, x - drift, H * .238), out_k(t), shadow=.18)
        put(lay, lead, W * .22, H * .155, vis=clamp((t - T0) / .2) * (1 - clamp((t - MONTHS) / .12)) * out_k(t))
        put(lay, tail, W * .28, H * .155, vis=clamp((t - MONTHS) / .2) * out_k(t))
    behind(o, base, P, draw)

# ---------- B  R20 counter + progress line ----------
def opt_b(o, t, P, base):
    if not T0 <= t < T1: return
    kc = easeOut(clamp((t - T0) / 1.0)); n = int(round(25 * kc))
    num = text_im(f'{n}', font('Inter.ttf', W * .2, 800), MID)
    kg = text_im('kg', font('Inter.ttf', W * .075, 800), INK)
    lab = text_im('in 4 months', font('Inter.ttf', W * .052, 600), INK)
    vis = clamp((t - T0) / .15) * out_k(t)
    def draw(lay):
        put(lay, num, W * .38, H * .163, sc=.9 + .1 * backOut(clamp((t - T0) / .3)), vis=vis, shadow=.18)
        put(lay, kg, W * .57, H * .15, vis=vis)
        x0, x1, y = int(W * .24), int(W * .76), int(H * .213)
        cv2.line(lay, (x0, y), (x1, y), (232, 222, 250), 6, cv2.LINE_AA)
        kb = easeOut(clamp((t - T0 - .2) / 1.3)); xe = int(x0 + (x1 - x0) * kb)
        cv2.line(lay, (x0, y), (xe, y), MID[::-1], 10, cv2.LINE_AA)
        for i in range(5):
            xx = int(x0 + (x1 - x0) * i / 4)
            cv2.circle(lay, (xx, y), 9, (MID[::-1] if xe >= xx - 2 else (232, 222, 250)), -1, cv2.LINE_AA)
        put(lay, lab, W * .66, H * .182, vis=clamp((t - MONTHS) / .2) * out_k(t))
    behind(o, base, P, draw)

# ---------- C  R15 giant caption + script ----------
def opt_c(o, t, P, base):
    if not T0 <= t < T1: return
    big = text_im('25 KG', font('Anton-Regular.ttf', W * .36), MID)
    scr = text_im('in 4 months', font('InstrumentSerif-Italic.ttf', W * .11), WHITE)
    k = easeOut(clamp((t - T0) / .45))
    def draw(lay):
        put(lay, big, W * .47, H * (.228 + .05 * (1 - k)), sc=.94 + .06 * k + .015 * clamp((t - T0) / 3), vis=clamp(k * 1.6) * out_k(t), shadow=.15)
    behind(o, base, P, draw)
    ks = easeOut(clamp((t - MONTHS) / .4))          # the script line crosses in front, above the faces
    if ks > 0:
        rgb, a = lift(*scr, blur=9, op=.75, dy=4)
        paste(o, rgb, a, flat(rgb, a, W * (.5 - .06 * (1 - ks)), H * .205), ks * out_k(t))

# ---------- D  R17 moody serif italic ----------
def opt_d(o, t, P, base):
    if not T0 <= t < T1: return
    big = text_im('25 kg', font('InstrumentSerif-Italic.ttf', W * .28), MID)
    sm = text_im('IN 4 MONTHS', font('Inter.ttf', W * .05, 700), INK)
    k = easeOut(clamp((t - T0) / .55))
    def draw(lay):
        rgb, a = big
        if k < 1:
            r = int(30 * (1 - k)) * 2 + 1; rgb = cv2.GaussianBlur(rgb, (r, r), 0); a = cv2.GaussianBlur(a, (r, r), 0)
        g = cv2.GaussianBlur(a, (0, 0), 22) * .35                     # soft glow, light purple
        paste(lay, np.zeros_like(rgb) + np.float32(LAV[::-1]), g, flat(rgb, a, W * .46, H * .232, 1.06 - .06 * k), k * out_k(t))
        paste(lay, rgb, a, flat(rgb, a, W * .46, H * .232, 1.06 - .06 * k + .01 * clamp((t - T0) / 3)), k * out_k(t))
        put(lay, sm, W * .3, H * .133, vis=clamp((t - MONTHS) / .25) * out_k(t))
    behind(o, base, P, draw)

# ---------- E  R17 spotlight ----------
def opt_e(o, t, P, base):
    if not T0 <= t < T1: return
    k = ease(clamp((t - T0) / .45)) * out_k(t)
    m = P(base)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if 'glow' not in _C:
        d = ((xx - W * .58) / (W * .42)) ** 2 + ((yy - H * .2) / (H * .17)) ** 2
        _C['glow'] = np.exp(-d * 1.6)[..., None]
    gl = _C['glow']
    dim = 1 - .62 * k * (1 - m) * (1 - gl * .8)                   # the room dims, people and the glow stay
    o *= dim
    o += (np.float32(LP[::-1]) * gl * .35 * k) * (1 - m)
    big = text_im('25 KG', font('PlayfairDisplay.ttf', W * .24, 800), grad=(WHITE, LAV))
    sm = text_im('in 4 months', font('Inter.ttf', W * .058, 600), WHITE)
    def draw(lay):
        put(lay, big, W * .5, H * .215, sc=1.04 - .04 * easeOut(clamp((t - T0) / .6)), vis=k, shadow=.0)
        put(lay, sm, W * .5, H * .135, vis=clamp((t - MONTHS) / .25) * out_k(t))
    behind(o, base, P, draw)

# ---------- F  R18 flip clock ----------
TW_, TH_ = int(W * .2), int(H * .115)
def tile(d):
    k = ('tile', d)
    if k in _C: return _C[k]
    im = Image.new('RGBA', (TW_, TH_)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, TW_ - 1, TH_ - 1), int(TW_ * .12), fill=LP + (255,))
    dr.text((TW_ / 2, TH_ / 2), d, font=font('Anton-Regular.ttf', TH_ * .78), fill=WHITE + (255,), anchor='mm')
    dr.line((0, TH_ // 2, TW_, TH_ // 2), fill=DEEP + (255,), width=4)
    _C[k] = im; return im

def flip_im(old, new, p):
    """the top flap of the old digit folds down onto the new one"""
    a, b = tile(old), tile(new); hh = TH_ // 2
    im = Image.new('RGBA', (TW_, TH_))
    im.paste(b.crop((0, 0, TW_, hh)), (0, 0)); im.paste(a.crop((0, hh, TW_, TH_)), (0, hh))
    if p < .5:
        s = max(1, int(hh * (1 - 2 * p))); f = a.crop((0, 0, TW_, hh)).resize((TW_, s))
        im.alpha_composite(f.point(lambda v: v), (0, hh - s))
    else:
        s = max(1, int(hh * (2 * p - 1))); f = b.crop((0, hh, TW_, TH_)).resize((TW_, s))
        im.alpha_composite(f, (0, hh))
    return im

def opt_f(o, t, P, base):
    if not T0 <= t < T1: return
    seq = [f'{v:02d}' for v in (0, 5, 10, 15, 20, 25)]; step = .16
    i = int(clamp((t - T0 - .2) / step, 0, len(seq) - 1)); p = clamp((t - T0 - .2) / step - i, 0, 1) if i < len(seq) - 1 else 1
    cur, nxt = seq[i], seq[min(i + 1, len(seq) - 1)]
    k = backOut(clamp((t - T0) / .3))
    kg = text_im('kg', font('Inter.ttf', W * .08, 800), INK)
    lab = text_im('in 4 months', font('Inter.ttf', W * .055, 600), INK)
    def draw(lay):
        for j in range(2):
            im = flip_im(cur[j], nxt[j], p) if cur[j] != nxt[j] else tile(cur[j])
            rgb, a = rgba(im)
            M = project(TW_, TH_, W * (.2 + .215 * j), H * .185, rx=8, sc=.85 + .15 * k)
            paste(lay, rgb, a, M, clamp((t - T0) / .15) * out_k(t), shadow=.3)
        put(lay, kg, W * .56, H * .2, vis=clamp((t - T0 - .3) / .2) * out_k(t), shadow=.15)
        put(lay, lab, W * .66, H * .152, vis=clamp((t - MONTHS) / .25) * out_k(t), shadow=.15)
    behind(o, base, P, draw)

OPTIONS = [('A  R20 dynamic word', opt_a), ('B  R20 counter + line', opt_b), ('C  R15 giant caption', opt_c),
           ('D  R17 moody italic', opt_d), ('E  R17 spotlight', opt_e), ('F  R18 flip clock', opt_f)]

if __name__ == '__main__':
    import edit, caps12
    A, B = 20.0, 23.9
    rd = edit.src_frames('raw/couple-1080p.mp4', A); n = int((B - A) * 30)
    cw, chh, bar = 360, 640, 44
    names = [nm for nm, _ in OPTIONS]
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{cw * 3}x{(chh + bar) * 2}', '-r', '30', '-i', '-',
                           '-ss', str(A), '-t', str(B - A), '-i', 'out/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '21',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', 'kg-6-options.mp4'], stdin=subprocess.PIPE)
    holds = {}
    for i in range(n):
        b = rd.stdout.read(W * H * 3); t = A + i / 30
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        s = 1 + .035 * (t - A) / (B - A)                    # a slow push-in (camera move)
        M = cv2.getRotationMatrix2D((W * .55, H * .35), 0, s); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        mk = {}
        def P(x, _c=mk):
            if 'm' not in _c: _c['m'] = edit.person_mask(x)
            return _c['m']
        cells = []
        for nm, fn in OPTIONS:
            o = img.astype(np.float32); fn(o, t, P, img); caps12.draw(o, t)
            o = np.clip(o, 0, 255).astype(np.uint8)
            if abs(t - 22.4) < 1 / 60: holds[nm] = o.copy()
            c = cv2.resize(o, (cw, chh), interpolation=cv2.INTER_AREA)
            lb = np.full((bar, cw, 3), 255, np.uint8); cv2.putText(lb, nm, (10, 31), cv2.FONT_HERSHEY_SIMPLEX, .75, (150, 70, 96), 2, cv2.LINE_AA)
            cells.append(np.vstack([lb, c]))
        wr.stdin.write(np.vstack([np.hstack(cells[:3]), np.hstack(cells[3:])]).tobytes())
    wr.stdin.close(); wr.wait()
    sw, sh, sb = 540, 960, 64
    rows = []
    for r in range(2):
        cs = []
        for nm in names[r * 3:r * 3 + 3]:
            lb = np.full((sb, sw, 3), (252, 243, 246), np.uint8); cv2.putText(lb, nm, (14, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.05, (150, 70, 96), 2, cv2.LINE_AA)
            cs.append(np.vstack([lb, cv2.resize(holds[nm], (sw, sh), interpolation=cv2.INTER_AREA)]))
        rows.append(np.hstack(cs))
    cv2.imwrite('kg-6-options.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85]); print('done')
