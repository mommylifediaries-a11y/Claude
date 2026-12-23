"""her note (22 Dec): the whole video gets normal captions at the bottom (what they say, in Roman Hinglish);
only the main things stay big at the top. Words in *stars* are the key words, in light purple."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gfx import paste, flat, clamp, easeOut
from themefx import cached, rgba
W, H = 1080, 1920
FONT = 'fonts/Inter.ttf'; WHITE = (255, 255, 255); KEY = (200, 176, 255)
CY = H * .745; MAXW = W * .72; SIZE = W * .062   # centred (her note): .14W..86W

LINES = [
    # 0-16 s re-timed to the real speech (faster-whisper, 22 Dec); 'yeh Sachin Tendulkar' removed (her note: it sits over the phone)
    (0.20, 1.50, 'Arre Avni, yeh *dekho*'), (2.28, 3.46, 'ke haath mein kya hai?'),
    (3.85, 4.70, 'Show *me?*'), (5.10, 6.70, 'Arre yeh hai, yeh toh'), (6.70, 7.40, '*SugarFit* hai'), (8.10, 8.90, '*SugarFit?*'),
    (9.60, 10.95, 'Haan, iske baare mein *suna* toh hai'), (11.15, 12.40, '*Insta* pe bhi dekha hai'),
    (12.65, 13.92, 'Toh yeh *kaam* karta bhi hai ya nahi?'),
    (13.92, 15.24, 'Arre aapko *Riya* yaad hai?'), (15.24, 16.22, 'meri college friend?'),
    # 16-30 s re-timed to the real speech (faster-whisper, 22 Dec)
    (16.26, 17.36, 'Haan haan, tumhari'), (17.36, 19.35, 'best friend *Riya*, yaad hai'),
    (19.55, 22.10, "She's *lost*"), (23.23, 24.02, '*literally* with'),   # her note 23 Dec: 'in 4 months' cut out (22.10-23.30)
    (24.02, 24.56, '@SugarFit'), (24.56, 25.45, '*Seriously?*'),
    (25.70, 27.35, 'Batao, ek hum hain'), (27.60, 28.82, 'jinka *Monday* ka diet plan'), (28.82, 30.00, '*Monday* tak nahi pahunchta'),
    # 30-47 s re-timed to the real speech (faster-whisper, 22 Dec)
    (30.88, 31.85, 'But *Gagan,*'), (32.05, 33.45, "it's just not about *Riya.*"),
    (33.58, 35.55, '*1 lakh* se zyada logon ne'), (35.55, 37.08, 'apni *health* transform ki hai'), (37.10, 37.95, 'with *SugarFit*'),
    (38.10, 39.60, 'Aur toh aur, they were also'), (39.60, 40.45, '*awarded* at the'),
    (40.45, 42.20, 'Times Network *HealthVerse* Summit'), (42.20, 43.70, 'and *Awards 2026*'),
    (43.80, 45.14, 'where Union *Health Minister*'), (45.14, 46.12, '*JP Nadda* ji'), (46.12, 47.40, 'presented the *award*'),   # her note 23 Dec: Union Health Minister
    (47.38, 48.60, 'Achha, yeh karte kya hain *exactly?*'), (48.60, 50.22, 'Bas ek *PDF* diet chart'), (50.22, 50.90, 'pakda dete hain?'),
    (50.90, 51.78, 'Arre *nahi!*'), (51.78, 53.45, 'pehle ghar pe hi aapke'), (53.45, 54.72, '*metabolic tests* hote hain'),
    (54.72, 55.92, 'phir woh *results*'), (55.92, 57.06, '*doctors* decode karte hain'), (57.06, 58.42, 'uske baad *nutritionist*'),
    (58.42, 59.90, 'aapki *body, lifestyle*'), (59.90, 61.22, 'aur *goals* ke according'),
    (61.22, 62.60, '*personalized* nutrition'), (62.60, 64.72, 'and fitness *plans* banate hain'),
    (64.76, 65.86, 'Par *office,*'), (65.86, 66.33, '*ghar, Udvir*'),   # her note (23 Dec): the line ran past the safe area
    (66.33, 67.38, 'aur phir yeh, yeh sab'), (67.38, 69.56, 'manage karna *mushkil* nahi hua?'),
    (69.96, 71.07, 'Actually *nahi*,'), (71.07, 72.94, 'you get dedicated *coaches*'), (72.94, 73.89, 'help, you get'),
    (73.89, 76.05, '*24 by 7 support*,'), (76.05, 77.02, '*guidance* and'), (77.02, 77.62, '*accountability*'),
    (77.62, 79.92, 'with a *plan* that fits your needs'), (79.92, 80.54, 'Wow *Avni!*'), (80.74, 81.47, "*Let's do it!*"),
    (81.47, 83.06, 'Ab Monday wale *excuses* band'), (83.06, 83.58, '*Done!*'), (83.58, 86.03, 'resolution *decided*'),   # (the big 2027 is above them: no double)
    (85.78, 86.91, 'Being *parents*,'), (86.91, 89.00, 'managing *home, work* and *kids*'), (89.00, 90.40, 'kai baar apni *health* ko'),
    (90.40, 92.80, '*prioritize* karna mushkil ho jaata hai'), (92.80, 94.44, 'But with right *guidance* and support'),   # (the whole phrase big ran off both sides)
    (94.98, 96.47, "You don't have to *figure out*"), (96.47, 97.85, 'everything on your *own*'),
]

def _parts(text):
    out = []
    for i, seg in enumerate(text.split('*')):
        for w in seg.split(' '):
            if not w: continue
            if out and w[0] in ',.!?' : out[-1] = (out[-1][0] + w, out[-1][1]); continue   # stick punctuation to the word before
            out.append((w, i % 2 == 1))
    return out

def _img(text):
    fo = ImageFont.truetype(FONT, int(SIZE)); fo.set_variation_by_axes([24, 800]) if hasattr(fo, 'set_variation_by_axes') else None
    sp = fo.getlength(' '); words = _parts(text)
    lines, cur, cw = [], [], 0
    for w, k in words:
        lw = LOGO_W if w.startswith('@') else fo.getlength(w)
        if cur and cw + sp + lw > MAXW: lines.append(cur); cur, cw = [], 0
        cur.append((w, k, lw)); cw += (sp if len(cur) > 1 else 0) + lw
    lines.append(cur)
    if len(lines) == 2:   # her check (22 Dec): no lonely word on the second line - split the two lines as evenly as the words allow
        allw = [x for ln in lines for x in ln]; best = None
        for i in range(1, len(allw)):
            a = sum(x[2] for x in allw[:i]) + sp * (i - 1); b = sum(x[2] for x in allw[i:]) + sp * (len(allw) - i - 1)
            if a <= MAXW and b <= MAXW and (best is None or max(a, b) < best[0]): best = (max(a, b), i)
        if best: lines = [allw[:best[1]], allw[best[1]:]]
    lh = int(SIZE * 1.22); wd = int(max(sum(l[2] for l in ln) + sp * (len(ln) - 1) for ln in lines)) + 60
    im = Image.new('RGBA', (wd, lh * len(lines) + 60)); d = ImageDraw.Draw(im)
    for j, ln in enumerate(lines):
        x = (wd - (sum(l[2] for l in ln) + sp * (len(ln) - 1))) / 2
        for w, k, lw in ln:
            if w.startswith('@'):                    # her note: the logo stands in for the word (not twice), only at 23.5 / 37.3 / 94.5
                lg = _logo_pill(); im.alpha_composite(lg, (int(x), int(30 + j * lh + SIZE * .62 - lg.height / 2)))
            else: d.text((x, 30 + j * lh), w, font=fo, fill=(KEY if k else WHITE) + (255,))
            x += lw + sp
    sh = Image.new('RGBA', im.size, (20, 8, 24, 0)); sh.putalpha(im.split()[3].point(lambda v: v * 170 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(9))
    o = Image.new('RGBA', im.size); o.alpha_composite(sh, (0, 4)); o.alpha_composite(im); return rgba(o)

LOGO_W = int(W * .34)
def _logo_pill():
    lg = Image.open('assets/sugarfit-logo.png').convert('RGBA'); lw = LOGO_W - 44
    lg = lg.resize((lw, int(lw * lg.height / lg.width)), Image.LANCZOS)
    pill = Image.new('RGBA', (LOGO_W, lg.height + 30)); ImageDraw.Draw(pill).rounded_rectangle((0, 0, LOGO_W - 1, pill.height - 1), pill.height // 2, fill=(255, 255, 255, 255))
    pill.alpha_composite(lg, (22, 15)); return pill

_DARK = {}
def draw(out, t):
    # her rule (22 Dec): never a box / grey background behind text; no captions over the phone
    import gfx
    if 1.26 <= t < 3.50 or 4.75 <= t < 7.35 or any(g0 <= t < g1 for g0, g1, _ in gfx.PHONE): return   # the phone shots
    for t0, t1, text in LINES:
        if t0 <= t < t1:
            rgb, a = cached(('cap12', text), lambda: _img(text))
            k = easeOut(clamp((t - t0) / .12))
            import gfx
            h, w = a.shape; y0 = int(CY - h / 2); x0 = int(W * .5 - w / 2)
            reg = cv2.cvtColor(out[max(0, y0):y0 + h, max(0, x0):x0 + w].astype(np.uint8), cv2.COLOR_BGR2GRAY)
            if False and _DARK.setdefault(t0, any(g0 <= t < g1 for g0, g1, _ in gfx.PHONE) or t < 6.2 or reg.std() > 45 or reg.mean() > 175):   # busy or bright behind: a soft dark card (decided once per line: no flicker)
                h, w = a.shape; bx = np.zeros((h, w), np.float32)
                cv2.rectangle(bx, (14, 18), (w - 14, h - 14), 1, -1); bx = cv2.GaussianBlur(bx, (0, 0), 8) * .55
                paste(out, np.zeros((h, w, 3), np.float32) + (60, 25, 45), bx, flat(rgb, a, W * .5, CY))
            paste(out, rgb, a, flat(rgb, a, W * .5, CY + (1 - k) * H * .008, .96 + .04 * k), clamp((t - t0) / .08))
            return
