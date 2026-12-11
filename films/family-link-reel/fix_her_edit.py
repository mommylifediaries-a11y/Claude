"""The user's own 4K edit (30 fps), changed in place (2026-12-11):
 1. the small word 'Google' above 'Family Link' -> the Google logo, exactly as tall as 'Family Link', no shadow
 2. the 'block apps' phone demo (Instagram) -> her Candy Crush recording, same phone, same timing
 3. '#Ad' small, white, Google Sans, top right, whole video
Usage: python fix_her_edit.py <her.mov> <out.mp4> <W> <H>"""
import sys, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/user/Claude/films/family-link-reel')
import edit as E
src, dst, W, H = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
k = W / 2160                                    # everything below was measured on the 4K frame
APPS = (1175, 1246)                             # frames of the Instagram demo (30 fps)
SX0, SY0, SW, SH = 433 * k, 749 * k, 1294 * k, 2879 * k   # the phone screen
TITLE = (977, 1039)   # 977-978 fade in, 1039 last
FONT = '/home/user/Claude/films/screen-time-talk/fonts/GoogleSans-500.ttf'
logo = cv2.imread('/home/user/Claude/films/sofa-chat-grade/logos/google-wordmark.png', cv2.IMREAD_UNCHANGED)

def rounded(w, h, r):
    m = np.zeros((h, w), np.uint8); r = int(r)
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return (m / 255.).astype(np.float32)

def white(f, y0, y1, x0, x1):
    c = f[y0:y1, x0:x1].astype(np.int16)
    return (c.min(2) > 225) & ((c.max(2) - c.min(2)) < 30)

def geometry():
    """measure the title once on a clear middle frame (1000): it does not move, it only fades in (977-978)"""
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', f"select=eq(n\\,1000),scale={W}:{H}:flags=lanczos",
                        '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    f = np.frombuffer(r, np.uint8).reshape(H, W, 3)
    y0, y1, x0, x1 = int(2700 * k), int(3150 * k), int(450 * k), int(1710 * k)
    m = white(f, y0, y1, x0, x1); rows = np.nonzero(m.sum(1) > max(1, 3 * k))[0]
    # 'Family Link' = the lowest run of text rows
    br = [rows[-1]]
    for r in rows[::-1][1:]:
        if br[-1] - r <= max(2, 3 * k): br.append(r)
        else: break
    ft, fb = min(br), max(br); cfl = np.nonzero(m[ft:fb + 1].any(0))[0]
    flt, flb, flx0, flx1 = y0 + ft, y0 + fb, x0 + cfl.min(), x0 + cfl.max(); hh = fb - ft + 1
    # the old small word: white pixels in the box just above it, within its width
    sy0, sy1 = flt - int(hh * .9), flt - 1
    mm = white(f, sy0, sy1, flx0, flx1 + 1); ys, xs = np.nonzero(mm)
    return dict(flt=flt, flb=flb, flx0=flx0, flx1=flx1, gy0=sy0 + ys.min(), gy1=sy0 + ys.max(), gx0=flx0 + xs.min(), gx1=flx0 + xs.max())
