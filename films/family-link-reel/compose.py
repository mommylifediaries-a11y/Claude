"""The user's re-cut, built from HER OWN video frames (2026-12-10).
Her frames are used as they are; only where her old text lines (and the floating phone / G logo she asked to remove)
sit, the pixels come from our clean rebuild. Then: Mummy ji's outfit calm, stickers, running captions, her audio.
Usage: CAPTIONS=1 STICKERS=1 GRADED=<graded video, same size as OUT> python compose.py <her video> <W> <H> <out.mp4>"""
import sys, subprocess, numpy as np, cv2
import edit as E

her_path, W, H, dst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
E.W, E.H = W, H
caption, stickers, tone = E.caption, E.stickers, E.tone_outfit
if E.os.environ.get("NO_OUTFIT") == "1": tone = lambda x: x   # the user asked once for a version with her mother's outfit exactly as filmed
FPS_HER = 25

def reader(p, vf=''):
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f'scale={W}:{H}' + vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
rh, rg = reader(her_path), reader(E.GRADED)
GB = {}
PREV = [None]
HOLD = {460}   # her frame 0:18.40: the last homework B-roll frame still carries her old title; repeat the frame before it
LAST = [None]
TF, TT = float(E.os.environ.get('TEST_FROM', -1)), float(E.os.environ.get('TEST_TO', 1e9))
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS_HER), '-i', '-',
                       '-i', her_path, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                       '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)
