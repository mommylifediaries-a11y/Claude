# Music bed + sound effects for the Moolank 1 reel, all synthesised here (no samples, no AI).
# Usage: python sound.py <voice.mp3> <length_s> <out.wav>
import sys, subprocess, numpy as np, wave
SR = 48000
voice_path, LEN, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
n = int(LEN * SR); t = np.arange(n) / SR
rng = np.random.default_rng(7)
mix = np.zeros((n, 2))

def env(length, a=.01, r=.3):
    k = np.arange(int(length * SR)) / SR
    return np.minimum(1, k / a) * np.exp(-k / r)
def put(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if i >= n or j <= i: return
    s = sig[:j - i] * gain
    mix[i:j, 0] += s * (1 - pan) ** .5; mix[i:j, 1] += s * (1 + pan) ** .5
def tone(f, length, a=.005, r=.6, harm=(1, .5, .25)):
    k = np.arange(int(length * SR)) / SR
    return sum(h * np.sin(2 * np.pi * f * (m + 1) * k) for m, h in enumerate(harm)) * env(length, a, r)
def noise(length): return rng.standard_normal(int(length * SR))
def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def whoosh(length=.7, rise=True):
    x = noise(length); k = np.linspace(0, 1, len(x))
    shape = np.sin(np.pi * (k if rise else 1 - k) ** (1.6 if rise else .6))
    hp = x - lowpass(x, 300)
    return lowpass(hp, 5000) * shape * .5
def boom(f=48, length=1.6):
    k = np.arange(int(length * SR)) / SR
    return (np.sin(2 * np.pi * (f + 60 * np.exp(-k * 18)) * k) * np.exp(-k / .45) + lowpass(noise(length), 160) * np.exp(-k / .2) * 1.2)
def chime(f, length=2.2): return tone(f, length, .002, .7, (1, .35, .12, .05)) + tone(f * 2.76, length, .002, .25, (.2,))
def shimmer(length=1.6):
    s = np.zeros(int(length * SR))
    for i in range(14):
        f = 1800 + rng.random() * 3200; at = rng.random() * length * .6
        c = tone(f, .5, .002, .12, (1,)) * .25; a = int(at * SR); s[a:a + len(c)] += c[:len(s) - a]
    return s
def thunder(length=2.4):
    x = noise(length); k = np.arange(len(x)) / SR
    crack = (x - lowpass(x, 900)) * np.exp(-k / .08) * 1.4
    roll = lowpass(x, 220) * (np.exp(-k / .9)) * 3.0
    return crack + roll
def coin():
    return sum(tone(f, .7, .001, .18, (1, .3)) for f in (3100, 4700, 6200)) * .4

# --- music bed: D drone with a slow pad (Dm -> Bb -> F -> C), swelling with the story ---
drone = (np.sin(2 * np.pi * 73.42 * t) + .5 * np.sin(2 * np.pi * 110.0 * t) + .3 * np.sin(2 * np.pi * 146.83 * t)) * (.6 + .4 * np.sin(2 * np.pi * .1 * t))
pad = np.zeros(n)
chords = [(0, [293.66, 349.23, 440.0]), (5.4, [233.08, 293.66, 349.23]), (9.9, [261.63, 349.23, 440.0, 523.25]), (14.9, [220.0, 261.63, 329.63])]
for ci, (st, fs) in enumerate(chords):
    en = chords[ci + 1][0] if ci + 1 < len(chords) else LEN
    i, j = int(st * SR), int(min(en + .8, LEN) * SR)
    k = np.arange(j - i) / SR; L = (j - i) / SR
    e = np.minimum(1, k / 1.2) * np.minimum(1, (L - k) / .8)
    pad[i:j] += sum(np.sin(2 * np.pi * f * k + np.sin(2 * np.pi * .3 * k) * .4) for f in fs) * e / len(fs)
bed = drone * .05 + pad * .07
cool = np.clip((t - 14.9) / .5, 0, 1) * (t < 20.4)
bed *= (1 - .35 * cool)
mix[:, 0] += bed; mix[:, 1] += bed
# soft pulse (heartbeat-like) under the hook and the 8 section
for b in np.arange(0.2, 5.2, .75): put(boom(55, .6) * .5, b, .12)
for b in np.arange(14.95, 20.0, .62): put(boom(45, .5) * .5, b, .14)

# --- effects, synced to the picture ---
put(boom(40, 2.0), 0.03, .55); put(shimmer(2.0), 0.1, .5)
for i, (at, f) in enumerate([(1.29, 880), (1.94, 988), (2.68, 1108), (3.65, 1318)]):
    put(chime(f), at, .32, pan=(-.4, .4, -.4, .4)[i])
put(whoosh(.55), 3.95, .5); put(boom(52, 1.4), 4.48, .6); put(chime(587.33 * 2, 2.5), 4.5, .25)
put(whoosh(.7), 5.85, .35); put(whoosh(.7), 6.2, .45); put(shimmer(1.4), 6.6, .45)
put(whoosh(.5), 8.3, .45); put(boom(60, 1.0), 8.66, .4); put(shimmer(2.2), 8.66, .8); put(shimmer(2.0), 8.9, .6)
put(whoosh(.9), 9.2, .45); put(boom(50, 1.3), 9.9, .5); put(chime(1174.66, 2.5), 9.95, .25)
for k in range(7): put(chime(1318.5 * 2 ** (k / 12 * 2), 1.0), 11.55 + k * .28, .12, pan=(k % 2 - .5) * .8)
put(chime(1760, 2.0), 13.72, .25)
put(whoosh(.6), 14.55, .5); put(boom(38, 1.8), 14.9, .6)
put(thunder(), 16.22, .7); put(boom(34, 2.0), 16.22, .6)
put(whoosh(.6), 16.7, .4); put(coin(), 17.2, .5); put(coin(), 17.45, .35); put(coin(), 17.7, .3)
put(boom(70, .5), 18.05, .55); put(tone(220, .4, .002, .15, (1, .6, .4, .2)), 18.05, .3)

# --- voice on top, music ducked under it ---
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", voice_path, "-t", str(LEN), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
v = np.frombuffer(pcm, np.int16).astype(np.float64) / 32768
v = np.pad(v, (0, max(0, n - len(v))))[:n]
vol = np.convolve(np.abs(v), np.ones(4800) / 4800, mode="same")
duck = 1 - .35 * np.clip(vol / .05, 0, 1)
mix *= duck[:, None]
mix[:, 0] += v * .95; mix[:, 1] += v * .95
fade = np.clip((LEN - t) / .5, 0, 1); mix *= fade[:, None]
mix /= max(1.0, np.abs(mix).max() / .95)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", out, LEN)