G = geometry(); print('title', G)
VIS = {977: .35, 978: .7}
h_ = G['flb'] - G['flt'] + 1; lw_ = int(round(logo.shape[1] * h_ / logo.shape[0]))
LOGO = cv2.resize(logo, (lw_, h_), interpolation=cv2.INTER_AREA).astype(np.float32)
def title(f, i):
    vis = VIS.get(i, 1.)
    # 1) remove the old word and its soft shadow (only those pixels; never touch 'Family Link' below it)
    ph = int((G['gy1'] - G['gy0']) * .45 + 3 * k)
    by0, by1, bx0, bx1 = G['gy0'] - ph, min(G['gy1'] + ph, G['flt'] - max(2, int(3 * k))), G['gx0'] - ph, G['gx1'] + ph
    p = 10
    crop = f[by0 - p:by1 + p, bx0 - p:bx1 + p].copy(); mk = np.zeros(crop.shape[:2], np.uint8); mk[p:-p, p:-p] = 255
    f[by0 - p:by1 + p, bx0 - p:bx1 + p] = cv2.inpaint(crop, mk, 5, cv2.INPAINT_TELEA)
    # 2) the Google logo: exactly as tall as 'Family Link', centred over it, a small gap above
    lh, lw = LOGO.shape[:2]; cx = (G['flx0'] + G['flx1']) / 2
    ly0 = int(G['flt'] - .09 * h_) - lh; lx0 = int(round(cx - lw / 2))
    STYLE = E.os.environ.get('LOGO_STYLE', 'none')
    if STYLE in ('card', 'frost', 'tag', 'cardsoft'): ly0 -= int(h_ * .32 * .4) + max(3, int(8 * k))   # lift the logo so its card sits clear above 'Family Link'
    if STYLE != 'none':
        pad = int(h_ * .32); X0, Y0, X1, Y1 = lx0 - int(pad * .55), ly0 - int(pad * .4), lx0 + lw + int(pad * .55), min(ly0 + lh + int(pad * .4), G['flt'] - max(3, int(8 * k)))
        if STYLE == 'lockup':    # one white card behind both lines, 'Family Link' turned Google grey (the classic Google lockup)
            fx0, fx1 = G['flx0'], G['flx1']; pw_ = int(h_ * .45)
            CX0, CX1 = min(fx0, lx0) - pw_, max(fx1, lx0 + lw) + pw_; CY0, CY1 = ly0 - int(pw_ * .7), G['flb'] + int(pw_ * .7)
            w_, hh = CX1 - CX0, CY1 - CY0; card = rounded(w_, hh, h_ * .45)[..., None] * vis
            reg = f[CY0:CY1, CX0:CX1].astype(np.float32); f[CY0:CY1, CX0:CX1] = (reg * (1 - card) + 255 * card).astype(np.uint8)
            rgb, al = E.text_img('Family Link', 200, bold=True, colour=(60, 64, 67))
            ys_, xs_ = np.nonzero(al > .5); rgb, al = rgb[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1], al[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
            tw, th = fx1 - fx0 + 1, G['flb'] - G['flt'] + 1
            rgb = cv2.resize(rgb.astype(np.float32), (tw, th), interpolation=cv2.INTER_AREA); al = cv2.resize(al.astype(np.float32), (tw, th), interpolation=cv2.INTER_AREA)[..., None] * vis
            reg = f[G['flt']:G['flb'] + 1, fx0:fx1 + 1].astype(np.float32)
            f[G['flt']:G['flb'] + 1, fx0:fx1 + 1] = (reg * (1 - al) + rgb * al).astype(np.uint8)
        elif STYLE == 'band':    # a soft light band across the frame behind the title, fading out at the edges
            by0_, by1_ = ly0 - int(h_ * .5), G['flb'] + int(h_ * .5); yy = np.linspace(0, 1, by1_ - by0_)[:, None]
            xx = np.linspace(0, 1, W)[None, :]
            al = (np.sin(np.pi * yy) ** .6 * np.clip(np.sin(np.pi * xx) * 1.6, 0, 1) * .55)[..., None] * vis
            reg = f[by0_:by1_].astype(np.float32); f[by0_:by1_] = (reg * (1 - al) + 255 * al).astype(np.uint8)
        elif STYLE == 'blur':    # only the picture behind the title goes soft (no colour added), so the logo pops
            by0_, by1_, bx0_, bx1_ = ly0 - int(h_ * .6), G['flb'] + int(h_ * .6), G['flx0'] - int(h_ * .8), G['flx1'] + int(h_ * .8)
            reg = f[by0_:by1_, bx0_:bx1_].astype(np.float32); bl = cv2.GaussianBlur(reg, (0, 0), h_ * .2)
            ww, hh = bx1_ - bx0_, by1_ - by0_; e = int(h_ * .4); inner = np.zeros((hh, ww), np.float32); inner[e:-e, e:-e] = rounded(ww - 2 * e, hh - 2 * e, h_ * .4)
            mk = cv2.GaussianBlur(inner, (0, 0), h_ * .2)
            txt = cv2.dilate(white(f, by0_, by1_, bx0_, bx1_).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)   # keep 'Family Link' sharp
            mk = (mk * (1 - cv2.GaussianBlur(txt, (0, 0), 1.5)))[..., None] * vis
            f[by0_:by1_, bx0_:bx1_] = (reg * (1 - mk) + (bl * .85 + 255 * .15) * mk).astype(np.uint8)
        elif STYLE == 'frost':     # frosted glass: the picture behind is blurred and lightened
            w_, hh = X1 - X0, Y1 - Y0; mk = rounded(w_, hh, hh * .5)[..., None] * vis
            reg = f[Y0:Y1, X0:X1].astype(np.float32); bl = cv2.GaussianBlur(reg, (0, 0), h_ * .25) * .45 + 255 * .55
            f[Y0:Y1, X0:X1] = (reg * (1 - mk) + bl * mk).astype(np.uint8)
        elif STYLE == 'tag':     # a crisp white label with small rounded corners
            w_, hh = X1 - X0, Y1 - Y0; card = rounded(w_, hh, hh * .18)[..., None] * vis
            reg = f[Y0:Y1, X0:X1].astype(np.float32); f[Y0:Y1, X0:X1] = (reg * (1 - card) + 255 * card).astype(np.uint8)
        elif STYLE == 'cardsoft':  # the white card, slightly see-through, with soft edges
            w_, hh = X1 - X0, Y1 - Y0; card = cv2.GaussianBlur(rounded(w_, hh, hh * .5), (0, 0), max(1, h_ * .03))[..., None] * .82 * vis
            reg = f[Y0:Y1, X0:X1].astype(np.float32); f[Y0:Y1, X0:X1] = (reg * (1 - card) + 255 * card).astype(np.uint8)
        elif STYLE == 'card':      # a small white rounded card behind the logo
            w_, hh = X1 - X0, Y1 - Y0; card = rounded(w_, hh, hh * .5)[..., None] * .96 * vis
            reg = f[Y0:Y1, X0:X1].astype(np.float32); f[Y0:Y1, X0:X1] = (reg * (1 - card) + 255 * card).astype(np.uint8)
        elif STYLE == 'glow':    # a soft white glow behind the letters
            gp = int(h_ * .6); al = np.zeros((lh + 2 * gp, lw + 2 * gp), np.float32); al[gp:gp + lh, gp:gp + lw] = LOGO[..., 3] / 255
            al = np.clip(cv2.GaussianBlur(cv2.dilate(al, np.ones((int(h_ * .12) | 1,) * 2, np.uint8)), (0, 0), h_ * .18) * 1.6, 0, .9)[..., None] * vis
            reg = f[ly0 - gp:ly0 + lh + gp, lx0 - gp:lx0 + lw + gp].astype(np.float32)
            f[ly0 - gp:ly0 + lh + gp, lx0 - gp:lx0 + lw + gp] = (reg * (1 - al) + 255 * al).astype(np.uint8)
        elif STYLE == 'outline': # a thin white outline around each letter
            op = int(h_ * .1) + 2; al = np.zeros((lh + 2 * op, lw + 2 * op), np.float32); al[op:op + lh, op:op + lw] = LOGO[..., 3] / 255
            r_ = max(2, int(h_ * .075)) * 2 + 1; al = cv2.GaussianBlur(cv2.dilate(al, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r_, r_))), (0, 0), 1)[..., None] * vis
            reg = f[ly0 - op:ly0 + lh + op, lx0 - op:lx0 + lw + op].astype(np.float32)
            f[ly0 - op:ly0 + lh + op, lx0 - op:lx0 + lw + op] = (reg * (1 - al) + 255 * al).astype(np.uint8)
    a = LOGO[..., 3:] / 255 * vis
    reg = f[ly0:ly0 + lh, lx0:lx0 + lw].astype(np.float32)
    f[ly0:ly0 + lh, lx0:lx0 + lw] = (reg * (1 - a) + LOGO[..., :3] * a).astype(np.uint8)
    return f

