"""Her ask (23 Dec): 'First show transitions' - every scene change of the reel in one short video, each with its sound,
labelled with its time in the full reel. Run: python transitions_preview.py transitions-preview.mp4"""
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import v14a, v14b, v14c, v14d, v14e, v14f, tighten
W, H, FPS = 1080, 1920, 30
PARTS = [(0, 16.26, v14a), (16.26, 29.78, v14b), (30.88, 47.40, v14c), (47.40, 64.72, v14d), (64.72, 80.10, v14e), (80.10, 98.12, v14f)]
SFX = sum((list(m.SFX) for _, _, m in PARTS), [])
def mod(t): return next(m for a, b, m in PARTS if a <= t < b)
def film(src):
    f = src if src < 29.78 else src - 1.1
    return f - sum(b - a for a, b in tighten.CUT if b <= f)
# (source cut, what it is) - the 29.78 join goes straight to Avni at 31.12 (tighten cuts Gagan's stray 'hai')
CLIPS = [(1.26, 'phone: punch'), (3.50, 'punch'), (4.75, 'punch'), (7.35, 'punch'), (14.30, 'parallax'), (24.60, 'punch'),
         (29.78, 'NEW: blur + glide'), (38.30, 'zoom-blur'), (47.70, 'lean'), (51.03, 'NEW: glide'), (64.73, 'tilt'),
         (69.93, 'vertigo'), (73.40, 'whip'), (80.10, 'truck'), (83.23, 'NEW: punch'), (86.03, 'NEW: zoom-blur'), (92.93, 'blur')]
FO = ImageFont.truetype('../screen-time-talk/fonts/GoogleSans-700.ttf', 44)
def label(img, txt):
    im = Image.fromarray(img[..., ::-1]); d = ImageDraw.Draw(im)
    d.text((W * .5, H * .14), txt, font=FO, fill=(255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(60, 30, 90))
    return np.asarray(im)[..., ::-1].copy()
def seg(a, b, txt, out):
    vid = out.replace('.mp4', '-v.mp4')
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    rd = v14a.edit.src_frames('raw/couple-1080p.mp4', a)
    for i in range(int(round((b - a) * FPS))):
        t = a + i / FPS; fr = np.frombuffer(rd.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy()
        wr.stdin.write(label(mod(t).frame(fr, t), txt).tobytes())
    wr.stdin.close(); wr.wait(); rd.kill()
    v14a.SFX = [s for s in SFX if a <= s[1] < b]; v14a.mix_audio(a, b, vid, out)
if __name__ == '__main__':
    outs = []
    for n, (c, what) in enumerate(CLIPS, 1):
        m, s = divmod(film(c), 60); txt = f'{n}. {int(m)}:{s:04.1f}  {what}'
        if c == 29.78:
            seg(29.1, 29.78, txt, f'out/tp{n}a.mp4'); seg(31.12, 31.8, txt, f'out/tp{n}b.mp4'); outs += [f'tp{n}a.mp4', f'tp{n}b.mp4']
        else:
            seg(max(0, c - .7), c + .75, txt, f'out/tp{n}.mp4'); outs.append(f'tp{n}.mp4')
    open('out/tp.txt', 'w').write(''.join(f"file '{p}'\n" for p in outs))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'out/tp.txt', '-c:v', 'libx264', '-crf', '21',
                    '-c:a', 'aac', '-b:a', '160k', sys.argv[1]], check=True)
    print('wrote', sys.argv[1])
