# Before/after face close-ups for the scenes the user asked about. Writes face-closeups.jpg.
import sys, json, numpy as np
sys.path.insert(0, '.')
import grade as G, tune as T
from PIL import Image, ImageDraw, ImageFont
p = {int(k): v for k, v in json.load(open('params.json')).items()}
fn = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSansBold.ttf', 40)
rows = []
for s in [2, 5, 9, 12, 13, 14]:
    for f in G.frames(s, n=3, w=1080, h=1920):
        b = T.F.faces(f)
        if b: break
    x, y, w, h = b[0][:4]
    m = int(w * .6); x0, y0, x1, y1 = max(0, x - m), max(0, y - m), min(1080, x + w + m), min(1920, y + h + m)
    crops = [Image.fromarray((np.clip(i, 0, 1) * 255).astype('uint8')[y0:y1, x0:x1]).resize((600, int(600 * (y1 - y0) / (x1 - x0)))) for i in (f, G.apply(f, p[s]))]
    r = Image.new('RGB', (1210, crops[0].height + 60), 'black'); d = ImageDraw.Draw(r)
    d.text((10, 8), f'Scene {s}: पहले', font=fn, fill='white'); d.text((620, 8), 'बाद', font=fn, fill='white')
    r.paste(crops[0], (0, 60)); r.paste(crops[1], (610, 60)); rows.append(r)
S = Image.new('RGB', (1210, sum(r.height + 10 for r in rows)), 'black'); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height + 10
S.save('face-closeups.jpg', quality=85)
print('scene 14 result', T.meas(14, p[14]))
