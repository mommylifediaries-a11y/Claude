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

# (start, end, beats, mood): ends are the edit's cuts
SECT = [(0.00, 7.24, 15, 'lofi'), (7.24, 10.28, 6, 'build'), (10.28, 17.16, 14, 'pop'), (17.16, 32.56, 32, 'pop2'),
        (32.56, 35.40, 6, 'hype'), (35.40, 48.88, 28, 'afro'), (48.88, 51.96, 6, 'quiz'), (51.96, 57.60, 12, 'outro')]
# F major: Fmaj7 - Am7 - Dm7 - Bbmaj7, one chord per bar
CH = [(41, [53, 57, 60, 64]), (45, [57, 60, 64, 67]), (38, [53, 57, 60, 62]), (46, [50, 53, 57, 62])]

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

# ---- write the score
bar = 0; KICKS = []
for (a, b, nb, mood) in SECT:
    bt = (b - a) / nb
    for k in range(nb):
        t = a + k * bt; beat = k % 4
        if beat == 0 and k > 0: bar += 1
        root, chord = CH[bar % 4]
        last = (k == nb - 1)
        if mood == 'lofi':
            if beat == 0 and t > .7: [add('keys', keys(m, bt * 3.6, .16), t + .012 * j, 1, (j - 1.5) * .3) for j, m in enumerate(chord)]
            if t > .7:
                if beat in (0, 2): add('drums', kick(.55, True), t); KICKS.append(t)
                if beat == 2: add('drums', kick(.35, True), t + bt * .75)
                if beat in (1, 3): add('drums', S_hit('claps', 'solo', .35), t, .5, .1)
                add('drums', S_hit('hihat', 'closed', .25), t + bt / 2, .35, .3)
            if beat == 0: add('bass', bass(root, bt * 1.6, .35), t)
        elif mood == 'build':
            if k == 0: add('fx', noise_riser(b - a), t, .5)
            sub = 2 if k < 2 else (4 if k < 4 else 8)              # snare roll speeding up
            for s in range(sub):
                add('drums', S_hit('snare', 'on', .25 + .5 * (t - a) / (b - a)), t + s * bt / sub, .35, 0)
            add('keys', pluck(chord[0] + 12 + 2 * k, .18, 2500), t, 1, 0)
        elif mood in ('pop', 'pop2', 'hype'):
            add('drums', kick(.9), t); KICKS.append(t)
            add('drums', S_hit('hihat', 'open' if mood != 'hype' else 'closed', .35), t + bt / 2, .3, .25)
            if beat in (1, 3): add('drums', S_hit('claps', 'group', .6), t, .55, -.05)
            if mood == 'hype':
                for s in range(4): add('drums', S_hit('shaker', None, .5), t + s * bt / 4, .35, -.3)
            for e8 in range(2):                                   # octave-bouncing bass on 8ths
                add('bass', bass(root + 12 * e8, bt * .45, .45), t + e8 * bt / 2)
            pat = [0, 2, 1, 3]                                    # chord pluck on the off-beats
            add('keys', pluck(chord[pat[beat]] + 12, .22), t + bt / 2, 1, .25 * (1 if beat % 2 else -1))
            if mood == 'pop2' and beat in (0, 2):                 # vibraphone hook
                mel = [72, 69, 72, 74, 72, 67, 69, 65]
                add('top', S_note('vibraphone', mel[(bar * 2 + beat // 2) % 8], bt * 1.8, .45), t, .55, .2)
            if k == 0 and mood != 'hype': add('fx', S_hit('crash', None, .55), t, .35, 0)
            if last: add('drums', S_hit('snare', 'on', .7), t + bt / 2, .3); add('drums', S_hit('snare', 'on', .8), t + bt * .75, .35)
        elif mood == 'afro':
            add('drums', kick(.8), t); KICKS.append(t)
            for s, (v, var) in enumerate([(.5, None), (.35, None), (.6, None), (.3, None)]):
                add('drums', S_hit('conga', s % 3, v), t + s * bt / 4, .45, .35 if s % 2 else -.35)
            if beat in (1, 3): add('drums', S_hit('claves', None, .45), t + bt * .5, .3, .4)
            add('drums', S_hit('shaker', None, .35), t + bt / 2, .25, -.3)
            add('bass', bass(root, bt * .7, .5), t)
            if beat in (0, 2):
                arp = [chord[0], chord[2], chord[1], chord[3]]
                for j in range(4): add('top', S_note('marimba', arp[j] + 12, bt * .5, .55), t + j * bt / 4, .45, (j - 1.5) * .2)
            if k == 0: add('fx', S_hit('crash', None, .5), t, .3, 0)
        elif mood == 'quiz':                                      # music steps back: tick-tock only, the "wrong answer" buzzer speaks
            add('drums', S_hit('woodblock', None, .55 if beat % 2 == 0 else .4), t, .4, -.3 if beat % 2 == 0 else .3)
            if beat == 0: add('bass', bass(38, bt * .5, .4), t)
        elif mood == 'outro':
            if k == 0:
                add('fx', S_hit('crash', None, .5), t, .3, 0)
                [add('keys', keys(m, 5.0, .2), t + .02 * j, 1, (j - 1.5) * .3) for j, m in enumerate([53, 57, 60, 64, 69])]
                add('bass', bass(41, 5.0, .4), t)
            if k < 8: add('drums', kick(.6, True), t) if beat in (0, 2) else add('drums', S_hit('claps', 'solo', .35), t, .45)
            if k < 8: KICKS.append(t)
            sp = [84, 81, 79, 77, 76, 72, 74, 72, 77, 76, 72, 69]
            add('top', S_note('hand_chimes', sp[k], bt * 2, .5), t + bt / 2, .4, (k % 3 - 1) * .4)
    if mood == 'lofi': add('fx', crackle(b - a + 1), a, .6)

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
