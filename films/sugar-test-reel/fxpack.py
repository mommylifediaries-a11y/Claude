"""Her chosen effects from @vibha.in.progress's pack (vendor/claude-video-effects, PolyForm Noncommercial: this is a sample reel).
Runs the pack's own effect code on our frames; the person mask is our U2-Net one and the face comes from the pack's YuNet model."""
import importlib.util, os, numpy as np, cv2
from PIL import Image
from gfx import W, H
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vendor', 'claude-video-effects')
_s = importlib.util.spec_from_file_location('vfx', os.path.join(ROOT, 'scripts', 'fx.py')); vfx = importlib.util.module_from_spec(_s); _s.loader.exec_module(vfx)

PLAN = [
    {'fx': 'reel-frame', 'start': 10.34, 'end': 12.05, 'text': '@sugarfit'},                       # "seen it on Insta too"
    {'fx': 'lean-in', 'start': 24.50, 'end': 25.35, 'zoom': '1.3'},                                # "Seriously?"
    {'fx': 'headline-wall', 'start': 38.40, 'end': 43.62, 'count': '4', 'handle': '@timesnetwork', 'total': 'AWARDED', 'label': 'HealthVerse 2026',
     'text': 'Times Network HealthVerse Awards::2026|1 lakh+ lives changed::SugarFit|Best in health tech::Awarded|Home metabolic tests::SugarFit'},
    {'fx': 'broll-split', 'start': 43.68, 'end': 47.34, 'text': 'JP Nadda ji', 'img': 'raw/award-photo-x4.jpg'},
    {'fx': 'reject-stamp', 'start': 50.62, 'end': 51.03, 'text': 'NO!', 'y': '0.15'},                           # "Oh no!" (PDF chart)
    {'fx': 'apple-toggles', 'start': 64.80, 'end': 69.80, 'text': 'Office|Home|Udvir', 'ticks': '0.14|0.75|1.01', 'zoom': '1.0', 'overlap': '-0.35', 'front': 1},   # in front of his hair so 'Udvir' isn't cut
    {'fx': 'backdrop-word', 'start': 73.45, 'end': 77.65, 'text': '24X7', 'color': '#e0473a'},
    {'fx': 'crayon-write', 'start': 83.45, 'end': 85.75, 'text': '2027'},                          # "2027 resolution decided"
    {'fx': 'slow-push', 'start': 89.00, 'end': 92.85, 'zoom': '1.25'},                              # "make our own health a priority"
]

class _F:
    def __init__(s, d):
        s.name = vfx.ALIASES.get(d['fx'], d['fx']); s.start, s.end = d['start'], d['end']; s.d = s.end - s.start
        s.o = {k: v for k, v in d.items() if k not in ('fx', 'start', 'end', 'img')}; s.state = {}
        s.cards = [Image.open(d['img']).convert('RGB')] if 'img' in d else []
FXS = [_F(d) for d in PLAN]
_FD = cv2.FaceDetectorYN.create(os.path.join(ROOT, 'models', 'yunet.onnx'), '', (540, 960), .6, .3, 20)
_prev = {'t': -9, 'f': None}

def face(base, t):
    _, f = _FD.detect(cv2.resize(base, (540, 960)))
    cur = None
    if f is not None and len(f):
        r = max(f, key=lambda r: r[2] * r[3] * r[-1]); cur = np.array([(r[0] + r[2] / 2) * 2, (r[1] + r[3] / 2) * 2, r[2] * 2])
    p = _prev['f'] if t - _prev['t'] < .1 else None
    if cur is None: cur = p if p is not None else np.array([W / 2, H * .3, W * .15])
    elif p is not None: cur = p + .25 * (cur - p)     # smooth so effects don't jitter
    _prev.update(t=t, f=cur); return cur

def apply(out, t, base, mask_fn):
    act = [f for f in FXS if f.start <= t < f.end]
    if not act: return
    c = vfx.Ctx(); c.W, c.H, c.t, c.fps = W, H, t, 30
    c.img = np.ascontiguousarray(np.clip(out[..., ::-1], 0, 255) / 255.).astype(np.float32)
    c.m = mask_fn(base)[..., 0].astype(np.float32)
    c.fx, c.fy, c.fw = face(base, t)
    m = c.m
    for f in act:
        c.lt = t - f.start; c.m = np.zeros_like(m) if f.o.get('front') else m
        vfx.EFFECTS[f.name][0](c, f)
    out[:] = np.clip(c.img[..., ::-1], 0, 1) * 255
