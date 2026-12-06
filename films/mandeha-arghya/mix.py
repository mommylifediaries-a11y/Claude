# Score + foley + voice -> out/mix.wav  (run with the library's .venv python; LIB in the environment)
# Music: Raga Bhairav on D (the dawn raga): tanpura drone, harp, flute (bansuri line), strings, chimes, frame drum.
import os, sys, subprocess, numpy as np
LIB = os.environ.get('LIB', '/root/lemo-opuscar'); sys.path.insert(0, f'{LIB}/core/audio')
import sampler as S
from sfx import SR, noise, bp, lp, hp, env_exp, t_, add, compress, limit, norm, whoosh, rumble, thump
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/out'; os.makedirs(OUT, exist_ok=True)
S.seed(7); rng = np.random.default_rng(5)

VO_AT = 0.4
T = [0, 6.7, 11.0, 13.8, 22.0, 26.8, 32.5, 41.7, 48.1, 54.4, 64.2, 72.35, 76.2, 79.3]; DUR = 87.2
N = int(DUR * SR)
def st(x, pan=0.0): x = np.asarray(x, np.float32); return np.stack([x * np.sqrt(.5 - pan / 2), x * np.sqrt(.5 + pan / 2)], 1)
def place(buf, x, at, g=1.0):
    i = int(at * SR); x = x if x.ndim == 2 else st(x); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g

