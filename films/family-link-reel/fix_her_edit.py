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
    g = np.argmax(np.diff(rows)); top, bot = rows[:g + 1], rows[g + 1:]
    cfl = np.nonzero(m[bot[0]:bot[-1] + 1].any(0))[0]; cg = np.nonzero(m[top[0]:top[-1] + 1].any(0))[0]
    return dict(flt=y0 + bot[0], flb=y0 + bot[-1], flx0=x0 + cfl.min(), flx1=x0 + cfl.max(),
                gy0=y0 + top[0], gy1=y0 + top[-1], gx0=x0 + cg.min(), gx1=x0 + cg.max())
G = geometry(); print('title', G)
VIS = {977: .35, 978: .7}
h_ = G['flb'] - G['flt'] + 1; lw_ = int(round(logo.shape[1] * h_ / logo.shape[0]))
LOGO = cv2.resize(logo, (lw_, h_), interpolation=cv2.INTER_AREA).astype(np.float32)
def title(f, i):
    vis = VIS.get(i, 1.)
    # 1) remove the old word and its soft shadow
    ph = int((G['gy1'] - G['gy0']) * .7 + 6 * k)
    by0, by1, bx0, bx1 = G['gy0'] - ph, G['gy1'] + ph, G['gx0'] - ph, G['gx1'] + ph
    crop = f[by0 - 8:by1 + 8, bx0 - 8:bx1 + 8].copy(); mk = np.zeros(crop.shape[:2], np.uint8); mk[8:-8, 8:-8] = 255
    f[by0 - 8:by1 + 8, bx0 - 8:bx1 + 8] = cv2.inpaint(crop, mk, 5, cv2.INPAINT_TELEA)
    # 2) the Google logo: exactly as tall as 'Family Link', centred over it, a small gap above
    lh, lw = LOGO.shape[:2]; cx = (G['flx0'] + G['flx1']) / 2
    ly0 = int(G['flt'] - .09 * h_) - lh; lx0 = int(round(cx - lw / 2))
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
