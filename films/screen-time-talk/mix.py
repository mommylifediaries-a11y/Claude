# Sound for the screen-time reel: the original dialogue, a soft piano bed that ducks under
# the voices, and a whoosh / pop / shimmer on every transition from out/events.json.
# Run with the lemo-opuscar venv (it has the sampler): ~/lemo-opuscar/.venv/bin/python mix.py
import json, os, subprocess, sys, numpy as np, soundfile as sf
LEMO = os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LEMO)
from core.audio import sampler as S, sfx as X
from core.audio.sfx import SR, add
from scipy.ndimage import uniform_filter1d

MAIN = 'raw/video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MAIN, '-vn', '-ac', '2', '-ar', str(SR), 'out/dialogue.wav'], check=True)
voice, _ = sf.read('out/dialogue.wav', dtype='float32')
N = len(voice); DUR = N / SR
ev = json.load(open('out/events.json'))

# ---------- music: warm broken piano chords, G - D/F# - Em - C, 96 bpm ----------
S.seed(3)
BEAT = 60 / 96; BAR = 4 * BEAT
CH = [['G2', 'D3', 'G3', 'B3', 'D4'], ['F#2', 'D3', 'A3', 'D4', 'F#4'], ['E2', 'B2', 'E3', 'G3', 'B3'], ['C3', 'G3', 'C4', 'E4', 'G4']]
TOP = [['B4', 'D5'], ['A4', 'F#5'], ['G4', 'B4'], ['E5', 'G4']]
evs = []
bar = 0; t = 0.
while t < DUR + BAR:
    c = CH[bar % 4]; lift = t >= 43.8  # second half (the tips) a little fuller
    evs.append((t, 'piano', c[0], BAR, .42, -.15))
    patt = [1, 2, 3, 4, 3, 2, 3, 4] if lift else [1, 2, 3, 2, 3, 2, 3, 4]
    for i, k in enumerate(patt):
        evs.append((t + i * BEAT / 2, 'piano', c[k], BEAT * 1.6, .30 + .06 * (i % 2 == 0), .1 * (k - 2)))
    if lift and bar % 2 == 1:
        for j, p in enumerate(TOP[bar % 4]): evs.append((t + 2 * BEAT + j * BEAT, 'piano', p, BEAT * 1.8, .33, .25))
    bar += 1; t += BAR
mus = S.render(evs, dur=DUR + 3)[:N]
mus = S.room(mus, size=.5, mix=.22)
# a soft pad underneath: detuned sines on the chord roots + fifths, slow swell
tt = np.arange(N) / SR; pad = np.zeros(N, np.float32)
for b in range(int(DUR / BAR) + 1):
    c = CH[b % 4]; s0, s1 = int(b * BAR * SR), min(N, int((b + 1) * BAR * SR) + int(.3 * SR))
    if s0 >= N: break
    seg = tt[s0:s1] - b * BAR; env = np.minimum(1, seg / .6) * np.minimum(1, (BAR + .3 - seg) / .5)
    for p in c[1:4]:
        f = S.hz(p) * 2
        pad[s0:s1] += (np.sin(2 * np.pi * f * seg) + np.sin(2 * np.pi * f * 1.004 * seg)) * env * .04
pad = X.lp(pad, 1800)
mus[:, 0] += pad; mus[:, 1] += pad
mus /= np.sqrt((mus ** 2).mean()) + 1e-9

# duck the music under the voices
v = np.abs(voice).mean(1)
envv = uniform_filter1d(v, int(.25 * SR)); envv /= envv.max()
speech = np.clip((envv - .02) / .06, 0, 1)
speech = uniform_filter1d(np.maximum.accumulate(speech[::-1])[::-1] * 0 + speech, int(.4 * SR))
vrms = np.sqrt((voice[speech > .5] ** 2).mean())
gain = vrms * (10 ** (-17 / 20) * speech + 10 ** (-9 / 20) * (1 - speech))  # 17 dB under speech, 9 dB in the gaps
mix = voice + mus * gain[:, None]
mix[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))[:, None] ** .5

# ---------- effects on the transitions ----------
sx = np.zeros((N, 2), np.float32)
for T, kind, d in ev['trans']:
    if kind == 'push': add(sx, X.whoosh(.32, .55), T - .14, 1, .4 * d)
    elif kind == 'land': add(sx, X.whoosh(.36, .6), T - .12, 1, .4 * d)
    elif kind == 'crash':
        add(sx, X.whoosh(.3, .55), T - .22, 1); add(sx, X.thump(.5), T, 1)
    elif kind == 'burn':
        r = X.hp(X.noise(.7), 2500) * np.linspace(0, 1, int(.7 * SR)) ** 2; add(sx, X.norm(r) * .3, T - .55, 1)
        add(sx, X.ding(.3), T, 1)
    elif kind == 'sil': add(sx, X.pop(.6), T, 1); add(sx, X.whoosh(.2, .3), T - .08, 1)
for o in ev['over']:
    if o['kind'] == 'split': add(sx, X.whoosh(.3, .4), o['t0'] - .05, 1)
mix += sx * vrms * 10 ** (-6 / 20) / (np.abs(sx).max() + 1e-9) * 2.2
mix = np.stack([X.limit(mix[:, 0], .95), X.limit(mix[:, 1], .95)], 1)
sf.write('out/mix.wav', mix.astype(np.float32), SR)
print('mix', DUR, 's, voice rms', vrms)
