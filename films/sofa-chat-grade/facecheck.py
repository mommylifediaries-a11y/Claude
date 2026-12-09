"""Face check: for every scene, find the faces and measure what the grade does to them.
exposure change in stops (linear light), face brightness, shine (skin pixels above 85 %), skin saturation."""
import os, sys, json, importlib.util, numpy as np, cv2
import grade as G
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
versions = [('new', G, json.load(open(os.path.join(G.HERE, 'params.json'))))]
if len(sys.argv) > 2: versions.insert(0, ('old', load(sys.argv[1], 'gold'), json.load(open(sys.argv[2]))))
det = [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in ['haarcascade_frontalface_default.xml', 'haarcascade_profileface.xml']]
def faces(img):
    g = cv2.cvtColor((img * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); out = []
    for d in det:
        for flip in [False, True]:
            gg = g[:, ::-1] if flip else g
            for (x, y, w, h) in d.detectMultiScale(gg, 1.1, 6, minSize=(90, 90)):
                if flip: x = g.shape[1] - x - w
                out.append((x, y, w, h))
    keep = []
    for b in sorted(out, key=lambda b: -b[2] * b[3]):
        if all(abs(b[0] - k[0]) > k[2] * .5 or abs(b[1] - k[1]) > k[3] * .5 for k in keep): keep.append(b)
    return keep[:2]
def skin(img, b):
    x, y, w, h = b; c = img[y + int(h * .2):y + int(h * .85), x + int(w * .2):x + int(w * .8)].reshape(-1, 3)
    Y = G.lum(c); return c[(Y > .12) & (c[:, 0] > c[:, 2])]   # skin-ish pixels, no eyes/hair
def lin(v): return np.clip(v, 0, 1) ** 2.2
res = {}
for s in range(1, len(G.CUTS)):
    fr = G.frames(s, n=4, w=1080, h=1920); row = {}
    px0 = []; pxs = {v[0]: [] for v in versions}
    for f in fr:
        bs = faces(f)
        if not bs: continue
        outs = {name: mod.apply(f, {**P[str(s)]} if str(s) in P else P[s]) for name, mod, P in versions}
        for b in bs:
            px0.append(skin(f, b))
            for name in outs: pxs[name].append(skin(outs[name], b))
    if not px0: print(f'scene {s:2d}: no face found'); continue
    a0 = np.concatenate(px0); Y0 = G.lum(a0)
    line = f'scene {s:2d}  face {Y0.mean()*100:4.1f}'
    for name in pxs:
        a = np.concatenate(pxs[name]); Y = G.lum(a)
        stops = np.log2(lin(Y).mean() / lin(Y0).mean())
        sat0 = ((a0.max(1) - a0.min(1)) / a0.max(1)).mean(); sat = ((a.max(1) - a.min(1)) / np.maximum(a.max(1), 1e-6)).mean()
        line += f' | {name}: face {Y.mean()*100:4.1f} ({stops:+.2f} stop)  shine {(Y0>.85).mean()*100:3.1f}%->{(Y>.85).mean()*100:3.1f}%  skin sat {sat0*100:3.0f}->{sat*100:3.0f}'
    print(line, flush=True)
