"""Before/after storyboard: one row per scene pair, with what changed in plain Hindi."""
import os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
import grade as G
HERE = G.HERE; params = {int(k): v for k, v in json.load(open(os.path.join(HERE, 'params.json'))).items()}
NOTES = {
 1: 'वाइड शॉट (रेफ़रेंस) – सिर्फ़ पेंटिंग/टेबल की चमक नरम की',
 2: 'डार्क था → ब्राइट किया, पीलापन कम किया',
 3: 'थोड़ा ब्राइट, स्किन टोन मैच किया',
 4: 'वाइड शॉट – पेंटिंग की चमक नरम की',
 5: 'सबसे डार्क सीन → चेहरा ब्राइट किया',
 6: 'वाइड शॉट – पेंटिंग की चमक नरम की',
 7: 'ब्राइट किया, ज़्यादा पीलापन हटाया',
 8: 'वाइड शॉट – लगभग वैसा ही',
 9: 'ब्राइट किया, पीलापन कम किया',
 10: 'ब्राइट किया, पीलापन कम किया',
 11: 'ठंडा (नीला) बी-रोल → बाकी जैसा गर्म किया',
 12: 'डार्क था → ब्राइट किया',
 13: 'फ़ीका और डार्क था → ब्राइट, रंग थोड़े भरे',
 14: 'बहुत पीली दीवार → थोड़ा न्यूट्रल किया',
}
fh = '/usr/share/fonts/truetype/freefont/FreeSans.ttf'
for c in ['/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf','/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf','/usr/share/fonts/truetype/fonts-deva-extra/kalimati.ttf']:
    if os.path.exists(c): fh = c; break
fb = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W, H = 360, 640; cols = 2; cellw = W * 2 + 30; cellh = H + 120
def font(p, s):
    try: return ImageFont.truetype(p, s)
    except Exception: return ImageFont.truetype(fb, s)
fN, fT, fL = font(fb, 34), font(fh, 26), font(fb, 22)
for page, scenes in enumerate([range(1, 8), range(8, 15)]):
    scenes = list(scenes); rows = (len(scenes) + cols - 1) // cols
    sheet = Image.new('RGB', (cellw * cols + 30, cellh * rows + 90), (20, 20, 26)); d = ImageDraw.Draw(sheet)
    d.text((30, 25), f'Colour grade – before | after   (page {page+1}/2)', font=fN, fill='white')
    for i, s in enumerate(scenes):
        f = G.frames(s, n=1, w=W, h=H)[0]; a = G.apply(f, params[s])
        x0, y0 = 30 + (i % cols) * cellw, 90 + (i // cols) * cellh
        for k, img in enumerate([f, a]):
            sheet.paste(Image.fromarray((img * 255).astype(np.uint8)), (x0 + k * (W + 10), y0))
            d.rectangle((x0 + k * (W + 10), y0, x0 + k * (W + 10) + 110, y0 + 34), fill=(0, 0, 0))
            d.text((x0 + k * (W + 10) + 8, y0 + 5), 'BEFORE' if k == 0 else 'AFTER', font=fL, fill=(255, 200, 80) if k == 0 else (120, 230, 140))
        t0, t1 = G.CUTS[s-1] / G.FPS, G.CUTS[s] / G.FPS
        d.text((x0, y0 + H + 10), f'{s}.  {int(t0//60)}:{t0%60:04.1f} – {int(t1//60)}:{t1%60:04.1f}', font=fN, fill='white')
        d.text((x0, y0 + H + 58), NOTES[s], font=fT, fill=(210, 210, 220))
    sheet.save(os.path.join(HERE, f'storyboard-{page+1}.jpg'), quality=88)
print('ok')
