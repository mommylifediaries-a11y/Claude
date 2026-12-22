"""Storyboard (22 Dec): every caption line of 0:00-0:30 in her new caption style (caps13), on the real frame with the film's graphics.
Run: python storyboard_caps13.py -> storyboard-captions-0-30.jpg"""
import sys; sys.path.insert(0, '.')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, caps12, caps13, v9fx
caps12.draw = caps13.draw                      # the new caption style everywhere
v9fx.scale_group = lambda *a, **k: None        # her note: the 25 kg meter goes; the caption carries it
import v14a, v14b
W, H = 1080, 1920
shots = []
for t0, t1, text in caps12.LINES:
    if t0 >= 29.78: break
    if 19.55 <= t0 < 23.35 and t0 != 19.55: continue
    t = min(t1 - .05, t0 + .6 * (t1 - t0))
    if t0 == 19.55: t, text = 22.6, "She's lost *25 kgs* in 4 months"
    shots.append((t, text))
tiles = []
for t, text in shots:
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    img = (v14a.frame if t < 16.26 else v14b.frame)(fr, t)
    tiles.append((t, text, cv2.cvtColor(np.asarray(img, np.uint8), cv2.COLOR_BGR2RGB)))
cols = 5; tw, th = 210, 373; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tw + 6) + 6, 90 + rows * (th + 64)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
f = lambda n: ImageFont.truetype('fonts/Poppins-SemiBold.ttf', n)
d.text((14, 26), 'Captions 0:00-0:30 in the new style (storyboard)', font=f(30), fill=(52, 30, 100))
for i, (t, text, im) in enumerate(tiles):
    r, c = divmod(i, cols); x = 6 + c * (tw + 6); y = 80 + r * (th + 64)
    sheet.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), (x, y))
    d.text((x + 2, y + th + 4), f'0:{int(t):02d}', font=f(20), fill=(124, 92, 214))
    note = 'phone: caption nahi' if (1.26 <= t < 3.5 or 4.75 <= t < 7.35) else 'logo dikhta hai' if 7.35 <= t < 8.9 or 23.55 <= t < 24.6 else ''
    d.text((x + 70, y + th + 8), note, font=ImageFont.truetype('fonts/Inter.ttf', 15), fill=(150, 140, 165))
    d.text((x + 2, y + th + 30), text.replace('*', '')[:27], font=ImageFont.truetype('fonts/Inter.ttf', 16), fill=(40, 36, 52))
sheet.save('storyboard-captions-0-30.jpg', quality=88)
print(len(tiles), 'tiles')
