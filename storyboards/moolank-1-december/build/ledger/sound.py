# Sound for the ledger reel: tanpura bed + pen, paper, stamp and coin effects, all synthesised (no samples, no AI).
# Usage: python sound.py <voice.mp3> <cues.json> <out.wav>
import sys, json, subprocess, numpy as np, wave
SR = 48000
voice_path, cues_path, out = sys.argv[1:4]
C = json.load(open(cues_path)); LEN = C["end"]
n = int(LEN * SR); t = np.arange(n) / SR
rng = np.random.default_rng(11)
mix = np.zeros((n, 2))

def put(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if i >= n or j <= i: return
    s = sig[:j - i] * gain
    mix[i:j, 0] += s * np.sqrt(1 - pan); mix[i:j, 1] += s * np.sqrt(1 + pan)
def band(x, lo, hi):  # FFT band-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= ((f >= lo) & (f <= hi)) * 1.0
    return np.fft.irfft(X, len(x))
def noise(length): return rng.standard_normal(int(length * SR))
def env(length, a=.005, r=.2):
    k = np.arange(int(length * SR)) / SR
    return np.minimum(1, k / a) * np.exp(-k / r)
def tone(f, length, a=.002, r=.5, harm=(1, .4, .15)):
    k = np.arange(int(length * SR)) / SR
    return sum(h * np.sin(2 * np.pi * f * (m + 1) * k) for m, h in enumerate(harm)) * env(length, a, r)

# --- tanpura: Pa, Sa', Sa', Sa (D), with a buzzing jawari bloom on each pluck ---
def pluck(f, length=4.5):
    k = np.arange(int(length * SR)) / SR; s = np.zeros_like(k)
    for h in range(1, 16):
        bloom = np.exp(-((k - .25 - h * .045) / (.35 + h * .03)) ** 2) * .8 + np.exp(-k / 2.5) * .25
        s += np.sin(2 * np.pi * f * h * k * (1 + .0004 * np.sin(2 * np.pi * 5 * k))) * bloom / h ** .8
    return s * np.minimum(1, k / .01) * np.exp(-k / 2.2)
SA = 146.83
notes = [SA * 1.5 / 2, SA, SA, SA / 2]
bed = np.zeros(n); P = [pluck(f) for f in notes]
at, i = 0.9, 0
while at < LEN:
    p = P[i % 4]; a = int(at * SR); b = min(n, a + len(p)); bed[a:b] += p[:b - a]
    at += .62 if i % 4 != 3 else .95; i += 1
bed = bed / np.abs(bed).max() * .09
fadein = np.clip((t - .9) / 2.0, 0, 1); bed *= fadein
# hush the bed a little during the "careful" section (page 2), lift it for the remedy
bed *= 1 - .3 * np.clip((t - 16.2) / .5, 0, 1) * (t < 23.3) + .25 * np.clip((t - 57) / 1.5, 0, 1)
mix[:, 0] += bed; mix[:, 1] += bed
# low soft swells (shruti box-like pad) for warmth
pad = (np.sin(2 * np.pi * SA / 2 * t) + .6 * np.sin(2 * np.pi * SA * .75 * t) + .4 * np.sin(2 * np.pi * SA * t)) * (.5 + .5 * np.sin(2 * np.pi * t / 9 - 1.5))
pad *= .025 * fadein; mix[:, 0] += pad; mix[:, 1] += pad

# --- pen scratch on paper for every stroke ---
for t0, t1, size in C["write"]:
    L = max(.04, t1 - t0); x = band(noise(L + .05), 1800, 7500)
    k = np.arange(len(x)) / SR
    mod = .45 + .55 * np.abs(np.sin(2 * np.pi * (9 + rng.random() * 5) * k + rng.random() * 6)) ** 2
    e = np.minimum(1, k / .015) * np.minimum(1, np.maximum(0, (L + .05 - k)) / .04)
    g = .05 * min(1.6, size / 55) ** .5
    put(x * mod * e, t0, g, pan=rng.uniform(-.25, .25))
    put(band(noise(.03), 2500, 6000) * env(.03, .001, .008), t0, .05)  # nib touching down

# --- page turns, cover, stamp, coins, sticky note, thumb ---
def rustle(length=.7):
    x = band(noise(length), 500, 9000); k = np.arange(len(x)) / SR
    crack = (rng.random(len(x)) < .002) * rng.standard_normal(len(x)) * 6
    shape = np.sin(np.pi * np.clip(k / length, 0, 1)) ** 1.5
    return (x + band(crack, 1500, 9000)) * shape
def thump(f=70, length=.6):
    k = np.arange(int(length * SR)) / SR
    return np.sin(2 * np.pi * (f + 90 * np.exp(-k * 30)) * k) * np.exp(-k / .12) + band(noise(length), 80, 900) * np.exp(-k / .03) * .6
for f in C["flip"]: put(rustle(.75), f - .05, .35, pan=.2); put(thump(90, .4), f + .55, .2)
put(thump(55, .9), C["cover"] + .62, .55); put(rustle(.8), C["cover"], .3)
for s in C["stamp"]:
    put(thump(60, .8), s + .12, .9); put(band(noise(.12), 200, 3000) * env(.12, .001, .03), s + .12, .3)
def clink():
    return sum(tone(f, .6, .0008, .12 + rng.random() * .1, (1, .3)) for f in (2900 + rng.random() * 300, 4500 + rng.random() * 400, 6100)) * .35
for c in C["coins"]:
    for i in range(6):
        land = c + i * .09 + .35
        put(clink(), land, .35, pan=rng.uniform(-.4, .4)); put(clink(), land + .12, .14); put(clink(), land + .2, .07)
for s in C["sticky"]: put(band(noise(.09), 300, 4000) * env(.09, .001, .025), s + .2, .45); put(thump(110, .25), s + .2, .25)
for s in C["thumb"]: put(thump(80, .4), s + .05, .35)

# --- a few bells where the story lands ---
def bell(f, length=3.0): return tone(f, length, .001, .9, (1, .5, .25, .1)) + tone(f * 2.76, length, .001, .3, (.25,))
for at, f in [(1.0, 587.3), (5.45, 1174.7), (13.72, 880), (34.95, 1174.7), (57.1, 587.3), (59.85, 880), (65.4, 1174.7)]:
    put(bell(f), at, .1)
put(thump(40, 1.6), 16.22, .5)  # weight under the crossed-out 8

# --- voice on top, everything ducked under it ---
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", voice_path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
v = np.frombuffer(pcm, np.int16).astype(np.float64) / 32768
v = np.pad(v, (0, max(0, n - len(v))))[:n]
vol = np.convolve(np.abs(v), np.ones(4800) / 4800, mode="same")
mix *= (1 - .3 * np.clip(vol / .05, 0, 1))[:, None]
mix[:, 0] += v; mix[:, 1] += v
mix *= np.clip((LEN - t) / .6, 0, 1)[:, None]
mix /= max(1.0, np.abs(mix).max() / .95)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", out, LEN)
