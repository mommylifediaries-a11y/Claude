"""Extra pictures for v8, made here in code:
- assets/brand/{almond,hazelnut}.png: the two Gritzo jars cut out of the user's gritzo.com screenshots (white taken off)
- assets/icons/{bread,roti,pancake,milk}.png: the food stickers cut out of her picture assets/icons-sheet.png
- assets/orbit/plate.jpg: the table product shot without the jar (for the jar flying from her hand onto the table)
- assets/mommode/NNN.png: her cut-out mask, frame by frame, 3.70-5.40 s (the "Mom Mode ON" title goes behind her head)
Usage: ~/.venv-reel/bin/python extras_prep.py RAW.mp4"""
import sys, os, subprocess, cv2, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = f'{HERE}/assets'
RAW = sys.argv[1]
FPS = 30

# ---------------------------------------------------------------- jars from the screenshots
def cut_jar(name, box):
    im = cv2.imread(f'{A}/brand/{name}-screenshot.png')
    x0, y0, x1, y1 = box
    c = im[y0:y1, x0:x1]
    d = np.abs(c.astype(np.int16) - 255).sum(2)
    m = (d > 28).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8) * 255
    ff = m.copy(); h, w = m.shape
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 255)
    m = m | (255 - ff)                                    # fill the cream label inside
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    ys, xs = np.where(m > 10)
    c, m = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1], m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(f'{A}/brand/{name}.png', np.dstack([c, m]))
    return c.shape

# ---------------------------------------------------------------- food stickers (her picture assets/icons-sheet.png)
STICKERS = {'roti': (20, 0, 740, 515), 'bread': (740, 0, 1536, 515),
            'pancake': (60, 500, 720, 1024), 'milk': (880, 490, 1500, 1024)}
def stickers():
    """Cut each food out of her sticker sheet (its checker background is painted in), then give it a clean white rim."""
    from rembg import remove, new_session
    ses = new_session('isnet-general-use')
    src = Image.open(f'{A}/icons-sheet.png').convert('RGB')
    P = 40
    for k, b in STICKERS.items():
        im = np.array(src.crop(b))
        m = np.array(remove(Image.fromarray(im), session=ses, only_mask=True))
        bw = cv2.morphologyEx((m > 140).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        cs, _ = cv2.findContours(bw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cs = sorted(cs, key=cv2.contourArea, reverse=True)
        food = np.zeros_like(bw)
        if k == 'milk':                                   # the glass is see-through: take its outline
            cv2.drawContours(food, [cv2.convexHull(cs[0])], -1, 1, -1)
        else:
            cv2.drawContours(food, [cs[0]], -1, 1, -1)
        food = cv2.erode(food, np.ones((5, 5), np.uint8))   # no grey halo
        im = cv2.copyMakeBorder(im, P, P, P, P, cv2.BORDER_REPLICATE)
        food = cv2.copyMakeBorder(food, P, P, P, P, cv2.BORDER_CONSTANT, 0)
        rim = cv2.dilate(food, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
        rim = cv2.GaussianBlur(rim.astype(np.float32), (0, 0), 3) > 0.5
        fa = cv2.GaussianBlur(food.astype(np.float32), (0, 0), 0.8)[..., None]
        out = 255 * (1 - fa) + im * fa
        a = cv2.GaussianBlur(rim.astype(np.float32), (0, 0), 0.9) * 255
        rgba = np.dstack([out.astype(np.uint8)[..., ::-1], a.astype(np.uint8)])
        ys, xs = np.where(a > 4)
        cv2.imwrite(f'{A}/icons/{k}.png', rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])

# ---------------------------------------------------------------- table without the jar
def plate():
    im = cv2.imread(f'{A}/orbit/frame.jpg'); m = cv2.imread(f'{A}/orbit/jar_mask.png', 0)
    H, W = m.shape
    hole = cv2.dilate((m > 20).astype(np.uint8) * 255, np.ones((61, 61), np.uint8))
    d = 6
    sm = cv2.resize(im, (W // d, H // d), interpolation=cv2.INTER_AREA)
    hm = cv2.resize(hole, (W // d, H // d), interpolation=cv2.INTER_NEAREST)
    f = cv2.inpaint(sm, hm, 9, cv2.INPAINT_TELEA)
    f = cv2.GaussianBlur(cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 6)
    a = cv2.GaussianBlur(hole, (0, 0), 12).astype(np.float32)[..., None] / 255
    cv2.imwrite(f'{A}/orbit/plate.jpg', (im * (1 - a) + f * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

# ---------------------------------------------------------------- her cut-out for "Mom Mode"
def mommode(t0=3.70, t1=5.40):
    from rembg import remove, new_session
    ses = new_session('isnet-general-use')
    out = f'{A}/mommode'; os.makedirs(out, exist_ok=True)
    n = int(round((t1 - t0) * FPS))
    p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{t0:.3f}', '-i', RAW, '-frames:v', str(n), '-vf', 'scale=540:960',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for i in range(n):
        b = p.stdout.read(540 * 960 * 3)
        if len(b) < 540 * 960 * 3: break
        fr = Image.frombytes('RGB', (540, 960), b)
        a = np.array(remove(fr, session=ses))[..., 3]
        cv2.imwrite(f'{out}/{i:03d}.png', a)
    p.wait()

if __name__ == '__main__':
    os.makedirs(f'{A}/icons', exist_ok=True)
    print(cut_jar('almond', (80, 620, 1240, 2290)), cut_jar('hazelnut', (40, 570, 1240, 2300)))
    stickers(); plate()
    if '--no-masks' not in sys.argv: mommode()
    print('ok')
