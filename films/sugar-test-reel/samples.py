"""Her ask (22 Dec): show, don't tell. A short low-res sample reel with a label on each part:
a  big word flies in from the top with motion blur and a bounce (R19), with a whoosh + hit
b  big word slides in sideways, tiny words above (R20) - the 'monday wale / excuses' part
f  whip-blur transition between two shots (R19)
c  small words curve round the head (R19)          d  dashed line traced round her (R19)
e  camera HUD: REC + corner brackets + handheld shake (R19)
Writes samples.mp4 (540x1020 with the label bar)."""
import math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, v9fx, gfx
from gfx import W, H, paste, flat, clamp, easeOut, easeIn, backOut
from themefx import rgba, behind, cached
LP, DEEP, WHITE = (150, 110, 235), (86, 52, 170), (255, 255, 255)
SANS = '../screen-time-talk/fonts/GoogleSans-700.ttf'

# ---- a: 24/7 drops in from the top ----
def support_drop(out, t, mask_fn, base, t0=73.89, t1=77.65):
    if not t0 <= t < t1: return
    rgb, a = cached(('big', '24/7'), lambda: v9fx.big_word('24/7', sq=1., maxw=W * .56, fit_to='24/7'))
    y_end = H * .255 - a.shape[0] / 2 + 20; k = clamp((t - t0) / .3); e = easeOut(k)
    y = y_end - (1 - e) * H * .4; kout = 1 - easeIn(clamp((t - (t1 - .25)) / .25))
    sp = int(H * .4 * (easeOut(clamp(k + .05)) - e) * 3.5)
    r2, a2 = rgb, a
    if sp > 2:
        pm = cv2.blur(rgb * a[..., None], (1, sp)); a2 = cv2.blur(a, (1, sp)); r2 = pm / np.maximum(a2[..., None], 1e-4)
    land = clamp((t - t0 - .3) / .25); sq = 1 + .12 * math.sin(math.pi * land) * (1 - land)   # a small squash on landing
    M = np.float32([[1 / sq, 0, W / 2 - a.shape[1] / sq / 2], [0, sq, y - a.shape[0] * sq / 2], [0, 0, 1]])
    behind(out, base, mask_fn, lambda lay: paste(lay, r2, a2, M, clamp(k * 3) * kout))
    v9fx.lower_third(out, t, 'support', 74.39, t1)

# ---- c: words curve round the head ----
WORDS_C = [('managing', 86.91), ('home,', 87.61), ('work', 88.04), ('and', 88.39), ('kids', 88.65)]
def curved(out, t, mask_fn, base, t0=86.85, t1=89.0):
    if not t0 <= t < t1: return
    m = mask_fn(base)[..., 0]; ys, xs = np.where(m[: int(H * .6)] > .5)
    if len(ys) == 0: return
    top = ys.min(); cx = xs[ys < top + H * .05].mean()
    R = W * .3; ccx, ccy = cx, top + R * .95          # arc sits just above the hair, never on the face
    fo = ImageFont.truetype(SANS, int(W * .062)); ko = 1 - easeIn(clamp((t - (t1 - .2)) / .2))
    text = ' '.join(w for w, s in WORDS_C if t >= s)
    if not text: return
    total = sum(fo.getlength(ch) for ch in text); ang = -math.pi / 2 - (total / R) / 2
    lay = Image.new('RGBA', (W, H));
    for ch in text:
        cw = fo.getlength(ch); a_ = ang + cw / 2 / R
        g = Image.new('RGBA', (int(cw + 20), int(W * .09))); ImageDraw.Draw(g).text((10, 0), ch, font=fo, fill=LP + (255,))
        g = g.rotate(-math.degrees(a_ + math.pi / 2), expand=True, resample=Image.BICUBIC)
        px, py = ccx + R * math.cos(a_), ccy + R * math.sin(a_)
        lay.alpha_composite(g, (int(px - g.width / 2), int(py - g.height / 2))); ang += cw / R
    rgb, a = rgba(lay); a = a[..., None] * ko
    out[:] = out * (1 - a) + rgb * a

# ---- d: dashed line traced round her ----
def outline(out, t, mask_fn, base, t0=32.83, t1=34.2):
    if not t0 <= t < t1: return
    m = (mask_fn(base)[..., 0] > .5).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs: return
    c = max(cs, key=cv2.contourArea)[:, 0]; c = c[c[:, 1] < H - 12]
    k = easeOut(clamp((t - t0) / .6)); n = int(len(c) * k); ko = 1 - easeIn(clamp((t - (t1 - .2)) / .2))
    lay = out.copy(); dash = 26
    for i in range(0, n - dash, dash * 2):
        seg = c[i:i + dash].reshape(-1, 1, 2).astype(np.int32)
        cv2.polylines(lay, [seg], False, (255, 255, 255), 7, cv2.LINE_AA)
    out[:] = out * (1 - ko) + lay * ko

