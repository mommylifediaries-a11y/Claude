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
    return mx, my, (cx, cy)
if __name__ == '__main__':
    a = cv2.imread(sys.argv[1]); mx, my, c = build(a, float(sys.argv[3]) if len(sys.argv) > 3 else 0.2)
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
