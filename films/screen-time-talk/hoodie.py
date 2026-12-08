# Gagan's tie-dye hoodie made lighter and calmer (the brand: the colours distract; the user first said white, then lighter),
# only his hoodie, never her outfit (the user), frame by frame, in code.
#   1. clothes: MediaPipe selfie multiclass segmenter (Apache 2.0, tools/selfie_multiclass_256x256.tflite), class 4 = clothes
#   2. only the tie-dye: clothes pixels where the tie-dye colours (yellow, green, blue, purple, pink, bright and pale) are dense
#      around them; her beige/brown sweater, his dark jeans and the teal sofa are left alone
#   3. white: the tie-dye blotches are flattened out of the brightness, folds and the black print are kept, the colour goes to a
#      soft white that sits in the room's light; edges feathered; the mask is eased between frames so it doesn't flicker
# Used by render_callouts.py (before the push-ins and the text). Work is done at 1080x1920 at most and scaled back.
import numpy as np, cv2, os
os.environ.setdefault('GLOG_minloglevel', '3')
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
# the shots he's in (seconds), True = seen from behind (over the shoulder)
SHOTS = [(2.6, 7.30, False), (7.30, 12.80, True), (12.80, 16.55, False), (19.85, 22.70, True), (26.50, 29.75, False),
         (32.85, 34.05, False), (52.50, 54.85, False), (72.90, 77.85, False), (80.30, 91.0, False)]
WHITE = np.array([238, 236, 231], np.float32) / 255          # RGB: a soft white in the room's warm light (not paper white)
_seg = None; _prev = None; _prev_f = -9; BGF = CF = None
def _segment(rgb):
    global _seg
    if _seg is None:
        _seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpt.BaseOptions(model_asset_path='tools/selfie_multiclass_256x256.tflite'), output_confidence_masks=True))
    r = _seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))).confidence_masks
    global SKIN, BG; SKIN = r[2].numpy_view() + r[3].numpy_view()   # body + face skin (kept by the caller)
    BG = r[0].numpy_view()                                         # background: the room, the table, the plant
    return r[4].numpy_view() + r[5].numpy_view()      # clothes + 'others': the model files some tie-dye patches under 'others'
_OUT = None
def _outfits():
    global _OUT
    if _OUT is None:
        z = np.load('tools/outfit-colours.npz'); her = z['her'].copy()
        her[24:, 4:, :] *= .02            # saturated purple/pink (hue 120-180, sat > 32): his sleeves; her outfit has none
        _OUT = (her, z['his'])
    return _OUT
