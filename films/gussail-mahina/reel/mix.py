"""Builds the reel soundtrack: the ElevenLabs voiceover placed on the reel timeline, plus a tanpura bed,
a soft dhol pulse and synthesised cues (whoosh, ding, pop, thud, fuse hiss, riser, boom, gong, door slam, fire),
all made here in code from out/timeline.json.
Usage: python3 mix.py  ->  out/mix.wav"""
import json, subprocess, os
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(HERE, "out/timeline.json")))
R = tl["reel"]
DUR = tl["dur"]
rng = np.random.default_rng(7)


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def put(buf, x, t, g=1.0):
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    j = min(len(buf), i + len(x))
    buf[i:j] += g * x[: j - i]


def fade(x, a=0.01, b=0.03):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x


def tt(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, fc):
    # one-pole low-pass, fc may be an array (sweeps)
    fc = np.broadcast_to(fc, x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); s = 0.0
    for k in range(len(x)):
        s = (1 - a[k]) * x[k] + a[k] * s
        y[k] = s
    return y


# ---------- cues ----------
def whoosh(d=0.6):
    t = tt(d); n = rng.standard_normal(len(t))
    env = np.sin(np.pi * t / d) ** 2
    y = lowpass(n, 300 + 5000 * np.sin(np.pi * t / d) ** 2) - lowpass(n, 150)
    return 0.55 * y * env


def ding():
    t = tt(1.4)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in [(1318.5, .5, 3.2), (1975.5, .25, 4.5), (2637, .12, 6)])
    return fade(0.35 * y, .002, .05)


def pop():
    t = tt(0.09); f = 380 + 900 * t / 0.09
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
    return fade(0.5 * y, .001, .01)


def heart():
    t = tt(0.5)
    def thump(t0, g):
        s = np.clip(t - t0, 0, None)
        return g * np.where(t >= t0, np.sin(2 * np.pi * 52 * s) * np.exp(-s * 16) + .5 * np.sin(2 * np.pi * 90 * s) * np.exp(-s * 25), 0)
    return fade(0.9 * (thump(0, 1) + thump(0.24, .75)), .002, .05)


def riser(d=1.2):
    t = tt(d); n = rng.standard_normal(len(t))
    y = lowpass(n, 200 + 6000 * (t / d) ** 2) * (t / d) ** 2
    return fade(0.35 * y, .05, .02)


def gong():
    t = tt(4.5)
    y = sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t * k) for f, a, k, p in
            [(73.4, 1, .7, 0), (146.8 * 1.01, .6, .9, 1), (220.6, .35, 1.2, 2), (311.1, .25, 1.6, .5), (466.2, .15, 2.4, 1.7), (587, .1, 3, 2.2)])
    y += 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 18)
    return fade(0.42 * y, .003, .3)


def boom():
    t = tt(1.2); f = 90 * np.exp(-t * 2) + 38
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)
    return fade(0.7 * y, .002, .1)


def hiss(d=2.4):
    t = tt(d); n = rng.standard_normal(len(t))
    y = (n - lowpass(n, 3000)) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t) ** 2)
    crack = np.zeros(len(t))
    for k in rng.integers(0, len(t) - 400, 40):
        crack[k:k + 200] += rng.standard_normal(200) * np.exp(-np.arange(200) / 40)
    return fade(0.22 * y + 0.25 * crack, .05, .1)


def thud():
    t = tt(0.35); f = 120 * np.exp(-t * 10) + 45
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    return fade(0.9 * y, .001, .05)


def slam():
    y = thud() * 1.2
    t = tt(0.35); n = rng.standard_normal(len(t))
    y = y + 0.5 * lowpass(n, 1500) * np.exp(-t * 25)
    rattle = np.zeros(int(0.8 * SR))
    for k in range(6):
        i = int((0.12 + k * 0.08) * SR); rattle[i:i + 600] += rng.standard_normal(600) * np.exp(-np.arange(600) / 120) * (0.3 - k * .04)
    out = np.zeros(len(rattle)); out[:len(y)] += y; out += rattle
    return fade(out, .001, .1)


