# Original music for the screen-time reel, made in code, and the final mix.
# A light, upbeat acoustic-pop groove (100 bpm, D - A - Bm - G): strummed guitar, plucked bass,
# soft kick / clap / shaker, and a kalimba hook from the "2 tools" part on.
# The music ducks well under the voices and comes up a little whenever nobody is speaking.
# Sound effects (also made in code) mark every transition: whooshes, a rising whoosh into the zooms,
# a whip whoosh, a camera click on the flash, a soft hit on the punch, swishes on the light leaks, and clicks when a phone screen or a B-roll panel lands.
# Run with the lemo-opuscar venv (sampler + pluck): ~/lemo-opuscar/.venv/bin/python music.py
# Reads out/voice.wav (from audio.py) and edit.json; writes out/music.wav and out/mix.wav.
import json, os, sys, numpy as np, soundfile as sf
LEMO = os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LEMO)
from core.audio import pluck as P, sampler as Smp
from core.audio import sfx as X
from core.audio.sfx import SR, add, limit
from scipy.ndimage import uniform_filter1d, minimum_filter1d, maximum_filter1d

voice, sr = sf.read('out/voice.wav', dtype='float32'); assert sr == SR
N = len(voice); DUR = N / SR
cuts = json.load(open('edit.json'))['cuts']
def M(ts):  # original time -> edited time
    out = ts
    for a, b in cuts:
        if ts >= b: out -= b - a
        elif ts > a: out -= ts - a
    return out
def F(ts): return round(M(ts) * 30) / 30
TOOLS = M(57.667)   # "2 tools for safe screen time": the music lifts
OUTRO = M(89.667)   # the closing "comment SAFE" two-shot

rng = np.random.default_rng(7); Smp.seed(7)
BPM = 100; BEAT = 60 / BPM; E8 = BEAT / 2; S16 = BEAT / 4; BAR = 4 * BEAT
CH = [  # guitar voicing, bass root, bass fifth, kalimba hook (8th-note grid, None = rest)
    (['D3', 'A3', 'D4', 'F#4', 'A4'], 'D2', 'A2', ['A4', None, 'D5', None, 'F#5', None, 'E5', 'D5']),
    (['E3', 'A3', 'C#4', 'E4', 'A4'], 'A1', 'E2', ['C#5', None, 'E5', None, 'A5', None, 'E5', 'C#5']),
    (['F#3', 'B3', 'D4', 'F#4', 'B4'], 'B1', 'F#2', ['D5', None, 'F#5', None, 'B5', None, 'A5', 'F#5']),
    (['G2', 'B2', 'D3', 'G3', 'B3', 'G4'], 'G1', 'D2', ['B4', None, 'D5', None, 'G5', None, 'F#5', 'E5']),
]
mus = np.zeros((N + 4 * SR, 2), np.float32)

# --- drums, synthesized ---
def kick(v=1.):
    t = X.t_(.32); f = 48 + 90 * np.exp(-t / .035)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .11)
    x[:120] += X.noise(120 / SR) * .25 * np.linspace(1, 0, 120)
    return (x * v).astype(np.float32)
def clap(v=1.):
    x = np.zeros(int(.25 * SR))
    for i, d in enumerate([0, .011, .022]):
        n = X.bp(X.noise(.2), 900, 3200) * X.env_exp(.2, .012 if i < 2 else .07)
        s = int(d * SR); x[s:s + len(n)] += n[:len(x) - s] * (.6 if i < 2 else 1)
    return (X.norm(x, .8) * v).astype(np.float32)
def shaker(v=1.):
    t = X.t_(.07); e = np.minimum(1, t / .012) * np.exp(-t / .018)
    return (X.norm(X.hp(X.noise(.07), 5500) * e, .5) * v).astype(np.float32)

