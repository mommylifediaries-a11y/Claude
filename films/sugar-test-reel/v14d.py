"""Part 4 of the SugarFit reel (source 47.40-64.72 s; film 0:46.3-1:03.6). Same look as parts 1-3: her captions (caps13),
the soft light leak on the cuts, her reference moves:
 47.70 cut  Gagan: 'Bas ek PDF diet chart?' - a PDF diet chart swings in by his head (behind him), its rows write in;
            a white X slams on it on 'Arre' and it drops away into the cut (v9fx.pdf)
 51.03 cut  Avni: 'Arre nahi!'
 52.70      'metabolic tests' - her screen recording on the phone (gfx.phone, her v12 pick), the shot behind goes soft
 55.28      'results' - a report card pops in on the wall left of her head
 55.75      'doctors decode / nutritionist / body / lifestyle / goals' - the phone again, one screen per word
 62.14      'nutrition', 'fitness', 'plans' - three white tiles with their icons pop down the wall left of her head, one per word
Run: python v14d.py still t... | python v14d.py render 47.40 64.72 sugarfit-v14-part4.mp4"""
import subprocess, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, caps12, caps13, v14a, v9fx, gfx
from gfx import W, H, clamp, easeOut, easeIn, backOut, project, paste
from themefx import behind, rgba, cached
FPS = 30
LEAKS = {47.70: (0, 0), 51.03: (1, .1)}
MID = (150, 110, 235); DEEP = (110, 70, 200); INK = (60, 52, 70)

# ---------- 55.28 'results': a report card on the wall left of her head ----------
RES = (55.20, 55.80)
def _report():
    w, h = 300, 380; q = 3; im = Image.new('RGBA', (w * q, h * q)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * q - 1, h * q - 1), 26 * q, fill=(255, 255, 255, 255))
    d.text((28 * q, 46 * q), 'Your results', font=ImageFont.truetype('fonts/Poppins-SemiBold.ttf', 30 * q), fill=INK + (255,), anchor='lm')
    for i, (v, c) in enumerate(((.78, MID), (.55, (190, 170, 240)), (.9, DEEP))):       # three bars, no made-up numbers
        y = (100 + i * 82) * q
        d.rounded_rectangle((28 * q, y, (w - 28) * q, y + 22 * q), 11 * q, fill=(238, 234, 246, 255))
        d.rounded_rectangle((28 * q, y, (28 + (w - 56) * v) * q, y + 22 * q), 11 * q, fill=c + (255,))
        d.rounded_rectangle((28 * q, y + 36 * q, (28 + 120 - 30 * i) * q, y + 48 * q), 6 * q, fill=(225, 220, 232, 255))
    cx, cy, r = (w - 60) * q, (h - 52) * q, 30 * q                                   # a purple tick
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=MID + (255,)); d.line([(cx - 13 * q, cy), (cx - 3 * q, cy + 11 * q), (cx + 15 * q, cy - 11 * q)], fill=(255, 255, 255, 255), width=7 * q)
    return rgba(im.resize((w, h), Image.LANCZOS))
def report(o, t, base):
    if not RES[0] <= t < RES[1]: return
    rgb, a = cached('report', _report); k = clamp((t - RES[0]) / .3); ko = easeIn(clamp((t - (RES[1] - .12)) / .12))
    def draw(L):
        M = project(a.shape[1], a.shape[0], W * .2, H * .25 + H * .03 * (1 - easeOut(k)), ry=-25 * (1 - easeOut(k)) + 8, rz=-4, sc=(.6 + .4 * backOut(k, 1.7)) * (1 - .15 * ko))
        paste(L, rgb, a, M, clamp(k / .25) * (1 - ko), shadow=.35)
    behind(o, base, edit.person_mask, draw)

