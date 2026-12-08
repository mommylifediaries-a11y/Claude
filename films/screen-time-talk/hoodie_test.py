# Test only (the user asked: can Gagan's hoodie colour change?): MediaPipe selfie multiclass segmenter (Apache 2.0,
# tools/selfie_multiclass_256x256.tflite) finds clothes; the tie-dye blotches are flattened and a solid colour put on, folds and print kept.
import subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpt.BaseOptions(model_asset_path='tools/selfie_multiclass_256x256.tflite'), output_confidence_masks=True))
def fr(t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','raw/user-edit-IMG_4096.mp4','-frames:v','1','-vf','scale=1080:1920','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(1920,1080,3).copy()
def hoodie_mask(im):
    c = cv2.resize(seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=im)).confidence_masks[4].numpy_view(), (1080, 1920))
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(np.float32)
    jeans = (hsv[..., 2] < 110) & (hsv[..., 0] > 95) & (hsv[..., 0] < 130)          # dark blue denim
    m = ((c > .5) & ~jeans).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    # keep the most colourful big piece: the tie-dye (her sweater is beige/brown)
    best, bs = 0, -1
    for i in range(1, n):
        if st[i, 4] < 20000: continue
        sat = hsv[..., 1][lab == i].mean()
        if sat > bs: best, bs = i, sat
    m = (lab == best).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5)
def recolour(im, m, col):
    f = im.astype(np.float32) / 255
    L = (.2126 * f[..., 0] + .7152 * f[..., 1] + .0722 * f[..., 2])
    w = m > .5; mean = L[w].mean()
    big = cv2.GaussianBlur(L * m, (0, 0), 45) / (cv2.GaussianBlur(m, (0, 0), 45) + 1e-4)       # the tie-dye blotches
    flat = np.clip(L - .85 * (big - mean), 0, 1)                                                 # blotches out, folds and print kept
    shade = (flat / mean) ** 1.1
    tgt = np.array(col, np.float32) / 255
    new = np.clip(tgt[None, None] * shade[..., None], 0, 1)
    out = f * (1 - m[..., None]) + new * m[..., None]
    return (out * 255).astype(np.uint8)
COLS = [('Original', None), ('Black', (38, 38, 42)), ('Navy', (32, 48, 92)), ('Olive', (88, 92, 58)), ('Maroon', (100, 32, 42)), ('Grey', (120, 122, 126))]
ims = [fr(t) for t in (75.0, 15.5)]; masks = [hoodie_mask(im) for im in ims]
for name, col in COLS:
    tiles = [im if col is None else recolour(im, m, col) for im, m in zip(ims, masks)]
    row = np.hstack([cv2.resize(t, (540, 960))[..., ::-1] for t in tiles])
    l = np.full((80, row.shape[1], 3), 255, np.uint8); cv2.putText(l, name, (16, 58), 0, 1.7, (0, 0, 0), 4)
    cv2.imwrite(f'out/hoodie-{name.lower()}.jpg', np.vstack([l, row]), [cv2.IMWRITE_JPEG_QUALITY, 88])
