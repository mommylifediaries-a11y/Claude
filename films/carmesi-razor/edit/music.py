# Original score for the Carmesi reel, written in code. Every sound is synthesised here or comes from
# CC0 sample libraries (VCSL, VSCO 2 CE), so the music is fully royalty free.
# Sections follow the edit: each section's beat grid starts exactly on its cut, so the big changes land on the picture.
# Run with the lemo-opuscar python:  ~/lemo-opuscar/.venv/bin/python edit/music.py  -> edit/music.wav
import os, sys, numpy as np, soundfile as sf
LIB = os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LIB)
from core.audio import sampler as S
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000; DUR = 57.6; N = int(DUR * SR) + SR
S.seed(7); rng = np.random.default_rng(7)

bufs = {k: np.zeros((N, 2), np.float32) for k in ['drums', 'bass', 'keys', 'top', 'fx']}
def add(bus, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(pan, 0)), sig * (1 + min(pan, 0))], 1)
    n = min(len(sig), N - i); bufs[bus][i:i + n] += sig[:n] * g
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a=.005, r=.2):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)

# ---- synth voices
def kick(v=1.0, soft=False):
    t = np.arange(int(.42 * SR)) / SR
    f = 48 + 95 * np.exp(-t / .045); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / (.16 if soft else .22)); x += .25 * np.sin(2 * ph) * np.exp(-t / .05)
    if not soft: x[:240] += rng.normal(0, .35, 240) * np.linspace(1, 0, 240)
    return (x * v).astype(np.float32)
def keys(m, dur, v=.5):          # soft electric piano (FM), warm and round
    n = int((dur + .8) * SR); t = np.arange(n) / SR; f = hz(m)
    idx = 1.6 * np.exp(-t / .35)
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) + .18 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .3)
    e = np.minimum(1, t / .006) * np.exp(-t / 1.6); e[int(dur * SR):] *= np.exp(-(t[int(dur * SR):] - dur) / .18)
    return (x * e * v * (1 + .12 * np.sin(2 * np.pi * 4.5 * t))).astype(np.float32)
def pluck(m, v=.5, br=3500, dec=.28):   # bright pop pluck: two detuned saws through a closing filter
    n = int(.9 * SR); t = np.arange(n) / SR; f = hz(m)
    x = ((t * f * 1.003) % 1 - .5) + ((t * f * .997) % 1 - .5)
    y = np.zeros(n); a = 0.0; cut = 300 + br * np.exp(-t / .09)
    k = 1 - np.exp(-2 * np.pi * cut / SR)
    for i in range(n): a += k[i] * (x[i] - a); y[i] = a
    return (y * env(n, .002, dec) * v).astype(np.float32)
