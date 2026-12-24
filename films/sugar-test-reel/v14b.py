"""v14, part 2 (16.26-29.78 s), her picks from the reference board (22 Dec): 6, 13, 14 (10 dropped: no Riya photos).
  20.36  'She's lost 25 kgs in 4 months': her weight meter (unchanged)
  23.60  'literally with SugarFit': the wall behind turns purple and the 3D logo lands (14, as at 0:08)
  24.60  light leak over the cut to Gagan
  25.80  'Batao, ek hum hain': three app icons pop up at the bottom in front of him (13, R24)
  27.85  'jinka Monday ka diet plan': Calendar and Notes app icons pop beside his head (6, R21);
         'Monday tak nahi pahunchta': the calendar's Monday keeps flipping to the next Monday
Real speech times from faster-whisper (see caps12)."""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import edit, caps12, caps13, v9fx, v14a, v14m, riya
from gfx import W, H, paste, project, clamp, easeOut, easeIn, backOut
from themefx import rgba, behind, lift
from v14a import cached, grid_panel, logo_top, leak, MID, INK

FPS = 30
import v14g
EM = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def F(n, k='Inter.ttf'): return ImageFont.truetype('fonts/' + k, n)

# ---------- 14: purple wall + logo only while 'SugarFit' is said ----------
WALL = (23.55, 24.60)   # her notes (22 Dec): SugarFit a little longer, not over Gagan's shot, and no logo animation
def purple_wall(o, t, P, base, t0=WALL[0], t1=WALL[1]):
    if not t0 <= t < t1: return
    k = 1
    def draw(L):
        prgb, pa = rgba(grid_panel()); ph = pa.shape[0]
        fade = np.clip((ph - np.arange(ph)) / (ph * .25), 0, 1)[:, None]
        drop = wall_drop(t, ph)
        y0 = max(0, drop); s0 = y0 - drop
        if s0 < ph:
            hh = ph - s0; A = (pa[s0:] * fade[s0:])[..., None] * k
            L[y0:y0 + hh] = L[y0:y0 + hh] * (1 - A) + prgb[s0:] * A
    behind(o, base, P, draw)

def wall_drop(t, ph):   # her check (22 Dec): the wall comes in the same way as in part 1 (drops from the top); it leaves with the cut
    return int(-ph * (1 - easeOut(clamp((t - WALL[0]) / .3))))
_LOGO = {}
def logo_still(o, t):
    """her note: the SugarFit logo just appears with the wall, no spin or opening; it leaves with the cut to Gagan"""
    if not WALL[0] <= t < WALL[1]: return
    if not _LOGO:
        k = np.zeros((H, W, 3), np.float32); w = np.full((H, W, 3), 255, np.float32)
        logo_top(k, 10.0, 8.0, 20.0); logo_top(w, 10.0, 8.0, 20.0)          # the landed, settled logo
        a = np.clip(1 - (w - k).mean(2, keepdims=True) / 255, 0, 1); _LOGO['c'] = np.where(a > 1e-3, k / np.maximum(a, 1e-3), 0); _LOGO['a'] = a
    a = _LOGO['a'] * clamp((t - WALL[0]) / .08); c = _LOGO['c']   # her note: no purple wall here, no animation - SugarFit simply on the picture
    o[:] = o * (1 - a) + c * a

# ---------- app icons ----------
def emoji(ch, size):
    im = Image.new('RGBA', (160, 160)); ImageDraw.Draw(im).text((80, 80), ch, font=ImageFont.truetype(EM, 109), embedded_color=True, anchor='mm')
    return im.resize((size, size), Image.LANCZOS)
def tile(s=200):
    c = Image.new('RGBA', (s, s)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, s - 1, s - 1), int(s * .23), fill=(255, 255, 255, 255)); return c, d
def bottom_icon(i):
    e, lab = [('🍕', 'Pizza'), ('📺', 'Series'), ('⏰', 'Snooze')][i]
    def mk():
        c, d = tile(200); c.alpha_composite(emoji(e, 124), (38, 38))
        t = Image.new('RGBA', (240, 280)); t.alpha_composite(c, (20, 0))
        ImageDraw.Draw(t).text((120, 248), lab, font=F(38), fill=(255, 255, 255, 255), anchor='mm')
        return lift(*rgba(t), blur=14, op=.45, dy=8)
    return cached(('bi', i), mk)
def cal_icon(day):
    def mk():
        c, d = tile(230)
        d.text((115, 46), 'MONDAY', font=F(30), fill=MID[::-1] if False else (150, 110, 235), anchor='mm')
        d.text((115, 138), str(day), font=F(118), fill=(30, 26, 40), anchor='mm')
        return lift(*rgba(c), blur=16, op=.4, dy=9)
    return cached(('cal', day), mk)
def notes_icon():
    def mk():
        c, d = tile(230); s = 230
        d.rounded_rectangle((0, 0, s - 1, s * .25), 53, fill=(206, 186, 255)); d.rectangle((0, s * .15, s - 1, s * .25), fill=(206, 186, 255))
        d.text((s / 2, s * .45), 'Diet plan', font=F(36), fill=(30, 26, 40), anchor='mm')
        for k in range(3): d.line((s * .18, s * (.62 + k * .11), s * .82, s * (.62 + k * .11)), fill=(220, 214, 232), width=6)
        return lift(*rgba(c), blur=16, op=.4, dy=9)
    return cached('notes', mk)

