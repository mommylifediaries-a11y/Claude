"""Her note (23 Dec): the 'Monday excuses' and '2027' moments must show the story in 3D so people understand it.
 81.48 Gagan 'Ab Monday wale excuses band': the excuses pop up round him as 3D speech bubbles ('Kal se pakka!',
       'Monday se start!', 'Next week...'); on 'band' the template X slams on them and they fall away.
 83.23 wide 'Done! 2027 resolution decided': a wall calendar swings in on its nail between them showing 2026;
       on '2027' its page flips over to 2027 'Resolution: Health'; on 'decided' a tick stamps on it."""
import riya
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from gfx import W, H, clamp, easeOut, easeIn, backOut, project, paste
from themefx import behind, rgba, cached, lift
import v9fx
LP, DEEP, INK, GREY, PALE = (126, 82, 228), (86, 52, 170), (60, 50, 80), (150, 140, 170), (222, 214, 240)
SANS = v9fx.F_SANS; ANTON = 'fonts/Anton-Regular.ttf'
f = lambda p, s: ImageFont.truetype(p, int(s))
Q = 2   # draw at 2x, then shrink, for clean edges

# ---------------- the excuses ----------------
EXC = [('Kal se pakka!', 81.50, (.715, .145), -4), ('Monday se start!', 81.82, (.655, .255), 3), ('Next week...', 82.16, (.725, .365), -2)]
BAND, FALL, E1 = 82.66, 82.86, 83.23
def _bubble(text, tail_left):
    fo = f(SANS, 46 * Q); tw = fo.getlength(text); w, h = int(tw + 64 * Q), int(96 * Q); th = 26 * Q
    im = Image.new('RGBA', (w, h + th)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 255))
    x = w * (.22 if tail_left else .78); d.polygon([(x - 18 * Q, h - 4), (x + 18 * Q, h - 4), (x + (-26 if tail_left else 26) * Q, h + th)], fill=(255, 255, 255, 255))
    d.text((w / 2, h / 2), text, font=fo, fill=LP + (255,), anchor='mm')
    im = im.resize((w // Q, (h + th) // Q), Image.LANCZOS)
    return lift(*rgba(im), blur=12, op=.3, dy=6)
def excuses(o, t, base, mask_fn):
    if not EXC[0][1] <= t < E1: return
    def draw(L):
        for i, (txt, t0, (x, y), rz) in enumerate(EXC):
            k = clamp((t - t0) / .32)
            if k <= 0: continue
            rgb, a = cached(('exc', i), lambda: _bubble(txt, True))
            u = clamp((t - FALL - .05 * i) / .37)                       # after the X: they drop and tumble away
            bob = H * .004 * math.sin((t - t0) * 5 + i)
            M = project(a.shape[1], a.shape[0], W * x, H * y + bob + H * .35 * easeIn(u),
                        ry=70 * (1 - easeOut(k)), rz=rz + (40 if i % 2 else -40) * easeIn(u), sc=.5 + .5 * backOut(k, 1.6))
            paste(L, rgb, a, M, clamp(k * 3) * (1 - u), shadow=.3)
        r = v9fx.slam_scale(t, BAND, .18)                                    # the template X slams on them
        if r:
            s, al = r; u = clamp((t - FALL - .1) / .3)
            xr, xa = cached('exc-x', v9fx._cross)
            paste(L, xr, xa, project(xa.shape[1], xa.shape[0], W * .7, H * .255 + H * .3 * easeIn(u), rz=-6 + 30 * easeIn(u), sc=1.05 * s), al * (1 - u), shadow=.35)
    behind(o, base, mask_fn, draw)

# ---------------- the 2027 calendar ----------------
C0, FLIP, TICK, C1 = 83.23, 83.76, 85.22, 86.40   # her note 23 Dec: the reel ends here, so the calendar stays to the last frame
CW, CH, BAND_H = 400, 460, 120
def _page(day, year, line):
    w, h = CW * Q, CH * Q; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); r = 30 * Q; bh = BAND_H * Q
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=(255, 255, 255, 255))
    d.rounded_rectangle((0, 0, w - 1, bh + r), r, fill=LP + (255,)); d.rectangle((0, bh, w - 1, bh + r), fill=(255, 255, 255, 255))
    d.text((w / 2, bh * .58), day, font=f(SANS, 50 * Q), fill=(255, 255, 255, 255), anchor='mm')
    d.text((w / 2, bh + (h - bh) * .43), year, font=f(ANTON, 190 * Q), fill=LP + (255,), anchor='mm')
    if line: d.text((w / 2, bh + (h - bh) * .83), line, font=f(SANS, 38 * Q), fill=INK + (255,), anchor='mm')
    return rgba(im.resize((CW, CH), Image.LANCZOS))
