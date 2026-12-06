import json, numpy as np, wave
D = '/tmp/claude-0/s/277133981846/scratchpad/el/'
tm = json.load(open(D + 'timing.json')); T = tm['times']; TOT = tm['total']
CH = json.load(open(D + 'chunks.json'))
def wt(ph, w, k=0):
    n = 0
    for c in CH:
        if c['ph'] == ph:
            for x, t in zip(c['words'], c['times']):
                if w in x:
                    if n == k: return t
                    n += 1
    raise KeyError((ph, w))
TS = wt(33, 'गिर')
SR = 44100
N = int(TOT * SR) + SR
rng = np.random.default_rng(3)
out = np.zeros(N, np.float32)

def ks(freq, dur, decay=.9985, bright=.5):
    n = int(dur * SR); p = int(SR / freq)
    buf = (rng.random(p) * 2 - 1).astype(np.float32)
    buf = np.convolve(buf, [bright, 1 - bright], 'same').astype(np.float32)
    y = np.zeros(n, np.float32)
    for i in range(n):
        y[i] = buf[i % p]
        buf[i % p] = decay * .5 * (buf[i % p] + buf[(i + 1) % p])
    return y

# tanpura: Pa Sa Sa sa, ~1.0 s per pluck, pre-synthesised strings reused
sa = 130.81
strings = [ks(sa * 3 / 4, 5.0), ks(sa, 5.0), ks(sa, 5.0, .9987, .45), ks(sa / 2, 6.0, .999, .6)]
for k in range(len(strings)):
    s = strings[k]; s = np.tanh(s * 2.2) * .5 + s * .5  # a little jawari buzz
    strings[k] = s / np.abs(s).max()
drone = np.zeros(N, np.float32)
t, k = 0.0, 0
while t < TOT + 1:
    s = strings[k % 4]; i = int(t * SR); j = min(N, i + len(s))
    drone[i:j] += s[:j - i] * (.9 if k % 4 else .75)
    t += 1.05 if k % 4 != 3 else 1.6; k += 1
# warm pad
tt = np.arange(N) / SR
drone += .25 * (np.sin(2 * np.pi * sa / 2 * tt) + .5 * np.sin(2 * np.pi * sa * 3 / 4 * tt)) * (0.75 + .25 * np.sin(2 * np.pi * .07 * tt))
# envelope: fade in, duck under the warning silence, return for the end
env = np.ones(N, np.float32)
def ramp(a, b, v0, v1):
    i, j = int(a * SR), int(b * SR); env[i:j] = np.linspace(v0, v1, j - i)
ramp(0, 2.0, 0, 1)
ramp(T[32][0] - .1, T[32][0] + 1.6, 1, .45); env[int((T[32][0] + 1.6) * SR):int((T[33][0] + .15) * SR)] = .45
ramp(T[33][0] + .15, T[33][0] + .75, .45, 0); env[int((T[33][0] + .75) * SR):int(T[34][0] * SR)] = 0
ramp(T[34][0], T[34][0] + 1.6, 0, .8); env[int((T[34][0] + 1.6) * SR):] = .8
ramp(TOT - 1.2, TOT, .8, .3)
out += drone / np.abs(drone).max() * env * .16

def add(sig, at, gain):
    i = int(at * SR); j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * gain

def bell(f0=660, dur=3.5):
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 1.6), (2.76, .5, 2.6), (5.4, .25, 4), (8.93, .12, 6)])
    return (y / 1.9).astype(np.float32)

def thump(f=52, dur=.35):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t * (1 - .3 * t)) * np.exp(-t * 14)).astype(np.float32)

def whoosh(dur=1.0):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    for a in (.02, .05):  # crude low-pass
        y = np.zeros(n, np.float32); acc = 0.0
        for i in range(0, n):
            acc += a * (x[i] - acc); y[i] = acc
        x = y
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x / np.abs(x).max() * e

def boom(dur=2.4):
    t = np.arange(int(dur * SR)) / SR
    f = 70 * np.exp(-t * 1.2) + 28
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t * 1.6)).astype(np.float32)

W = whoosh(1.1)
for at in (T[2][0] - .7, T[3][0] - .6, T[5][0] + .9, T[8][0] - .6, T[25][0] - .7, T[26][0] - .5, T[32][0] - .5, T[34][0] - .6):
    add(W, at, .22)
B = bell(); Bh = bell(990, 2.5); Bl = bell(440, 4)
add(B, wt(2, 'एक') + .1, .22)            # सिर्फ़ एक
add(Bl, T[8][0] + .3, .25)    # 33
for i, ph in enumerate(range(10, 15)):
    add(Bh, T[ph][0], .12)    # each group of the 33
add(B, T[21][1] - .4, .25)   # आखिर में एक
add(Bl, T[23][0], .28)       # प्राण
add(Bl, wt(26, 'करोड़'), .18); add(Bh, wt(27, 'प्रकार'), .14)  # कोटि: करोड़ / प्रकार
add(boom(), TS, .6)          # सिर गिर जाएगा
add(Bl, T[35][0], .22)       # Part 2
# heartbeat through the countdown, speeding up
t, gap = T[16][0] - .2, .82
while t < T[21][1]:
    add(thump(), t, .5); add(thump(46), t + .16, .35); t += gap; gap = max(.46, gap * .9)
# breath swell under प्राण
add(whoosh(2.2), T[23][0] - 1.2, .18)

out = np.clip(out, -1, 1)
def blip(f=880, dur=.12):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 40)).astype(np.float32)
for at in (wt(6, '3,306'), wt(8, '33')): add(blip(660, .2), at, .28)
for ph in range(10, 15): add(blip(1320), T[ph][0] + .3, .12)
for at in (wt(17, '6'), wt(18, '3'), wt(19, '2'), wt(20, 'डेढ़')): add(blip(990), at, .16)
t = T[32][0]
while t < TS - .3: add(thump(), t, .55); add(thump(46), t + .16, .38); t += .7
out = np.clip(out, -1, 1)
with wave.open('/tmp/claude-0/s/277133981846/scratchpad/el/bed4.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print('bed', round(N / SR, 1))