def _backproject(hsv, h):
    b = (hsv[..., 0].astype(np.int32) * 36 // 180, hsv[..., 1].astype(np.int32) * 32 // 256, hsv[..., 2].astype(np.int32) * 16 // 256)
    return h[b]
def _mask_core(rgb, back, c, person=None):
    """soft mask (0..1) of Gagan's hoodie only, at the size of rgb. Her outfit is never in it: clothes are told apart by colour
    (tools/outfit-colours.npz: her outfit's and his hoodie's colours, learnt from shots where each is alone), smoothed over
    the area so each garment is taken as a whole; denim (his jeans) is left out.
    back=True: the over-the-shoulder shots, where his back is a soft blur in front of the lens and the clothes model doesn't see
    it: there the tie-dye is taken by its colours on his side of the frame (right of her outfit)."""
    H, W = rgb.shape[:2]; s = W / 1080
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    her, his = _outfits()
    clothes = (c > .35).astype(np.float32)
    if clothes.mean() < .01: return None
    ph, pr = _backproject(hsv, his) * clothes, _backproject(hsv, her) * clothes
    sh, sr = cv2.GaussianBlur(ph, (0, 0), 45 * s), cv2.GaussianBlur(pr, (0, 0), 45 * s)   # whole garments, not patches
    denim = (hsv[..., 2] < 105) & (hsv[..., 1] > 45) & (hsv[..., 0] >= 95) & (hsv[..., 0] <= 130)
    m = ((clothes > 0) & (sh > 1.4 * sr) & (sh > 1e-4) & ~denim).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 4000 * s * s: keep[lab == i] = 1
    if keep.sum() == 0: return None
    # her outfit's area (where her colours win over a wide patch), with a margin: never touched
    shn, srn = cv2.GaussianBlur(ph, (0, 0), 12 * s), cv2.GaussianBlur(pr, (0, 0), 12 * s)          # a closer look for her edge
    her_zone = ((clothes > 0) & (srn > 2.5 * shn) & (sr > 1.2 * sh)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(her_zone)                 # her garment = big pieces, not stray specks
    big = max([st[i, 4] for i in range(1, n)] + [0])               # her outfit = the big piece(s); a stray patch on him is not
    ring_k = np.ones((int(31 * s) | 1,) * 2, np.uint8); ids_ = []
    for i in range(1, n):
        if st[i, 4] <= max(6000 * s * s, .2 * big): continue
        x, y, w, h_b = st[i, :4]; m0 = max(0, y - 20), max(0, x - 20)
        pc = (lab[m0[0]:y + h_b + 20, m0[1]:x + w + 20] == i).astype(np.uint8)
        ring = (cv2.dilate(pc, ring_k) > 0) & (pc == 0)
        hs = hsv[m0[0]:y + h_b + 20, m0[1]:x + w + 20]; hh = hs[..., 0].astype(np.int16)
        dye = (hs[..., 1] > 40) & (hs[..., 2] > 70) & ~((hh >= 4) & (hh <= 24)) & ~((hh >= 80) & (hh <= 115) & (hs[..., 2] < 190))
        if (keep[m0[0]:y + h_b + 20, m0[1]:x + w + 20][ring] > 0).mean() + dye[ring].mean() > .5:
            if DEBUG: print('drop her piece', st[i]); continue  # a pale patch on his hoodie, ringed by his tie-dye: his, not hers
        ids_.append(i)
    her_zone = np.isin(lab, ids_).astype(np.uint8)
    her_core = her_zone > 0                                                    # her outfit itself
    her_zone = cv2.dilate(her_zone, np.ones((int(15 * s) | 1,) * 2, np.uint8)) > 0
    # the pink roses on the table (in front of him in the sofa shots): big clusters of pale pink, never touched. A pink
    # patch of the tie-dye is smaller and smooth; roses are big and full of petal edges
    pp = ((hsv[..., 1] >= 12) & (hsv[..., 1] <= 90) & (hsv[..., 2] > 170) & ((hsv[..., 0] >= 158) | (hsv[..., 0] <= 8))).astype(np.float32)
    rz = (cv2.GaussianBlur(pp, (0, 0), 10 * s) > .45).astype(np.uint8)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gm = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) / max(s, 1e-3)
    n, lab, st, _ = cv2.connectedComponentsWithStats(rz)
    roses = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 12000 * s * s or (st[i, 4] > 8000 * s * s and gm[lab == i].mean() > 28)])
    roses = cv2.dilate(roses.astype(np.uint8), np.ones((int(9 * s) | 1,) * 2, np.uint8)) > 0
    her_zone = her_zone | roses; her_core = her_core | roses
    # grow along his hoodie: colourful clothes joined to what was found (the lavender/pink sleeves read close to her
    # grey-lavender leaves, so they come in by being part of his hoodie, not by colour alone)
    h_ = hsv[..., 0].astype(np.int16)
    # the teal sofa, in light and in shade (the user saw a faded patch of it next to his sleeve); his sky-blue tie-dye is
    # brighter and paler than the sofa
    # (the sofa is teal, hue 93-99; his blue-lavender sleeve runs 97-125 and only its bluest specks read as sofa, so the sofa
    # is taken as solid areas, never specks inside his sleeve: the user saw a sleeve left pink at 0:27)
    sofa = ((h_ >= 80) & (h_ <= 100) & (hsv[..., 1] > 100) & (hsv[..., 2] < 200)) | ((h_ >= 85) & (h_ <= 101) & (hsv[..., 1] > 55) & (hsv[..., 2] < 200))
    if BGF is not None and BGF.shape == h_.shape and CF is not None:
        # sofa-coloured, room to the model, and not clothes on the whole frame: the sofa, even where his arm half closes round it
        sofa |= (BGF > .5) & (CF < .3) & (h_ >= 80) & (h_ <= 103) & (hsv[..., 1] > 20) & (hsv[..., 2] < 205)
    sofa = cv2.morphologyEx(sofa.astype(np.uint8), cv2.MORPH_OPEN, np.ones((int(9 * s) | 1,) * 2, np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(sofa)
    cf_ = CF if (CF is not None and CF.shape == h_.shape) else c
    # a teal-blue dye patch on his hoodie is as teal as the sofa: the clothes model is sure of it there, never of the sofa
    sofa = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 2500 * s * s and cf_[lab == i].mean() < .6]).astype(np.uint8)
    sofa = cv2.dilate(sofa, np.ones((int(5 * s) | 1,) * 2, np.uint8)) > 0
    sofa_bg = sofa
    colourful = (hsv[..., 1] > 28) & (hsv[..., 2] > 70) & ~((h_ >= 4) & (h_ <= 24)) & ~denim & ~sofa & (c > .2)   # purple in shadow too
    cand = (((keep > 0) | colourful) & ~her_zone).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand)
    ids = np.unique(lab[(keep > 0) & (cand > 0)]); ids = ids[ids > 0]
    keep = np.isin(lab, ids).astype(np.uint8)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((int(13 * s) | 1,) * 2, np.uint8))
    # holes inside his hoodie (pale patches, the print) filled; his hands are not clothes, so they stay out
    inv = (1 - keep).astype(np.uint8); ff = inv.copy(); cv2.floodFill(ff, None, (0, 0), 2)
    pad = np.pad(inv, 1, constant_values=1); cv2.floodFill(pad, None, (0, 0), 2); holes = pad[1:-1, 1:-1] == 1
    keep = ((keep > 0) | (holes & (c > .35))) & ~denim & ~her_zone
    if back:
        col = (hsv[..., 1] > 28) & (hsv[..., 2] > 45) & ~((h_ >= 4) & (h_ <= 24)) & ~denim & ~sofa & ~her_zone
        col = cv2.morphologyEx(col.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((int(31 * s) | 1,) * 2, np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(col)
        col = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 8000 * s * s])
        keep = (keep | col) & ~her_zone
        pad = np.pad((~keep).astype(np.uint8), 1, constant_values=1); cv2.floodFill(pad, None, (0, 0), 2)
        keep = (keep | (pad[1:-1, 1:-1] == 1)) & ~her_zone                      # gaps inside his back filled
    # last: grow out from his hoodie, step by step, into touching tie-dye colours (sleeve edges the model half-sees),
    # up to her outfit itself but never into it; roses, the plant and the room aren't clothes to the model, so they stay out
    # strong tie-dye colours (his sleeves at the frame edge, where the model is unsure) come in even where the model has
    # nothing; never the plant, the roses or her outfit
    loose = (hsv[..., 1] > 25) & (hsv[..., 2] > 45) & ~((h_ >= 4) & (h_ <= 24)) & ~denim & ~sofa & ((c > .05) | (hsv[..., 1] > 45)) & ~her_core
    if person is not None and not back: loose &= person
    k9 = np.ones((int(9 * s) | 1,) * 2, np.uint8)
    for _ in range(GROW):
        nk = keep | (cv2.dilate(keep.astype(np.uint8), k9) > 0) & loose
        if (nk != keep).sum() == 0: break
        keep = nk
    # the QR cards at the end (white cards with a red label) are never touched
    card = ((hsv[..., 2] > 225) & (hsv[..., 1] < 25)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(card)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a > .01 * H * W and a > .6 * w * h and .6 < w / h < 1.1:
            mg = int(12 * s); keep[max(0, y - mg):y + h + mg, max(0, x - mg):x + w + mg] = False
    # only his hoodie: the big piece (and big parts of it a hand or the book cuts off); small pieces elsewhere, like the pink
    # roses the model counts as an 'accessory', are dropped
    n, lab, st, _ = cv2.connectedComponentsWithStats(keep.astype(np.uint8))
    if n > 1:
        big = st[1:, 4].max(); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= .15 * big])
    keep = keep & ~roses & ~sofa
    if person is not None and not back: keep = keep & person      # the plant is never his hoodie
    global DBG; DBG = dict(roses=roses, her_zone=her_zone, loose=loose, person=person if person is not None else np.ones_like(loose), sofa=sofa, colourful=colourful, clothes=clothes > 0)
    if keep.sum() == 0: return None
    return cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.6 * s)