def _rings():
    w, h = CW * Q, 60 * Q; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    for x in (.28, .72):
        d.rounded_rectangle((w * x - 9 * Q, 0, w * x + 9 * Q, h - 1), 9 * Q, fill=(235, 232, 242, 255), outline=(170, 160, 190, 255), width=2 * Q)
    return rgba(im.resize((CW, 60), Image.LANCZOS))
def _tick():
    s = 130 * Q; im = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, s - 4, s - 4), fill=DEEP + (255,), outline=(255, 255, 255, 255), width=8 * Q)
    c = s / 2; d.line([(c - 30 * Q, c + 2 * Q), (c - 8 * Q, c + 24 * Q), (c + 32 * Q, c - 22 * Q)], fill=(255, 255, 255, 255), width=14 * Q, joint='curve')
    return rgba(im.resize((130, 130), Image.LANCZOS))
def calendar(o, t, base, mask_fn):
    if not C0 <= t < C1: return
    u = t - C0; k = clamp(u / .45); ko = easeIn(clamp((t - (C1 - .22)) / .22))
    cx, top = W * .555, H * .128
    swing = 14 * math.exp(-u * 3.2) * math.cos(u * 9) if u > .2 else 0     # hangs on its nail and swings to rest
    drop = (1 - backOut(k, 1.2)) * H * .2
    sc = .9 * (1 - .2 * ko); vis = clamp(k * 4) * (1 - ko)
    def M_(rx=0.):   # every part hangs from the nail at the top centre
        return project(CW, CH, cx, top - drop, rx=rx, rz=swing, sc=sc, anchor=(.5, 0))
    def draw(L):
        new_rgb, new_a = cached('cal27', lambda: lift(*_page('1 JAN', '2027', 'Resolution: Health'), blur=14, op=.32, dy=8))
        old_rgb, old_a = cached('cal26', lambda: _page('31 DEC', '2026', ''))
        Mn = project(new_a.shape[1], new_a.shape[0], cx, top - drop, rz=swing, sc=sc, anchor=(.5, (14 + 8) / new_a.shape[0] * 0 + 0.0))
        pad = (new_a.shape[1] - CW) / 2
        Mn = project(new_a.shape[1], new_a.shape[0], cx, top - drop, rz=swing, sc=sc, anchor=(.5, pad / new_a.shape[0]))
        paste(L, new_rgb, new_a, Mn, vis)
        f_ = clamp((t - FLIP) / .42); ang = 180 * (f_ * f_ * (3 - 2 * f_))
        if ang < 90:                                                      # the 2026 page flips up over the rings
            paste(L, old_rgb, old_a, M_(rx=-ang), vis)
        elif ang < 150:                                                   # its back, going over the top behind the rings, then gone
            back = cached('calback', lambda: (np.full((CH, CW, 3), 236, np.float32), old_a))
            paste(L, back[0], back[1], M_(rx=-ang), vis * (1 - (ang - 90) / 60))
        rr, ra = cached('rings', _rings)
        paste(L, rr, ra, project(CW, 60, cx, top - drop, rz=swing, sc=sc, anchor=(.5, .5)), vis)
        kt = clamp((t - TICK) / .22)
        if kt > 0:                                                        # 'decided': a tick stamps on the corner
            tr, ta = cached('caltick', _tick); pt = M_() @ np.float32([CW * .86, CH * .3, 1]); pt = pt[:2] / pt[2]
            paste(L, tr, ta, project(130, 130, pt[0], pt[1], rz=-10, sc=sc * (.85 + .9 * (1 - backOut(kt, 1.8)))), clamp(kt * 4) * (1 - ko), shadow=.3)
    behind(o, base, mask_fn, draw)

