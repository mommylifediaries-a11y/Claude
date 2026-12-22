"""Storyboard for part 3 (0:30-0:46): real frames through v14c.frame. Run: python storyboard_p3.py -> storyboard-part4.jpg"""
import sys; sys.path.insert(0, '.')
import numpy as np, cv2, edit, v14d as v14c
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
SH = [(48.2, 'Achha, yeh karte kya hain exactly?', 'cut par roshni'), (49.9, 'Bas ek PDF diet chart', 'PDF diet chart aata hai'),
      (50.9, 'pakda dete hain?', 'PDF par X, gir jaata'), (51.5, 'Arre nahi!', 'cut par roshni'),
      (53.6, 'metabolic tests hote hain', 'phone: test ki screen'), (55.4, 'phir woh results', 'report card'),
      (56.5, 'doctors decode karte hain', 'phone: doctor'), (57.8, 'uske baad nutritionist', 'phone: plan'),
      (59.6, 'aapki body, lifestyle', 'phone: body, age'), (60.7, 'aur goals ke according', 'phone: goal'),
      (62.4, 'personalized nutrition', 'plate tile'), (63.8, 'and fitness plans banate hain', 'dumbbell + plan tile')]
tiles = []
for t, line, note in SH:
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    tiles.append((t, line, note, cv2.cvtColor(v14c.frame(fr, t), cv2.COLOR_BGR2RGB)))
cols = 5; tw, th = 210, 373; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tw + 6) + 6, 80 + rows * (th + 70)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
f = lambda n: ImageFont.truetype('fonts/Poppins-SemiBold.ttf', n); g = lambda n: ImageFont.truetype('fonts/Inter.ttf', n)
d.text((14, 22), 'Part 4 storyboard (0:46-1:03)', font=f(30), fill=(52, 30, 100))
for i, (t, line, note, im) in enumerate(tiles):
    r, c = divmod(i, cols); x = 6 + c * (tw + 6); y = 74 + r * (th + 70)
    sheet.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), (x, y))
    ft = t - 1.10
    d.text((x + 2, y + th + 4), f'{int(ft)//60}:{int(ft)%60:02d}', font=f(20), fill=(124, 92, 214)); d.text((x + 62, y + th + 9), note, font=g(14), fill=(150, 140, 165))
    d.text((x + 2, y + th + 32), line[:26], font=g(16), fill=(40, 36, 52))
sheet.save('storyboard-part4.jpg', quality=88)