# ---------- 62.14 'nutrition', 'fitness', 'plans': white icon tiles down the wall left of her head ----------
TILES = [('plate', 62.10, .175), ('dumbbell', 63.14, .285), ('plan', 63.58, .395)]
T_END = 64.72
def _tile(kind):
    s, q = 190, 3; S = s * q; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S - 1, S - 1), 44 * q, fill=(255, 255, 255, 255)); c = S / 2
    if kind == 'plate':
        d.ellipse((c - 62 * q, c - 62 * q, c + 62 * q, c + 62 * q), fill=(236, 230, 248, 255)); d.ellipse((c - 44 * q, c - 44 * q, c + 44 * q, c + 44 * q), fill=(255, 255, 255, 255))
        d.ellipse((c - 30 * q, c - 22 * q, c + 4 * q, c + 12 * q), fill=(120, 190, 120, 255)); d.ellipse((c - 2 * q, c - 30 * q, c + 30 * q, c + 2 * q), fill=(240, 120, 100, 255))
        d.ellipse((c - 6 * q, c + 4 * q, c + 26 * q, c + 30 * q), fill=(250, 200, 90, 255))
    elif kind == 'dumbbell':
        d.rounded_rectangle((c - 52 * q, c - 6 * q, c + 52 * q, c + 6 * q), 4 * q, fill=INK + (255,))
        for sx in (-1, 1):
            d.rounded_rectangle((c + sx * 34 * q - 9 * q, c - 34 * q, c + sx * 34 * q + 9 * q, c + 34 * q), 6 * q, fill=MID + (255,))
            d.rounded_rectangle((c + sx * 56 * q - 7 * q, c - 22 * q, c + sx * 56 * q + 7 * q, c + 22 * q), 5 * q, fill=DEEP + (255,))
    else:
        d.rounded_rectangle((c - 42 * q, c - 52 * q, c + 42 * q, c + 56 * q), 10 * q, fill=(236, 230, 248, 255)); d.rounded_rectangle((c - 18 * q, c - 62 * q, c + 18 * q, c - 44 * q), 6 * q, fill=DEEP + (255,))
        for i in range(3):
            y = c - 22 * q + i * 30 * q; d.ellipse((c - 30 * q, y - 8 * q, c - 14 * q, y + 8 * q), fill=MID + (255,)); d.rounded_rectangle((c - 6 * q, y - 5 * q, c + 30 * q, y + 5 * q), 4 * q, fill=(190, 180, 205, 255))
    return rgba(im.resize((s, s), Image.LANCZOS))
def tiles(o, t, base):
    if not TILES[0][1] <= t < T_END: return
    ko = easeIn(clamp((t - (T_END - .2)) / .2))
    def draw(L):
        for kind, t0, cy in TILES:
            k = clamp((t - t0) / .3)
            if k <= 0: continue
            rgb, a = cached(('tile', kind), lambda: _tile(kind))
            M = project(a.shape[1], a.shape[0], W * .21, H * cy + H * .02 * (1 - easeOut(k)), ry=-30 * (1 - easeOut(k)), rz=-3, sc=(.5 + .5 * backOut(k, 1.8)) * (1 - .2 * ko))
            paste(L, rgb, a, M, clamp(k / .2) * (1 - ko), shadow=.3)
    behind(o, base, edit.person_mask, draw)

def frame(img, t):
    img = edit.push(img, t); base = img
    o = img.astype(np.float32)
    if not gfx.phone(o, t, base):
        v9fx.pdf(o, t, edit.person_mask, base, t0=48.94, t1=51.03, cross=50.86)
        report(o, t, base); tiles(o, t, base)
    caps13.draw(o, t)      # (no captions over the phone: caps13 skips gfx.PHONE)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    return out

SFX = [('whoosh-quick', 47.6, .3), ('paper-slide', 48.95, .4), ('stamp', 50.86, .45), ('whoosh-quick', 50.98, .3),
       ('whoosh-short', 52.6, .35), ('pop', 55.22, .35), ('whoosh-short', 55.68, .3),
       ('pop', 62.12, .3), ('pop', 63.16, .3), ('pop', 63.6, .3), ('whoosh-quick', 64.6, .25)]

def render(a, b, dst):
    vid = 'out/v14d-video.mp4'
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
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14d.jpg', np.hstack(outs))
    else:
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
