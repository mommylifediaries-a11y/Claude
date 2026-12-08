# Key-phrase text callouts on the user's own edit (raw/user-edit-IMG_4096.mp4, 2160x3840, 90.4 s).
# Style from the user's reference: a small white line, one big bold YELLOW key word, a small white line (Poppins 800/700),
# soft dark shadow, no box. Rules from the user: never on a face; at the top if there is empty space there,
# otherwise low, where Instagram subtitles usually sit, still clear of faces.
# Timings come from the words in the user's edit (raw/user-edit-words.json, faster-whisper).
# Usage: python callouts.py mock   -> out/callouts-mock/*.jpg and out/callouts-mock-sheet-*.jpg (static mockups to approve)
import json, os, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VID = 'raw/user-edit-IMG_4096.mp4'
W, H = 2160, 3840
WHITE = (255, 255, 255, 255)
COLOURS = {'White': (255, 255, 255), 'Yellow': (255, 226, 0), 'Hot pink': (255, 45, 140), 'Orange': (255, 125, 0), 'Lighter orange': (255, 172, 75), 'Aqua': (0, 228, 210), 'Red coral': (255, 80, 65)}   # v4: brighter, with a dark edge (the user: colours not showing)
KEY = COLOURS['Hot pink']   # the big word's colour (the user did not like yellow: options sheet with `python callouts.py colours`)

# (t0, t1, small line above, BIG word, small line below)  -- the user's list, timed to the words
CALLOUTS = [
    (3.00, 6.60, 'Back Then, a Phone Was', 'A Big Deal', ''),   # B, C, D: my ideas, the user said okay
    (14.62, 16.30, 'Phone:', 'A Necessity', ''),
    (16.34, 17.20, '', 'Homework', ''),       # one word at a time as Gagan says them
    (17.20, 17.90, '', 'Research', ''),
    (17.90, 19.50, '', 'Learning', ''),
    (24.00, 27.30, 'Knowledge at Their', 'Fingertips', ''),
    (30.40, 33.50, 'Learns', 'Something New', ''),
    (34.00, 36.10, '', 'Shares', 'What He Learns'),
    (40.60, 42.50, '', 'Curious', 'Minds'),
    (44.20, 47.20, 'Learning', 'Right & Wrong', ''),          # the user asked for this one
    (48.30, 51.95, '', 'Monitor', 'Online Content'),
    (52.40, 54.65, 'Two Useful', 'Tools', ''),
    (55.30, 57.15, '', 'Safer', 'Digital Experience'),
    (58.20, 59.70, '@google Google', 'SafeSearch', ''),       # @name: a logo before the words (the user)
    (59.80, 64.25, 'Filters', 'Explicit & Violent', 'Content'),
    (65.50, 67.75, '', 'Age-Appropriate', 'Results'),
    (68.75, 70.40, '@youtube YouTube', 'Shorts Feed', 'Limit'),
    (73.30, 75.22, '', 'Customisable', 'Limits'),
    (75.90, 77.70, 'Can Set', 'Zero Minutes!', ''),
    (78.60, 82.15, 'Simple Yet', 'Important', ''),
    (82.25, 83.70, 'Comment', '"SAFE"', ''),
    (84.00, 86.95, 'Check Your', 'DM!', ''),
    (89.45, 90.40, '', 'Scan', ''),           # the user: the one word, just above the QR codes, never on them
]
STACK_T = [16.34, 17.20, 17.90]   # when each of Homework / Research / Learning appears

# font options (the user: Poppins too broad, wants an elegant font): name -> (big word font, its max size, small line font)
FONTS = {
    'Google Sans': ('fonts/GoogleSans-700.ttf', 240, 'fonts/GoogleSans-500.ttf'),   # v6 (the user): all white, Google Sans (OFL, Google Fonts)
    'Playfair italic': ('fonts/PlayfairDisplay-800Italic.ttf', 215, 'fonts/DMSans-600.ttf'),   # the user's pick; v4 heavier so the colour shows; v5 smaller (the user: too big)
    'Montserrat': ('fonts/Montserrat-600.ttf', 250, 'fonts/Montserrat-500.ttf'),
    'DM Sans': ('fonts/DMSans-600.ttf', 270, 'fonts/DMSans-500.ttf'),
    'Cormorant': ('fonts/CormorantGaramond-600.ttf', 320, 'fonts/Montserrat-500.ttf'),
}
BIG, BIGMAX, SMALL = FONTS['Playfair italic']
MAXW = .70 * W                     # keep clear of the Instagram buttons on the right edge

