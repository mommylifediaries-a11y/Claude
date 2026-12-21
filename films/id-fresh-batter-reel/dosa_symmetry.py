import cv2, numpy as np, sys
def build(a, keep=0.2):
    h, w = a.shape[:2]
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); H, S, V = [hsv[..., i].astype(int) for i in range(3)]
    yel = ((H >= 12) & (H <= 32) & (S > 110) & (V > 150)).astype(np.uint8)
    wht = ((S < 60) & (V > 190)).astype(np.uint8)
    k = np.ones((31, 31), np.uint8)
    core = cv2.morphologyEx(wht, cv2.MORPH_CLOSE, k)
    cs, _ = cv2.findContours(core, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cw = max(cs, key=cv2.contourArea)
    core = np.zeros_like(core); cv2.drawContours(core, [cw], -1, 1, -1)
    ring = cv2.morphologyEx(((yel | core) > 0).astype(np.uint8), cv2.MORPH_CLOSE, k)
    cs, _ = cv2.findContours(ring, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cy_ = max(cs, key=cv2.contourArea)
    ring = np.zeros_like(ring); cv2.drawContours(ring, [cy_], -1, 1, -1)
    M = cv2.moments(ring); cx, cy = M['m10'] / M['m00'], M['m01'] / M['m00']
    asp = 0.76                                   # the pan seen from above at an angle: circles look 0.76 as tall
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx, (yy - cy) / asp
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    N = 720; bins = ((th + np.pi) / (2 * np.pi) * N).astype(int) % N
    def radius(m):
        rr = np.zeros(N)
        np.maximum.at(rr, bins[m > 0], r[m > 0])
        rr = np.where(rr == 0, np.median(rr[rr > 0]), rr)
        ker = np.ones(31) / 31
        return np.convolve(np.r_[rr[-15:], rr, rr[:15]], ker, 'valid')
    rw, ry = radius(core), radius(ring)
    tw = rw.mean() + keep * (rw - rw.mean()); ty = ry.mean() + keep * (ry - ry.mean())
    ro = 1.5 * np.maximum(ry, ty)
    RW, RY, RO, TW, TY = [x[bins] for x in (rw, ry, ro, tw, ty)]
    s = np.where(r < TW, r * RW / TW,
        np.where(r < TY, RW + (r - TW) * (RY - RW) / (TY - TW),
        np.where(r < RO, RY + (r - TY) * (RO - RY) / (RO - TY), r)))
    mx = (cx + s * np.cos(th)).astype(np.float32); my = (cy + s * np.sin(th) * asp).astype(np.float32)
    return mx, my, (cx, cy), (r, TW, TY, th)
if __name__ == '__main__':
    a = cv2.imread(sys.argv[1]); mx, my, c, _ = build(a, float(sys.argv[3]) if len(sys.argv) > 3 else 0.2)
    b = cv2.remap(a, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    cv2.imwrite(sys.argv[2], b); print('centre', c)

def clean_core(a):
    """the brown-yellow streak inside the white centre is filled with the white batter around it"""
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); S, V = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    wht = ((S < 60) & (V > 190)).astype(np.uint8)
    core = cv2.morphologyEx(wht, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    cs, _ = cv2.findContours(core, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cw = max(cs, key=cv2.contourArea)
    core = np.zeros_like(core); cv2.drawContours(core, [cv2.convexHull(cw)], -1, 1, -1)
    inner = cv2.erode(core, np.ones((9, 9), np.uint8))
    hole = ((inner > 0) & (wht == 0)).astype(np.uint8)
    hole = cv2.dilate(hole, np.ones((7, 7), np.uint8)) & inner
    b = cv2.inpaint(a, hole * 255, 15, cv2.INPAINT_TELEA)
    m = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]
    return (b * m + a * (1 - m)).astype(np.uint8)


def blue_ring(a, geo, frac=0.42, soft=14.0, hue=104, sat=0.75, val=0.88):
    """after build's remap: a blue ring on the inner part of the yellow ring, right around the white centre
    (red, green, yellow, blue, white from the outside in). Its outer edge wanders a little, like poured batter,
    and fades softly into the yellow; only batter pixels inside that band are recoloured, keeping their texture."""
    r, TW, TY, th = geo
    wob = 1 + 0.10 * np.sin(3 * th + 0.7) + 0.06 * np.sin(5 * th + 2.1) + 0.04 * np.sin(8 * th + 4.0)
    edge = TW + frac * (TY - TW) * wob
    w = np.clip((r - TW) / 6 + 0.6, 0, 1) * np.clip((edge - r) / soft + 0.5, 0, 1)
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32)
    Hh, Ss, Vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    w = w * np.clip((Ss - 50) / 30, 0, 1) * np.clip(1 - np.abs(Hh - 18) / 16, 0, 1)
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 3)[..., None]
    hb = hsv.copy(); hb[..., 0] = hue; hb[..., 1] = np.clip(Ss * sat, 0, 255); hb[..., 2] = np.clip(Vv * val, 0, 255)
    return (cv2.cvtColor(hb.astype(np.uint8), cv2.COLOR_HSV2BGR) * w + a * (1 - w)).astype(np.uint8)


def lab_ring(a, geo, shift, frac=0.42, soft=14.0):
    """the same ring, coloured by moving the yellow batter's colour by `shift` in Lab (lightness, a, b): the
    texture and light of her own batter stay, only its colour moves (to her reference's carrot orange)"""
    r, TW, TY, th = geo
    wob = 1 + 0.10 * np.sin(3 * th + 0.7) + 0.06 * np.sin(5 * th + 2.1) + 0.04 * np.sin(8 * th + 4.0)
    edge = TW + frac * (TY - TW) * wob
    w = np.clip((r - TW) / 6 + 0.6, 0, 1) * np.clip((edge - r) / soft + 0.5, 0, 1)
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32)
    w = w * np.clip((hsv[..., 1] - 50) / 30, 0, 1) * np.clip(1 - np.abs(hsv[..., 0] - 18) / 16, 0, 1)
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 3)[..., None]
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32) + np.float32(shift)
    b = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (b * w + a * (1 - w)).astype(np.uint8)