# ---- e: camera HUD + handheld shake ----
def hud(o, t, t0=89.0, t1=91.6):
    if not t0 <= t < t1: return o
    s = t * 7.3; dx, dy = 9 * math.sin(s) + 5 * math.sin(s * 2.7), 7 * math.cos(s * 1.3) + 4 * math.sin(s * 3.1)
    z = 1.05; M = np.float32([[z, 0, W / 2 - z * W / 2 + dx], [0, z, H / 2 - z * H / 2 + dy]])
    o = cv2.warpAffine(o, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    L, th, col = int(W * .08), 5, (255, 255, 255); x0, x1, y0, y1 = int(W * .07), int(W * .85), int(H * .15), int(H * .78)
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        cv2.line(o, (x, y), (x + sx * L, y), col, th, cv2.LINE_AA); cv2.line(o, (x, y), (x, y + sy * L), col, th, cv2.LINE_AA)
    if int(t * 2) % 2 == 0: cv2.circle(o, (x0 + 30, y0 + 50), 11, (60, 60, 235), -1, cv2.LINE_AA)
    cv2.putText(o, 'REC', (x0 + 52, y0 + 62), cv2.FONT_HERSHEY_SIMPLEX, 1.1, col, 3, cv2.LINE_AA)
    return o

SEGS = [('a  word flies in from the top', 73.3, 76.2), ('b  word slides in, small words on top', 81.2, 83.2),
        ('f  whip transition', 23.7, 25.6), ('c  words curve round the head', 86.6, 89.0),
        ('d  dashed line round her', 32.4, 34.4), ('e  camera REC + handheld shake', 89.0, 91.6)]
SFX = [('whoosh-short', 73.7, .35), ('impact-bass-1', 74.15, .22), ('click-soft', 81.61, .4), ('whoosh-short', 82.2, .35),
       ('whoosh', 24.45, .35), ('click-soft', 86.91, .3), ('click-soft', 87.61, .3), ('click-soft', 88.04, .3), ('click-soft', 88.65, .3),
       ('whoosh-short', 32.8, .25), ('click', 89.05, .3)]

if __name__ == '__main__':
    import glob
    v9fx.support = support_drop
    edit.TRANS[24.60] = 'whip'
    real_frame = edit.frame
    def frame(img, t):
        o = real_frame(img, t).astype(np.float32); base = img
        P = edit.person_mask
        curved(o, t, P, o.astype(np.uint8)); outline(o, t, P, o.astype(np.uint8))
        return hud(np.clip(o, 0, 255).astype(np.uint8), t)
    cw, ch = 540, 960
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{cw}x{ch + 60}', '-r', '30', '-i', '-',
                           '-c:v', 'libx264', '-crf', '23', '-pix_fmt', 'yuv420p', 'out/samples-v.mp4'], stdin=subprocess.PIPE)
    for lab, a, b in SEGS:
        rd = edit.src_frames('raw/couple-1080p.mp4', a)
        for i in range(int((b - a) * 30)):
            t = a + i / 30; img = np.frombuffer(rd.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy()
            o = cv2.resize(frame(img, t), (cw, ch))
            bar = np.full((60, cw, 3), 255, np.uint8); cv2.putText(bar, lab, (12, 40), cv2.FONT_HERSHEY_SIMPLEX, .78, (120, 60, 90), 2, cv2.LINE_AA)
            wr.stdin.write(np.vstack([bar, o]).tobytes())
        rd.kill()
        print(lab, flush=True)
    wr.stdin.close(); wr.wait()
    # sound: her own audio for each part + the effect sounds
    FX = glob.glob('/root/.claude/plugins/**/media-use/audio/assets/sfx', recursive=True)[0]
    ins, fc, parts = ['-i', 'raw/couple-1080p.mp4'], '', []
    for j, (lab, a, b) in enumerate(SEGS):
        mix = [f'[v{j}]']; fc += f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[v{j}];'
        for name, s, vol in SFX:
            if a <= s < b:
                ins += ['-i', f'{FX}/{name}.mp3']; n = len(ins) // 2 - 1; ms = int((s - a) * 1000)
                fc += f'[{n}:a]adelay={ms}|{ms},volume={vol}[x{n}];'; mix.append(f'[x{n}]')
        fc += f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,atrim=0:{b - a}[p{j}];"; parts.append(f'[p{j}]')
    fc += f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1[a]"
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[a]', 'out/samples-a.wav'], check=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'out/samples-v.mp4', '-i', 'out/samples-a.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-shortest', 'samples.mp4'], check=True)
    print('wrote samples.mp4')
