"""Storyboard for part 3 (0:30-0:46): real frames through v14c.frame. Run: python storyboard_p3.py -> storyboard-part3.jpg"""
import sys; sys.path.insert(0, '.')
import numpy as np, cv2, edit, v14c
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
SH = [(31.5, 'But Gagan,', 'cut par roshni'), (32.7, "it's just not about Riya.", ''), (33.9, '1 lakh se zyada logon ne', 'number ginti'),
      (34.8, '1,00,000+ holds', ''), (36.3, 'apni health transform ki hai', ''), (37.5, 'with SugarFit', 'logo, upar baayein'),
      (39.0, 'Aur toh aur, they were also', 'cut par roshni'), (40.0, 'awarded at the', 'award photo aati hai'),
      (41.3, 'Times Network HealthVerse Summit', ''), (42.8, 'and Awards 2026', ''), (44.4, 'where Union Minister', ''),
      (45.8, 'JP Nadda ji', 'photo me zoom'), (47.0, 'presented the award', 'photo jaati hai'), ]
tiles = []
for t, line, note in SH:
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    tiles.append((t, line, note, cv2.cvtColor(v14c.frame(fr, t), cv2.COLOR_BGR2RGB)))
cols = 5; tw, th = 210, 373; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tw + 6) + 6, 80 + rows * (th + 70)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
f = lambda n: ImageFont.truetype('fonts/Poppins-SemiBold.ttf', n); g = lambda n: ImageFont.truetype('fonts/Inter.ttf', n)
d.text((14, 22), 'Part 3 storyboard (0:30-0:46)', font=f(30), fill=(52, 30, 100))
for i, (t, line, note, im) in enumerate(tiles):
    r, c = divmod(i, cols); x = 6 + c * (tw + 6); y = 74 + r * (th + 70)
    sheet.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), (x, y))
    ft = t - 1.10   # film time (29.78-30.88 is cut out)
    d.text((x + 2, y + th + 4), f'0:{int(ft):02d}', font=f(20), fill=(124, 92, 214)); d.text((x + 62, y + th + 9), note, font=g(14), fill=(150, 140, 165))
    d.text((x + 2, y + th + 32), line[:26], font=g(16), fill=(40, 36, 52))
sheet.save('storyboard-part3.jpg', quality=88)