def even_ring(a, geo, lab_target, frac=0.5, soft=7.0, keep=0.55):
    """her note: the orange must be one even colour all round. Every pixel in the band takes the same colour
    (lab_target); only its fine texture (bubbles, grain) is kept, so it still looks like batter, not paint."""
    r, TW, TY, th = geo
    wob = 1 + 0.10 * np.sin(3 * th + 0.7) + 0.06 * np.sin(5 * th + 2.1) + 0.04 * np.sin(8 * th + 4.0)
    edge = TW + frac * (TY - TW) * wob
    w = np.clip((r - TW) / 4 + 0.5, 0, 1) * np.clip((edge - r) / soft + 0.5, 0, 1)
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.5)[..., None]
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]; detail = L - cv2.GaussianBlur(L, (0, 0), 6)
    out = np.empty_like(lab)
    out[..., 0] = lab_target[0] + keep * detail
    out[..., 1] = lab_target[1]; out[..., 2] = lab_target[2]
    b = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (b * w + a * (1 - w)).astype(np.uint8)


def natural_rings(a, geo, orange_lab, frac=0.48):
    """her notes: like a real rainbow dosa: even rings (white centre, carrot orange, yellow), each one colour all
    round, with the batter's own grain and bubbles kept and edges that wander a little, like poured batter.
    Each zone takes one colour (its median, or the orange from her reference); its light and texture stay."""
    r, TW, TY, th = geo
    R1, R3 = float(np.median(TW)), float(np.median(TY))
    R2 = R1 + frac * (R3 - R1)
    wob = lambda p: 1 + 0.025 * np.sin(3 * th + p) + 0.015 * np.sin(7 * th + 2 * p)
    e1, e2, e3 = R1 * wob(0.3), R2 * wob(1.9), R3 * wob(4.2)
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0]; low = cv2.GaussianBlur(L, (0, 0), 10); det = L - low
    def zone(lo, hi, s=3.0):
        w = np.ones_like(r) if lo is None else np.clip((r - lo) / s + 0.5, 0, 1)
        return w * np.clip((hi - r) / s + 0.5, 0, 1)
    wz, oz, yz = zone(None, e1), zone(e1, e2), zone(e2, e3)
    med = lambda m: np.median(lab[m > 0.9], 0)
    tw, ty = med(wz), med(yz)
    out = lab.copy()
    for z, t in ((wz, tw), (oz, np.float32(orange_lab)), (yz, ty)):
        lz = t[0] + 0.35 * (low - np.median(low[z > 0.9])) + det     # even light, real grain
        for c, v in enumerate((lz, t[1] + 0.25 * (lab[..., 1] - t[1]) * 0, t[2] + 0 * lab[..., 2])):
            out[..., c] = out[..., c] * (1 - z) + v * z
    fade = np.clip((e3 + 10 - r) / 12, 0, 1)            # outside the yellow: her footage as it was
    b = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (b * fade[..., None] + a * (1 - fade[..., None])).astype(np.uint8)


