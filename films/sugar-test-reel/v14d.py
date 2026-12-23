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
LEAKS = {}   # her note (23 Dec): no light effect; transitions in edit.TRANS
MID = (150, 110, 235); DEEP = (110, 70, 200); INK = (60, 52, 70)

# ---------- the PDF: comes in by Gagan's head on 'PDF'; over the cut it slides to the wall left of Avni's head,
# and the X slams on it when SHE says 'nahi' (her note: she says it, not Gagan); then it drops away ----------
P0, CUT, NAHI, P1 = 48.94, 51.03, 51.30, 51.80
def pdf(o, t, base):
    if not P0 <= t < P1: return
    rgb0, a = cached('pdf', v9fx._pdf); h_, w_ = a.shape; rgb = rgb0.copy()
    for j, (lab, ta) in enumerate(v9fx.ROWS):                                   # the rows write themselves in
        k = clamp((t - ta) / .25)
        if k <= 0: continue
        y = h_ * (.24 + .25 * j); lr, la = cached(('row', lab), lambda: rgba(v9fx._row(lab, w_))); gfx.stamp_into(rgb, lr, la * k, 0, y)
        for q in range(2):
            x1 = w_ * .1 + (w_ * (.8 - .2 * q)) * easeOut(clamp(k * 1.4 - .2 * q))
            cv2.rectangle(rgb, (int(w_ * .1), int(y + h_ * (.09 + .055 * q))), (int(x1), int(y + h_ * (.115 + .055 * q))), (222, 214, 228), -1)
    k = (t - P0) / .5; ks = easeOut(clamp((t - (CUT - .12)) / .3)); ko = easeIn(clamp((t - (P1 - .25)) / .25))
    cx = (W * .7 + (1 - easeOut(k)) * W * .5) * (1 - ks) + W * .2 * ks; cy = H * .225 + H * .02 * ks + H * .3 * ko
    rz = (6 - 14 * (1 - easeOut(k))) * (1 - ks) - 5 * ks + 25 * ko
    def draw(L):
        M = project(w_, h_, cx, cy, ry=-60 * (1 - easeOut(k)) - 8 * (1 - ks), rz=rz)
        paste(L, rgb, a, M, clamp(k * 3), shadow=.45, sh_off=.015)
        r = v9fx.slam_scale(t, NAHI, .18)
        if r:
            sc, al = r; xr, xa = cached('X', v9fx._cross)
            paste(L, xr, xa, project(xr.shape[1], xr.shape[0], cx, cy, rz=rz, sc=sc), al, shadow=.4)
    behind(o, base, edit.person_mask, draw)

def frame(img, t):
    img = edit.push(img, t); base = img
    o = img.astype(np.float32)
    if not gfx.phone(o, t, base):
        pdf(o, t, base)      # (her note: no results card, no icon tiles)
    caps13.draw(o, t)      # (no captions over the phone: caps13 skips gfx.PHONE)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    out = edit.cam_transition(edit.transition(out, t), t, base)   # her note (23 Dec): every scene change has its transition (they were never applied in v14)
    return out

SFX = [('whoosh-quick', 47.6, .3), ('paper-slide', 48.95, .4), ('whoosh-quick', 50.98, .3), ('stamp', 51.30, .45),
       ('whoosh-short', 52.6, .35), ('whoosh-short', 55.68, .3), ('whoosh-quick', 61.25, .25)]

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