bars = int(DUR / BAR) + 2
for b in range(bars):
    t0 = b * BAR; chord, root, fifth, hook = CH[b % 4]
    lift = t0 >= TOOLS - .05; outro = t0 >= OUTRO - BAR
    intro = b < 1
    # guitar: D . D U . U D U
    for pos, up, v in [(0, False, .78), (2, False, .62), (3, True, .45), (5, True, .5), (6, False, .6), (7, True, .45)]:
        if intro and pos > 0: continue
        notes = chord[-3:] if up else chord
        g = P.strum('acoustic_guitar', notes, (BAR if intro else E8 * 1.6), vel=v, spread=.012 if up else .02, up=up)
        add(mus, g.astype(np.float32), t0 + pos * E8, .55, -.25)
        add(mus, g.astype(np.float32), t0 + pos * E8 + .012, .35, .35)   # double-tracked, a little wider
    if intro: continue
    # bass
    for pos, p, d in [(0, root, E8 * 2.5), (3, root, E8), (4, fifth, E8 * 1.5), (6, root, E8), (7, fifth, E8 * .8)]:
        add(mus, P.pluck('upright_bass_pizz', p, d, vel=.85).astype(np.float32), t0 + pos * E8, .9, 0)
    # drums
    for pos in (0, 3, 4) if not (lift or outro) else (0, 3, 4, 7):
        add(mus, kick(.75 if pos in (0, 4) else .45), t0 + pos * E8, .8, 0)
    if b >= 2:
        for pos in (2, 6):
            add(mus, clap(.55 if lift or outro else .38), t0 + pos * E8, .6, .1)
    for i in range(16):
        add(mus, shaker((.5 if i % 2 else .3) * (1 + .2 * rng.random())), t0 + i * S16 + rng.normal(0, .003), .45, .45)
    # kalimba hook once the tips start
    if lift or outro:
        for i, p in enumerate(hook):
            if p: add(mus, P.pluck('kalimba', p, 1.2, vel=.65).astype(np.float32), t0 + i * E8, .32, -.1 + .05 * (i % 3))