# ---------------------------------------------------------------- Bhairav on D
SA = 62  # D4
BH = [0, 1, 4, 5, 7, 8, 11]          # S r G m P d N
def sw(deg, octv=0): return SA + BH[deg % 7] + 12 * (deg // 7 + octv)

ev = []
def harp_arp(t0, t1, degs, step=.28, vel=.42, oct_=-1, pan=0):
    t, i = t0, 0
    while t < t1 - .1:
        ev.append(dict(t=t, inst='harp', pitch=sw(degs[i % len(degs)], oct_), dur=2.5, vel=vel * (.85 + .3 * rng.random()), pan=pan + (rng.random() - .5) * .3)); t += step; i += 1
def pad(t0, t1, pitches, vel=.32, inst='violas'):
    for p in pitches: ev.append(dict(t=t0, inst=('violas' if inst.startswith('violins') and p < 55 else inst), pitch=p, dur=t1 - t0, vel=vel, attack=.9, release=1.2, pan=(rng.random() - .5) * .6))
def flute(t0, phrase, vel=.5):
    t = t0
    for deg, d in phrase:
        if deg is not None: ev.append(dict(t=t, inst='flute', pitch=sw(deg, 1 if deg < 7 else 0), dur=d * .95, vel=vel, attack=.06, release=.4, pan=.15))
        t += d
def chime(t, deg=7, vel=.45): ev.append(dict(t=t, inst='hand_chimes', pitch=sw(deg, 1), dur=3, vel=vel, pan=(rng.random() - .5) * .8))
def glock(t, degs, vel=.35, step=.09):
    for k, d in enumerate(degs): ev.append(dict(t=t + k * step, inst='glockenspiel', pitch=sw(d, 1), dur=2, vel=vel, pan=.3 - k * .15))
def drum(t, v='large', vel=.8): ev.append(dict(t=t, inst='frame_drum', pitch=v, vel=vel, pan=0))

# 1 hook (0-6.7): mysterious — low strings + slow harp, flute rises
pad(0, 6.9, [SA - 24, SA - 17, SA - 12], .26, 'cellos')
harp_arp(.2, 6.6, [0, 4, 7, 8, 7, 4], .46, .36)
flute(1.0, [(0, .6), (1, .4), (2, .8), (3, .5), (4, 1.4), (5, .4), (4, 1.0)], .42)
# 2 kitchen (6.7-11): music drops to a held fifth; chime when the lota lights
pad(6.7, 11.1, [SA - 12, SA - 5], .22, 'violas'); chime(6.7 + 2.0, 7, .55); glock(6.7 + 2.05, [7, 9, 11], .3)
# 3 Mandeha (11-13.8): gong + low drum under the title
ev.append(dict(t=11.15, inst='gong2', pitch='big', vel=.55, pan=0)); drum(11.15, 'large', .7)
pad(11.0, 13.9, [SA - 24, SA - 23], .28, 'cellos')
# 4 curse (13.8-22): pizzicato motion, crumble by day, smoky low notes by night
harp_arp(13.9, 18.0, [0, 1, 4, 7, 4, 1], .3, .36)
pad(13.8, 18.0, [SA - 12, SA - 5, SA], .22, 'violins')
pad(18.0, 22.1, [SA - 24, SA - 23, SA - 12], .26, 'cellos')
for k in range(8): ev.append(dict(t=19.4 + k * .3, inst='cellos_pizz', pitch=sw([0, 1, 0, 8, 7, 8, 7, 4][k], -2), dur=.4, vel=.55, pan=-.2))
# 5 yudh (22-26.8): drums build, hit on "yudh"
for k in range(10): drum(22.2 + k * .33, 'small' if k % 2 else 'large', .35 + .05 * k)
YUDH = 24.96 + VO_AT; drum(YUDH, 'large', 1.0); ev.append(dict(t=YUDH, inst='timpani', pitch='D3', dur=2.5, vel=.9, pan=0)); ev.append(dict(t=YUDH, inst='sus_cymbal', pitch='cresc', vel=.4, pan=0))
pad(22.0, 26.4, [SA - 24, SA - 17, SA - 11], .34, 'cellos')
# 6 the question (26.8-32.5): near-silence, then the answer lands on a warm chord
pad(26.8, 30.6, [SA - 12, SA - 5], .16, 'violas')
AAP = 30.56 + VO_AT
harp_arp(AAP, 32.6, [0, 4, 7, 11, 14], .12, .5, 0)
pad(AAP, 33.0, [SA - 12, SA - 5, SA + 4], .3, 'violins'); chime(AAP, 7, .5)
# 7 arghya (32.5-41.7): the main theme — flute over flowing harp, strings swell; glock as the water pours; chime on the title
harp_arp(32.6, 41.6, [0, 4, 7, 8, 11, 8, 7, 4], .24, .38, -1)
pad(32.5, 37.0, [SA - 12, SA - 5, SA], .3, 'violins'); pad(37.0, 41.8, [SA - 10, SA - 5, SA + 2], .3, 'violins')
flute(33.2, [(7, .5), (8, .25), (7, .25), (4, .8), (5, .4), (4, .4), (2, .6), (1, .4), (0, 1.4), (None, .4), (4, .4), (5, .4), (7, .8), (8, .4), (11, .4), (14, 1.8)], .5)
for k in range(5): glock(32.5 + 5.6 + k * .45, [14 - k, 11 - k], .22, .12)
chime(32.5 + 7.2, 7, .55); chime(32.5 + 7.35, 11, .45)
# 8 vajra (41.7-48.1): bolts — drum + timpani on each strike, tremolo strings
BOLTS = [41.7 + 2.2 + k * .55 for k in range(6)]
pad(41.7, 48.2, [SA - 12, SA - 11, SA - 5], .3, 'violins_trem')
for k, b in enumerate(BOLTS): drum(b, 'large', .8); ev.append(dict(t=b, inst='timpani', pitch=['D3', 'A2', 'G2'][k % 3], dur=2, vel=.75, pan=0))
ev.append(dict(t=BOLTS[-1] + .4, inst='crash', pitch=None, vel=.45, pan=0))
# 9 grey (48.1-54.4): everything thins: one low line and the drone
pad(48.1, 54.5, [SA - 24, SA - 23], .22, 'cellos')
for k, d in enumerate([8, 7, 5, 4, 1, 0]): ev.append(dict(t=48.6 + k * .95, inst='harp', pitch=sw(d, -2), dur=3, vel=.32, pan=-.2))
# 10 science (54.4-64.2): colour returns — brighter, D major (Bilawal): harp + flute, light pizz
MAJ = [0, 2, 4, 5, 7, 9, 11]
def mj(deg, o=0): return SA + MAJ[deg % 7] + 12 * (deg // 7 + o)
t = 54.5
while t < 64.0:
    for k, d in enumerate([0, 4, 7, 9, 7, 4]): ev.append(dict(t=t + k * .22, inst='harp', pitch=mj(d, -1), dur=2, vel=.36, pan=.2));
    t += 1.32
pad(54.4, 59.0, [SA - 12, SA - 5, SA + 4], .26, 'violins'); pad(59.0, 64.3, [SA - 10, SA - 3, SA + 2], .26, 'violins')
for k, d in enumerate([4, 5, 7, 9, 7, 5, 4, 2, 4]): ev.append(dict(t=56.6 + k * .5, inst='flute', pitch=mj(d, 1), dur=.48, vel=.42, attack=.05, release=.3, pan=.1))
# 11 the sill (64.2-72.35): gentle — hang / kalimba-like plucks with harp
for k in range(14): ev.append(dict(t=64.4 + k * .56, inst='harp', pitch=mj([0, 2, 4, 7, 4, 2][k % 6], 0), dur=2, vel=.3, pan=-.2 + .4 * (k % 2)))
pad(64.2, 72.4, [SA - 12, SA - 5], .2, 'violas'); chime(69.2 + VO_AT, 7, .45)
# 12 the sleeper (72.35-76.2): playful pizzicato
for k, d in enumerate([0, 4, 7, 4, 9, 7, 4, 2, 0, 4, 7, 11]): ev.append(dict(t=72.5 + k * .3, inst='violins_pizz', pitch=mj(d, 0), dur=.3, vel=.55, pan=.2))
for k in range(6): ev.append(dict(t=72.5 + k * .6, inst='cellos_pizz', pitch=mj(0 if k % 2 == 0 else 4, -2), dur=.4, vel=.6, pan=-.2))
# 13 they return (76.2-79.3): dark Bhairav again, rising low strings, drum
pad(76.2, 79.4, [SA - 24, SA - 23, SA - 17], .3, 'cellos'); drum(76.3, 'large', .7); drum(77.96 + VO_AT, 'large', .9)
ev.append(dict(t=76.2, inst='sus_cymbal', pitch='cresc', vel=.35, pan=0))
# 14 ending (79.3-87.2): the theme on flute once more, harp, resolve on Sa
harp_arp(79.4, 86.4, [0, 4, 7, 8, 7, 4], .3, .36)
pad(79.3, 87.2, [SA - 12, SA - 5, SA], .26, 'violins')
flute(80.0, [(7, .6), (8, .3), (7, .3), (4, .9), (5, .45), (4, .45), (1, .7), (0, 2.6)], .45)
chime(85.6, 7, .4); chime(85.75, 11, .35)

print('rendering score…', len(ev), 'events')
music = S.render(ev, dur=DUR + 3, master=False)[:N]
if len(music) < N: music = np.vstack([music, np.zeros((N - len(music), 2), np.float32)])

# tanpura drone: Pa Sa Sa Sa(low), jawari buzz = rich harmonics with a moving formant
def tanpura_pluck(f, d=3.0):
    tt = t_(d); x = np.zeros_like(tt)
    for h in range(1, 18): x += np.sin(2 * np.pi * f * h * tt + rng.random() * 6) / h ** .9 * (1 + .6 * np.sin(2 * np.pi * (.6 + h * .05) * tt))
    x *= env_exp(d, 1.3) * (1 - np.exp(-tt / .01))
    return lp(x, 2600) * .06
drone = np.zeros((N, 2), np.float32)
cycle = [(SA - 17, 0), (SA - 12, .2), (SA - 12, -.2), (SA - 24, 0)]
t = 0.0; k = 0
while t < DUR:
    p, pan = cycle[k % 4]; place(drone, st(tanpura_pluck(440 * 2 ** ((p - 69) / 12)), pan), t); t += .72; k += 1
dmask = np.ones(N, np.float32)
def dim(t0, t1, g):
    i0, i1 = int(t0 * SR), int(t1 * SR); r = int(.3 * SR); dmask[i0:i1] = np.minimum(dmask[i0:i1], g)
dim(26.8, 31.0, .25); dim(41.7, 48.1, .6)
music = music + drone * dmask[:, None]
music = S.room(music, size=.7, mix=.28)

# ---------------------------------------------------------------- foley
fx = np.zeros((N, 2), np.float32)
def river(t0, t1, g=.05):
    d = t1 - t0; x = lp(bp(noise(d), 200, 1800), 1200); m = .6 + .4 * np.sin(2 * np.pi * .35 * t_(d)) * np.sin(2 * np.pi * .13 * t_(d) + 1)
    f = np.minimum(1, np.minimum(t_(d) / .4, (d - t_(d)) / .4)); place(fx, st(norm(x * m * f) * g, -.1), t0)
for a, b in [(0, 6.7), (22.0, 26.8), (26.8, 32.5), (32.5, 41.7), (41.7, 48.1), (76.2, 79.3), (79.3, 87.2)]: river(a, b, .05)
def scrape(t, g=.18):  # palette knife on every paint-over
    d = .45; x = bp(noise(d), 1800, 6000) * env_exp(d, .12) * (1 - np.exp(-t_(d) / .02)); place(fx, st(norm(x) * g, .2), t)
for t0 in T[1:]: scrape(t0 - .02)
def ring(t, f=1180, g=.12):  # copper ring when the lota lights
    d = 2.5; x = sum(np.sin(2 * np.pi * f * m * t_(d)) * a for m, a in [(1, 1), (2.76, .5), (5.4, .25)]) * env_exp(d, .7); place(fx, st(x * g, .1), t)
ring(6.7 + 2.0)
def pour(t0, d, g=.12):
    x = bp(noise(d), 900, 5000); x *= (.7 + .3 * np.sin(2 * np.pi * 13 * t_(d))) * np.minimum(1, t_(d) / .3) * np.minimum(1, (d - t_(d)) / .5); place(fx, st(norm(x) * g, .15), t0)
pour(32.5 + 5.5, 3.6)
def thunder(t, g=.5):
    d = 1.6; x = hp(noise(d), 1500) * env_exp(d, .05) * .6 + lp(noise(d), 160) * env_exp(d, .45); place(fx, st(norm(x) * g), t)
for b in BOLTS: thunder(b, .45)
def crumble(t0, d, g=.12):
    x = np.zeros(int(d * SR))
    for k in range(int(d * 60)):
        i = int(rng.random() * (len(x) - 800)); x[i:i + 800] += bp(noise(800 / SR), 1500, 5000) * env_exp(800 / SR, .004) * rng.random()
    place(fx, st(x * g, .2), t0)
crumble(13.8 + 4.2, 3.0); crumble(41.7 + 2.3, 3.4, .1)
def bird(t, f0=3800, g=.05):
    d = .16; tt = t_(d); f = f0 + 1600 * np.sin(np.pi * tt / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2; place(fx, st(x * g, .4), t)
for k in range(10): bird(27.2 + k * .5 + rng.random() * .2, 3400 + rng.random() * 900)
for k in range(14): bird(54.8 + k * .6 + rng.random() * .3, 3600 + rng.random() * 1000)
def snore(t0, n=2, g=.1):
    for k in range(n):
        d = 1.2; x = lp(noise(d), 300) * np.sin(np.pi * t_(d) / d) ** 2 * (1 + .5 * np.sin(2 * np.pi * 28 * t_(d))); place(fx, st(norm(x) * g, -.3), t0 + k * 1.6)
snore(72.5, 2)
place(fx, st(norm(whoosh(.8)) * .18), 22.1)                            # the claw sweeps in
place(fx, st(norm(lp(noise(2.0), 90) * env_exp(2.0, .7)) * .25), 11.1)  # low swell under the title
for k in range(26): place(fx, st(np.sin(2 * np.pi * 2200 * t_(.06)) * env_exp(.06, .015) * .03, (rng.random() - .5)), 76.2 + .2 + rng.random() * 1.6)  # eyes opening

# ---------------------------------------------------------------- voice
vo_wav = f'{OUT}/vo.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{HERE}/voice/take1.mp3', '-ar', str(SR), '-ac', '1', vo_wav], check=True)
import soundfile as sf
vo, _ = sf.read(vo_wav, dtype='float32')
vo = compress(vo, thr=.2, ratio=3.0); vo = norm(vo, .9)
V = np.zeros((N, 2), np.float32); place(V, st(vo), VO_AT)
# duck music + fx under the voice (~8 dB), smoothed envelope
env = np.abs(V[:, 0]); k = int(.25 * SR); env = np.convolve(env, np.ones(k) / k, 'same')
duck = 1 - .6 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
mix = (music * .65 * duck[:, None] + fx * (.6 + .4 * duck[:, None]) + V * 1.0)
mix = np.stack([limit(mix[:, 0], .92), limit(mix[:, 1], .92)], 1)
sf.write(f'{OUT}/mix.wav', mix, SR, subtype='PCM_24')
print('wrote', f'{OUT}/mix.wav', mix.shape[0] / SR, 's')
print('\n'.join(S.credits(['harp', 'flute', 'violas', 'violins', 'violins_trem', 'violins_pizz', 'cellos', 'cellos_pizz', 'hand_chimes', 'glockenspiel', 'frame_drum', 'timpani', 'gong2', 'sus_cymbal', 'crash'])))
if os.environ.get('STEMS'):
    sf.write(f'{OUT}/stem_music.wav', music * .65 * duck[:, None], SR); sf.write(f'{OUT}/stem_fx.wav', fx * (.6 + .4 * duck[:, None]), SR); sf.write(f'{OUT}/stem_vo.wav', V, SR)
