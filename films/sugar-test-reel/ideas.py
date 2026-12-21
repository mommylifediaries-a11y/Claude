# Mock-ups (stills) of six cleaner ways to show the award and "2027", on her own frames, for her to pick.
# Usage: python ideas.py -> out/ideas-sheet.jpg (+ out/idea-A.jpg ... idea-F.jpg)
import os, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
import gfx
from gfx import W, H, text_rgba, soft_text, paste, flat, project, rounded, clamp
F_TALL = '../gritzo-spread-reel/fonts/LeagueGothic.ttf'
F_SERIF = '../gritzo-spread-reel/fonts/DMSerifDisplay-Regular.ttf'
F_THIN = '../screen-time-talk/fonts/Montserrat-300.ttf'
F_SANS_M = gfx.F_SANS_M
F_SCRIPT = '../carmesi-razor/edit/fonts/Caveat.ttf'
F_HINDI = '../mandeha-arghya/fonts/TiroDevanagariHindi.ttf'

def grab(t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', 'raw/couple-1080p.mp4', '-frames:v', '1', '-vf', f'scale={W}:-2,crop={W}:{H}',
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3).copy()

_S = None
def person_mask(img):
    global _S
    import onnxruntime as ort
    if _S is None: _S = ort.InferenceSession('../screen-time-talk/tools/u2netp.onnx', providers=['CPUExecutionProvider'])
    x = cv2.resize(img[..., ::-1], (320, 320)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    m = _S.run(None, {_S.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / (m.max() - m.min() + 1e-6); m = np.clip((m - .3) / .3, 0, 1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 2)[..., None]

def caption(o, text):
    soft_text(o, text, gfx.F_SANS, int(W * .052), W / 2, H * .80)

def spaced(text, font, size, track, colour=(255, 255, 255)):
    """letter-spaced small caps line"""
    f = ImageFont.truetype(font, size); d = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [d.textlength(c, font=f) for c in text]; w = int(sum(ws) + track * (len(text) - 1) + size)
    im = Image.new('RGBA', (w, int(size * 1.6)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = size / 2
    for c, cw in zip(text, ws): dd.text((x, size * .8), c, font=f, fill=colour + (255,), anchor='lm'); x += cw + track
    arr = np.asarray(im).astype(np.float32); return arr[..., 2::-1].copy(), arr[..., 3] / 255

def put(o, rgb, a, cx, cy, vis=1.):
    sh = cv2.GaussianBlur(a, (0, 0), W * .006)
    paste(o, np.zeros_like(rgb), np.clip(sh, 0, 1) * .8, flat(rgb, a, cx, cy + 3), vis)
    paste(o, rgb, a, flat(rgb, a, cx, cy), vis)

def top_shade(o, y1=.34, k=.42):
    g = np.clip(1 - np.linspace(0, 1, int(H * y1)) , 0, 1) ** 1.4 * k
    o[:len(g)] *= (1 - g)[:, None, None]

# A: magazine headline: the shot freezes, goes a little paler, pushes in; a clean serif headline with a thin rule
def idea_A():
    img = grab(42.0); o = img.astype(np.float32)
    grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32)
    o = o * .55 + grey * .45; o = cv2.warpAffine(o, np.float32([[1.06, 0, -W * .03], [0, 1.06, -H * .02]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    top_shade(o)
    put(o, *spaced('AWARDED AT', F_SANS_M, int(W * .03), int(W * .012)), W / 2, H * .158)
    put(o, *text_rgba('Times Network Health', F_SERIF, int(W * .075)), W / 2, H * .198)
    put(o, *text_rgba('Summit & Awards 2026', F_SERIF, int(W * .075)), W / 2, H * .243)
    cv2.line(o, (int(W * .4), int(H * .277)), (int(W * .6), int(H * .277)), (255, 255, 255), 3, cv2.LINE_AA)
    caption(o, 'Plus, they were awarded'); return o

# B: one tall word on the wall, behind their heads; the award name small above it
def idea_B():
    img = grab(42.0); o = img.astype(np.float32); m = person_mask(img)
    layer = o.copy()
    rgb, a = text_rgba('AWARDED', F_TALL, int(W * .42)); sc = W * .78 / a.shape[1]
    sh = cv2.GaussianBlur(a, (0, 0), W * .01)
    paste(layer, np.zeros_like(rgb), np.clip(sh, 0, 1) * .45, flat(rgb, a, W * .45, H * .31 + 6, sc))
    paste(layer, rgb, a * .96, flat(rgb, a, W * .45, H * .31, sc))
    o = layer * (1 - m) + o * m
    put(o, *spaced('TIMES NETWORK HEALTH SUMMIT', F_SANS_M, int(W * .03), int(W * .007)), W * .45, H * .16)
    put(o, *spaced('& AWARDS 2026', F_SANS_M, int(W * .03), int(W * .007)), W * .45, H * .185)
    caption(o, 'Plus, they were awarded'); return o

# C: the real award photo (her picture or SugarFit's post) slides in on a clean white-framed card
def idea_C():
    img = grab(42.0); o = img.astype(np.float32)
    w, h = int(W * .5), int(W * .34); pad = int(W * .014)
    card = np.full((h + 2 * pad, w + 2 * pad, 3), 250, np.float32)
    ph = np.zeros((h, w, 3), np.float32) + np.linspace(70, 120, w)[None, :, None]
    ph[..., 0] += 30
    ImageDraw.Draw(Image.new('L', (1, 1)))
    t1 = text_rgba('your real award photo', F_SANS_M, int(W * .03), (235, 235, 235)); gfx.centre_into(ph, *t1, w / 2, h / 2)
    card[pad:pad + h, pad:pad + w] = ph
    a = rounded(card.shape[1], card.shape[0], int(W * .012))
    M = project(card.shape[1], card.shape[0], W * .28, H * .215, ry=10, rz=-3)
    paste(o, card, a, M, shadow=.55)
    put(o, *text_rgba('Times Network', gfx.F_SANS, int(W * .042)), W * .695, H * .19)
    put(o, *text_rgba('Health Summit', F_SANS_M, int(W * .036)), W * .695, H * .218)
    put(o, *text_rgba('& Awards 2026', F_SANS_M, int(W * .036)), W * .695, H * .244)
    caption(o, 'Plus, they were awarded'); return o

def leak(o, k=.6):
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    pos = (xx / W * .7 + yy / H * .3) - .35
    band = np.exp(-pos * pos / (2 * .2 ** 2)) * k
    band = cv2.resize(band, (W, H))[..., None]
    return o * (1 - band) + np.float32([170, 205, 255]) * band

# D: 2027 on the wall behind them, a soft golden light leak over the handshake
def idea_D():
    img = grab(84.6); o = img.astype(np.float32); m = person_mask(img)
    layer = o.copy()
    rgb, a = text_rgba('2027', F_TALL, int(W * .5)); sc = H * .2 / a.shape[0]
    sh = cv2.GaussianBlur(a, (0, 0), W * .01)
    paste(layer, np.zeros_like(rgb), np.clip(sh, 0, 1) * .55, flat(rgb, a, W * .5, H * .285 + 6, sc))
    paste(layer, rgb, a * .97, flat(rgb, a, W * .5, H * .285, sc))
    o = layer * (1 - m) + o * m
    o = leak(o, .22)
    caption(o, '2027 resolution decided.'); return o

# E: 2026 rolls to 2027: the last digit turns over like a counter, thin clean type above their heads
def idea_E():
    img = grab(84.6); o = img.astype(np.float32)
    top_shade(o, .36, .3)
    size = int(W * .2)
    r7, a7 = text_rgba('2027', F_THIN, size); r6, a6 = text_rgba('2026', F_THIN, size)
    _, a3 = text_rgba('202', F_THIN, size)
    split = int(np.nonzero(a3.max(0) > .05)[0].max() + size * .04)      # where the last digit starts
    hh, ww = a7.shape; sh = int(size * .95)
    a6 = a6[:, :ww] if a6.shape[1] >= ww else np.pad(a6, ((0, 0), (0, ww - a6.shape[1])))
    r6 = r6[:, :ww] if r6.shape[1] >= ww else np.pad(r6, ((0, 0), (0, ww - r6.shape[1]), (0, 0)))
    # the rolling column: the old 6 leaving upward (faint, blurred), the 7 settling in; clipped to the line's height
    col_r = r7.copy(); col_a = a7.copy()
    six = np.zeros_like(a6); six[:hh - sh] = a6[sh:]                      # 6 shifted up
    six_r = np.zeros_like(r6); six_r[:hh - sh] = r6[sh:]
    k = (np.arange(ww) >= split)[None, :]
    col_a = np.where(k, np.clip(a7 + six * .45, 0, 1), a7)
    col_a[:, split:] = cv2.blur(col_a[:, split:], (1, 25)) * .45 + col_a[:, split:] * .55
    ink = np.nonzero(a7.max(1) > .05)[0]; top, bot = ink.min() - size * .1, ink.max() + size * .1
    yy = np.arange(hh)[:, None]; col_a = np.where(k & ((yy < top) | (yy > bot)), 0, col_a)
    put(o, r7, col_a, W / 2, H * .225)
    put(o, *spaced('NEW YEAR. NEW ME.', F_SANS_M, int(W * .028), int(W * .01)), W / 2, H * .3)
    caption(o, '2027 resolution decided.'); return o

# F: flash and freeze: a soft camera flash, the handshake freezes as a photo with a white edge, a handwritten word
def idea_F():
    img = grab(84.6); o = img.astype(np.float32)
    bg = cv2.GaussianBlur(o, (0, 0), 30) * .75
    sc = .86; ph = cv2.resize(o, (int(W * sc), int(H * sc)))
    hh, ww = ph.shape[:2]; b = int(W * .018)
    card = np.full((hh + 2 * b, ww + 2 * b, 3), 252, np.float32); card[b:b + hh, b:b + ww] = ph * .92 + 255 * .08
    a = np.ones(card.shape[:2], np.float32)
    M = project(card.shape[1], card.shape[0], W / 2, H * .47, rz=-2.5)
    out = bg.copy(); paste(out, card, a, M, shadow=.6)
    rr, ra = text_rgba('resolution', F_SCRIPT, int(W * .11)); put(out, rr, ra, W * .56, H * .7)
    x0 = W * .56 + ra.shape[1] / 2 + W * .01; y0 = H * .7
    for col, wd, off in [((0, 0, 0), 14, 3), ((255, 255, 255), 9, 0)]:
        cv2.polylines(out, [np.int32([(x0, y0 + off), (x0 + W * .03, y0 + W * .03 + off), (x0 + W * .08, y0 - W * .04 + off)])], False, col, wd, cv2.LINE_AA)
    caption(out, 'Done! 2027 resolution decided.'); return out

def main():
    os.makedirs('out', exist_ok=True)
    ideas = [('A', idea_A, 'A  मैगज़ीन हेडलाइन'), ('B', idea_B, 'B  दीवार पर बड़ा शब्द, पीछे से'), ('C', idea_C, 'C  असली अवॉर्ड फ़ोटो'),
             ('D', idea_D, 'D  2027 दीवार पर, पीछे से'), ('E', idea_E, 'E  2026 से 2027 घूमे'), ('F', idea_F, 'F  फ़्लैश और फ़्रीज़')]
    tiles = []
    for k, fn, label in ideas:
        o = np.clip(fn(), 0, 255).astype(np.uint8); cv2.imwrite(f'out/idea-{k}.jpg', o, [cv2.IMWRITE_JPEG_QUALITY, 88])
        t = cv2.resize(o, (540, 960))
        im = Image.fromarray(np.vstack([t[..., ::-1], np.full((90, 540, 3), 255, np.uint8)]))
        ImageDraw.Draw(im).text((270, 1005), label, font=ImageFont.truetype(F_HINDI, 40), fill=(30, 30, 30), anchor='mm')
        tiles.append(np.asarray(im)[..., ::-1])
    gap = np.full((1050, 20, 3), 255, np.uint8)
    row1 = np.hstack([tiles[0], gap, tiles[1], gap, tiles[2]]); row2 = np.hstack([tiles[3], gap, tiles[4], gap, tiles[5]])
    head = Image.new('RGB', (row1.shape[1], 110), 'white')
    ImageDraw.Draw(head).text((row1.shape[1] / 2, 55), 'अवॉर्ड के लिए: A, B, C        2027 के लिए: D, E, F', font=ImageFont.truetype(F_HINDI, 52), fill=(30, 30, 30), anchor='mm')
    sheet = np.vstack([np.asarray(head)[..., ::-1], row1, np.full((30, row1.shape[1], 3), 255, np.uint8), row2])
    cv2.imwrite('out/ideas-sheet.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 85]); print('ok')

if __name__ == '__main__': main()