def pop(o, rgb, a, cx, cy, t, t0, t1, rz=0, lift_from=60):
    if not t0 <= t < t1: return
    k = clamp((t - t0) / .4); ko = easeIn(clamp((t - (t1 - .22)) / .22))
    sc = .2 + .8 * backOut(k, 2.0); sc *= 1 - .3 * ko
    M = project(a.shape[1], a.shape[0], cx, cy + lift_from * (1 - easeOut(k)) + 30 * ko, rz=rz * easeOut(k), sc=sc + 1e-3)
    paste(o, rgb, a, M, clamp(k * 4) * (1 - ko))

BOT = (25.80, 27.40)   # 'Batao, ek hum hain' 25.76-27.26
def bottom_icons(o, t):
    for i in range(3):
        rgb, a = bottom_icon(i); pop(o, rgb, a, W * (.25 + .25 * i), H * .565, t, BOT[0] + .14 * i, BOT[1])
MON = (27.85, 29.98)   # 'jinka Monday ka diet plan' 27.66-28.82, 'Monday tak nahi pahunchta' 28.82-29.78
FLIPS = [28.95, 29.2, 29.45]
def side_icons(o, t):
    day = 6 + 7 * sum(t >= f for f in FLIPS)
    rgb, a = cal_icon(day); pop(o, rgb, a, W * .145, H * .215, t, MON[0], MON[1], rz=8, lift_from=-40)
    rgb, a = notes_icon(); pop(o, rgb, a, W * .15, H * .355, t, 28.38, MON[1], rz=-6, lift_from=-40)   # stacked on the left: he leans right

LEAKS = {}
SER = 24.60   # her note: an impact on 'Seriously?' - a white flash on the cut and a snap punch-in on Gagan, held through the word
def seriously(img, t):
    u = t - SER
    if not 0 <= u < .9: return img
    z = 1 + .16 * easeOut(clamp(u / .1)) - .16 * easeOut(clamp((u - .55) / .35))
    cx, cy = W * .43, H * .30
    M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def flash(out, t):
    u = t - SER
    if 0 <= u < .2: out[:] = np.clip(out.astype(np.float32) + 255 * .75 * (1 - u / .2) ** 2, 0, 255).astype(np.uint8)
def frame(img, t):
    img = seriously(riya.split_video(edit.push(img, t), t), t); base = img   # her note (23 Dec): Riya's photos
    o = img.astype(np.float32); P = edit.person_mask
    riya.panel(o, t, base); logo_still(o, t); v14g.kg_counter(o, t, base, riya.mask(t))   # her pick (23 Dec): 25 KG counter on the wall
    v14m.diet_card(o, t, base)   # her note: a diet-plan card in the theme (was notes2); theme colours, in from the edge (was v14m.notes); her pick (22 Dec): 3D sticky notes for the Monday line, Fri/Sat/Sun ticked, Monday falls
    if not WALL[0] <= t < WALL[1]: caps13.draw(o, t)   # her note: SugarFit at the top only
    out = np.clip(o, 0, 255).astype(np.uint8)
    for c, cor in LEAKS.items(): out = leak(out, t - c, cor)
    out = edit.cam_transition(edit.transition(out, t), t, base)   # her note (23 Dec): every scene change has its transition (they were never applied in v14)
    flash(out, t)
    return out

SFX = [('page', 19.55, .3), ('whoosh-short', 20.36, .3), ('coin', 21.22, .4),   # her pick (23 Dec): the 25 KG counter rolls up and lands
       ('pop', 23.58, .3), ('whoosh-short', 24.42, .3), ('impact-bass-1', 24.60, .55),
       ('pop', 27.62, .25),   # (her note 24 Dec: the two pops on Fri/Sat sounded odd - out)
       ]   # (her note 24 Dec: no sound between 'Monday tak nahi pahunchta' and 'But Gagan' - paper-fast 28.95 and whoosh-quick 29.25 out)   # the diet card: in, Fri, Sat, comes loose, falls

def render(a, b, dst):
    vid = 'out/v14b-video.mp4'
    rd = edit.src_frames('raw/couple-1080p.mp4', a)
    wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    for i in range(int(round((b - a) * FPS))):
        fr = rd.stdout.read(W * H * 3)
        if len(fr) < W * H * 3: break
        wr.stdin.write(frame(np.frombuffer(fr, np.uint8).reshape(H, W, 3).copy(), a + i / FPS).tobytes())
        if i % 60 == 0: print(f'{a + i / FPS:.1f}s', flush=True)
    wr.stdin.close(); wr.wait(); rd.kill()
    v14a.SFX = SFX; v14a.mix_audio(a, b, vid, dst)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        rd = None; outs = []
        for t in map(float, sys.argv[2:]):
            p = edit.src_frames('raw/couple-1080p.mp4', t); fr = np.frombuffer(p.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3).copy(); p.kill()
            outs.append(cv2.resize(frame(fr, t), (360, 640)))
        cv2.imwrite('/tmp/claude-0/s/877951032138/scratchpad/v14b.jpg', np.hstack(outs))
    else:
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
