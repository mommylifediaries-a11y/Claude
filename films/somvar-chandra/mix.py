# Score + foley + voice -> out/mix.wav  (run with the library's .venv python; LIB in the environment)
# Music: Raga Bhairav on D (the dawn raga, Shiva's raga): tanpura drone, harp, flute (bansuri line), strings, chimes, frame drum.
import os, sys, subprocess, numpy as np
LIB = os.environ.get('LIB', '/root/lemo-opuscar'); sys.path.insert(0, f'{LIB}/core/audio')
import sampler as S
from sfx import SR, noise, bp, lp, hp, env_exp, t_, add, compress, limit, norm, whoosh, rumble, thump
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/out'; os.makedirs(OUT, exist_ok=True)
S.seed(7); rng = np.random.default_rng(5)


VO_AT = 0.4
T = [0.0, 6.7, 8.4, 12.3, 21.1, 23.85, 27.15, 31.3, 34.5, 42.3, 48.3, 55.6, 62.1, 66.0, 68.7, 73.3, 77.8, 84.75, 92.75, 98.1, 99.3]; DUR = 104.0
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

def bell(t, p='D5', vel=.4): ev.append(dict(t=t, inst='tubular_bells', pitch=p, dur=4, vel=vel, pan=(rng.random() - .5) * .6))
def damru(t, n=8, vel=.5):
    for k in range(n): ev.append(dict(t=t + k * .085, inst='frame_drum', pitch='small' if k % 2 else 'hand', vel=vel * (.7 + .3 * (k % 2)), pan=(-.2 if k % 2 else .2)))
