"""Storyboard for part 3 (0:30-0:46): real frames through v14c.frame. Run: python storyboard_p3.py -> storyboard-part5.jpg"""
import sys; sys.path.insert(0, '.')
import numpy as np, cv2, edit, v14e as v14c
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
SH = [(65.3, 'Par office...', 'Office pill'), (66.0, '...ghar...', 'Ghar pill'), (66.8, '...Udvir', 'Udvir pill'),
      (69.3, 'manage karna mushkil nahi hua?', 'pills bheed me'), (70.7, 'Actually nahi,', 'cut + roshni, zoom'),
      (72.2, 'you get dedicated coaches', 'phone: coaches'), (74.6, '24 by 7 support', 'split: 24x7 card'),
      (76.6, 'guidance and', '+ Guidance card'), (77.4, 'accountability', '+ Accountability card'),
      (79.0, 'with a plan that fits your needs', 'phone: plan')]
tiles = []
for t, line, note in SH:
    p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
    tiles.append((t, line, note, cv2.cvtColor(v14c.frame(fr, t), cv2.COLOR_BGR2RGB)))
cols = 5; tw, th = 210, 373; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tw + 6) + 6, 80 + rows * (th + 70)), (250, 248, 255)); d = ImageDraw.Draw(sheet)
f = lambda n: ImageFont.truetype('fonts/Poppins-SemiBold.ttf', n); g = lambda n: ImageFont.truetype('fonts/Inter.ttf', n)
d.text((14, 22), 'Part 5 storyboard (1:00-1:15)', font=f(30), fill=(52, 30, 100))
for i, (t, line, note, im) in enumerate(tiles):
    r, c = divmod(i, cols); x = 6 + c * (tw + 6); y = 74 + r * (th + 70)
    sheet.paste(Image.fromarray(im).resize((tw, th), Image.LANCZOS), (x, y))
    ft = t - 1.10 - 3.6 - .25
    d.text((x + 2, y + th + 4), f'{int(ft)//60}:{int(ft)%60:02d}', font=f(20), fill=(124, 92, 214)); d.text((x + 62, y + th + 9), note, font=g(14), fill=(150, 140, 165))
    d.text((x + 2, y + th + 32), line[:26], font=g(16), fill=(40, 36, 52))
sheet.save('storyboard-part5.jpg', quality=88)
