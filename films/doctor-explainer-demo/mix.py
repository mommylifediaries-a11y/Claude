"""Score, sound effects and voiceover mix for the Doctor Explainer demo.

Writes out/mix.wav. Music and effects are synthesised here (no samples), so the
film rebuilds from source. Cues (whooshes, pops, typing) come from out/cues.json,
which render.js exports from film.js.
"""
import json, subprocess, sys
import numpy as np
from scipy.signal import butter, lfilter, sosfilt

SR = 44100
DUR = 74.2
HERE = sys.path[0] or '.'
rng = np.random.default_rng(3)


def tt(d):
    return np.arange(int(d * SR)) / SR


def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    buf[i: i + len(x)] += x * gain


N = int(DUR * SR)
music = np.zeros(N)
sfx = np.zeros(N)

# ---- pad: warm detuned saw chords, a worried minor turn, then a brighter turn at the offer ----
BEAT = 60 / 96
BAR = BEAT * 4
dark = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
bright = [[48, 52, 55, 59], [55, 59, 62], [57, 60, 64], [53, 57, 60, 64]]  # Cmaj7 G Am Fadd9


def saw(f, d):
    x = tt(d)
    return 2 * ((x * f) % 1) - 1


def pad_chord(ch, d):
    out = np.zeros(int(d * SR))
    for m in ch:
        for det in (-0.07, 0.0, 0.08):
            out += saw(note(m + det), d)
        out += 0.6 * np.sin(2 * np.pi * note(m - 12) * tt(d))
    out = lp(out, 900) / (len(ch) * 3)
    env = np.minimum(1, tt(d) / 0.6) * np.minimum(1, (d - tt(d)) / 0.5)
    return out * env


t0, i = 0.0, 0
while t0 < DUR:
    prog = bright if t0 >= 44.5 else dark
    add(music, pad_chord(prog[i % 4], BAR * 2 + 0.4), t0, 0.5)
    t0 += BAR * 2
    i += 1


# ---- pluck arpeggio + soft pulse once the solution starts (from the offer) ----
def pluck(f, d=0.35):
    x = tt(d)
    return np.sin(2 * np.pi * f * x) * np.exp(-x * 9) + 0.3 * np.sin(4 * np.pi * f * x) * np.exp(-x * 14)


def kick(d=0.25):
    x = tt(d)
    f = 50 + 70 * np.exp(-x * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14)


def hat(d=0.06):
    return bp(rng.standard_normal(int(d * SR)), 6000, 12000) * np.exp(-tt(d) * 60)


step = BEAT / 2
k = 0
t0 = 44.99
while t0 < 72.6:
    bar_i = int((t0 - 44.99) // (BAR * 2))
    ch = bright[bar_i % 4]
    add(music, pluck(note(ch[k % len(ch)] + 12)), t0, 0.16)
    if k % 2 == 0:
        add(music, kick(), t0, 0.32 if t0 > 47 else 0.0)
    else:
        add(music, hat(), t0, 0.05)
    t0 += step
    k += 1

# low heartbeat pulse under the problem section
t0 = 0.0
while t0 < 29.0:
    add(music, kick(0.3), t0, 0.22)
    add(music, kick(0.3), t0 + 0.22, 0.12)
    t0 += BEAT * 2

music = lp(music, 7000)


# ---- effects ----
def whoosh(d=0.55, lo=300, hi=3000):
    x = tt(d)
    n = rng.standard_normal(len(x))
    out = np.zeros_like(n)
    seg = 512
    for j in range(0, len(n), seg):  # sweep a band-pass upward
        c = j / len(n)
        f1 = lo + (hi - lo) * c
        out[j: j + seg] = bp(n[max(0, j - 2048): j + seg], f1, f1 * 2.2)[-len(n[j: j + seg]):]
    env = np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2
    return out * env


def burn():
    x = tt(1.1)
    rumble = lp(rng.standard_normal(len(x)), 180) * 3
    return (whoosh(1.1, 150, 2000) + rumble) * np.sin(np.pi * x / 1.1) ** 2


def popfx():
    x = tt(0.12)
    f = 900 * np.exp(-x * 25) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 35)


def typing(d=0.55):
    out = np.zeros(int(d * SR))
    t1 = 0.0
    while t1 < d - 0.03:
        c = bp(rng.standard_normal(int(0.02 * SR)), 2000, 7000) * np.exp(-tt(0.02) * 300)
        add(out, c, t1, 0.6 + 0.4 * rng.random())
        t1 += 1 / 30 + rng.random() * 0.01
    return out


def click():
    return bp(rng.standard_normal(int(0.03 * SR)), 1500, 5000) * np.exp(-tt(0.03) * 200)


def ding():
    x = tt(1.2)
    return sum(a * np.sin(2 * np.pi * f * x) * np.exp(-x * dcy) for f, a, dcy in [(1318, 1, 4), (2637, .4, 6), (3951, .2, 8)])


def hit():  # soft impact under a white flash: low thump + bright noise burst
    x = tt(0.6)
    return kick(0.6) * 1.2 + bp(rng.standard_normal(len(x)), 3000, 9000) * np.exp(-x * 18) * 0.5


def flip():  # paper page flick
    x = tt(0.09)
    return bp(rng.standard_normal(len(x)), 1200, 6000) * np.exp(-x * 60) * (1 - np.exp(-x * 400))


def splash():
    x = tt(0.7)
    n = bp(rng.standard_normal(len(x)), 500, 5000) * np.exp(-x * 7)
    return n + 0.5 * np.sin(2 * np.pi * np.cumsum(600 - 400 * x) / SR) * np.exp(-x * 12)


FX = {'whoosh': (lambda: whoosh(), 0.10), 'burn': (burn, 0.10), 'pop': (popfx, 0.22),
      'type': (lambda: typing(), 0.10), 'click': (click, 0.25), 'ding': (ding, 0.10),
      'whip': (lambda: whoosh(0.32, 600, 6000), 0.14), 'hit': (hit, 0.16), 'ink': (lambda: burn() * 1.0, 0.13),
      'flip': (flip, 0.14), 'drop': (lambda: whoosh(0.4, 800, 4000), 0.12), 'splash': (splash, 0.14)}
for at, kind in json.load(open(f'{HERE}/out/cues.json')):
    fn, g = FX[kind]
    x = fn()
    add(sfx, x / (np.abs(x).max() + 1e-9), max(0, at), g)

# ---- voiceover ----
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/voice/take1.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                     capture_output=True, check=True).stdout
vo = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
voice = np.zeros(N)
add(voice, vo, 0.0)

# duck the music under the voice
env = np.abs(voice)
env = lfilter([1 - 0.9995], [1, -0.9995], env)
env = env / (env.max() + 1e-9)
duck = 1 - 0.6 * np.clip(env * 4, 0, 1)
music = music / (np.abs(music).max() + 1e-9) * 0.2 * duck

fade = np.ones(N)
fl = int(1.2 * SR)
fade[-fl:] = np.linspace(1, 0, fl)
mixL = (voice * 0.95 + music + sfx) * fade
# light stereo width: music and effects spread, voice centred
side = lp(np.roll(music + sfx, 300), 6000) * 0.25
stereo = np.stack([mixL + side, mixL - side], axis=1)
stereo /= np.abs(stereo).max() / 0.9
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'{HERE}/out/mix.wav'],
               input=stereo.astype(np.float32).tobytes(), check=True)
print('wrote out/mix.wav')