E.W, E.H = 1080, 1920   # the steps() clip size only
scr_mask = None
def apps(f, i):
    global scr_mask
    lt = (i - APPS[0]) / 30; dur = (APPS[1] + 1 - APPS[0]) / 30
    fr = E.screen_grade(E.steps('apps', lt, dur))
    x0, y0, w, h = int(round(SX0)), int(round(SY0)), int(round(SW)), int(round(SH))
    fr = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    if scr_mask is None: scr_mask = rounded(w, h, 90 * k)[..., None]
    reg = f[y0:y0 + h, x0:x0 + w].astype(np.float32)
    f[y0:y0 + h, x0:x0 + w] = (fr * scr_mask + reg * (1 - scr_mask)).astype(np.uint8)
    return f

def main():
    rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    fs = int(W * .036); mg = int(W * .055); o = max(1, W // 540)
    ad = (f"drawtext=fontfile={FONT}:text='#Ad':fontsize={fs}:fontcolor=black@0.35:x=w-tw-{mg}+{o}:y=h*0.045+{o},"
          f"drawtext=fontfile={FONT}:text='#Ad':fontsize={fs}:fontcolor=white:x=w-tw-{mg}:y=h*0.045")
    crf = '16' if W >= 2000 else '20'
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                           '-i', src, '-map', '0:v', '-map', '1:a?', '-vf', ad, '-c:v', 'libx264', '-crf', crf, '-preset', 'veryfast',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', dst], stdin=subprocess.PIPE)
    sz = W * H * 3; i = 0
    while True:
        b = rd.stdout.read(sz)
        if len(b) < sz: break
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        if TITLE[0] <= i <= TITLE[1]: f = title(f, i)
        if APPS[0] <= i <= APPS[1]: f = apps(f, i)
        wr.stdin.write(f.tobytes()); i += 1
    wr.stdin.close(); wr.wait(); print('frames', i)


if __name__ == '__main__': main()