def fire(d=1.6):
    t = tt(d); n = rng.standard_normal(len(t))
    y = lowpass(n, 900) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3 * t + rng.standard_normal(len(t)) * .2)))
    y += 0.4 * (n - lowpass(n, 2500)) * (rng.random(len(t)) > .995)
    return fade(0.7 * y, .2, .5)


CUES = {"whoosh": whoosh(), "ding": ding(), "pop": pop(), "riser": riser(), "gong": gong(), "boom": boom(),
        "hiss": hiss(), "thud": thud(), "slam": slam(), "fire": fire()}
GAIN = {"whoosh": .5, "ding": .45, "pop": .55, "riser": .8, "gong": .9, "boom": 1.0, "hiss": .6, "thud": .7, "slam": 1.0, "fire": .5}


def dhol(total, bpm=96):
    out = np.zeros(int(total * SR) + SR)
    t = tt(0.4)
    lo = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 6) + 55) / SR) * np.exp(-t * 9)
    hi = (rng.standard_normal(len(t)) * np.exp(-t * 40)) * .3 + np.sin(2 * np.pi * 320 * t) * np.exp(-t * 30) * .4
    beat = 60 / bpm
    pat = [(0, lo, 1), (1.5, hi, .6), (2, lo, .7), (3, hi, .8)]
    pos = 0.0
    while pos < total:
        for off, x, g in pat:
            put(out, x, pos + off * beat, g)
        pos += 4 * beat
    return out[: int(total * SR)]


# ---------- tanpura bed (Pa Sa' Sa' Sa cycle on D) ----------
def tanpura(total):
    out = np.zeros(int(total * SR) + SR * 4)
    notes = [220.0, 293.66, 293.66, 146.83]
    t = tt(3.2)
    plucks = []
    for f in notes:
        y = sum((0.9 ** h) / h * np.sin(2 * np.pi * f * h * t * (1 + 0.0007 * h)) for h in range(1, 12))
        y *= np.exp(-t * 0.9) * (1 + 0.15 * np.sin(2 * np.pi * 5.5 * t))
        plucks.append(fade(y, .01, .3))
    k, pos = 0, 0.0
    while pos < total:
        put(out, plucks[k % 4], pos, 1.0)
        pos += 0.62 if k % 4 != 3 else 1.1
        k += 1
    out = out[: int(total * SR)]
    return 0.6 * lowpass(out, 2400) / (np.abs(out).max() + 1e-9)


N = int(DUR * SR)
vo = load(os.path.join(HERE, "audio/vo-take1.mp3"))
voice = np.zeros(N)
# voice, with extra silence before "अप्रैल!" while the fuse burns
g = int(R["GAP_AT"] * SR)
put(voice, fade(vo[:g], .005, .03), R["O"])
put(voice, fade(vo[g:], .005, .05), R["O"] + R["GAP_AT"] + R["GAP"])

fx = np.zeros(N)
for name, t in tl["events"]:
    put(fx, CUES[name], t, GAIN[name])

bed = np.zeros(N)
bed[:] = tanpura(DUR) + 0.35 * dhol(DUR)
# bed level: low, ducked under the voice, silent for the heartbeat beat, swells after the gong
env = np.full(N, 0.10)
s0, s1 = tl["silent"]
i0, i1 = int(s0 * SR), int(s1 * SR)
env[i0:i1] = 0
ramp = int(0.4 * SR)
env[i0 - ramp:i0] = np.linspace(0.10, 0, ramp)
# duck: follow the voice envelope
vabs = np.abs(voice)
k = int(0.25 * SR)
venv = np.convolve(vabs, np.ones(k) / k, mode="same")
duck = 1 - 0.55 * np.clip(venv / (venv.max() * 0.25), 0, 1)
bed *= env * duck
# fade bed in/out
bed[: int(1.5 * SR)] *= np.linspace(0, 1, int(1.5 * SR))
bed[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))

mix = voice + 0.6 * fx + bed
mix /= np.abs(mix).max() / 0.89
pcm = (mix * 32767).astype(np.int16)
import wave
with wave.open(os.path.join(HERE, "out/mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("mix", round(DUR, 2), "s")