def bass(m, dur, v=.6):
    n = int((dur + .05) * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .18 * np.sin(6 * np.pi * f * t)   # harmonics so it speaks on phones
    e = np.minimum(1, t / .008) * np.minimum(1, (dur + .05 - t) / .04).clip(0)
    return (x * e * v).astype(np.float32)
def noise_riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    out = np.zeros(n); seg = 2400
    for s in range(0, n, seg):
        p = s / n; c = 400 * (30 ** p)
        out[s:s + seg] = hp(lp(x[s:s + seg], min(c * 1.6, 18000)), c)
    return (out * (t / dur) ** 2 * .5).astype(np.float32)
def crackle(dur):
    n = int(dur * SR); x = lp(rng.normal(0, .02, n), 3000)
    clicks = rng.random(n) < 6 / SR; x[clicks] += rng.normal(0, .5, clicks.sum())
    return hp(x, 500).astype(np.float32)
def S_hit(name, var=None, v=.7):
    try: return S.hit(name, var, v)
    except Exception: return np.zeros(1, np.float32)
def S_note(name, m, d, v=.6):
    try: return S.note(name, m, d, vel=v)
    except Exception: return np.zeros(1, np.float32)

# ONE steady upbeat pop track at 126 BPM. The grid is set so the big cuts land on downbeats:
# 0.76 (first cut), 10.27 (pack reveal), 48.86 (myth) and 52.15 (end card) are all bar starts.
BPM = 126.0; BT = 60 / BPM; OFF = 0.27
def tb(k): return OFF + k * BT                     # time of beat k (bars start at k = 1, 5, 9, ...)
CH = [(41, [57, 60, 64, 65]), (36, [55, 60, 64, 67]), (38, [57, 62, 65, 69]), (34, [58, 62, 65, 70])]   # F  C  Dm  Bb
MEL = [(0, 72), (1, 69), (1.5, 72), (2, 74), (3, 72), (4, 69), (5, 65), (5.5, 67), (6, 69), (7, None)]   # 2-bar hook (beats)
CUTS = [0.76, 1.88, 3.52, 4.6, 7.24, 10.28, 11.92, 13.36, 14.48, 15.16, 17.16, 18.68, 20.04, 23.04, 24.76, 26.48, 28.4, 30.0,
        31.36, 32.56, 35.4, 37.44, 38.8, 40.24, 41.04, 42.92, 44.04, 44.76, 45.72, 47.04, 48.88, 50.0, 51.96]
KICKS = []
DROP, BREAK, BACK, END = 21, 102, 109, 121          # beat numbers
for k in range(0, END):
    t = tb(k); beat = (k - 1) % 4; barn = (k - 1) // 4
    root, chord = CH[barn % 4]
    intro = k < DROP; brk = BREAK <= k < BACK
    bri = 1400 if intro else 3800                   # intro is the same groove, just filtered and lighter
    if t > DUR: break
    if brk:                                          # myth: groove pauses, quiz tick-tock, the buzzer speaks
        add('drums', S_hit('woodblock', None, .55 if beat % 2 == 0 else .4), t, .35, -.3 if beat % 2 == 0 else .3)
        if beat == 0: add('bass', bass(root, BT * .4, .35), t)
        if k == BACK - 1:                            # pickup back into the groove
            for s in range(4): add('drums', S_hit('snare', 'on', .4 + .1 * s), t + s * BT / 4, .3)
        continue
    # drums
    if k >= 1:
        if intro: 
            if beat in (0, 2): add('drums', kick(.55, True), t); KICKS.append(t)
        else: add('drums', kick(.95), t); KICKS.append(t)
        if beat in (1, 3): add('drums', S_hit('claps', 'group', .6 if not intro else .4), t, .5 if not intro else .35, -.05)
        add('drums', S_hit('hihat', 'closed', .3), t + BT / 2, .28 if not intro else .2, .25)
        if not intro and beat % 2 == 1: add('drums', S_hit('hihat', 'open', .25), t + BT / 2, .14, .3)
        if 32.4 < t < 35.4:                          # fast montage: shaker 16ths lift the energy
            for s in range(4): add('drums', S_hit('shaker', None, .5), t + s * BT / 4, .3, -.3)
    # bass: bouncy octave 8ths after the drop
    if k >= 1:
        if intro:
            if beat == 0: add('bass', bass(root, BT * 1.8, .35), t)
        else:
            for e8 in range(2): add('bass', bass(root + 12 * e8, BT * .42, .45), t + e8 * BT / 2)
    # chords: off-beat plucks
    if k >= 1:
        pat = [0, 2, 1, 3]
        add('keys', pluck(chord[pat[beat]], .2, bri), t + BT / 2, 1, .25 * (1 if beat % 2 else -1))
        if beat == 0: add('keys', pluck(chord[0] - 12, .12, bri * .6, .5), t, 1, 0)
    # hook melody after the drop (pluck + glockenspiel sparkle), every bar pair
    if not intro and beat == 0 and barn % 2 == (((DROP - 1) // 4) % 2):
        for off, m in MEL:
            if m is None: continue
            add('top', pluck(m, .22, 5000, .22), t + off * BT, 1, .15)
            add('top', S_note('glockenspiel', m + 12, BT * .5, .35), t + off * BT, .25, -.2)
    if k == DROP - 8: add('fx', noise_riser(8 * BT), t, .45)          # build into the drop
    if DROP - 4 <= k < DROP:
        for s in range(2 if k < DROP - 2 else 4): add('drums', S_hit('snare', 'on', .35 + .1 * (k - DROP + 4)), t + s * BT / (2 if k < DROP - 2 else 4), .3)
    if k in (DROP, BACK): add('fx', S_hit('crash', None, .55), t, .35, 0)
# accents on cuts that sit on the grid (within 2 frames): a light snap so the edit and the beat hit together
for c in CUTS:
    q = round((c - OFF) / (BT / 2)) * (BT / 2) + OFF
    if abs(q - c) <= .08 and not (tb(BREAK) <= q < tb(BACK)): add('fx', S_hit('claps', 'solo', .45), q, .22, .2)
# ending: a final chord on the last downbeat
tE = tb(117)
for j, m in enumerate([53, 57, 60, 65, 69]): add('keys', keys(m, 2.0, .2), tE + .01 * j, 1, (j - 2) * .25)
# ---- mix: sidechain pump from the kick, gentle room, master
pump = np.ones(N, np.float32)
for t in KICKS:
    i = int(t * SR); n = min(int(.22 * SR), N - i)
    if n > 0: pump[i:i + n] = np.minimum(pump[i:i + n], .55 + .45 * (np.arange(n) / n) ** .7)
mix = bufs['drums'] * .9 + (bufs['bass'] * .8 + bufs['keys'] + bufs['top']) * pump[:, None] + bufs['fx'] * .7
mix = mix + S.room(lp(mix, 6000), size=.35, mix=.12) * .6
mix = hp(mix, 35)
mix = mix[:int(DUR * SR)]
fade = np.ones(len(mix)); fo = int(.6 * SR); fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]
mix = mix / (np.abs(mix).max() + 1e-9) * .9
sf.write(os.path.join(HERE, 'music.wav'), mix.astype(np.float32), SR, subtype='PCM_16')
print('music.wav', round(len(mix) / SR, 2), 's')
