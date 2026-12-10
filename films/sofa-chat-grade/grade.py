"""Scene-by-scene natural colour grade for the user's 4K sofa-chat reel.
Source: the user's Google Drive video (2160x3840, 30 fps, 60.2 s) -> SRC below.
Every scene is matched to the wide sofa shots (white balance, brightness), never darkened,
highlights get a soft roll-off so the wall paintings never wash out, then one light shared look.
Usage:  python grade.py analyse | luts | preview | final
"""
import os, sys, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('SRC', '/tmp/claude-0/s/069041852599/scratchpad/dl/video.mov')
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
FPS = 30
CUTS = [0, 159, 349, 423, 489, 696, 774, 873, 1045, 1131, 1266, 1431, 1483, 1653, 1806]   # scene start frames
REF = [1, 4, 6, 8]                       # wide sofa shots = the look every scene is matched to
WB_STRENGTH = {11: .7, 14: .6}           # B-roll and the last (different room): match only partly
KNEE, WHITE = .80, .955                  # highlight roll-off: 1.0 lands at 0.955, nothing clips

def lum(x): return .2126 * x[..., 0] + .7152 * x[..., 1] + .0722 * x[..., 2]

def frames(scene, n=5, w=270, h=480):
    a, b = CUTS[scene - 1] / FPS, CUTS[scene] / FPS; out = []
    for t in np.linspace(a + .15, b - .15, n):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', SRC, '-frames:v', '1', '-vf', f'scale={w}:{h}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        out.append(np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32) / 255)
    return np.stack(out)

def stats(f):
    Y = lum(f); mx, mn = f.max(-1), f.min(-1); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    mid = (Y > .25) & (Y < .75); rgb = np.array([f[..., k][mid].mean() for k in range(3)])
    return dict(Y=float(Y.mean()), p2=float(np.percentile(Y, 2)), p98=float(np.percentile(Y, 98)), sat=float(sat.mean()), rgb=rgb.tolist())

# ---------- the grade (same function makes the LUT and the check) ----------
def shoulder(x):
    c = (WHITE - KNEE) / (1 - KNEE); k = 1.0
    for _ in range(40):   # solve so that 1.0 -> WHITE
        y = c * (1 - np.exp(-1 / c)) if False else None
        break
    s = 1 - KNEE; a = s * 1.6   # softness
    top = KNEE + (WHITE - KNEE) * (1 - np.exp(-(x - KNEE) / a)) / (1 - np.exp(-s / a))
    return np.where(x > KNEE, top, x)

def scurve(x, amt=.08):
    x = np.clip(x, 0, 1); return x + amt * ((3 * x * x - 2 * x ** 3) - x)

