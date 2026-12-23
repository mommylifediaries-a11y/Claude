"""Part 6, the end of the SugarFit reel (source 80.10-98.12 s). Same look as parts 1-5; nothing she has called fake:
 80.10 Gagan  'Wow Avni! Let's do it!' (her punch-in on 'let's do it')
 81.48        'Ab Monday wale excuses band' - the Weekly Diet Plan card comes back (a callback to 0:23): the line runs past Sunday
              all the way to Monday this time, and Monday gets its tick on 'band'
 83.23 wide   'Done! 2027 resolution decided' - her pick Y2: big 2026 above both heads, the 6 falls, the 7 drops in
 86.03 Avni   'Being parents, managing home, work and kids...' - the camera steps in on home, work, kids
 92.93 Gagan  'But with right guidance and support by SugarFit...' - plain, SugarFit in the caption; a soft fade out at the very end
Run: python v14f.py still t... | python v14f.py render 80.10 98.12 sugarfit-v14-part6.mp4"""
import subprocess, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw
import edit, caps13, v14a, v14c, v14m, v14g, gfx
from gfx import W, H, clamp, easeOut, easeIn, backOut, project, paste
from themefx import behind, rgba, cached
FPS = 30
LEAKS = {}   # her note (23 Dec): no light effect; transitions in edit.TRANS

# ---------- 81.48 the diet card again: this time Monday comes ----------
C0, C_RUN, C_TICK, C1 = 81.48, 81.85, 82.62, 83.20
def _tick():
    q = 3; s = 40; im = Image.new('RGBA', (s * q, s * q)); d = ImageDraw.Draw(im); r = s * q / 2 - 2
    d.ellipse((2, 2, s * q - 2, s * q - 2), fill=(255, 255, 255, 255))
    c = s * q / 2; d.line([(c - 9 * q, c), (c - 2 * q, c + 7 * q), (c + 10 * q, c - 8 * q)], fill=v14m._TP + (255,), width=5 * q, joint='curve')
    return rgba(im.resize((s, s), Image.LANCZOS))
def diet_again(o, t, base):
    if not C0 <= t < C1: return
    k = clamp((t - C0) / .35); ko = easeIn(clamp((t - (C1 - .25)) / .25))
    prog = round((.63 + .26 * easeOut(clamp((t - C_RUN) / .5))) * 40) / 40          # Sun -> Mon
    rgb, a = cached(('diet-again', prog), lambda: v14m._card2(prog, 3))
    sc = 1.1 * (.6 + .4 * backOut(k, 1.5)) * (1 - .15 * ko); cx, cy = W * .7, H * .165 + H * .015 * (1 - easeOut(k))
    M = project(v14m.CW, v14m.CH_, cx, cy, ry=25 * (1 - easeOut(k)), rz=3, sc=sc)
    def draw(L):
        paste(L, rgb, a, M, clamp(k / .2) * (1 - ko), shadow=.35)
        kt = clamp((t - C_TICK) / .2)
        if kt > 0:                                                        # Monday's tick lands on 'band'
            tr, ta = cached('mon-tick', _tick); pt = M @ np.float32([22 + 3 * 66 + 29, v14m.CY0 + 56, 1])
            paste(L, tr, ta, project(40, 40, pt[0], pt[1], rz=3, sc=sc * (1 + .8 * (1 - backOut(kt, 2)))), clamp(kt * 3) * (1 - ko), shadow=.2)
    behind(o, base, edit.person_mask, draw)

# ---------- 86.03 Avni: a small step in on home, work, kids; it opens out on 'health' ----------
STEPS = [(87.62, 87.94, 88.56, 90.20, (.50, .26))]
def steps(img, t):
    for *ts, out, (fx, fy) in STEPS:
        if not ts[0] <= t < out + .45: continue
        z = 1 + sum(.04 * v14c._ss((t - a) / .22) for a in ts) * (1 - v14c._ss((t - out) / .45))
        M = np.float32([[z, 0, W * fx * (1 - z)], [0, z, H * fy * (1 - z)]])
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    return img

# her note (23 Dec): on 'by SugarFit' the purple wall drops in behind Gagan with the logo, as at 0:07; not in the captions
SF0, SF1 = 94.24, 96.0
def sugarfit_wall(o, t, base):
    if not SF0 <= t < SF1: return
    k = clamp((t - SF0) / .3); kp = clamp((t - (SF1 - .3)) / .3)
    def draw(L):
        prgb, pa = cached('sf-panel', lambda: rgba(v14a.grid_panel())); ph = pa.shape[0]
        fade = np.clip((ph - np.arange(ph)) / (ph * .25), 0, 1)[:, None]
        drop = int(-ph * (1 - easeOut(k)) - ph * 1.1 * easeIn(kp)); y0 = max(0, drop); s0 = y0 - drop
        if s0 < ph:
            hh = min(ph - s0, H - y0); A = (pa[s0:s0 + hh] * fade[s0:s0 + hh])[..., None]
            L[y0:y0 + hh] = L[y0:y0 + hh] * (1 - A) + prgb[s0:s0 + hh] * A
    behind(o, base, edit.person_mask, draw)
    v14a.logo_top(o, t, SF0 + .08, SF1 - .1, cy0=.145)   # above his head

END = 98.12
def frame(img, t):
    img = steps(edit.push(img, t), t); base = img   # her note (23 Dec): no tags here ('2 leave it') - the zoom steps stay
    o = img.astype(np.float32)
    v14g.excuses(o, t, base, edit.person_mask); v14g.calendar(o, t, base, edit.person_mask)   # her note (23 Dec): show the story
    sugarfit_wall(o, t, base)
    caps13.draw(o, t)
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = v14a.leak(out, t - c, cor)
    out = edit.cam_transition(edit.transition(out, t), t, base)   # her note (23 Dec): every scene change has its transition (they were never applied in v14)
    f = clamp((t - (END - .45)) / .45)                                    # a soft fade to white at the very end
    if f > 0: out = np.clip(out * (1 - f) + 252 * f, 0, 255).astype(np.uint8)
    return out

SFX = [('pop', 81.52, .3), ('pop-bubble', 81.84, .3), ('pop', 82.18, .3), ('stamp', 82.66, .45), ('whoosh-quick', 82.88, .25),
       ('whoosh-short', 83.25, .3), ('paper-fast', 83.76, .45), ('confetti-pop', 83.74, 1.), ('crowd-cheer-happy', 83.8, .3),   # her pick B (23 Dec)
       ('pop-hard', 85.22, .4), ('whoosh-short', 85.85, .3), ('whoosh-short', 94.22, .35), ('pop', 94.75, .3), ('whoosh-quick', 95.15, .25)]

def render(a, b, dst):
    vid = 'out/v14f-video.mp4'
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
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14f.jpg', np.hstack(outs))
    else:
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
