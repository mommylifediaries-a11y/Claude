"""Monday line (27.3-29.8 s): her three picks from the 3D board, as video to compare. 1 clipboard, 2 desk calendar, 3 sticky notes.
Blender renders in out/chart (blender/chart.py, blender/monday5.py). Run: python v14m.py -> monday-3d-123.mp4"""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, caps12, v14a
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
