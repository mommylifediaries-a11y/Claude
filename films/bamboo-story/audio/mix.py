# Voice + paper sound effects made in code (no music). python mix.py  ->  mix.wav
import sys, os, numpy as np, wave, subprocess
sys.path.insert(0, os.path.expanduser('~/lemo-opuscar/core/audio'))
from sfx import *
import sfx
SR = sfx.SR; DUR = 34.4; here = os.path.dirname(os.path.abspath(__file__)); N = int(DUR * SR); rng = np.random.default_rng(4)
fx = np.zeros((N, 2)); t = lambda d: np.arange(int(d * SR)) / SR
def put(x, at, g=1., pan=0.):
    i = int(at * SR); x = np.asarray(x, float); x = x[:max(0, N - i)]; fx[i:i + len(x), 0] += x * g * (1 - max(0, pan)); fx[i:i + len(x), 1] += x * g * (1 + min(0, pan))
nz = lambda d: rng.standard_normal(int(d * SR))
def swish(d, lo, hi, rev=False): e = np.sin(np.pi * np.linspace(0, 1, int(d * SR)) ** (1.6 if rev else .7)) ** 2; return norm(bp(nz(d), lo, hi) * e)
def paperpop(f): d = .16; T = t(d); return norm(np.sin(2 * np.pi * (f * T + f * 2.2 * T * T)) * np.exp(-T / .035) + .35 * hp(nz(d), 2500) * np.exp(-T / .02))
def thud(f): T = t(.4); return norm(np.sin(2 * np.pi * f * T * np.exp(-T * 2)) * np.exp(-T / .08) + .3 * lp(nz(.4), 900) * np.exp(-T / .05))
def bell(f, d=1.2): T = t(d); return norm(sum(a * np.sin(2 * np.pi * f * k * T) * np.exp(-T * (3 + k)) for k, a in ((1, 1), (2.76, .35), (5.4, .12))))
put(swish(.9, 300, 2600), .3, .30); put(swish(.7, 160, 1100, True), .98, .26); put(thud(82), 1.52, .42)
for i, (a, p) in enumerate(((1.12, 0), (1.3, -.5), (1.44, .5), (1.58, -.7), (1.72, .6), (1.86, -.2))): put(paperpop(260 + [0, 90, 40, 150, 70, 190][i]), a, .22, p)
for i in range(5): put(lp(thud(140 + 25 * (i % 3)), 1400), 2.12 + i * .242, .10, -.5 + i * .08)
put(paperpop(520), 4.9, .2, .15); put(paperpop(330), 5.35, .15, -.1)
for a, b in ((6.0, 7.15), (17.5, 19.05)):
    d = b - a; e = np.minimum(1, np.minimum(t(d) / .15, (d - t(d)) / .2)); put(bp(nz(d), 1400, 6500) * e, a, .035, .15)
    for q in np.arange(a + .3, b + .25, .085): f = rng.uniform(700, 1700); T = t(.06); put(np.sin(2 * np.pi * (f * T + 5000 * T * T)) * np.exp(-T / .014), q + rng.uniform(0, .04), .07, rng.uniform(0, .4))
put(swish(.6, 250, 1500), 7.1, .16, -.3); put(swish(.6, 380, 2100), 7.68, .16, .3); put(swish(.8, 220, 1300), 8.95, .14)
d = 1.75; e = np.minimum(1, np.minimum(t(d) / .35, (d - t(d)) / .5)); put(hp(nz(d), 2200) * e, 9.2, .022)
for q in np.arange(9.4, 10.75, .06): put(np.exp(-t(.03) / .006) * bp(nz(.03), 900, 3000), q + rng.uniform(0, .05), .10, rng.uniform(-.8, .8))
for i, a in enumerate((11.24, 11.4, 11.56)): put(paperpop([300, 420, 240][i]), a, .28, [-.6, .4, .8][i])
for i, a in enumerate((16.72, 16.82, 16.92)): put(swish(.22, [700, 500, 900][i], 4200), a, .13, [-.6, .4, .8][i])
for k in range(7):    # soft crickets while he waters in the dark
    a = 17.3 + k * .36
    for j in range(3): T = t(.035); put(np.sin(2 * np.pi * 4300 * T) * np.sin(np.pi * T / .035) ** 2, a + j * .055, .022, .6 if k % 2 else -.6)
put(paperpop(600), 21.58, .32); [put(bell(f), 21.66 + i * .09, .10, .1) for i, f in enumerate((1047, 1319, 1568))]
for i in range(12): put(paperpop(230 * 2 ** (i / 9)), 22.7 + 2.3 * (i / 12) ** .8, .17, .25 * (-1) ** i)
for i, a in enumerate((23.05, 23.23, 23.41)): put(swish(.16, 900, 4500), a, .10, [-.6, .4, .8][i])
put(swish(1.2, 150, 900), 26.8, .13); put(swish(.8, 200, 1800, True), 29.55, .28); put(thud(62), 30.33, .5); put(swish(.3, 900, 5000), 30.36, .12)
for i in range(34): u = i / 34; put(np.exp(-t(.04) / .007) * bp(nz(.04), 500 + 60 * i, 2600 + 90 * i), 29.95 + 2.4 * u + rng.uniform(0, .04), .16 * (1 - .4 * u), rng.uniform(-.7, .7))
[put(bell(f, 1.8), 32.45 + i * .11, .085, (-.3, .3, 0, .2)[i]) for i, f in enumerate((784, 988, 1175, 1568))]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', here + '/voice.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
v = np.frombuffer(raw, np.float32); vo = np.zeros(N); i = int(.5 * SR); v = v[:N - i]; vo[i:i + len(v)] = v
e = np.convolve(np.abs(vo), np.ones(int(.12 * SR)) / int(.12 * SR), 'same'); duck = 1 - .35 * np.clip(e / .05, 0, 1)
m = vo[:, None] * 1.0 + fx * .62 * duck[:, None]; m = np.tanh(m * 1.05) * .92
m[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
with wave.open(here + '/mix.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype('<i2').tobytes())
r = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print('voice rms', r(vo), 'fx rms', r(fx * .62), 'peak', np.abs(m).max())
