"""The user's re-cut, built from HER OWN video frames (2026-12-10).
Her frames are used as they are; only where her old text lines (and the floating phone / G logo she asked to remove)
sit, the pixels come from our clean rebuild. Then: Mummy ji's outfit calm, stickers, running captions, her audio.
Usage: CAPTIONS=1 STICKERS=1 GRADED=<graded video, same size as OUT> python compose.py <her video> <W> <H> <out.mp4>"""
import sys, subprocess, numpy as np, cv2
import edit as E

her_path, W, H, dst = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
E.W, E.H = W, H
caption, stickers, tone = E.caption, E.stickers, E.tone_outfit
FPS_HER = 25

def reader(p, vf=''):
    return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f'scale={W}:{H}' + vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
rh, rg = reader(her_path), reader(E.GRADED)
wr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS_HER), '-i', '-',
                       '-i', her_path, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                       '-c:a', 'copy', '-shortest', dst], stdin=subprocess.PIPE)
sz = W * H * 3; gi = -1; g = None
k = int(W * .006) * 2 + 1; ker = np.ones((k, k), np.uint8); sig = W * .006
i = 0; cov = []; errs = []
while True:
    b = rh.stdout.read(sz)
    if len(b) < sz: break
    her = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = i / FPS_HER; i += 1
    s = t if t < 2.8 else t + 2.76
    for a, c in E.REMOVE:
        if s >= a: s += c - a
    j = int(round(s * E.FPS))
    while gi < j:
        gb = rg.stdout.read(sz)
        if len(gb) < sz: break
        g = np.frombuffer(gb, np.uint8).reshape(H, W, 3); gi += 1
    # our clean rebuild: no captions, no stickers, no outfit change
    E.caption = lambda o, t: None; E.STICKERS = False; E.tone_outfit = lambda x: x
    mine = E.frame(g.copy(), s)
    E.caption, E.tone_outfit = caption, tone
    hf, mf = cv2.GaussianBlur(her.astype(np.float32), (0, 0), 1.5), cv2.GaussianBlur(mine.astype(np.float32), (0, 0), 1.5)
    d = np.abs(hf - mf).max(2); hl, ml = hf.mean(2), mf.mean(2)
    sh = cv2.cvtColor(her, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32); sm_ = cv2.cvtColor(mine, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
    # exact mask of her old text: draw the old text lines (and the old Google-G title) the way her video had them,
    # on a plain grey card, through the same transition, and see which pixels they touch
    E.CAPTIONS = False
    c1 = np.full((H, W, 3), 128, np.float32); c0 = c1.copy()
    E.sub(c1, s)
    for L in E.LOCKUPS: E.lockup(c1, s, *L)
    E.CAPTIONS = True
    t1_ = E.transition(np.clip(c1, 0, 255).astype(np.uint8), s).astype(np.float32); t0_ = E.transition(c0.astype(np.uint8), s).astype(np.float32)
    m0 = (np.abs(t1_ - t0_).max(2) > 2).astype(np.uint8)
    if 31.5 <= t <= 35.6:   # the floating phone she asked to remove (top of the frame only)
        ph = (((d > 45) & (hl > ml + 35)) | (d > 90)).astype(np.uint8); box = np.zeros_like(ph)
        box[:int(H * .3), int(W * .4):int(W * .72)] = 1; m0 |= ph & box          # only where the phone itself was
        g = ((d > 25) & (sh > sm_ + 60)).astype(np.uint8); g[:int(H * .6)] = 0; g[int(H * .86):] = 0; m0 |= g   # the coloured G
    cov.append(m0.mean())
    m = cv2.GaussianBlur(cv2.dilate(m0, ker).astype(np.float32), (0, 0), sig)[..., None]
    # use our clean picture only where it lines up with hers (checked on a ring around the text);
    # in transition frames (blur, flash, zoom steps) it does not, so the text is filled from her own frame instead
    md = cv2.dilate(m0, ker); ring = (cv2.dilate(m0, np.ones((k * 4, k * 4), np.uint8)) > 0) & (md == 0)
    err = float(d[ring].mean()) if ring.any() else 0.
    src_fill = mine if err < 8 else cv2.inpaint(her, md, 7, cv2.INPAINT_TELEA)
    errs.append(err)
    comp = (her * (1 - m) + src_fill * m).astype(np.uint8)
    comp = tone(comp)
    out = comp.astype(np.float32)
    if E.os.environ.get('STICKERS') == '1': E.STICKERS = True; stickers(out, s, comp)
    caption(out, s)
    wr.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
    if i % 125 == 0: print(f'{t:.0f}s', flush=True)
wr.stdin.close(); wr.wait(); print('wrote', dst, 'max patch share %.3f, frames over 3%%: %d' % (max(cov), sum(c > .03 for c in cov)), 'frames filled from her own frame: %d' % sum(e >= 8 for e in errs))