sz = W * H * 3; gi = -1
k = int(W * .01) * 2 + 1; ker = np.ones((k, k), np.uint8); sig = W * .006
i = 0; cov = []; errs = []
while True:
    b = rh.stdout.read(sz)
    if len(b) < sz: break
    her = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = i / FPS_HER; i += 1
    s = t if t < 2.8 else t + 2.76
    for a, c in E.REMOVE:
        if s >= a: s += c - a
    j = int(round(s * E.FPS))
    while gi < j + 2:
        gb = rg.stdout.read(sz)
        if len(gb) < sz: break
        gi += 1; GB[gi] = np.frombuffer(gb, np.uint8).reshape(H, W, 3)
    for kk in [kk for kk in GB if kk < j - 3]: del GB[kk]
    if not TF <= t <= TT: continue
    def clean(jj):   # our clean rebuild at graded frame jj: no captions, no stickers, no outfit change
        jj = max(min(jj, gi), min(GB)); ss = s + (jj - j) / E.FPS
        E.caption = lambda o, t: None; E.STICKERS = False; E.tone_outfit = lambda x: x; L_ = E.LOCKUPS; E.LOCKUPS = []
        r = E.frame(GB[jj].copy(), ss); E.caption, E.tone_outfit, E.LOCKUPS = caption, tone, L_; return r
    mine = clean(j)
    hf, mf = cv2.GaussianBlur(her.astype(np.float32), (0, 0), 1.5), cv2.GaussianBlur(mine.astype(np.float32), (0, 0), 1.5)
    d = np.abs(hf - mf).max(2); hl, ml = hf.mean(2), mf.mean(2)
    sh = cv2.cvtColor(her, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32); sm_ = cv2.cvtColor(mine, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
    # exact mask of her old text: draw the old text lines (and the old Google-G title) the way her video had them,
    # on a plain grey card, through the same transition, and see which pixels they touch
    def old_mask(ss):
        E.CAPTIONS = False
        c1 = np.full((H, W, 3), 128, np.float32); c0 = c1.copy()
        E.sub(c1, ss)
        for L in E.LOCKUPS: E.lockup(c1, ss, *L, newlogo=False)
        if E.WALL_T0 <= ss < E.WALL_T1:   # the floating phone on the wall she asked to remove, drawn exactly as it was
            k_ = E.easeOut(E.clamp((ss - E.WALL_T0) / .5)); ko_ = E.easeIn(E.clamp((ss - (E.WALL_T1 - .25)) / .25))
            body, a_ = E.wall_screen_img()
            E.place(c1, body, a_, W * .565, H * (.155 + .01 * (1 - k_)), sc=.97 + .03 * k_, vis=k_ * (1 - ko_), shadow=.3)
        E.CAPTIONS = True
        t1_ = E.transition(np.clip(c1, 0, 255).astype(np.uint8), ss).astype(np.float32); t0_ = E.transition(c0.astype(np.uint8), ss).astype(np.float32)
        m0 = (np.abs(t1_ - t0_).max(2) > 10).astype(np.uint8)
        if E.WALL_T1 - .15 <= ss < E.WALL_T1 + .2:   # the old phone leaving: catch its faint edges too, with a wider margin
            m0 |= cv2.dilate((np.abs(t1_ - t0_).max(2) > 3).astype(np.uint8), np.ones((k * 3, k * 3), np.uint8))
        return m0
    m0 = np.zeros((H, W), np.uint8)
    for off in range(-5, 3): m0 |= old_mask(s + off / E.FPS)   # her editor's timing can sit a frame or two off ours
    cov.append(m0.mean())
    m = cv2.GaussianBlur(cv2.dilate(m0, ker).astype(np.float32), (0, 0), sig)[..., None]
    # use our clean picture only where it lines up with hers (checked on a ring around the text);
    # in transition frames (blur, flash, zoom steps) it does not, so the text is filled from her own frame instead
    md = cv2.dilate(m0, ker); ring = (cv2.dilate(m0, np.ones((k * 4, k * 4), np.uint8)) > 0) & (md == 0)
    def ring_err(x):
        xf = cv2.GaussianBlur(x.astype(np.float32), (0, 0), 1.5); return float(np.abs(hf - xf).max(2)[ring].mean()) if ring.any() else 0.
    err = ring_err(mine)
    if err >= 6 and m0.any():   # her editor's frame timing can sit a frame off ours: pick the nearest matching frame
        for off in (-1, 1, -2, 2):
            cand = clean(j + off); e2 = ring_err(cand)
            if e2 < err: mine, err = cand, e2
    if E.WALL_T0 - .1 <= s < E.WALL_T1 + .2 and m0.any():
        # our footage runs at 30 frames a second, hers at 25: blend the two nearest of ours to her exact moment,
        # so the hair under the old phone moves smoothly with hers instead of stepping
        f_ = s * E.FPS; j0_ = int(np.floor(f_)); w_ = f_ - j0_
        cand = ((1 - w_) * clean(j0_).astype(np.float32) + w_ * clean(j0_ + 1).astype(np.float32) + .5).astype(np.uint8)
        e2 = ring_err(cand)
        if e2 <= err + .5: mine, err = cand, e2   # only where it lines up at least as well (never across a cut)
        # the old phone sits over Mummy ji's hair: line our frame up with hers to the pixel, so the hair never jumps
        ys_, xs_ = np.nonzero(cv2.dilate(m0, np.ones((k * 8, k * 8), np.uint8)))
        y0_, y1_, x0_, x1_ = ys_.min(), ys_.max() + 1, xs_.min(), xs_.max() + 1
        a_ = hf[y0_:y1_, x0_:x1_].mean(2); b_ = cv2.GaussianBlur(mine.astype(np.float32), (0, 0), 1.5)[y0_:y1_, x0_:x1_].mean(2)
        mk_ = md[y0_:y1_, x0_:x1_] > 0; a_ = np.where(mk_, b_, a_)
        win_ = cv2.createHanningWindow((x1_ - x0_, y1_ - y0_), cv2.CV_32F)
        (dx_, dy_), resp_ = cv2.phaseCorrelate(b_.astype(np.float32), a_.astype(np.float32), win_)
        if abs(dx_) < W * .02 and abs(dy_) < W * .02:
            cand = cv2.warpAffine(mine, np.float32([[1, 0, dx_], [0, 1, dy_]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
            e2 = ring_err(cand)
            if e2 < err: mine, err = cand, e2
    src_fill = mine   # the nearest lined-up frame of our clean rebuild
    if err >= 14 and PREV[0] is not None: src_fill = PREV[0]   # a cut frame nothing lines up with: carry the last clean fill
    PREV[0] = src_fill
    errs.append(err)
    comp = (her * (1 - m) + src_fill * m).astype(np.uint8)
    if E.CT[10] + .04 <= s < 44.6 - .04: comp = clean(j)   # the user (2026-12-11): the 'block apps' phone part redrawn whole, with the Candy Crush recording
    E.TONE_T = t; comp = tone(comp)
    out = comp.astype(np.float32)
    if E.os.environ.get('STICKERS') == '1': E.STICKERS = True; stickers(out, s, comp)
    caption(out, s)
    for t0_, t1_, sm_l, bg_l, x_, y_, ic_ in E.LOCKUPS: E.lockup(out, s, t0_, t1_, sm_l, bg_l, x_, y_, ic_)   # the title drawn whole on top: Family Link logo + 'Family Link' (the user, 2026-12-11)
    fr_ = np.clip(out, 0, 255).astype(np.uint8)
    if (i - 1) in HOLD and LAST[0] is not None: fr_ = LAST[0]
    LAST[0] = fr_
    wr.stdin.write(fr_.tobytes())
    if i % 125 == 0: print(f'{t:.0f}s', flush=True)
wr.stdin.close(); wr.wait(); print('wrote', dst, 'max patch share %.3f, frames over 3%%: %d' % (max(cov), sum(c > .03 for c in cov)), 'frames filled from her own frame: %d' % sum(e >= 14 for e in errs))