def logo(name, h):
    """small product logos drawn in code (no downloads), h px high: the Google 'G' and the YouTube play button"""
    S = 4; hh = h * S
    if name == 'youtube':
        w = int(hh * 1.42); im = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, hh - 1), radius=int(hh * .28), fill=(255, 0, 0, 255))
        cx, cy, r = w * .52, hh / 2, hh * .22
        d.polygon([(cx - r * .8, cy - r), (cx - r * .8, cy + r), (cx + r * 1.05, cy)], fill=(255, 255, 255, 255))
    else:   # Google G: a ring in four colours, open at the right, with the blue bar
        w = hh; im = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        th = int(hh * .2); box = (th / 2, th / 2, hh - th / 2, hh - th / 2)
        for a0, a1, c in [(0, 45, (66, 133, 244)), (45, 140, (52, 168, 83)), (140, 215, (251, 188, 5)), (215, 320, (234, 67, 53))]:
            d.arc(box, a0, a1, fill=c + (255,), width=th)
        d.rectangle((hh / 2, hh / 2 - th / 2, hh - th / 4, hh / 2 + th / 2), fill=(66, 133, 244, 255))
        bg = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); ImageDraw.Draw(bg).ellipse((-hh * .06, -hh * .06, hh * 1.06, hh * 1.06), fill=(255, 255, 255, 255))
        bg.alpha_composite(im); im = bg                                     # on a white disc, as the app icon, so it reads on any background
    return im.resize((w // S, h), Image.LANCZOS)

BIG_SHADOW = True   # the soft dark shadow behind the coloured word (the white lines keep theirs, or they vanish on white)
EDGE = True   # the dark edge round the orange word (the user asked to see it without)

def block(top, big, bot, n_big=None):
    """RGBA picture of one callout (tight box) and the box height"""
    bigs = big.split('|')[:n_big] if n_big else big.split('|')
    items = []
    if top: items.append((top, SMALL, 96, WHITE))
    for b in bigs:
        f = ImageFont.truetype(BIG, BIGMAX)
        sz = int(min(BIGMAX, BIGMAX * MAXW / max(1, f.getlength(b))))
        items.append((b, BIG, sz if len(bigs) == 1 else min(sz, 230), KEY + (255,)))
    if bot: items.append((bot, SMALL, 104, WHITE))
    pad = 60; rows = []
    for text, fp, sz, col in items:
        icon = None
        if text.startswith('@'): name, text = text[1:].split(' ', 1); icon = logo(name, int(sz * 1.05))
        f = ImageFont.truetype(fp, sz); x0, y0, x1, y1 = f.getbbox(text)
        iw = icon.width + int(sz * .3) if icon else 0
        rows.append((text, f, col, x1 - x0 + iw, max(y1 - y0, icon.height if icon else 0), y0, icon, iw))
    gap = 30
    bw = int(max(r[3] for r in rows)) + 2 * pad; bh = int(sum(r[4] for r in rows) + gap * (len(rows) - 1)) + 2 * pad
    lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); shd = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(shd); y = pad
    for text, f, col, tw, th, oy, icon, iw in rows:
        x = (bw - tw) / 2
        if icon:                                                              # logo first, then the words, centred together
            ds.rectangle((x + 4, y + 10, x + icon.width - 4, y + icon.height + 6), fill=(0, 0, 0, 120))
            lay.alpha_composite(icon, (int(x), int(y + (th - icon.height) / 2))); x += iw
            oy -= (th - (f.getbbox(text)[3] - f.getbbox(text)[1])) / 2
        if col == WHITE or BIG_SHADOW: ds.text((x, y - oy + 10), text, font=f, fill=(0, 0, 0, 200), stroke_width=6, stroke_fill=(0, 0, 0, 200))
        if col != WHITE and EDGE: d.text((x, y - oy), text, font=f, fill=col, stroke_width=5, stroke_fill=(40, 16, 24, 255))   # dark edge: the colour stands out on clothes and white screens
        else: d.text((x, y - oy), text, font=f, fill=col)
        y += th + gap
    shd = shd.filter(ImageFilter.GaussianBlur(14)); shd.alpha_composite(lay)
    return shd

def frame(t, w=W, h=H):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', VID, '-frames:v', '1', '-vf', f'scale={w}:{h}',
                          '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).copy()

FD = None
def blocked(img):
    """face boxes (grown to cover hair, chin, ears) and bright phone screens, as fractions (x0, y0, x1, y1)"""
    global FD
    if FD is None: FD = cv2.FaceDetectorYN.create('tools/yunet.onnx', '', (540, 960), .55, .3, 5000)
    sm = cv2.resize(img, (540, 960)); out = []
    n, faces = FD.detect(sm)
    for f in (faces if faces is not None else []):
        x, y, w, h = f[:4] / [540, 960, 540, 960]
        out.append((x - .3 * w, y - .6 * h, x + 1.3 * w, y + 1.35 * h))
    # a phone screen: a big, bright, low-colour rectangle
    hsv = cv2.cvtColor(sm, cv2.COLOR_BGR2HSV); m = ((hsv[..., 2] > 170) & (hsv[..., 1] < 40)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a > .06 * 540 * 960 and .3 < w / h < .9 and a > .6 * w * h:
            out.append((x / 540 - .02, y / 960 - .02, (x + w) / 540 + .02, (y + h) / 960 + .02))
    return out

def busy(img, y0, y1):
    g = cv2.cvtColor(cv2.resize(img, (540, 960)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    e = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1))
    return e[int(y0 * 960):int(y1 * 960), 54:486].mean()

def place(imgs, bh, bw):
    """centre y (fraction of H) for a block bh px high: top if a calm, face-free space is there, else the Instagram subtitle zone"""
    boxes = [b for im in imgs for b in blocked(im)]
    hh, hw = bh / H / 2, bw / W / 2
    def free(y):
        return all(not (b[0] < .5 + hw and b[2] > .5 - hw and b[1] < y + hh and b[3] > y - hh) for b in boxes)
    # v2 (the user): low by default, where Instagram subtitles sit, the bottom of the text no lower than .87 of the height
    low = [y for y in np.arange(.60, .87 - hh, .005) if free(y)]
    if low: return float(min(low, key=lambda y: abs(y - .79))), 'low'
    top = [y for y in np.arange(.10 + hh, .42, .005) if free(y) and max(busy(im, y - hh, y + hh) for im in imgs) < 14]
    if top: return float(top[0]), 'top'
    anyy = [y for y in np.arange(.10 + hh, .80, .005) if free(y)]
    return (float(min(anyy, key=lambda y: abs(y - .79))), 'free') if anyy else (.79, 'forced')

# checked by eye: phone shots have no empty space, so the text goes on the plain part of the screen, away from what Gagan is showing
OVERRIDE = {3: .79, 4: .79, 22: .47}   # v3: Research, Learning low like Homework (the workbook read as a phone screen); SafeSearch low too (the user)

def mock():
    os.makedirs('out/callouts-mock', exist_ok=True); tiles = []; plan = {}
    for i, (t0, t1, top, big, bot) in enumerate(CALLOUTS):
        lay = block(top, big, bot)
        ts = [t0 + .15, (t0 + t1) / 2, t1 - .15]
        imgs = [frame(t, 540, 960) for t in ts]
        y, where = place(imgs, lay.height, lay.width)
        if i in OVERRIDE: y, where = OVERRIDE[i], 'checked by eye'
        plan[i] = (round(y, 3), where)
        img = Image.fromarray(frame((t0 + t1) / 2)[..., ::-1]).convert('RGBA')
        img.alpha_composite(lay, (W // 2 - lay.width // 2, int(y * H) - lay.height // 2))
        out = np.asarray(img.convert('RGB'))[..., ::-1]
        cv2.imwrite(f'out/callouts-mock/{i + 1:02d}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 85])
        sm = cv2.resize(out, (360, 640)); cv2.putText(sm, f'{i + 1}  {t0:.0f}s', (10, 34), 0, 1, (0, 0, 255), 2); tiles.append(sm)
        print(i + 1, big, '->', round(y, 3), where, flush=True)
    json.dump(plan, open('callouts-pos.json', 'w'), indent=0)
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[k:k + 4]) for k in range(0, len(tiles), 4)]
    for n in range(0, len(rows), 2): cv2.imwrite(f'out/callouts-mock-sheet-{n // 2 + 1}.jpg', np.vstack(rows[n:n + 2]), [cv2.IMWRITE_JPEG_QUALITY, 88])

def options(kind):
    """the same three shots with each font (kind='fonts', in coral) or each colour (kind='colours', in Playfair), to choose from"""
    global KEY, BIG, BIGMAX, SMALL
    picks = [10, 17, 16]   # Monitor (her sweater), Customisable (Gagan's hoodie), Shorts Feed (white phone screen)
    plan = json.load(open('callouts-pos.json'))
    rows = []
    opts = FONTS.items() if kind == 'fonts' else [(n, c) for n, c in COLOURS.items() if n != 'Yellow']
    for name, c in opts:
        if kind == 'fonts': BIG, BIGMAX, SMALL = c
        else: KEY = c
        tiles = []
        for i in picks:
            t0, t1, top, big, bot = CALLOUTS[i]; lay = block(top, big, bot); y = plan[str(i)][0]
            img = Image.fromarray(frame((t0 + t1) / 2)[..., ::-1]).convert('RGBA')
            img.alpha_composite(lay, (W // 2 - lay.width // 2, int(y * H) - lay.height // 2))
            sm = cv2.resize(np.asarray(img.convert('RGB'))[..., ::-1], (360, 640))[300:600]
            tiles.append(sm)
        row = np.hstack(tiles); lab = np.full((60, row.shape[1], 3), 255, np.uint8)
        cv2.putText(lab, name, (12, 44), 0, 1.3, (0, 0, 0), 3); rows.append(np.vstack([lab, row]))
    cv2.imwrite(f'out/callouts-{kind}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])

if __name__ == '__main__' and sys.argv[1:] == ['mock']: mock()
if __name__ == '__main__' and sys.argv[1:2] == ['options']: options(sys.argv[2])
