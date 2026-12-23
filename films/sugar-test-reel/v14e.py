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
LEAKS = {}   # her note (23 Dec): no light effect; transitions in edit.TRANS / CAM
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

# ---------- her notes (22 Dec): no icons ('looks tech'); my pick, her go: both moments in the split she liked
# (the video slides down under a wavy lilac edge, an ivory panel above) ----------
import options_p5 as OP
TL = (222, 214, 240); TP = (126, 82, 228)
def _wave(o, base, t, k, y_edge, pan):
    pic = cv2.warpAffine(pan, np.float32([[1, 0, 0], [0, 1, -H * y_edge * (1 - k)]]), (W, H))     # the panel comes down with its curve
    xs = np.arange(W, dtype=np.float32); ys = np.arange(H, dtype=np.float32)[:, None]
    e = H * (-.05 + (y_edge + .05) * k) + H * .014 * np.sin(xs / W * 2 * np.pi * 1.1 + t * 2) + H * .007 * np.sin(xs / W * 2 * np.pi * 2.6 - t * 1.4)
    mm = np.clip((e[None, :] - ys) / 2.5, 0, 1); ln = np.clip(1 - np.abs(ys - e[None, :]) / 6.0, 0, 1)
    def draw(L):
        L[:] = L * (1 - mm[..., None]) + pic * mm[..., None]
        L[:] = L * (1 - ln[..., None]) + np.float32(MID[::-1]) * ln[..., None]
    behind(o, base, edit.person_mask, draw)
def _bg():
    if 'bg' not in _PAN: _PAN['bg'] = v14c.BG().copy() * np.ones((H, W, 3), np.float32)
    return _PAN['bg'].copy()
_PAN = {}
def _k(t, a, b): return 0. if not a <= t < b else v14c._ss((t - a) / .55) * (1 - v14c._ss((t - (b - .5)) / .5))

# 64.9 'office, ghar, Udvir': her own three photos, big, one per word, the word under each
G0, G1, G_SHIFT, G_Y = 64.80, 69.88, .22, .365   # content inside the Instagram safe top (.12)
GT = [64.98, 65.86, 66.38]
def gk(t): return _k(t, G0, G1)
def _photo(i):
    rgb, a = OP.rounded(i, 300, 330); return rgb, a
def photos(o, t, base):
    k = gk(t)
    if k <= 0: return
    pan = _bg()
    for i, t0 in enumerate(GT):
        kc = clamp((t - t0) / .35)
        if kc <= 0: continue
        rgb, a = cached(('ph5', i), lambda: _photo(i)); cx = W * (.19 + .31 * i)
        paste(pan, rgb, a, project(300, 330, cx, H * .205 + H * .02 * (1 - easeOut(kc)), ry=-30 * (1 - easeOut(kc)), sc=.6 + .4 * backOut(kc, 1.5)), clamp(kc / .2), shadow=.25)
        if kc > .4: OP.text(pan, OP.PH[i][1], cx, H * .312, OP.PS(44), INK)
    _wave(o, base, t, k, G_Y, pan)

# 73.8 '24 by 7 support, guidance and accountability': the template's paper card, one tick per word
S0, S1, S_SHIFT, S_Y = 73.80, 78.05, .22, .345
ST = [73.96, 76.14, 77.08]
def sk(t): return _k(t, S0, S1)
def _coach(n):
    cw, ch, q = 760, 440, 2; im = Image.new('RGBA', (cw * q, ch * q)); d = ImageDraw.Draw(im); fold = 70 * q
    d.polygon([(0, 0), (cw * q - fold, 0), (cw * q, fold), (cw * q, ch * q), (0, ch * q)], fill=(255, 255, 255, 255)); d.polygon([(cw * q - fold, 0), (cw * q - fold, fold), (cw * q, fold)], fill=TL + (255,))
    d.text((50 * q, 70 * q), 'Your SugarFit coach', font=PS(46 * q), fill=INK + (255,), anchor='lm')
    for j, w in enumerate(['24x7 support', 'Guidance', 'Accountability']):
        y = (170 + 92 * j) * q; cx = 76 * q; r = 26 * q
        if j < n:
            d.ellipse((cx - r, y - r, cx + r, y + r), fill=TP + (255,)); d.line([(cx - 12 * q, y), (cx - 3 * q, y + 10 * q), (cx + 13 * q, y - 10 * q)], fill=(255, 255, 255, 255), width=7 * q)
            d.text((124 * q, y), w, font=PS(44 * q), fill=INK + (255,), anchor='lm')
        else:
            d.ellipse((cx - r, y - r, cx + r, y + r), outline=TL + (255,), width=4 * q)
            d.rounded_rectangle((124 * q, y - 9 * q, (124 + 230 - 40 * j) * q, y + 9 * q), 9 * q, fill=(240, 236, 246, 255))
    return rgba(im.resize((cw, ch), Image.LANCZOS))
