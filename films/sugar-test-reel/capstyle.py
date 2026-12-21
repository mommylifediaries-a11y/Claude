"""Her caption style from reference R16 ('V's hierarchy'): small white sans words, one key word in big gold italic serif,
words arriving one by one (fade, lift, small bounce), low in the frame, soft shadow, no box."""
import re, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from gfx import W, H, paste, flat, clamp, easeOut, backOut

F_WORD = '../screen-time-talk/fonts/GoogleSans-700.ttf'
F_KEY = '../screen-time-talk/fonts/PlayfairDisplay-800Italic.ttf'
GOLD = (255, 255, 255)   # her note: no yellow; key word is white italic serif, set larger
S_WORD, S_KEY = int(W * .05), int(W * .078)
_T = {}
def token(text, key):
    k = (text, key)
    if k not in _T:
        f = ImageFont.truetype(F_KEY if key else F_WORD, S_KEY if key else S_WORD)
        w = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)) + 8
        hh = int(S_KEY * 1.7); base = int(S_KEY * 1.25)
        im = Image.new('RGBA', (w + 16, hh), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((8, base), text, font=f, fill=(GOLD if key else (255, 255, 255)) + (255,), anchor='ls')
        a = np.asarray(im).astype(np.float32); _T[k] = (a[..., 2::-1].copy(), a[..., 3] / 255, w, base)
    return _T[k]

def tokens(text):
    """'our *Monday* diet plan' -> [(word, is_key)]; a starred phrase stays one key token"""
    out = []
    for part in re.split(r'(\*[^*]+\*)', text):
        if part.startswith('*'): out.append((part.strip('*'), True))
        else: out += [(w, False) for w in part.split()]
    return out

def layout(text):
    toks = tokens(text); sp = S_WORD * .32
    lines, cur, cw = [], [], 0
    for tk in toks:
        w = token(*tk)[2]
        if cur and cw + sp + w > W * .84: lines.append(cur); cur, cw = [], 0
        cur.append(tk); cw += (sp if cw else 0) + w
    lines.append(cur)
    if len(lines) == 2 and len(lines[1]) == 1 and len(lines[0]) > 2: lines = [lines[0][:-1], [lines[0][-1]] + lines[1]]
    return lines, sp

def draw(out, t, t0, t1, text, cy=H * .80):
    lines, sp = layout(text); n = sum(len(l) for l in lines)
    ko = clamp((t - (t1 - .1)) / .1); i = 0
    gap = S_KEY * 1.05
    for j, line in enumerate(lines):
        widths = [token(*tk)[2] for tk in line]; x = W / 2 - (sum(widths) + sp * (len(line) - 1)) / 2
        base_y = cy + (j - (len(lines) - 1) / 2) * gap + S_WORD * .35
        for tk, w in zip(line, widths):
            ta = t0 + (t1 - t0) * .7 * i / max(1, n); i += 1
            k = clamp((t - ta) / .22)
            if k > 0:
                rgb, a, _, b = token(*tk); lift = (1 - easeOut(k)) * S_WORD * .5
                sc = (.7 + .3 * backOut(k, 2.2)) if tk[1] else 1.
                cx = x + w / 2 + 8; cyy = base_y - b + a.shape[0] / 2 + lift
                vis = clamp(k * 2) * (1 - ko)
                sh = cv2.GaussianBlur(a, (0, 0), W * .006)
                paste(out, np.zeros_like(rgb), np.clip(sh * 1.3, 0, 1), flat(rgb, a, cx, cyy + W * .004, sc), vis * .85)
                paste(out, rgb, a, flat(rgb, a, cx, cyy, sc), vis)
            x += w + sp
