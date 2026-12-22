"""Part 5 of the SugarFit reel (source 64.72-80.10 s): same look as parts 1-4 (her captions caps13, the leak on the cuts,
white cards in the template, everything behind the person mask).
 64.9  Gagan: 'Par office, ghar, Udvir' - three white pills pop on the wall right of his head, one per word (icon + word);
       on 'manage karna mushkil' they crowd together and tip, then leave with the cut
 69.93 cut  'Actually nahi' (her punch-in on 'nahi')
 71.07 'dedicated coaches' - the SugarFit doctors & coaches screen on the phone (her v12 pick)
 73.40 cut  Avni: '24 by 7 support, guidance and accountability' - the split she liked (video slides down under a wavy edge),
       in the panel three white cards come in one per word: 24x7 Support, Guidance, Accountability
 77.72 'a plan that fits your needs' - the plan screen on the phone
Run: python v14e.py still t... | python v14e.py render 64.72 80.10 sugarfit-v14-part5.mp4"""
import subprocess, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, caps13, v14a, v14c, gfx
from gfx import W, H, clamp, easeOut, easeIn, backOut, project, paste
from themefx import behind, rgba, cached
FPS = 30
LEAKS = {69.93: (1, .1), 73.40: (0, 0)}
MID, DEEP, INK, LP, LIL = (150, 110, 235), (110, 70, 200), (60, 52, 70), (200, 176, 255), (236, 230, 248)
PS = lambda n: ImageFont.truetype('fonts/Poppins-SemiBold.ttf', n)

def _icon(d, kind, cx, cy, r, q):
    """simple line icons in white on the purple circle"""
    wl = 5 * q; c = (255, 255, 255, 255)
    if kind == 'office':
        d.rounded_rectangle((cx - r * .55, cy - r * .3, cx + r * .55, cy + r * .45), 4 * q, outline=c, width=wl)
        d.rounded_rectangle((cx - r * .22, cy - r * .5, cx + r * .22, cy - r * .3), 3 * q, outline=c, width=wl)
        d.line([(cx - r * .55, cy + r * .02), (cx + r * .55, cy + r * .02)], fill=c, width=wl)
    elif kind == 'home':
        d.line([(cx - r * .6, cy - r * .02), (cx, cy - r * .55), (cx + r * .6, cy - r * .02)], fill=c, width=wl, joint='curve')
        d.rectangle((cx - r * .4, cy - r * .1, cx + r * .4, cy + r * .5), outline=c, width=wl)
        d.rectangle((cx - r * .12, cy + r * .15, cx + r * .12, cy + r * .5), fill=c)
    elif kind == 'kid':
        d.ellipse((cx - r * .2, cy - r * .58, cx + r * .2, cy - r * .18), outline=c, width=wl)
        d.arc((cx - r * .45, cy - r * .1, cx + r * .45, cy + r * .9), 180, 360, fill=c, width=wl)
        d.line([(cx - r * .45, cy + r * .4), (cx + r * .45, cy + r * .4)], fill=c, width=wl)
    elif kind == 'clock':
        d.ellipse((cx - r * .55, cy - r * .55, cx + r * .55, cy + r * .55), outline=c, width=wl)
        d.line([(cx, cy - r * .32), (cx, cy), (cx + r * .25, cy + r * .15)], fill=c, width=wl, joint='curve')
    elif kind == 'chat':
        d.rounded_rectangle((cx - r * .55, cy - r * .45, cx + r * .55, cy + r * .25), 10 * q, outline=c, width=wl)
        d.polygon([(cx - r * .25, cy + r * .2), (cx - r * .3, cy + r * .55), (cx + r * .05, cy + r * .2)], fill=c)
        for i in (-1, 0, 1): d.ellipse((cx + i * r * .25 - 4 * q, cy - r * .12 - 4 * q, cx + i * r * .25 + 4 * q, cy - r * .12 + 4 * q), fill=c)
    elif kind == 'target':
        d.ellipse((cx - r * .55, cy - r * .55, cx + r * .55, cy + r * .55), outline=c, width=wl)
        d.line([(cx - r * .28, cy), (cx - r * .06, cy + r * .22), (cx + r * .3, cy - r * .2)], fill=c, width=wl + q, joint='curve')

# ---------- 64.9 'office, ghar, Udvir': three pills on the wall right of Gagan's head ----------
PILLS = [('office', 'Office', 64.98, .16), ('home', 'Ghar', 65.86, .235), ('kid', 'Udvir', 66.38, .31)]
P_END = 69.90; CROWD = 68.95     # 'mushkil'
def _pill(kind, word):
    q = 3; h = 112; w = 118 + int(PS(46).getlength(word)) + 40
    im = Image.new('RGBA', (w * q, h * q)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * q - 1, h * q - 1), h * q / 2, fill=(255, 255, 255, 255))
    r = 42 * q; cx, cy = 16 * q + r, h * q / 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=MID + (255,)); _icon(d, kind, cx, cy, r, q)
    d.text((118 * q, cy), word, font=PS(46 * q), fill=INK + (255,), anchor='lm')
    return rgba(im.resize((w, h), Image.LANCZOS))