mus = mus[:N + 2 * SR]
mus = Smp.room(mus, size=.35, mix=.14)
mus = mus[:N]
# start and end: a quick fade in, and a gentle fade over the last 1.2 s
fi = int(.08 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(1.2 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
mus /= np.sqrt((mus ** 2).mean()) + 1e-9   # RMS 1, set below against the voice

# --- sound effects on the transitions (times read from render.py) ---
src = open('render.py').read()
lit = lambda name: eval(src[src.index(name + ' = ['):].split('\n]\n')[0].split('=', 1)[1] + '\n]', {'SON': 0, 'SAFE': 0, 'BLUR': 0, 'YT': 0, 'os': os})
TRANS = lit('TRANS'); OVER = lit('OVER')
POST = eval(src[src.index('POST = {'):].split('\n')[0].split('=', 1)[1])
fx = np.zeros((N + 2 * SR, 2), np.float32)
def sweep(d, f0, f1, q=.35):
    """noise through a band-pass that glides from f0 to f1 (log), the core of every whoosh"""
    n = X.noise(d); out = np.zeros_like(n); B = 480
    for i in range(0, len(n), B):
        hi = min(len(n), i + B); f = f0 * (f1 / f0) ** (i / len(n))
        out[i:hi] = X.bp(n[max(0, i - 2400):hi], f * (1 - q), min(f * (1 + q), 20000))[-(hi - i):]
    return out
def env(d, peak=.5, a=2., r=2.):
    t = np.linspace(0, 1, int(round(d * SR))); return np.where(t < peak, (t / peak) ** a, ((1 - t) / (1 - peak)) ** r)
def put(x, at, gain, p0=0., p1=None):
    """place mono x at time at; the pan glides p0 -> p1"""
    x = X.norm(x.astype(np.float32)); s0 = int(at * SR)
    if s0 < 0: x = x[-s0:]; s0 = 0
    n = min(len(x), len(fx) - s0)
    if n <= 0: return
    p = np.linspace(p0, p0 if p1 is None else p1, n); th = (p + 1) * np.pi / 4
    fx[s0:s0 + n, 0] += x[:n] * np.cos(th) * gain; fx[s0:s0 + n, 1] += x[:n] * np.sin(th) * gain
def whoosh(d=.45, lo=300, hi=3500, peak=.55): return sweep(d, lo, hi) * env(d, peak, 2.2, 1.6)
def click(v=1.):
    d = .05; t = X.t_(d)
    x = X.hp(X.noise(d), 3000) * X.env_exp(d, .0012) + .7 * np.sin(2 * np.pi * 2400 * t) * X.env_exp(d, .006) + .4 * np.sin(2 * np.pi * 900 * t) * X.env_exp(d, .01)
    return x * v
def thud():
    d = .4; t = X.t_(d); f = 45 + 70 * np.exp(-t / .04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * X.env_exp(d, .12)
def shimmer(d=.7):
    return X.hp(X.noise(d), 4500) * env(d, .6, 2.5, 1.2) + .3 * sweep(d, 6000, 9000, .2) * env(d, .6, 2.5, 1.2)
Smp.seed(11)
for T, kind, o in TRANS:
    t = F(T); post = POST.get(kind, .4)
    if kind in ('slide', 'slideup'):
        d = .5; dr = o.get('d', 1)
        put(whoosh(d, 250, 3200), t + post * .45 - d * .55, .8, -.7 * dr, .7 * dr)
    elif kind == 'zoom':                                # rising whoosh into the zoom, a soft low hit as it lands
        d = .55; put(whoosh(d, 200, 5000, .85), t - d * .85, .75, -.2, .2); put(thud(), t, .45)
    elif kind == 'spin':
        d = .6; w = whoosh(d, 250, 4200, .5) * (1 + .5 * np.sin(2 * np.pi * 11 * np.linspace(0, d, int(round(d * SR)))))
        put(w, t + post * .5 - d * .5, .85, -.8, .8); put(thud(), t + post * .5, .3)
    elif kind == 'cutout':
        d = .55; dr = o.get('d', 1); put(whoosh(d, 300, 3000), t + post * .3 - d * .4, .75, .6 * dr, -.6 * dr)
        put(click(), t + post * .75, .35, -.5 * dr)
    elif kind == 'circle':
        d = .45; put(whoosh(d, 600, 6000, .4), t - d * .3, .6, 0, 0); put(click(), t + post * .35, .3)
    elif kind == 'whip':                               # quick, bright whoosh across the stereo field
        d = .32; dr = o.get('d', 1); put(whoosh(d, 500, 6000, .5), t + post * .5 - d * .5, .85, -.9 * dr, .9 * dr)
    elif kind == 'flash':                              # camera click + airy swish as the flash fades
        put(click(1.2), t + post * .15, .5); put(shimmer(.5), t + post * .15, .35, -.2, .2)
    elif kind == 'punch':                              # short swoosh into a soft low hit
        d = .3; put(whoosh(d, 400, 3000, .8), t - d * .8, .55, 0, 0); put(thud(), t, .55)
    elif kind in ('blurdiss', 'leak'):                 # soft airy swish, no hard edge
        d = .8; put(shimmer(d), t + post * .5 - d * .6, .45, -.3, .3)
# clicks where a phone screen lands and where a B-roll panel drops in from the top
for o in OVER:
    t = F(o['t0'])
    if o['kind'] == 'top':
        d = .45; put(whoosh(d, 2500, 400, .5), t - .05, .5, 0, 0); put(click(.9), t + .4, .32)
    elif any(abs(F(T) - t) < .05 for T, *_ in TRANS):
        put(click(), t + .32, .3)
fx = fx[:N]

# --- ducking: speech detection on the voice track ---
w = int(.01 * SR); k = N // w
lv = 20 * np.log10(np.sqrt((voice[:k * w].mean(1).reshape(k, w) ** 2).mean(1)) + 1e-7)
talk = (lv > -34).astype(np.float32)
talk = maximum_filter1d(talk, 13)                  # bridge the tiny gaps between words (±0.06 s)
talk = minimum_filter1d(talk, 11)                  # ignore single clicks
talk = np.maximum(talk, np.roll(talk, -12))        # start ducking 0.12 s before the voice comes in
vr = np.sqrt((voice[:k * w][np.repeat(talk, w) > .5] ** 2).mean())
# music 18 dB under the voice while we talk to camera, 15 dB under while B-roll is on screen,
# and up to 9 dB under in the pauses and at the end
UNDER, BROLL, OPEN = 10 ** (-18 / 20), 10 ** (-15 / 20), 10 ** (-9 / 20)
tt = (np.arange(k) + .5) * w / SR
broll = np.zeros(k, bool)
for a, b in [(20.20, 23.95), (26.90, 30.95), (34.00, 38.10), (63.40, 69.733), (74.30, 79.60)]:  # OVER in render.py
    broll |= (tt >= M(a)) & (tt < M(b))
target = np.where(talk > .5, np.where(broll, BROLL, UNDER), OPEN) * vr
g = np.empty_like(target); g[0] = target[0]
for i in range(1, len(target)):                     # fast down (60 ms), slow up (450 ms)
    a = .01 / (.06 if target[i] < g[i - 1] else .45)
    g[i] = g[i - 1] + (target[i] - g[i - 1]) * min(1, a)
gain = np.interp(np.arange(N), np.arange(k) * w + w / 2, g).astype(np.float32)
music = mus * gain[:, None]
fx_peak = np.abs(fx).max() + 1e-9
fx *= vr * 1.6 / fx_peak                            # effects sit under the voice: peaks near the voice's level, not above it
music = music + fx
mix = limit(voice + music, .95)
sf.write('out/music.wav', music, SR, subtype='PCM_24')
sf.write('out/mix.wav', mix, SR, subtype='PCM_24')
op = (g > UNDER * vr * 1.2).mean() * 100
print(f'{DUR:.2f} s; music raised in {op:.0f}% of the time; voice rms {20 * np.log10(vr):.1f} dB')