DEBUG = False
GROW = 60   # steps of growth along touching tie-dye (the user saw a sleeve at the frame edge left pink)
KEEP_COL, LIFT = .35, .45   # v4 B (my pick, the brand: too bright): 35 % of the colour kept (pastel), the deep dye lifted 45 %
def mask(rgb, back=False):
    """two passes: the clothes model on the whole frame, then again on a crop round what was found (it sees him larger
    there, and finds sleeve edges and patches it missed); the clothes score is the better of the two"""
    H, W = rgb.shape[:2]
    c = cv2.resize(_segment(rgb), (W, H), interpolation=cv2.INTER_LINEAR)
    skin = cv2.resize(SKIN, (W, H), interpolation=cv2.INTER_LINEAR)
    global BGF, CF; BGF = cv2.resize(BG, (W, H), interpolation=cv2.INTER_LINEAR); CF = c   # the room and the clothes, as the model sees them on the whole frame   # the room, as the model sees it on the whole frame
    s_ = W / 1080
    # the plant and filler flowers on the table: what the model calls room (on the whole frame) and is busy with leaf and
    # petal edges; his sleeves next to it are smooth tie-dye (and the room round them is plain), so they stay in
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    ls = np.sqrt(np.maximum(cv2.GaussianBlur(g * g, (0, 0), 3 * s_) - cv2.GaussianBlur(g, (0, 0), 3 * s_) ** 2, 0))
    tex = cv2.GaussianBlur((ls > 9).astype(np.float32), (0, 0), 8 * s_)
    hsv0 = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); h0 = hsv0[..., 0]
    leaves = ((h0 >= 25) & (h0 <= 55) & (hsv0[..., 1] > 50) & (hsv0[..., 2] > 60)).astype(np.float32)   # green leaves
    near = cv2.dilate((cv2.GaussianBlur(leaves, (0, 0), 15 * s_) > .25).astype(np.uint8), np.ones((int(41 * s_) | 1,) * 2, np.uint8)) > 0
    plant = ((cv2.resize(BG, (W, H), interpolation=cv2.INTER_LINEAR) > .5) & (tex > .4) & near).astype(np.uint8)
    plant = cv2.morphologyEx(plant, cv2.MORPH_OPEN, np.ones((int(15 * s_) | 1,) * 2, np.uint8))     # not thin edges round people
    person = cv2.dilate(plant, np.ones((int(5 * s_) | 1,) * 2, np.uint8)) == 0
    m = _mask_core(rgb, back, c, person)
    if m is None: return None
    ys, xs = np.where(m > .5)
    if len(xs) < 100: return m
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); px, py = int(.3 * (x1 - x0)), int(.3 * (y1 - y0))
    x0, x1, y0, y1 = max(0, x0 - px), min(W, x1 + px), max(0, y0 - py), min(H, y1 + py)
    c2 = c.copy()
    c2[y0:y1, x0:x1] = np.maximum(c[y0:y1, x0:x1], cv2.resize(_segment(rgb[y0:y1, x0:x1]), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR))
    skin[y0:y1, x0:x1] = np.maximum(skin[y0:y1, x0:x1], cv2.resize(SKIN, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR))
    m2 = _mask_core(rgb, back, c2, person)
    m = m if m2 is None else m2
    # hands, face, neck: never touched (his hand over the hoodie must keep its colour)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); h_ = hsv[..., 0].astype(np.int16)
    skin_hue = ((h_ <= 22) | (h_ >= 172)) & (hsv[..., 1] > 35) & (hsv[..., 2] > 50)
    protect = cv2.dilate(((skin > .3) | ((skin > .1) & skin_hue)).astype(np.uint8), np.ones((int(5 * s_) | 1,) * 2, np.uint8))
    return m * (1 - cv2.GaussianBlur(protect.astype(np.float32), (0, 0), 2 * s_))