def apply(rgb, p):
    x = np.clip(rgb, 0, 1)
    g = np.array([np.exp(p['wb']), np.exp(-p.get('tint', 0)), np.exp(-p['wb'])]); g /= lum(g[None])[0]
    lin = x ** 2.2 * g; x = np.clip(lin, 0, None) ** (1 / 2.2)          # white balance in linear light
    if p.get('wwb') or p.get('wtint'):                                                       # wall-only colour: bright, colourless pixels
        Yw = lum(np.clip(x, 0, 1))[..., None]; c = (x.max(-1) - x.min(-1))[..., None]          # (the wall, white cardigan) move to cream;
        k = np.clip((Yw - .5) / .2, 0, 1) ** 2 * np.clip(1 - c / .25, 0, 1)                   # skin, hair and clothes are left alone
        gw = np.array([np.exp(p.get('wwb', 0)), np.exp(-p.get('wtint', 0)), np.exp(-p.get('wwb', 0))]); gw /= lum(gw[None])[0]
        x = x * (1 + k * (gw - 1))
    x = np.clip((x - p['bp']) / (1 - p['bp']), 0, None)                                     # black point (only hazy shots)
    xc = np.clip(x, 0, 1)                                                                    # mid-tone lift per channel: skin keeps its colour,
    bump = xc * (1 - xc) ** 1.4 / .1858                                                      # peaks at ~0.42, almost nothing on shine/highlights
    x = xc + p['lift'] * bump                                                                # and blacks stay put
    if p.get('flift'):                                                                       # face-only lift: skin tones (0.12-0.68) rise,
        Yf = np.maximum(lum(x)[..., None], 1e-4); t = np.clip((Yf - .12) / .56, 0, 1)       # the bright wall above 0.68 does not move;
        x = x * (Yf + p['flift'] * np.sin(np.pi * t) ** 2) / Yf                              # same ratio on R, G, B keeps the skin colour
    Y = lum(x)[..., None]; x = Y + (x - Y) * p['sat']                                        # saturation
    if any(p.get(k) for k in ('skY', 'skW', 'skS', 'shine')):                              # skin-only touch: warm hues of skin saturation;
        xc = np.clip(x, 0, 1); mx, mn = xc.max(-1), xc.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-4)   # wall (too pale), dupatta (too vivid),
        hue = (xc[..., 1] - xc[..., 2]) / np.maximum(xc[..., 0] - xc[..., 2], 1e-4)        # sofa and top (not warm) are left alone
        Ys = lum(xc)
        k = ((xc[..., 0] > xc[..., 1]) & (xc[..., 1] > xc[..., 2])) * np.clip((sat - .2) / .08, 0, 1) * np.clip((.68 - sat) / .08, 0, 1) \
            * np.clip(1 - np.abs(hue - .45) / .35, 0, 1) * np.clip((Ys - .12) / .1, 0, 1)
        k = k[..., None]; Y = lum(x)[..., None]
        if p.get('shine'):                                                                   # soften shine: bright skin pulled down
            hi = np.clip((Y - .62) / .3, 0, 1); Y2 = Y - p['shine'] * hi ** 2 * (Y - .62); x = x * (1 + k * (Y2 / np.maximum(Y, 1e-4) - 1)); Y = lum(x)[..., None]
        if p.get('skS'): x = x + k * (x - Y) * (p['skS'] - 1)
        if p.get('skW'): x = x * (1 + k * np.array([p['skW'], 0, -p['skW']]))
        if p.get('skY'): x = x * (1 + k * p['skY'])
    x = scurve(x)                                                                            # gentle cinematic contrast
    x = shoulder(x)                                                                          # protect highlights (paintings, white table)
    return np.clip(x, 0, 1)

def solve(scene_frames, st, ref):
    def rbn(c): return (c[0] - c[2]) / (sum(c) / 3)          # warmth, independent of brightness
    Y0 = lum(scene_frames); M = (Y0 > .2) & (Y0 < .8)          # judge warmth and colour on the same pixels before and after
    def rb(f): return rbn([f[..., k][M].mean() for k in range(3)])
    def satm(f): mx, mn = f.max(-1)[M], f.min(-1)[M]; return ((mx - mn) / np.maximum(mx, 1e-6)).mean()
    p = dict(gains=[1, 1, 1], bp=0.0, sat=1.0, lift=0.0, wb=0.0)
    ref_rb = rbn(ref['rgb']); src_rb = rb(scene_frames); src_sat = satm(scene_frames)
    tY = st['Y'] + max(0, .6 * (ref['Y'] - st['Y']))     # 60 % of the way to the wide shots: brighter, never flat or shiny
    def gains(t): g = np.array([np.exp(t), 1.0, np.exp(-t)]); return (g / lum(g[None])[0]).tolist()
    def bisect(key, lo, hi, f, tgt, n=14, rising=True):
        for _ in range(n):
            p[key] = (lo + hi) / 2
            if (f(apply(scene_frames, p)) > tgt) == rising: hi = p[key]
            else: lo = p[key]
    for _ in range(2):
        bisect('lift', -.1, .35, lambda g: lum(g).mean(), tY)                        # 1. brightness
        cap = WB_STRENGTH.get(st['scene'], .8); tgt = src_rb + cap * (ref_rb - src_rb)
        bisect('wb', -.4, .4, rb, tgt); p['gains'] = gains(p['wb'])                   # 2. warmth (after brightening)
        bisect('sat', .9, 1.2, satm, src_sat)                                         # 3. keep the scene's own colour strength (skin never redder, never paler)
    p['gains'] = gains(p['wb'])
    return p

