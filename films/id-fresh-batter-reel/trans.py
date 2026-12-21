"""Transitions for the iD Fresh reel, taken from her Gritzo reel (films/gritzo-spread-reel/render.py, Reel Moves
T20 whip, T44 slide/tilt, T45 push, T47 cube, zoom-through, glow, ramp, spin, focus). Frames are BGR uint8 arrays."""
import numpy as np, cv2
from PIL import Image

ease_out = lambda u: 1 - (1 - u) ** 3
ease_io = lambda u: u * u * (3 - 2 * u)
clamp = lambda u: min(1.0, max(0.0, u))
ease_back = lambda u, k=1.7: 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2

def _down(img, d):
    return cv2.resize(img, (max(1, img.shape[1] // d), max(1, img.shape[0] // d)), interpolation=cv2.INTER_AREA)
def _up(img, ref):
    return cv2.resize(img, (ref.shape[1], ref.shape[0]), interpolation=cv2.INTER_LINEAR)
def smear(img, px, vertical=False):
    """Motion blur along x (or y), px long at full size; done small, it is heavy blur anyway."""
    if px < 2: return img
    d = max(1, int(px // 48)); sm = _down(img, d); k = max(1, int(px / d))
    return _up(cv2.blur(sm, (1, k) if vertical else (k, 1)), img)
def defocus(img, r):
    if r < 1: return img
    d = max(1, int(r // 6)); return _up(cv2.GaussianBlur(_down(img, d), (0, 0), r / 2 / d), img)
def mix(a, b, w):
    return cv2.addWeighted(a, 1 - w, b, w, 0)
def scale_at(img, sc, p=(0.5, 0.5)):
    H, W = img.shape[:2]; px, py = p[0] * W, p[1] * H
    return cv2.warpAffine(img, np.float32([[sc, 0, px - sc * px], [0, sc, py - sc * py]]), (W, H),
                          flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def radial(img, amt, p=(0.5, 0.5)):
    if amt < 0.004: return img
    acc = np.zeros(img.shape, np.float32)
    for j in range(5): acc += scale_at(img, 1 + amt * j / 4, p)
    return (acc / 5).astype(np.uint8)
ease_in = lambda u: u ** 3
_LEAK = {}
def leak(img, pos, strength):
    """Warm light leak: a soft diagonal band of orange-pink-white light at pos (-0.3..1.3), screen-blended."""
    H, W = img.shape[:2]; key = (W, H)
    if key not in _LEAK:
        yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
        _LEAK[key] = (xx / (W / 8) + 0.35 * yy / (H / 8)) / 1.35
    d = _LEAK[key] - pos; band = np.exp(-d * d / (2 * 0.16 ** 2)) * strength
    col = np.stack([135 + 90 * np.exp(-d * d / 0.004), 198 + 45 * np.exp(-d * d / 0.004), np.full_like(d, 255)], -1)   # golden to white
    lay = cv2.resize((band[..., None] * col).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    f = img.astype(np.float32)
    return np.clip(255 - (255 - f) * (255 - lay) / 255, 0, 255).astype(np.uint8)

def rot_scale(img, sc, ang, p=(0.5, 0.5), dx=0.0, dy=0.0):
    """Scale and turn the picture about point p (0-1), then shift by (dx, dy) fractions of the frame."""
    H, W = img.shape[:2]
    M = cv2.getRotationMatrix2D((p[0] * W, p[1] * H), ang, sc)
    M[0, 2] += dx * W; M[1, 2] += dy * H
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def cube(A, B, k, d):
    """3D cube turn: A on the front face turns away, B on the side face turns to the front; the camera pulls back a little."""
    H, W = A.shape[:2]
    th = np.radians(90 * ease_io(k)) * (-d)
    D = 2.4 * W
    g = 1 - 0.22 * np.sin(np.pi * k)                 # pull back mid-turn so the cube reads
    bg = defocus(mix(A, B, ease_io(k)), 0.05 * W)
    out = (bg.astype(np.float32) * 0.92).astype(np.uint8)   # her v6 rule: no added darkness
    def proj(x, y, z):                                # cube centre at depth W/2, rotate about the vertical axis
        X = x * np.cos(th) - z * np.sin(th); Z = x * np.sin(th) + z * np.cos(th) + W / 2
        f = D / (D + Z) * g
        return [W / 2 + X * f, H / 2 + y * f], Z
    faces = []
    # A: front face (x from -W/2 to W/2 at z = -W/2)
    qa, za = zip(*[proj(x, y, -W / 2) for x, y in [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]])
    na = np.cos(th)                                    # how much it faces the camera
    faces.append((np.mean([z for z in za]), A, qa, na))
    # B: side face, sharing A's edge on the side the cube turns towards
    xs = W / 2 * d
    pts = [(xs, -H / 2, -W / 2), (xs, -H / 2, W / 2), (xs, H / 2, W / 2), (xs, H / 2, -W / 2)] if d > 0 else \
          [(xs, -H / 2, W / 2), (xs, -H / 2, -W / 2), (xs, H / 2, -W / 2), (xs, H / 2, W / 2)]
    qb, zb = zip(*[proj(*p) for p in pts])
    nb = abs(np.sin(th))
    faces.append((np.mean(zb), B, qb, nb))
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    for z, img, q, nrm in sorted(faces, key=lambda x: -x[0]):
        if nrm < 0.03: continue
        M = cv2.getPerspectiveTransform(src, np.float32(q))
        lit = (img.astype(np.float32) * (0.80 + 0.20 * nrm)).astype(np.uint8)
        cv2.warpPerspective(lit, M, (W, H), dst=out, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    return out

_PM = {}
def person_mask(img):
    """Soft mask of the person in a frame (rembg, human model), cached."""
    key = img[::41, ::37].tobytes()
    if key not in _PM:
        from rembg import remove, new_session
        if 'ses' not in _PM: _PM['ses'] = new_session('u2net_human_seg')
        H, W = img.shape[:2]; sc = 540 / W
        small = cv2.resize(img, (540, int(H * sc)), interpolation=cv2.INTER_AREA)
        rgba = np.array(remove(Image.fromarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB)), session=_PM['ses']))
        m = cv2.resize(rgba[..., 3], (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
        m = np.clip((m - 0.15) / 0.7, 0, 1)
        _PM[key] = cv2.GaussianBlur(m, (0, 0), max(1.0, W / 260))       # feathered edge
    return _PM[key]
MASKS = {}      # cut-out masks for the cut-out transitions (filled by Film)
def transition(kind, o, A, B, k, c):
    """A = outgoing frame, B = incoming frame, k = progress 0..1, c = where the cut sits in k."""
    f = _transition(kind, o, A, B, k, c)
    if kind in ('slide', 'blurdiss', 'ramp', 'zoomthru'):   # a soft golden-white light leak sweeps across at the cut
        f = leak(f, -0.35 + 1.7 * k, 0.55 * np.sin(np.pi * k) ** 1.2)
    return f

def _transition(kind, o, A, B, k, c):
    H, W = A.shape[:2]
    if kind in ('slide', 'tilt'):                     # the camera pans (or tilts) from one shot to the next:
        e = ease_io(k); d = o.get('d', 1); sn = np.sin(np.pi * k)     # both shots travel, soft join, motion blur
        vert = kind == 'tilt'; L = H if vert else W; n = L * e * d
        def sh(img, off):
            M = np.float32([[1, 0, 0], [0, 1, off]]) if vert else np.float32([[1, 0, off], [0, 1, 0]])
            return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        a, b = sh(A, -n), sh(B, L * d - n)
        seam = L - n if d > 0 else -n
        xx = np.arange(L, dtype=np.float32)
        m = np.clip((xx - seam) / (0.18 * L) * d + 0.5, 0, 1)
        m = m[:, None, None] if vert else m[None, :, None]
        out = (a * (1 - m) + b * m).astype(np.uint8)
        return smear(out, (0.06 * H if vert else 0.08 * W) * sn * sn, vertical=vert)
    if kind == 'push':                               # push into the subject, come out in the next shot
        p = o.get('f', (0.5, 0.5))
        if k < c: u = k / c; return radial(scale_at(A, 1 + 0.5 * ease_in(u), p), 0.10 * u, p)
        u = (k - c) / (1 - c); e = ease_out(u)
        b = radial(scale_at(B, 1 + 0.25 * (1 - e)), 0.09 * (1 - u))
        return mix(scale_at(A, 1.5, p), b, clamp(u / 0.25))
    if kind == 'land':                               # the next shot arrives a little big and turned, and settles
        e = ease_out(k)
        b = rot_scale(B, 1 + 0.10 * (1 - e), 2.2 * (1 - e), (0.5, 0.45), 0, 0.02 * (1 - e))
        if k < 0.35: b = smear(b, 0.04 * H * (1 - k / 0.35), vertical=True)
        return mix(A, b, clamp(k / 0.25)) if k < 0.25 else b
    if kind == 'cube':
        return cube(A, B, k, o.get('d', 1))
    if kind == 'whip':                               # a fast flicked pan with heavy motion blur (T20, her pick in R2)
        e = ease_io(k); out = np.empty_like(B); n = int(W * e); d = o.get('d', 1)
        if d > 0: out[:, :W - n] = A[:, n:]; out[:, W - n:] = B[:, :n]
        else: out[:, n:] = A[:, :W - n]; out[:, :n] = B[:, W - n:]
        return smear(out, 0.32 * W * np.sin(np.pi * k))
    if kind == 'punch':                              # the next shot lands zoomed in and settles with a bounce (T22)
        z = 1 + 0.2 * (1 - ease_back(k)); out = scale_at(B, max(z, 0.985))
        return radial(out, 0.08 * (1 - k)) if k < 0.5 else out
    if kind == 'leak':                               # warm light leak sweeps across while the shots cross (T19)
        pos = -0.3 + 1.6 * k; st = 0.9 * np.sin(np.pi * k)
        if k < c: return leak(A, pos, st)
        return leak(mix(A, B, ease_io(clamp((k - c) / (1 - c) / 0.5))), pos, st)
    if kind == 'cutout':                             # T14: she (cut out) stays in front while the next shot slides in
        m = MASKS.get(o['mask'] + str(o.get('idx', 0)))  # behind her, then she whips off the other way
        e = ease_io(clamp(k / 0.75)); n = int(W * e)
        bg = np.empty_like(B); bg[:, :W - n] = A[:, n:] if n < W else bg[:, :0]; bg[:, W - n:] = B[:, :n]
        bg = smear(bg, 0.06 * W * np.sin(np.pi * clamp(k / 0.75)))
        if m is None or k > 0.97: return bg
        u = clamp((k - 0.62) / 0.35); off = -int(W * 1.1 * ease_in(u))
        her = A if k < c else A
        fg = cv2.warpAffine(her, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))
        mm = cv2.warpAffine(m, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))[..., None]
        if u > 0: fg = smear(fg, 0.25 * W * np.sin(np.pi * u)); mm = smear((mm * 255).astype(np.uint8), 0.25 * W * np.sin(np.pi * u)).astype(np.float32)[..., None] / 255 if mm.ndim == 3 else mm
        return (bg * (1 - mm) + fg * mm).astype(np.uint8)
    if kind in ('circle', 'band', 'strips', 'drip', 'card'):   # reveals: the old shot holds, the new one opens over it
        if k < c: return A
        u = (k - c) / (1 - c); e = ease_io(u)
        if kind == 'circle':                         # T16: a circle opens from a face, thin white edge
            fx, fy = o.get('f', (0.5, 0.5)); cx, cy = int(fx * W), int(fy * H)
            rmax = np.hypot(max(cx, W - cx), max(cy, H - cy)) + 4; r = max(1, int(rmax * e))
            m = np.zeros((H, W), np.float32); cv2.circle(m, (cx, cy), r, 1.0, -1, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
            out = (A * (1 - 0.35 * e)) * (1 - m) + B * m
            if e < 0.98: cv2.circle(out, (cx, cy), r, (255, 255, 255), max(1, W // 300), cv2.LINE_AA)
            return np.clip(out, 0, 255).astype(np.uint8)
        if kind == 'band':                           # T27: a thin band across the middle opens up and down
            hh = max(1, int(H / 2 * e)); yy = np.abs(np.arange(H) - H / 2)
            m = np.clip((hh - yy) / 3 + 0.5, 0, 1).astype(np.float32)[:, None, None]
            bb = scale_at(B, 1.06 - 0.06 * e)
            return ((A * (1 - 0.35 * e)) * (1 - m) + bb * m).astype(np.uint8)
        if kind == 'strips':                         # four strips of the new shot slide in, from above and below in turn
            out = (A * (1 - 0.35 * e)).astype(np.uint8); sw = W / 4
            for j in range(4):
                p = ease_out(clamp((u - 0.10 * j) / 0.60)); dy = int((1 - p) * H * (1 if j % 2 else -1))
                x0, x1 = int(j * sw), int((j + 1) * sw)
                st = np.roll(B[:, x0:x1], dy, axis=0)
                if dy > 0: st[:dy] = out[:dy, x0:x1]
                elif dy < 0: st[dy:] = out[dy:, x0:x1]
                out[:, x0:x1] = st
            return out
        if kind == 'drip':                           # chocolate drip: the new shot runs down over the old one in drips,
            if 'drip' not in _LEAK:                  # with a glossy chocolate edge
                rng = np.random.default_rng(5); xs = np.arange(W, dtype=np.float32)
                prof = np.zeros(W, np.float32)
                for _ in range(9):
                    c0 = rng.uniform(0, W); wd = rng.uniform(0.025, 0.06) * W; ln = rng.uniform(0.10, 0.28)
                    prof = np.maximum(prof, ln * np.exp(-((xs - c0) / wd) ** 2))
                prof += 0.02 * np.sin(xs / W * 9.0)
                _LEAK['drip'] = prof
            prof = _LEAK['drip']
            front = (-0.30 + 1.65 * e) * H + prof * H * (1 - 0.3 * e)
            yy = np.arange(H, dtype=np.float32)[:, None]
            m = np.clip((front[None, :] - yy) / 2.0, 0, 1)[..., None]
            edge = np.clip(1 - np.abs(front[None, :] - yy) / (0.010 * H), 0, 1)[..., None]
            out = A * (1 - m) + B * m
            choc = np.array([28, 52, 92], np.float32)            # BGR: milk chocolate
            out = out * (1 - 0.85 * edge) + choc * 0.85 * edge
            hl = np.clip(1 - np.abs(front[None, :] - 0.004 * H - yy) / (0.002 * H), 0, 1)[..., None]
            out = out + 90 * hl * (e < 0.97)
            return np.clip(out, 0, 255).astype(np.uint8)
        if kind == 'card':                           # the old shot shrinks to a rounded card and flies up, the new one is under it
            s1 = 1 - 0.16 * ease_out(clamp(u / 0.35)); dy = -1.15 * H * ease_in(clamp((u - 0.25) / 0.75))
            bb = (scale_at(B, 1.05 - 0.05 * e) * (0.65 + 0.35 * e)).astype(np.uint8)
            cw, ch = int(W * s1), int(H * s1)
            card = cv2.resize(A, (cw, ch), interpolation=cv2.INTER_AREA)
            rr = int(0.05 * W); mk = np.zeros((ch, cw), np.uint8)
            cv2.rectangle(mk, (rr, 0), (cw - rr, ch), 255, -1); cv2.rectangle(mk, (0, rr), (cw, ch - rr), 255, -1)
            for (x_, y_) in [(rr, rr), (cw - rr, rr), (rr, ch - rr), (cw - rr, ch - rr)]: cv2.circle(mk, (x_, y_), rr, 255, -1, cv2.LINE_AA)
            spr = np.dstack([card, mk])
            if u > 0.25: spr = smear(spr, 0.10 * H * np.sin(np.pi * clamp((u - 0.25) / 0.75)), vertical=True)
            out = bb.copy()
            sh = np.zeros((ch, cw, 4), np.uint8); sh[..., 3] = (mk * 0.55).astype(np.uint8)
            over(out, cv2.GaussianBlur(sh, (0, 0), W * 0.02), W / 2, H / 2 + dy + 0.015 * H)
            over(out, spr, W / 2, H / 2 + dy)
            return out
    if kind == 'xzoom':                              # T31: both shots push in about 10 % while they dissolve
        e = ease_io(k)
        return mix(scale_at(A, 1 + 0.10 * e), scale_at(B, 1.10 - 0.10 * e + 0.0), e)
    if kind == 'enter':                              # T25: the next shot's subject (the real jar, cut out of it) slides in
        m = MASKS.get('hero')                         # over the current shot first, lands where it sits, then its shot appears
        if k >= c or m is None: return B if k >= c else A
        u = k / c; e = ease_out(u); off = int(W * 0.9 * (1 - e))
        fg = cv2.warpAffine(B, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))
        mm = cv2.warpAffine(m, np.float32([[1, 0, off], [0, 1, 0]]), (W, H))[..., None]
        if u < 0.8: fg = smear(fg, 0.10 * W * (1 - e)); mm = smear((mm[..., 0] * 255).astype(np.uint8), 0.10 * W * (1 - e)).astype(np.float32)[..., None] / 255
        base = (A * (1 - 0.25 * e)).astype(np.float32)
        return np.clip(base * (1 - mm) + fg * mm, 0, 255).astype(np.uint8)
    if kind == 'zoomthru':                           # zoom through: the shot rushes in, the next one settles out of it
        if k < c:
            u = ease_in(k / c); return radial(scale_at(A, 1 + 0.30 * u), 0.10 * u)
        u = (k - c) / (1 - c); e = ease_out(u)
        return radial(scale_at(B, 1 + 0.30 * (1 - e)), 0.10 * (1 - e))
    if kind == 'spin':                               # a smooth turn: the shot turns and zooms away, the next turns in
        d = o.get('d', 1)
        if k < c:
            u = ease_in(k / c); img, ang, sc = A, 22 * u * d, 1 + 0.35 * u; sp = 6 * u
        else:
            u = 1 - ease_out((k - c) / (1 - c)); img, ang, sc, sp = B, -22 * u * d, 1 + 0.35 * u, 6 * u
        acc = np.zeros(img.shape, np.float32)            # spin blur: several turned copies
        for j in range(5): acc += rot_scale(img, sc, ang + sp * (j - 2) / 2 * d)
        return (acc / 5).astype(np.uint8)
    if kind == 'zoomcut':                            # a smooth zoom into the closer framing of the same take
        z, p = o.get('z', 1.06), o.get('f', (0.5, 0.4))
        if k < c:
            u = ease_in(k / c); return radial(scale_at(A, 1 + (z - 1) * u, p), 0.05 * u, p)
        return radial(B, 0.05 * (1 - (k - c) / (1 - c)), p)
    if kind == 'orbit':                              # the camera arcs round her to the next angle (v10): the picture
        e = ease_io(k); d = o.get('d', 1); sn = np.sin(np.pi * k)   # travels sideways and turns a little, soft seam
        n = W * e * d
        a = cv2.warpAffine(A, np.float32([[1, 0, -n], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        b = cv2.warpAffine(B, np.float32([[1, 0, W * d - n], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        seam = W - n if d > 0 else -n
        xx = np.arange(W, dtype=np.float32)
        m = np.clip((xx - seam) / (0.22 * W) * d + 0.5, 0, 1)[None, :, None]
        out = (a * (1 - m) + b * m).astype(np.uint8)
        out = smear(out, 0.05 * W * sn * sn)
        y = 0.055 * sn * d                             # the turn: one side of the frame comes nearer
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dst = np.float32([[0, -y * H], [W, y * H], [W, H - y * H], [0, H + y * H]])
        out = cv2.warpPerspective(out, cv2.getPerspectiveTransform(src, dst), (W, H), borderMode=cv2.BORDER_REFLECT)
        return scale_at(out, 1 + 0.07 * sn)
    if kind == 'focus':                              # focus pull: A slips out of focus into soft light, B comes into focus
        ra = 0.030 * W * ease_io(clamp(k / 0.55)); rb = 0.030 * W * (1 - ease_io(clamp((k - 0.45) / 0.55)))
        w = ease_io(clamp((k - 0.3) / 0.4)); g = 0.08 * np.sin(np.pi * k)
        out = mix(defocus(A, ra), defocus(B, rb), w).astype(np.float32)
        return np.clip(out * (1 + g) + 14 * g, 0, 255).astype(np.uint8)
    if kind == 'ramp':                               # speed-ramped whip, left to right: the camera swings from A to B
        u = k * k * (3 - 2 * k); u = u * u * (3 - 2 * u)               # slow - very fast - slow
        x0 = int(round(W * (1 - u)))
        strip = np.hstack([B, A]); out = np.ascontiguousarray(strip[:, x0:x0 + W])
        return smear(out, 0.17 * W * np.sin(np.pi * k) ** 2)
    if kind == 'glow':                               # soft golden (or white) light blooms, the shots cross inside it
        tone = np.array([150, 214, 255] if o.get('tone') == 'gold' else [246, 248, 255], np.float32)   # BGR
        g = 0.72 * np.sin(np.pi * k) ** 1.5
        base = mix(A, B, ease_io(clamp((k - 0.35) / 0.30))).astype(np.float32)
        bloom = cv2.GaussianBlur(base, (0, 0), 0.035 * W)
        out = base + 0.35 * g * bloom
        out = 255 - (255 - out) * (1 - g * tone / 255)                  # screen the light over the picture
        return np.clip(out, 0, 255).astype(np.uint8)
    if kind == 'stay':                               # she stays in front while the next shot opens behind her (wipe up),
        m = person_mask(A)                           # then she fades into it
        r = clamp(k / 0.62); e = ease_io(r)
        if o.get('side'):                            # the next shot sweeps in from the side behind her, motion-blurred
            xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
            wm = np.broadcast_to(np.clip((xx - (1.1 - 1.3 * e)) / 0.10, 0, 1), (H, W))
            bb = smear(B, 0.12 * W * np.sin(np.pi * r))
        else:
            yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
            wm = np.broadcast_to(np.clip((yy - (1.1 - 1.45 * e)) / 0.16, 0, 1), (H, W)); bb = B
        back = A.astype(np.float32) * (1 - wm[..., None]) + bb.astype(np.float32) * wm[..., None]
        u = clamp((k - 0.52) / 0.30)                 # then she leaves: a quick whip off to the left, no see-through ghost
        off = -W * 1.15 * ease_in(u)
        M = np.float32([[1, 0, off], [0, 1, 0]])
        her = cv2.warpAffine(A, M, (W, H)); mm = cv2.warpAffine(m, M, (W, H))
        if u > 0:
            px = 0.22 * W * np.sin(np.pi * u); her = smear(her, px)
            mm = smear((mm * 255).astype(np.uint8), px).astype(np.float32) / 255
        fg = mm[..., None]
        return np.clip(back * (1 - fg) + her.astype(np.float32) * fg, 0, 255).astype(np.uint8)
    if kind == 'blurdiss':
        e = ease_io(k)
        a = defocus(scale_at(A, 1 + 0.06 * e), 0.02 * W * e)
        b = defocus(scale_at(B, 1.05 - 0.05 * e), 0.02 * W * (1 - e))
        return mix(a, b, e)
    raise ValueError(kind)

_GRADE = {}