def coach(o, t, base):
    k = sk(t)
    if k <= 0: return
    pan = _bg(); n = sum(t >= x for x in ST)
    rgb, a = cached(('coach', n), lambda: _coach(n))
    kc = clamp((t - (S0 + .2)) / .4)
    paste(pan, rgb, a, project(760, 440, W / 2, H * .225 + H * .02 * (1 - easeOut(kc)), rx=-20 * (1 - easeOut(kc)), rz=-1.5, sc=.8 * (.85 + .15 * backOut(kc, 1.4))), clamp(kc / .2), shadow=.3)
    _wave(o, base, t, k, S_Y, pan)

# her note (22 Dec): the photos and the coach card felt 'fake n artificial' - no graphics here, only the camera:
# a small step in on each word, eased, and the camera opens out again (the words are in her captions)
STEPS = [(73.96, 76.14, 77.08, 77.62, (.53, .30))]    # Avni: 24 by 7 support, guidance, accountability ... out on 'with a plan'
def steps(img, t):
    for *ts, out, (fx, fy) in STEPS:
        if not ts[0] <= t < out + .45: continue
        z = 1 + sum(.045 * v14c._ss((t - a) / .22) for a in ts) * (1 - v14c._ss((t - out) / .45))
        M = np.float32([[z, 0, W * fx * (1 - z)], [0, z, H * fy * (1 - z)]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    return img
# her pick A (22 Dec, 'split is too common now'): pile-up - each of her photos drops onto the one before on its word,
# a stack piling up beside Gagan; on 'mushkil' the pile leans, then it slides away before the cut
PILE = [(-.03, .06, -9), (.03, 0., 7), (-.01, -.06, -3)]
def pile(o, t, base):
    if not GT[0] <= t < G1: return
    lean = v14c._ss((t - 68.95) / .4) * 5; ko = easeIn(clamp((t - (G1 - .35)) / .35))
    def draw(L):
        for i, ((dx, dy, rz), t0) in enumerate(zip(PILE, GT)):
            k = clamp((t - t0) / .3)
            if k <= 0: continue
            rgb, a = cached(('pile', i), lambda: OP.print_(i, 250, 200))
            drop = 1 - backOut(k, 1.3)                                         # falls in from above, lands with a little bounce
            cx = W * (.72 + dx) + W * .4 * ko; cy = H * (.19 + dy) - H * .12 * drop
            paste(L, rgb, a, project(a.shape[1], a.shape[0], cx, cy, rz=rz + 14 * drop + lean, sc=1.12 + .1 * drop), clamp(k / .15) * (1 - ko), shadow=.4)
    behind(o, base, edit.person_mask, draw)
def split_video(img, t):
    s = H * G_SHIFT * gk(t)
    if s <= 0: return img
    return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, s]]), (W, H), borderMode=cv2.BORDER_REPLICATE)

def frame(img, t):
    img = steps(edit.push(img, t), t); base = img
    o = img.astype(np.float32)
    if not gfx.phone(o, t, base): pile(o, t, base)   # the real SugarFit screens on "coaches" and "plan"
    caps13.draw(o, t)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    out = edit.cam_transition(edit.transition(out, t), t, base)   # her note (23 Dec): every scene change has its transition (they were never applied in v14)
    return out

SFX = [('whoosh-short', 64.75, .3), ('shutter', 64.98, .6), ('click', 65.86, .6), ('shutter', 66.38, .6), ('whoosh-quick', 69.4, .3),
       ('whoosh-short', 70.98, .3), 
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
