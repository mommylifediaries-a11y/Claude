# Original music for the screen-time reel, made in code, and the final mix.
# A light, upbeat acoustic-pop groove (100 bpm, D - A - Bm - G): strummed guitar, plucked bass,
# soft kick / clap / shaker, and a kalimba hook from the "2 tools" part on.
# The music ducks well under the voices and comes up a little whenever nobody is speaking.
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
mix = limit(voice + music, .95)
sf.write('out/music.wav', music, SR, subtype='PCM_24')
sf.write('out/mix.wav', mix, SR, subtype='PCM_24')
op = (g > UNDER * vr * 1.2).mean() * 100
print(f'{DUR:.2f} s; music raised in {op:.0f}% of the time; voice rms {20 * np.log10(vr):.1f} dB')