MAJ = [0, 2, 4, 5, 7, 9, 11]
def mj(deg, o=0): return SA + MAJ[deg % 7] + 12 * (deg // 7 + o)
V = lambda w: w + VO_AT   # voice time -> film time

# 1 hook (0-6.7): the moon fades — low strings, slow harp, a falling flute
pad(0, 6.9, [SA - 24, SA - 17, SA - 12], .26, 'cellos')
harp_arp(.2, 6.5, [7, 4, 1, 0, 1, 4], .5, .34)
flute(1.0, [(7, .8), (8, .4), (7, .4), (4, 1.0), (1, .6), (0, 1.6)], .42)
# 2 Mahadev (6.7-8.4): gong, drum, damru
ev.append(dict(t=V(6.95), inst='gong2', pitch='big', vel=.6, pan=0)); drum(V(6.95), 'large', .9); ev.append(dict(t=V(6.95), inst='timpani', pitch='D3', dur=2.5, vel=.8, pan=0)); damru(V(7.5), 8, .45)
pad(6.7, 8.6, [SA - 24, SA - 12, SA - 5], .3, 'cellos')
# 3-4 the sisters and the 27 nakshatras (8.4-21.1): harp in Bhairav, a glockenspiel spark for each star
harp_arp(8.5, 21.0, [0, 4, 7, 8, 11, 8, 7, 4], .25, .34)
pad(8.4, 14.6, [SA - 12, SA - 5, SA], .24, 'violins'); pad(14.6, 21.2, [SA - 11, SA - 5, SA + 1], .24, 'violins')
for i in range(27): ev.append(dict(t=12.3 + .25 + i * .07, inst='glockenspiel', pitch=sw([7, 9, 11, 12, 14][i % 5], 0), dur=1.5, vel=.18 + .1 * (i % 3 == 0), pan=-.6 + 1.2 * i / 26))
chime(V(15.68), 7, .45)
# 5 Rohini (21.1-23.85): a warm flute phrase over strings
pad(21.1, 23.9, [SA - 12, SA - 5, SA + 4], .28, 'violins')
flute(21.3, [(4, .5), (5, .3), (7, .9), (8, .4), (7, .6)], .46)
# 6 the court (23.85-27.15): low strings, pizzicato steps
pad(23.85, 27.2, [SA - 24, SA - 17], .26, 'cellos')
for k in range(9): ev.append(dict(t=24.0 + k * .35, inst='cellos_pizz', pitch=sw([0, 1, 0, 1, 4, 1, 0, 8, 7][k], -2), dur=.4, vel=.55, pan=-.2))
# 7 the curse (27.15-31.3): drum + timpani on "shraap", tremolo strings, the moon greys
SHRAAP = V(27.56); drum(SHRAAP, 'large', 1.0); ev.append(dict(t=SHRAAP, inst='timpani', pitch='D3', dur=2.5, vel=.9, pan=0)); ev.append(dict(t=SHRAAP, inst='crash', pitch=None, vel=.4, pan=0))
pad(27.15, 31.4, [SA - 12, SA - 11, SA - 5], .32, 'violins_trem')
ev.append(dict(t=28.6, inst='sus_cymbal', pitch='cresc', vel=.35, pan=0))
# 8 night after night (31.3-34.5): a slow falling harp line, thin
for k, d in enumerate([11, 8, 7, 5, 4, 1, 0]): ev.append(dict(t=31.4 + k * .45, inst='harp', pitch=sw(d, -1), dur=3, vel=.32, pan=-.2))
pad(31.3, 34.6, [SA - 24, SA - 23], .2, 'cellos')
# 9 Prabhas (34.5-42.3): meditation — drone forward, bansuri, soft temple bell
flute(35.2, [(0, 1.2), (1, .6), (0, .6), (None, .5), (4, .9), (5, .5), (4, .5), (1, 1.4)], .4)
bell(V(37.76), 'D5', .3); bell(V(40.48), 'A4', .25)
pad(34.5, 42.4, [SA - 12, SA - 5], .2, 'violas')
# 10 Shiva appears (42.3-48.3): swell — cymbal, rising strings, timpani roll, big chord when he takes form
ev.append(dict(t=42.4, inst='sus_cymbal', pitch='cresc', vel=.45, pan=0))
for k in range(12): ev.append(dict(t=42.5 + k * .12, inst='timpani', pitch='D3', dur=.5, vel=.25 + .04 * k, pan=0))
pad(42.3, 44.2, [SA - 12, SA - 5, SA], .3, 'violins_trem')
pad(44.2, 48.4, [SA - 24, SA - 12, SA - 5, SA, SA + 4], .36, 'violins'); ev.append(dict(t=44.2, inst='gong2', pitch='big', vel=.5, pan=0)); damru(44.3, 10, .4)
harp_arp(44.3, 48.2, [0, 4, 7, 11, 14, 11, 7, 4], .16, .36, -1)
# 11 the wheel (48.3-55.6): circling harp; glock as each moon appears; resolve on "lautega"
harp_arp(48.4, 55.5, [0, 4, 7, 8, 7, 4, 1, 4], .22, .36)
for i in range(12): ev.append(dict(t=48.3 + .15 + i * .09, inst='glockenspiel', pitch=sw([14, 11, 8, 7, 4, 1, 0, 1, 4, 7, 8, 11][i], 0), dur=1.5, vel=.2, pan=-.5 + i / 11))
pad(48.3, 52.0, [SA - 12, SA - 5, SA], .26, 'violins'); pad(52.0, 55.7, [SA - 12, SA - 5, SA + 4], .3, 'violins')
chime(V(54.48), 7, .5); chime(V(54.48) + .15, 11, .4)
# 12 Somnath (55.6-62.1): temple bell, warm strings, chime on the title
bell(55.7, 'D5', .4); pad(55.6, 62.2, [SA - 24, SA - 12, SA - 5, SA], .3, 'violins')
harp_arp(56.0, 62.0, [0, 4, 7, 11, 7, 4], .32, .32)
chime(V(58.96), 7, .55); glock(V(58.96) + .1, [7, 11, 14], .25)
# 13 the moon on his head (62.1-66.0): the flute theme
flute(62.3, [(7, .6), (8, .3), (7, .3), (4, .8), (5, .4), (4, .4), (1, .6), (0, 1.2)], .45)
pad(62.1, 66.1, [SA - 12, SA - 5, SA], .26, 'violas')
# 14 Monday -> Somvar (66.0-68.7): light pizzicato, chime on Somvar
for k, d in enumerate([0, 4, 7, 4, 8, 7]): ev.append(dict(t=66.1 + k * .28, inst='violins_pizz', pitch=sw(d, 0), dur=.3, vel=.45, pan=.2))
chime(V(66.96), 7, .55); glock(V(66.96) + .05, [11, 14], .25)
# 15-16 city + temple (68.7-77.8): brighter colour (Bilawal), harp + strings, a temple bell
t = 68.8
while t < 77.6:
    for k, d in enumerate([0, 4, 7, 9, 7, 4]): ev.append(dict(t=t + k * .22, inst='harp', pitch=mj(d, -1), dur=2, vel=.32, pan=.2))
    t += 1.32
pad(68.7, 73.3, [SA - 12, SA - 5, SA + 4], .26, 'violins'); pad(73.3, 77.9, [SA - 10, SA - 3, SA + 2], .26, 'violins')
chime(V(69.04), 7, .45); bell(73.4, 'D5', .35); bell(75.6, 'A4', .28)
for k, d in enumerate([4, 5, 7, 9, 7, 5, 4, 2, 4]): ev.append(dict(t=74.0 + k * .42, inst='flute', pitch=mj(d, 1), dur=.4, vel=.38, attack=.05, release=.3, pan=.1))
# 17 abhishek (77.8-84.75): bell as the water falls, devotional strings + flute
bell(78.95, 'D5', .45); pad(77.8, 84.8, [SA - 12, SA - 5, SA], .28, 'violins')
flute(80.0, [(0, .6), (1, .3), (4, .9), (5, .4), (7, 1.2), (8, .4), (7, 1.4)], .42)
harp_arp(77.9, 84.6, [0, 4, 7, 11, 7, 4], .3, .3)
# 18 rooftop (84.75-92.75): sparse and low, then the major chord when the moon "comes back"
for k, d in enumerate([0, 1, 4, 1, 0, 8, 7]): ev.append(dict(t=85.0 + k * .7, inst='harp', pitch=sw(d, -1), dur=3, vel=.3, pan=-.2 + .4 * (k % 2)))
pad(84.75, 90.5, [SA - 24, SA - 12], .22, 'cellos')
LAUT = V(90.23); pad(LAUT, 92.9, [SA - 12, SA - 5, SA + 4, SA + 7], .34, 'violins'); harp_arp(LAUT, 92.7, [0, 4, 7, 11, 14], .12, .42, 0); chime(LAUT, 7, .5)
# 19 window (92.75-98.1): gentle flute + harp
flute(93.0, [(4, .6), (5, .3), (4, .3), (2, .8), (0, 1.6)], .4)
harp_arp(92.8, 98.0, [0, 4, 7, 4], .45, .28)
pad(92.75, 98.2, [SA - 12, SA - 5, SA + 4], .24, 'violins')
# 20-21 ending (98.1-104): damru + gong, back to Bhairav, the moon starts to fade again
damru(98.15, 10, .5); ev.append(dict(t=99.3, inst='gong2', pitch='big', vel=.45, pan=0))
pad(99.3, 104.0, [SA - 24, SA - 17, SA - 12], .28, 'cellos')
harp_arp(99.4, 103.6, [7, 4, 1, 0, 1, 4], .45, .32)
chime(102.7, 7, .35)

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
dim(6.7, 8.4, .5); dim(27.15, 31.3, .5); dim(66.0, 73.3, .7)
music = music + drone * dmask[:, None]
music = S.room(music, size=.7, mix=.28)

# ---------------------------------------------------------------- foley
fx = np.zeros((N, 2), np.float32)
def scrape(t, g=.16):  # palette knife on every paint-over
    d = .45; x = bp(noise(d), 1800, 6000) * env_exp(d, .12) * (1 - np.exp(-t_(d) / .02)); place(fx, st(norm(x) * g, .2), t)
for t0 in T[1:]: scrape(t0 - .02)
def sea_wash(t0, t1, g=.06):
    d = t1 - t0; x = lp(bp(noise(d), 120, 2400), 1500); m = .5 + .5 * np.sin(2 * np.pi * .18 * t_(d)) ** 2
    f = np.minimum(1, np.minimum(t_(d) / .5, (d - t_(d)) / .5)); place(fx, st(norm(x * m * f) * g, -.1), t0)
for a, b in [(34.5, 48.3), (55.6, 62.1)]: sea_wash(a, b, .06)
def night(t0, t1, g=.02):  # crickets
    d = t1 - t0; tt = t_(d); x = np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 28 * tt) > .6) * (.5 + .5 * np.sin(2 * np.pi * .7 * tt)); place(fx, st(x * g * np.minimum(1, np.minimum(tt / .4, (d - tt) / .4)), .3), t0)
