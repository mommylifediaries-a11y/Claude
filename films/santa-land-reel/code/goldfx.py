"""Her own edit's effects (uploaded reference 0b462c6f), rebuilt in code so they sit on her original, sharp clips:
gold sparkle comet that draws a ring round them, warm light bloom over a cut, white bloom, gold streak with falling
stars, orange bokeh burst, block glitch, and floating gold specks. All light is added with a screen blend."""
import math
import numpy as np, cv2

W, H = 1080, 1920
h2 = lambda: np.zeros((H // 2, W // 2), np.float32)
GOLD = np.float32([70, 175, 255]) / 255      # BGR
AMBER = np.float32([40, 130, 255]) / 255
WARM = np.float32([175, 225, 255]) / 255
WHITE = np.float32([235, 245, 255]) / 255


def ss(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)


def screen(fr, L):
    f = fr / 255.0; return (1 - (1 - f) * (1 - np.clip(L, 0, 1))) * 255


def up(m):
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)


def glow(I, sig=(1.2, 4, 12, 32), w=(1.0, .8, .5, .35)):
    return sum(cv2.GaussianBlur(I, (0, 0), s) * k for s, k in zip(sig, w))


def tint(m, col):
    return up(m)[:, :, None] * col[None, None, :]


# ---------------------------------------------------------------- sparkle comet (head + trail + sparkles)
class Comet:
    def __init__(self, t0, dur, path, seed=1, n=2600, life=(.7, 1.5), drift=(0, 25), width=26):
        self.t0, self.dur, self.path, self.width = t0, dur, path, width
        r = np.random.default_rng(seed)
        self.sb = r.random(n)                                      # where on the path each sparkle is born
        self.jit = r.normal(0, 34, (n, 2))
        ang = r.random(n) * 2 * math.pi; sp = r.random(n) ** 2 * 70
        self.v = np.stack([np.cos(ang) * sp + drift[0], np.sin(ang) * sp + drift[1]], 1)
        self.life = life[0] + r.random(n) * (life[1] - life[0])
        self.size = r.choice([2, 2, 3, 3, 4, 6], n).astype(np.float32)
        self.ph = r.random(n) * 6.28; self.star = r.random(n) < .12; self.white = r.random(n) < .35

    def draw(self, fr, t):
        s = (t - self.t0) / self.dur
        if s < -0.02 or t > self.t0 + self.dur + 1.2: return fr
        head, trail, spk, star = h2(), h2(), h2(), h2()
        if 0 <= s <= 1.0:
            for k in range(70):                                    # thick glowing trail behind the head (like her comet)
                q = s - k * .005
                if q < 0: break
                x, y = self.path(q); a = (1 - k / 70) ** 1.3
                cv2.circle(trail, (int(x / 2), int(y / 2)), max(2, int(self.width * a)), a, -1, cv2.LINE_AA)
            x, y = self.path(s); cv2.circle(head, (int(x / 2), int(y / 2)), int(self.width * 1.3), 1.0, -1, cv2.LINE_AA)
        age = t - (self.t0 + self.sb * self.dur)
        on = (age > 0) & (age < self.life) & (self.sb <= max(s, 0))
        for i in np.where(on)[0]:
            p = np.array(self.path(self.sb[i])) + self.jit[i] + self.v[i] * age[i] + [0, 60 * age[i] ** 2]
            b = (1 - age[i] / self.life[i]) * (.55 + .45 * math.sin(self.ph[i] + t * 40))
            cx, cy = int(p[0] / 2), int(p[1] / 2)
            if not (0 <= cx < W // 2 and 0 <= cy < H // 2): continue
            cv2.circle(spk, (cx, cy), int(self.size[i] // 2), float(b), -1, cv2.LINE_AA)
            if self.star[i] and b > .4:
                L = int(5 + 7 * b); cv2.line(star, (cx - L, cy), (cx + L, cy), float(b), 1, cv2.LINE_AA)
                cv2.line(star, (cx, cy - L), (cx, cy + L), float(b), 1, cv2.LINE_AA)
        g = tint(glow(trail, (3, 10, 28, 60), (1.3, .9, .6, .4)), GOLD) * 1.4 + tint(cv2.GaussianBlur(trail, (0, 0), 3) ** 2, WHITE) * .9
        g += tint(glow(head, (4, 12, 35, 80), (2.0, 1.3, .8, .5)), WARM) * 1.6
        g += tint(glow(spk, (.8, 3, 9), (1.8, .9, .45)), GOLD) * 1.5 + tint(cv2.GaussianBlur(star, (0, 0), .8), WHITE) * 1.2
        return screen(fr, g)


def ring_path(cx, cy, rx, ry, a0, turn, x_in, y_in):
    """Comes in from (x_in, y_in) and draws an oval ring round (cx, cy), the way her comet circles them."""
    def p(s):
        if s < .18:                                                 # fly in to the ring
            u = s / .18; a = math.radians(a0); ex, ey = cx + rx * math.cos(a), cy + ry * math.sin(a)
            return x_in + (ex - x_in) * u, y_in + (ey - y_in) * u - 220 * math.sin(math.pi * u)
        u = (s - .18) / .82; a = math.radians(a0 + turn * u); k = 1 - .12 * u
        return cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)
    return p


def streak_path(x0, y0, x1, y1, bend):
    def p(s):
        return x0 + (x1 - x0) * s + bend * math.sin(math.pi * s), y0 + (y1 - y0) * s
    return p


# ---------------------------------------------------------------- light bloom over a cut
def bloom(fr, t, tc, col=WARM, peak=.85, a=.35, b=.45, flare=True):
    if not tc - a <= t <= tc + b: return fr
    k = ss(tc - a, tc, t) if t < tc else 1 - ss(tc, tc + b, t)
    small = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA) / 255.0
    lum = cv2.GaussianBlur(small, (0, 0), 6)
    L = up(np.clip(lum.mean(2) * 1.4 + .25, 0, 1))[:, :, None] * col[None, None, :] * peak * k
    if flare:                                                       # soft anamorphic streak + two lens ghosts
        y = int(H * (.38 + .1 * (t - tc))); st = h2(); cv2.line(st, (0, y // 2), (W // 2, y // 2), 1.0, 3)
        st = cv2.GaussianBlur(st, (0, 0), sigmaX=60, sigmaY=4) * 1.6
        gh = h2()
        for f_, r_ in ((.25, 30), (.7, 50)):
            cv2.circle(gh, (int(W / 2 * (.5 + (f_ - .5) * (1.2 - 2 * (t - tc)))), int(H / 2 * (.3 + f_ * .4))), r_, .35, -1, cv2.LINE_AA)
        L = L + tint(st, WARM) * k + tint(cv2.GaussianBlur(gh, (0, 0), 6), AMBER) * k
    return screen(fr, L)


# ---------------------------------------------------------------- orange bokeh burst
class Bokeh:
    def __init__(self, tc, seed=3, n=70):
        r = np.random.default_rng(seed); self.tc = tc
        self.p = np.stack([r.random(n) * W, r.random(n) * H], 1); self.v = r.normal(0, 1, (n, 2)) * [60, 90] + [0, -80]
        self.r = 12 + r.random(n) ** 2 * 70; self.c = np.where(r.random(n) < .6, 0, 1); self.ph = r.random(n) * 6

    def draw(self, fr, t, a=.35, b=.65):
        if not self.tc - a <= t <= self.tc + b: return fr
        k = ss(self.tc - a, self.tc, t) if t < self.tc else 1 - ss(self.tc, self.tc + b, t)
        m = [h2(), h2()]
        for i in range(len(self.r)):
            x, y = self.p[i] + self.v[i] * (t - self.tc)
            cv2.circle(m[self.c[i]], (int(x / 2), int(y / 2)), int(self.r[i] / 2), float(.5 + .5 * math.sin(self.ph[i] + t * 6)), -1, cv2.LINE_AA)
        L = tint(cv2.GaussianBlur(m[0], (0, 0), 2.5), AMBER) + tint(cv2.GaussianBlur(m[1], (0, 0), 2.5), GOLD)
        wash = np.zeros_like(L); wash[:] = AMBER * .35
        return screen(fr, (L * .9 + wash) * k)


# ---------------------------------------------------------------- block glitch between two shots
def blocks(A, B, t, tc, a=.2, b=.12, seed=7):
    if not tc - a <= t <= tc + b: return None
    u = (t - (tc - a)) / (a + b); r = np.random.default_rng(seed + int(t * 25) // 2)
    out = (A if t < tc else B).copy(); x = 0
    while x < W:
        w = int(r.integers(30, 160))
        if r.random() < .25 + .6 * math.sin(math.pi * u):
            src = B if r.random() < u else A; dy = int(r.integers(-120, 120))
            out[:, x:x + w] = np.roll(src[:, x:x + w], dy, 0) * (1 + .25 * r.random())
        x += w
    return out


# ---------------------------------------------------------------- floating gold specks
class Specks:
    def __init__(self, seed=11, n=60):
        r = np.random.default_rng(seed)
        self.p = np.stack([r.random(n) * W, r.random(n) * H], 1); self.v = r.normal(0, 1, (n, 2)) * [10, 8] + [0, -18]
        self.s = r.choice([1, 1, 2], n); self.ph = r.random(n) * 6.28; self.f = 2 + r.random(n) * 4

    def draw(self, fr, t, amt=1.0):
        m = h2()
        for i in range(len(self.s)):
            x, y = (self.p[i] + self.v[i] * t) % [W, H]
            b = max(0, math.sin(self.ph[i] + t * self.f[i])) ** 2
            if b > .05: cv2.circle(m, (int(x / 2), int(y / 2)), int(self.s[i]), float(b), -1, cv2.LINE_AA)
        return screen(fr, tint(glow(m, (.8, 3, 9), (1.4, .6, .3)), GOLD) * .9 * amt)