def cube(p, path, n=33):
    r = np.linspace(0, 1, n); b, g, rr = np.meshgrid(r, r, r, indexing='ij')
    grid = np.stack([rr, g, b], -1).reshape(-1, 3); out = apply(grid, p)
    with open(path, 'w') as f:
        f.write(f'LUT_3D_SIZE {n}\n'); f.writelines(f'{a:.6f} {b_:.6f} {c:.6f}\n' for a, b_, c in out)

def analyse():
    fr = {s: frames(s) for s in range(1, len(CUTS))}
    st = {s: dict(stats(fr[s]), scene=s) for s in fr}
    refF = np.concatenate([fr[s] for s in REF]); ref = stats(refF)
    params = {}
    for s in fr:
        params[s] = solve(fr[s], st[s], ref); g = apply(fr[s], params[s]); after = stats(g)
        Y0 = lum(fr[s]); M = (Y0 > .2) & (Y0 < .8); after['rgb'] = [g[..., k][M].mean() for k in range(3)]; st[s]['rgb'] = [fr[s][..., k][M].mean() for k in range(3)]
        print(f"scene {s:2d}  Y {st[s]['Y']*100:4.1f}->{after['Y']*100:4.1f}  p98 {st[s]['p98']*100:4.1f}->{after['p98']*100:4.1f}"
              f"  p2 {st[s]['p2']*100:4.1f}->{after['p2']*100:4.1f}  sat {st[s]['sat']*100:4.1f}->{after['sat']*100:4.1f}"
              f"  warm {(st[s]['rgb'][0]-st[s]['rgb'][2])/np.mean(st[s]['rgb'])*100:5.1f}->{(after['rgb'][0]-after['rgb'][2])/np.mean(after['rgb'])*100:5.1f} (ref {(ref['rgb'][0]-ref['rgb'][2])/np.mean(ref['rgb'])*100:4.1f})  lift {params[s]['lift']:.3f} wb {params[s]['wb']:.2f}")
    json.dump(params, open(os.path.join(HERE, 'params.json'), 'w'), indent=1)
    return fr, params

def luts():
    params = json.load(open(os.path.join(HERE, 'params.json')))
    os.makedirs(os.path.join(HERE, 'luts'), exist_ok=True)
    for s, p in params.items(): cube(p, os.path.join(HERE, 'luts', f'scene{int(s):02d}.cube'))

def render(kind):
    w, h, enc = (540, 960, ['-c:v', 'libx264', '-crf', '24', '-preset', 'fast']) if kind == 'low' else \
                (1080, 1920, ['-c:v', 'libx264', '-crf', '20', '-preset', 'medium']) if kind == 'preview' else \
                (2160, 3840, ['-c:v', 'libx265', '-crf', '20', '-preset', 'medium', '-tag:v', 'hvc1', '-x265-params', 'log-level=error'])
    parts = []
    for s in range(1, len(CUTS)):
        a, b = CUTS[s - 1], CUTS[s]; seek = max(0, a / FPS - 2); o = os.path.join(OUT, f'{kind}_{s:02d}.mkv'); parts.append(o)
        vf = (f"trim=start_frame={a - round(seek * FPS)}:end_frame={b - round(seek * FPS)},setpts=PTS-STARTPTS,"
              f"format=rgb48le,lut3d=file={HERE}/luts/scene{s:02d}.cube:interp=tetrahedral,scale={w}:{h}:flags=lanczos,format=yuv420p")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{seek:.3f}', '-i', SRC, '-an', '-vf', vf, *enc,
                        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-r', str(FPS), o], check=True)
        print('scene', s, 'done', flush=True)
    lst = os.path.join(OUT, f'{kind}.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    name = os.path.join(HERE, 'sofa-chat-graded.mp4' if kind == 'final' else f'out/{kind}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', SRC, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'copy', '-movflags', '+faststart', name], check=True)
    print('wrote', name)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'analyse': analyse()
    elif cmd == 'luts': luts()
    else: render(cmd)