def pills(o, t, base):
    if not PILLS[0][2] <= t < P_END: return
    ko = easeIn(clamp((t - (P_END - .3)) / .3)); kc = v14c._ss((t - CROWD) / .45)
    def draw(L):
        for j, (kind, word, t0, y) in enumerate(PILLS):
            k = clamp((t - t0) / .32)
            if k <= 0: continue
            rgb, a = cached(('pill', kind), lambda: _pill(kind, word))
            cx = W * .725 + W * .35 * ko; cy = H * y + H * .015 * (1 - easeOut(k))
            cy += (H * .235 - cy) * .45 * kc                                    # 'mushkil': they crowd together and tip
            rz = (-3, 2, -1)[j] + (9, -7, 6)[j] * kc
            paste(L, rgb, a, project(a.shape[1], a.shape[0], cx, cy, ry=-30 * (1 - easeOut(k)), rz=rz, sc=.6 + .4 * backOut(k, 1.7)), clamp(k / .2) * (1 - ko), shadow=.35)
    behind(o, base, edit.person_mask, draw)

# ---------- 73.8-77.66 the split: Avni slides down, three cards in the panel ----------
S0, S1, S_SHIFT, S_Y = 73.80, 78.05, .22, .37   # her face stays clear of the captions
CARDS = [('clock', '24x7', 'Support', 73.96), ('chat', '', 'Guidance', 76.14), ('target', '', 'Accountability', 77.08)]
def _sk(t):
    if not S0 <= t < S1: return 0.
    return v14c._ss((t - S0) / .55) * (1 - v14c._ss((t - (S1 - .5)) / .5))
def split_video(img, t):
    k = _sk(t)
    if k <= 0: return img
    return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, H * S_SHIFT * k]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
CW_, CH2 = 300, 330
def _card(kind, big, word):
    q = 3; im = Image.new('RGBA', (CW_ * q, CH2 * q)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, CW_ * q - 1, CH2 * q - 1), 30 * q, fill=(255, 255, 255, 255))
    r = 62 * q; cx, cy = CW_ * q / 2, 96 * q
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=MID + (255,)); _icon(d, kind, cx, cy, r, q)
    if big: d.text((cx, 208 * q), big, font=PS(60 * q), fill=DEEP + (255,), anchor='mm')
    d.text((cx, (270 if big else 236) * q), word, font=PS((44 if len(word) < 10 else 34) * q), fill=INK + (255,), anchor='mm')
    return rgba(im.resize((CW_, CH2), Image.LANCZOS))
_PAN = {}
def support(o, t, base):
    k = _sk(t)
    if k <= 0: return
    if 'bg' not in _PAN: _PAN['bg'] = v14c.BG().copy() * np.ones((H, W, 3), np.float32)
    pan = _PAN['bg'].copy()
    for j, (kind, big, word, t0) in enumerate(CARDS):                    # one card per word
        kc = clamp((t - t0) / .35)
        if kc <= 0: continue
        rgb, a = cached(('scard', word), lambda: _card(kind, big, word))
        paste(pan, rgb, a, project(CW_, CH2, W * (.2 + .3 * j), H * .195 + H * .02 * (1 - easeOut(kc)), ry=-30 * (1 - easeOut(kc)), sc=(.6 + .4 * backOut(kc, 1.6)) * .98), clamp(kc / .2), shadow=.3)
    pic = cv2.warpAffine(pan, np.float32([[1, 0, 0], [0, 1, -H * S_Y * (1 - k)]]), (W, H))     # the panel comes down with its curve
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    e = H * (-.05 + (S_Y + .05) * k) + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1 + t * 2) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6 - t * 1.4)
    mm = np.clip((e[None, :] - ys) / 2.5, 0, 1); ln = np.clip(1 - np.abs(ys - e[None, :]) / 6.0, 0, 1)
    def draw(L):
        L[:] = L * (1 - mm[..., None]) + pic * mm[..., None]
        L[:] = L * (1 - ln[..., None]) + np.float32(MID[::-1]) * ln[..., None]
    behind(o, base, edit.person_mask, draw)

def frame(img, t):
    img = split_video(edit.push(img, t), t); base = img
    o = img.astype(np.float32)
    if not gfx.phone(o, t, base):
        pills(o, t, base); support(o, t, base)
    caps13.draw(o, t)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    return out

SFX = [('pop', 64.98, .3), ('pop', 65.86, .3), ('pop', 66.38, .3), ('whoosh-quick', 69.7, .3),
       ('whoosh-short', 70.98, .3), ('whoosh-short', 73.72, .35), ('pop', 73.96, .3), ('pop', 76.14, .3), ('pop', 77.06, .3),
       ('whoosh-short', 77.98, .3)]

def render(a, b, dst):
    vid = 'out/v14e-video.mp4'
    rd = edit.src_frames('raw/couple-1080p.mp4', a)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    for i in range(int(round((b - a) * FPS))):
        fr = rd.stdout.read(W * H * 3)
        if len(fr) < W * H * 3: break
        wr.stdin.write(frame(np.frombuffer(fr, np.uint8).reshape(H, W, 3).copy(), a + i / FPS).tobytes())
        if i % 60 == 0: print(f'{a + i / FPS:.1f}s', flush=True)
    wr.stdin.close(); wr.wait(); rd.kill()
    v14a.SFX = [s for s in SFX if a <= s[1] < b]; v14a.mix_audio(a, b, vid, dst)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        outs = []
        for t in map(float, sys.argv[2:]):
            p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
            outs.append(cv2.resize(frame(fr, t), (360, 640)))
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14e.jpg', np.hstack(outs))
    else:
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