def soft_ring(a, geo, orange_lab, frac=0.45, pull_L=0.55, pull_ab=0.8):
    """her notes: one orange all round, but never painted-looking. The ring's broad colour is pulled most of the
    way to the reference orange, while its grain, bubbles and small shade changes stay from her own batter; the
    yellow and the white are left as shot. Edges wander and fade softly, like batter that has spread."""
    r, TW, TY, th = geo
    wob = 1 + 0.08 * np.sin(3 * th + 0.7) + 0.05 * np.sin(5 * th + 2.1) + 0.03 * np.sin(9 * th + 4.0)
    edge = TW + frac * (TY - TW) * wob
    w = np.clip((r - TW) / 8 + 0.4, 0, 1) * np.clip((edge - r) / 10 + 0.5, 0, 1)
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32)
    w = w * np.clip((hsv[..., 1] - 45) / 35, 0, 1)                 # the white centre keeps its own edge
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2.5)[..., None]
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
    low = cv2.GaussianBlur(lab, (0, 0), 9)
    t = np.float32(orange_lab)
    out = lab.copy()
    out[..., 0] += pull_L * (t[0] - low[..., 0])
    out[..., 1:] += pull_ab * (t[1:] - low[..., 1:])
    b = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (b * w + a * (1 - w)).astype(np.uint8)


def orange_touch(a, t=(187, 151, 174), pull_L=0.3, pull_ab=0.65):
    """the cooked dosa (on the tawa, the flip): its deep-yellow centre near the fold moves towards the same carrot
    orange, so the orange of the swirl still shows once it is cooked. Per pixel, so it follows the dosa as it moves."""
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    w = np.clip((S - 100) / 30, 0, 1) * np.clip(1 - np.abs(H - 20) / 8, 0, 1) * np.clip((V - 100) / 30, 0, 1)
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 3)[..., None]
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); low = cv2.GaussianBlur(lab, (0, 0), 7)
    t = np.float32(t); out = lab.copy()
    out[..., 0] += pull_L * (t[0] - low[..., 0]); out[..., 1:] += pull_ab * (t[1:] - low[..., 1:])
    b = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (b * w + a * (1 - w)).astype(np.uint8)

def ring_centre(a):
    """the centre of the folded dosa's rings: the middle of its yellow-orange spot, moved onto the fold edge"""
    hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV).astype(np.float32); H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    m=((S>100)&(np.abs(H-20)<8)&(V>100)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    if n<2: return None, 0
    k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); c=cen[k]; area=st[k,cv2.CC_STAT_AREA]
    dosa=((S>60)&(V>60)).astype(np.uint8); dosa=cv2.morphologyEx(dosa,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    pan=np.argwhere(dosa==0)
    if len(pan):
        d=np.hypot(pan[:,1]-c[0],pan[:,0]-c[1]); j=np.argmin(d)
        if d[j] < 250: e=np.array([pan[j,1],pan[j,0]],float); c=e+(c-e)/max(d[j],1)*8
    return c, area
def grow(a, c, R, amt=0.4, asp=0.8):
    h,w=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    dx=xx-c[0]; dy=(yy-c[1])/asp; r=np.hypot(dx,dy)+1e-6; u=np.clip(r/R,0,1)
    s=r*(1-amt*(1-u)**2)
    mx=(c[0]+dx*s/r).astype(np.float32); my=(c[1]+dy*s/r*asp).astype(np.float32)
    return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)


def cooked_ring(a, c, t=(187, 151, 174), inner=0.55, asp=0.8, pull_L=0.55, pull_ab=0.8):
    """the folded dosa, like the swirl (her note): the yellow keeps its own colour; only the inner part of the
    yellow half-ring, nearest the centre on the fold, turns the same natural carrot orange, with soft wandering
    edges and the batter's grain kept."""
    h, w = a.shape[:2]
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32); H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    yel = np.clip((S - 90) / 30, 0, 1) * np.clip(1 - np.abs(H - 20) / 9, 0, 1) * np.clip((V - 90) / 30, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - c[0], (yy - c[1]) / asp; r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    N = 360; bins = ((th + np.pi) / (2 * np.pi) * N).astype(int) % N
    m = yel > 0.5
    rr = np.zeros(N)
    if m.sum() < 500: return a
    for b_ in np.unique(bins[m]):
        sel = r[m & (bins == b_)]
        if len(sel) > 5: rr[b_] = np.percentile(sel, 90)
    have = rr > 0
    rr = np.where(have, rr, np.median(rr[have]))
    rr = np.convolve(np.r_[rr[-10:], rr, rr[:10]], np.ones(21) / 21, 'valid')
    wob = 1 + 0.07 * np.sin(3 * th + 1.1) + 0.04 * np.sin(7 * th + 0.4)
    edge = inner * rr[bins] * wob
    wz = np.clip((edge - r) / (0.08 * rr[bins] + 4) + 0.5, 0, 1) * np.clip(yel * 1.4, 0, 1)
    wz = cv2.GaussianBlur(wz.astype(np.float32), (0, 0), 3)[..., None]
    lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32); low = cv2.GaussianBlur(lab, (0, 0), 9)
    t = np.float32(t); out = lab.copy()
    out[..., 0] += pull_L * (t[0] - low[..., 0]); out[..., 1:] += pull_ab * (t[1:] - low[..., 1:])
    b = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    return (b * wz + a * (1 - wz)).astype(np.uint8)