def recolour(rgb, m, keep_col=None, lift=None):
    """v4 (the user: white looked fake): a natural, washed-out tie-dye. The fabric's own light and shade (folds, texture,
    the black print) are kept as they are; only the colour is softened to a pastel, and the darkest dye blotches (deep
    purple, pink) are lifted a little, so they read as faded dye and not as grey dirt"""
    keep_col = KEEP_COL if keep_col is None else keep_col; lift = LIFT if lift is None else lift
    f = rgb.astype(np.float32) / 255
    L = (.2126 * f[..., 0] + .7152 * f[..., 1] + .0722 * f[..., 2])[..., None]
    sat = f.max(2, keepdims=True) - f.min(2, keepdims=True)
    dye = np.clip((sat - .12) / .25, 0, 1) * np.clip((.75 - L) / .35, 0, 1)    # strong, darker dye (not the print, not folds in pale cloth)
    Lc = L + lift * dye * (.85 - L)
    calm = Lc + (f - L) * keep_col
    out = f * (1 - m[..., None]) + calm * m[..., None]
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)
def process(img_bgr, f, back=False):
    """the frame (BGR, any size) with the hoodie white; f = frame number (for easing the mask between frames)"""
    global _prev, _prev_f
    H, W = img_bgr.shape[:2]; k = min(1, 1080 / W)
    small = cv2.resize(img_bgr, (int(W * k), int(H * k)), interpolation=cv2.INTER_AREA) if k < 1 else img_bgr
    rgb = np.ascontiguousarray(small[..., ::-1])
    m = mask(rgb, back)
    if m is None: _prev = None; return img_bgr
    if _prev is not None and f - _prev_f == 1 and _prev.shape == m.shape and np.abs(_prev - m).mean() < .05:
        m = .65 * m + .35 * _prev                                     # ease between frames of the same shot
    _prev, _prev_f = m, f
    if k < 1:
        mb = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        return recolour(np.ascontiguousarray(img_bgr[..., ::-1]), mb)[..., ::-1].copy()
    return recolour(rgb, m)[..., ::-1].copy()

