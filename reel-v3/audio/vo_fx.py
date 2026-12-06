# Studio voice chain: hall reverb with sends that swell on key words, ping-pong echo throws,
# reverse-reverb swells, a low shadow double under the warning, and a soft stereo double.
import numpy as np, wave, json, subprocess
SR = 44100
D = '/tmp/claude-0/s/277133981846/scratchpad/el/'
tm = json.load(open(D + 'timing.json')); T = tm['times']; LEAD = tm['lead']; TOTAL = tm['total']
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
def rd(f):
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)
v = rd(D + 'vo_dry.wav')
N = int(TOTAL * SR) + SR
dry = np.zeros(N, np.float32); i0 = int(LEAD * SR); dry[i0:i0 + len(v)] = v[:N - i0]
rng = np.random.default_rng(7)
def lp(x, a):  # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    # vectorised-ish via cumulative filter in blocks would be faster; plain loop is fine for IRs
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def conv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)].astype(np.float32)
def hall(rt=3.2, seed=0):
    r = np.random.default_rng(seed); L = int(rt * 1.2 * SR); t = np.arange(L) / SR
    bright = r.standard_normal(L) * np.exp(-t * 9); dark = lp(r.standard_normal(L).astype(np.float32), .18) * 2.2 * np.exp(-t * 6.9 / rt)
    h = (bright * .5 + dark).astype(np.float32); pre = int(.03 * SR); h = np.concatenate([np.zeros(pre, np.float32), h])
    for ms, gn in ((13, .5), (21, .35), (34, .3), (47, .22), (66, .15)): h[int(ms / 1000 * SR)] += gn * (1 if r.random() > .5 else -1) * 6
    return h / np.sqrt((h ** 2).sum())
HL, HR = hall(seed=1), hall(seed=2)
# reverb send: base level, swelling on key words
env = np.full(N, 1.0, np.float32)
def swell(t0, t1, g):
    a, b = int(t0 * SR), int(t1 * SR); w = np.hanning(b - a).astype(np.float32); env[a:b] = np.maximum(env[a:b], 1 + (g - 1) * w)
KEYS = [(2, 'एक'), (5, 'देवता'), (6, '3,306'), (8, '33'), (21, 'एक'), (23, 'प्राण'), (24, 'आधार'), (33, 'सिर'), (33, 'जाएगा'), (34, 'था'), (35, 'Part')]
for ph, w in KEYS:
    t = wt(ph, w); swell(t - .3, t + 1.4, 2.6)
swell(T[32][0], T[33][1] + .2, 1.8)
send = dry * env
wetL, wetR = conv(send, HL), conv(send, HR)
# ping-pong echo throws on the big words
thr = np.zeros((N, 2), np.float32)
def throw(t, dur=.7, delay=.36, gains=(.5, .32, .2, .12)):
    a, b = int(t * SR), int((t + dur) * SR); seg = dry[a:b] * np.hanning(b - a).astype(np.float32) ** .3
    seg = lp(seg, .25)
    for k, gn in enumerate(gains):
        s = a + int(delay * (k + 1) * SR); e = min(N, s + len(seg)); thr[s:e, k % 2] += seg[:e - s] * gn
for ph, w in [(2, 'एक'), (21, 'एक'), (23, 'प्राण'), (33, 'जाएगा'), (35, '2')]: throw(wt(ph, w))
# reverse-reverb swells into प्राण and the final question
rev = np.zeros(N, np.float32)
for ph, w, d in [(23, 'प्राण', .7), (34, 'आखिर', .6), (6, '3,306', .6)]:
    t = wt(ph, w); a, b = int(t * SR), int((t + d) * SR); seg = dry[a:b][::-1].copy()
    tail = conv(np.concatenate([seg, np.zeros(int(2.2 * SR), np.float32)]), HL)[::-1]
    tail *= np.linspace(0, 1, len(tail)) ** 2; s = a - (len(tail) - len(seg)); rev[max(0, s):a + len(seg)] += tail[max(0, -s):][:a + len(seg) - max(0, s)] * .9
# a low shadow voice under "...तो तुम्हारा सिर गिर जाएगा!"
t0, t1 = wt(33, 'तो') - .05, T[33][1] + .1
seg = dry[int(t0 * SR):int(t1 * SR)]
wave_ = wave.open(D + '_seg.wav', 'wb'); wave_.setnchannels(1); wave_.setsampwidth(2); wave_.setframerate(SR); wave_.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes()); wave_.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D + '_seg.wav', '-af', 'rubberband=pitch=0.7:formant=preserved', D + '_low.wav'], check=True)
low = rd(D + '_low.wav'); low = low[:len(seg)]
shadow = np.zeros(N, np.float32); shadow[int(t0 * SR):int(t0 * SR) + len(low)] = low * .38
# soft stereo double (Haas)
hz = int(.016 * SR); dbl = np.zeros(N, np.float32); dbl[hz:] = lp(dry, .5)[:-hz] * .16
outL = dry + dbl * 0 + wetL * .2 + thr[:, 0] + rev * .55 + shadow + conv(shadow, HL) * .35
outR = dry + dbl + wetR * .2 + thr[:, 1] + rev * .55 + shadow + conv(shadow, HR) * .35
out = np.stack([outL, outR], 1); out /= np.abs(out).max() / .95
with wave.open(D + 'vo_fx.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('vo_fx', round(N / SR, 2))