for a, b in [(31.3, 34.5), (84.75, 92.75)]: night(a, b)
def pour(t0, d, g=.12):
    x = bp(noise(d), 900, 5000); x *= (.7 + .3 * np.sin(2 * np.pi * 13 * t_(d))) * np.minimum(1, t_(d) / .3) * np.minimum(1, (d - t_(d)) / .5); place(fx, st(norm(x) * g, .15), t0)
pour(77.8 + 1.15, 5.6)
def thunder(t, g=.4):
    d = 1.8; x = hp(noise(d), 1500) * env_exp(d, .05) * .5 + lp(noise(d), 160) * env_exp(d, .5); place(fx, st(norm(x) * g), t)
thunder(SHRAAP - .05, .35)
place(fx, st(norm(lp(noise(2.0), 90) * env_exp(2.0, .7)) * .22), V(6.95))       # low swell under "Mahadev"
place(fx, st(norm(whoosh(1.4)) * .16), 42.5)                                     # the light rises from the sea
place(fx, st(norm(lp(noise(2.5), 110) * env_exp(2.5, .9)) * .2), 44.1)          # he takes form
def bird(t, f0=3800, g=.04):
    d = .16; tt = t_(d); f = f0 + 1600 * np.sin(np.pi * tt / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2; place(fx, st(x * g, .4), t)
for k in range(10): bird(73.6 + k * .42 + rng.random() * .2, 3400 + rng.random() * 900)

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
print('\n'.join(S.credits(['harp', 'flute', 'violas', 'violins', 'violins_trem', 'violins_pizz', 'cellos', 'cellos_pizz', 'hand_chimes', 'glockenspiel', 'frame_drum', 'timpani', 'gong2', 'sus_cymbal', 'crash', 'tubular_bells', 'violins_trem'])))
if os.environ.get('STEMS'):
    sf.write(f'{OUT}/stem_music.wav', music * .65 * duck[:, None], SR); sf.write(f'{OUT}/stem_fx.wav', fx * (.6 + .4 * duck[:, None]), SR); sf.write(f'{OUT}/stem_vo.wav', V, SR)