_C = None
def process_cached(img_bgr, f):
    """the frame with the hoodie calmed, from the masks worked out and steadied beforehand (hoodie_masks.py, hoodie_smooth.py):
    the same for the low-res preview and the 4K final"""
    global _C
    if _C is None:
        import json
        _C = ({f: i for i, f in enumerate(json.load(open('out/hoodie-frames.json')))}, np.load('out/hoodie-smooth.npy', mmap_mode='r'))
    i = _C[0].get(f)
    if i is None: return img_bgr
    m = np.asarray(_C[1][i])
    if m.max() == 0: return img_bgr
    H, W = img_bgr.shape[:2]
    mb = cv2.resize(m.astype(np.float32) / 255, (W, H), interpolation=cv2.INTER_LINEAR)
    return recolour(np.ascontiguousarray(img_bgr[..., ::-1]), mb)[..., ::-1].copy()

# ---- v5 (the user: a plain hoodie that looks reshot, not edited; the print gone too, so nothing gives it away) ----
SOLID = None    # RGB 0..1 of the plain hoodie, or None for the v4 pastel
def recolour_solid(rgb, m, col=None):
    """the hoodie as a plain, single-colour hoodie: the fabric's light and folds kept from the original, the tie-dye blotches
    and the black print taken out; the thin coloured rim the mask leaves at the edges (collar, cuffs, hood) brought in too"""
    col = np.array(SOLID if col is None else col, np.float32)
    H, W = rgb.shape[:2]; s = W / 1080
    f = rgb.astype(np.float32) / 255; V = f.max(2); sat = V - f.min(2)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); h = hsv[..., 0].astype(np.int16)
    # the rim: tie-dye colours just outside the mask (not skin, not the teal sofa, not her browns), joined to the hoodie
    solid = (m > .5).astype(np.uint8)
    near = cv2.dilate(solid, np.ones((int(15 * s) | 1,) * 2, np.uint8)) > 0
    dyed = (sat > .12) & (V > .25) & ~((h >= 2) & (h <= 20)) & ~((h >= 80) & (h <= 101) & (sat > .35) & (V < .8))
    rim = cv2.GaussianBlur((near & dyed & (m <= .5)).astype(np.float32), (0, 0), 1.5 * s)
    a = np.maximum(m, rim * cv2.GaussianBlur(near.astype(np.float32), (0, 0), 3 * s))
    w = (a > .5).astype(np.float32)
    # the print and the little tag: dark and colourless, inside the hoodie (the mask has the print as holes: filled first);
    # never his hands, watch or beard (dark pieces touching skin are left)
    pad = np.pad(1 - solid, 1, constant_values=1); cv2.floodFill(pad, None, (0, 0), 2)
    filled = (solid > 0) | (pad[1:-1, 1:-1] == 1)
    inner = cv2.erode(filled.astype(np.uint8), np.ones((int(11 * s) | 1,) * 2, np.uint8)) > 0
    reach = cv2.dilate(filled.astype(np.uint8), np.ones((int(41 * s) | 1,) * 2, np.uint8)) > 0
    cand = ((V < .45) & (sat < .3) & reach).astype(np.uint8)
    cand = cv2.dilate(cand, np.ones((int(5 * s) | 1,) * 2, np.uint8))
    skinish = (((h >= 3) & (h <= 26) & (hsv[..., 1] > 40) & (V > .25)) | ((h >= 170) & (hsv[..., 1] > 60) & (V > .3))) & ~(m > .5)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cand)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(skinish.astype(np.uint8))      # hands and face are big; dye bits small
    skinish = np.isin(lab2, [i for i in range(1, n2) if st2[i, 4] > 1500 * s * s])
    sk = cv2.dilate(skinish.astype(np.uint8), np.ones((int(9 * s) | 1,) * 2, np.uint8)) > 0
    bad = np.unique(lab[sk & (cand > 0)])
    inside = np.bincount(lab[inner], minlength=n) / np.maximum(st[:, 4], 1)      # the print lies (mostly) on his hoodie
    okid = np.nonzero(inside > .5)[0]; okid = okid[okid > 0]
    ink = np.isin(lab, okid) & ~np.isin(lab, bad[bad > 0])
    ink = cv2.dilate(ink.astype(np.uint8), np.ones((int(5 * s) | 1,) * 2, np.uint8)) > 0
    ink &= reach
    w = np.maximum(w, ink.astype(np.float32))
    # fabric light: brightness against the hoodie's own wide average (blotches softened, folds kept), the print filled from round it
    k = np.maximum(V, .2)
    good = w * (~ink)
    sg = 30 * s
    # each dye colour is darker or lighter by itself (deep purple vs pale yellow): its own typical brightness in this frame
    # is taken out, so only the light and the folds stay (the user saw blotches left in the grey)
    gb = good > .5
    hb = np.minimum(h // 10, 17).astype(np.int32) + 18 * (sat > .18)
    ref = np.full(36, np.median(k[gb]) if gb.any() else .7, np.float32)
    if gb.any():
        cnt = np.bincount(hb[gb], minlength=36)
        for b in np.nonzero(cnt > 300 * s * s)[0]: ref[b] = np.median(k[gb & (hb == b)])
    rm = ref[hb]
    rm = cv2.GaussianBlur(rm * good, (0, 0), 4 * s) / np.maximum(cv2.GaussianBlur(good, (0, 0), 4 * s), 1e-3)
    gref = np.median(k[gb]) if gb.any() else .7
    kn = k / np.maximum(rm, .05) * gref
    vb = cv2.GaussianBlur(kn * good, (0, 0), sg) / np.maximum(cv2.GaussianBlur(good, (0, 0), sg), 1e-3)
    sh = np.clip(kn / np.maximum(vb, 1e-3), .3, 1.5) ** .75
    sf = 10 * s
    fill = cv2.GaussianBlur(sh * good, (0, 0), sf) / np.maximum(cv2.GaussianBlur(good, (0, 0), sf), 1e-3)
    fill2 = cv2.GaussianBlur(sh * good, (0, 0), 3 * sf) / np.maximum(cv2.GaussianBlur(good, (0, 0), 3 * sf), 1e-3)
    wt = cv2.GaussianBlur(good, (0, 0), sf)
    fill = np.where(wt > .05, fill, fill2)
    inkf = cv2.GaussianBlur(ink.astype(np.float32), (0, 0), 1.5 * s)
    sh = sh * (1 - inkf) + fill * inkf
    a = np.maximum(a, inkf)
    # a little fine grain, as cotton fleece has (fixed per pixel, so it doesn't crawl)
    out = col * sh[..., None]
    out = f * (1 - a[..., None]) + out * a[..., None]
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)