# ---------------- her pick (23 Dec) #1: '25 kgs' - a big counter on the wall above Avni, 0 -> 25 KG ----------------
K0, K_ROLL, K1 = 20.42, .8, 23.55   # rolls on '25', lands on 'kgs'; stays with Riya's photo until the purple wall
def kg_counter(o, t, base, mask_fn):
    if not K0 - .05 <= t < K1: return
    k = clamp((t - K0) / K_ROLL); n = int(round(25 * (1 - (1 - k) ** 3)))
    rgb, a = cached(('kg3', n), lambda: v9fx.big_word(f'{n} KG', sq=1., maxw=W * riya.COUNTER_W, fit_to='25 KG'))   # beside Riya's photo (her pick C)
    ko = easeIn(clamp((t - (K1 - .25)) / .25)); land = clamp((t - K0 - K_ROLL) / .3)
    sc = (.85 + .15 * easeOut(clamp((t - K0) / .2))) * (1 + .08 * math.sin(math.pi * land) * (land < 1))
    def draw(L): paste(L, rgb, a, project(a.shape[1], a.shape[0], W * riya.COUNTER_XY[0], H * riya.COUNTER_XY[1], sc=sc * (1 - .1 * ko)), clamp((t - K0 + .05) / .12) * (1 - ko))
    behind(o, base, mask_fn, draw)

# ---------------- her pick (23 Dec) #2: Avni 'managing home, work and kids... health... mushkil' ----------------
# three 3D tags come round her on their words; on 'health' a small pale HEALTH tag squeezes in, and on 'mushkil' it falls off
TAGS = [('HOME', 87.62, (.2, .17), -5), ('WORK', 87.94, (.21, .26), 4), ('KIDS', 88.56, (.2, .35), -3)]   # a list down the free wall on her left
HEALTH, DROP_H, T_END = 90.20, 91.62, 92.93
def _tag(text, pale=False):
    fo = f(SANS, (44 if pale else 66) * Q); tw = fo.getlength(text); w, h = int(tw + (60 if pale else 90) * Q), int((82 if pale else 118) * Q)
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(h * .3), fill=(255, 255, 255, 255) if not pale else (240, 236, 248, 255))
    d.text((w / 2, h / 2), text, font=fo, fill=(LP if not pale else GREY) + (255,), anchor='mm')
    return lift(*rgba(im.resize((w // Q, h // Q), Image.LANCZOS)), blur=12, op=.3, dy=6)
def life_tags(o, t, base, mask_fn):
    if not TAGS[0][1] <= t < T_END: return
    ko = easeIn(clamp((t - (T_END - .3)) / .3))
    def draw(L):
        for i, (txt, t0, (x, y), rz) in enumerate(TAGS):
            k = clamp((t - t0) / .3)
            if k <= 0: continue
            rgb, a = cached(('tag', txt), lambda: _tag(txt))
            bob = H * .004 * math.sin((t - t0) * 4 + i * 2)
            paste(L, rgb, a, project(a.shape[1], a.shape[0], W * x, H * y + bob, ry=-70 * (1 - easeOut(k)), rz=rz, sc=.5 + .5 * backOut(k, 1.6)),
                  clamp(k * 3) * (1 - ko), shadow=.3)
        k = clamp((t - HEALTH) / .3); u = clamp((t - DROP_H) / .5)
        if k > 0 and u < 1:                                               # health: small, pale, squeezed in at the side; then it falls
            rgb, a = cached(('tag', 'health'), lambda: _tag('HEALTH', pale=True))
            paste(L, rgb, a, project(a.shape[1], a.shape[0], W * .2, H * .43 + H * .4 * easeIn(u), rz=5 - 70 * easeIn(u), sc=.6 + .4 * backOut(k, 1.4)),
                  clamp(k * 3) * (1 - u) * (1 - ko), shadow=.25)
    behind(o, base, mask_fn, draw)
