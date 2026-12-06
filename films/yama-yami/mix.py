# Score + foley + voice -> out/mix.wav  (run with the library's .venv python; LIB in the environment)
# Music: Raga Bhairavi on D (grief, and the raga that ends a night): tanpura drone, harp, bansuri-style flute, strings,
# chimes, frame drum; it opens into Bilawal (major) at the first sunrise.
import os, sys, subprocess, numpy as np
LIB = os.environ.get('LIB', '/root/lemo-opuscar'); sys.path.insert(0, f'{LIB}/core/audio')
import sampler as S
from sfx import SR, noise, bp, lp, hp, env_exp, t_, add, compress, limit, norm, whoosh, rumble, thump
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/out'; os.makedirs(OUT, exist_ok=True)
S.seed(11); rng = np.random.default_rng(9)


VO_AT = 0.4
T = [0.0, 5.2, 8.9, 17.4, 28.4, 34.0, 39.9, 44.3, 50.7, 55.7, 63.2, 69.1]; DUR = 76.6
N = int(DUR * SR)
def st(x, pan=0.0): x = np.asarray(x, np.float32); return np.stack([x * np.sqrt(.5 - pan / 2), x * np.sqrt(.5 + pan / 2)], 1)
def place(buf, x, at, g=1.0):
    i = int(at * SR); x = x if x.ndim == 2 else st(x); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g

SA = 62  # D4
BV = [0, 1, 3, 5, 7, 8, 10]          # Bhairavi: S r g m P d n
def sw(deg, octv=0): return SA + BV[deg % 7] + 12 * (deg // 7 + octv)
MAJ = [0, 2, 4, 5, 7, 9, 11]
def mj(deg, o=0): return SA + MAJ[deg % 7] + 12 * (deg // 7 + o)

ev = []
def harp_arp(t0, t1, degs, step=.28, vel=.42, oct_=-1, pan=0, f=None):
    f = f or sw; t, i = t0, 0
    while t < t1 - .1:
        ev.append(dict(t=t, inst='harp', pitch=f(degs[i % len(degs)], oct_), dur=2.5, vel=vel * (.85 + .3 * rng.random()), pan=pan + (rng.random() - .5) * .3)); t += step; i += 1
def pad(t0, t1, pitches, vel=.32, inst='violas'):
    for p in pitches: ev.append(dict(t=t0, inst=('violas' if inst.startswith('violins') and p < 55 else inst), pitch=p, dur=t1 - t0, vel=vel, attack=.9, release=1.2, pan=(rng.random() - .5) * .6))
def flute(t0, phrase, vel=.5, f=None):
    f = f or sw; t = t0
    for deg, d in phrase:
        if deg is not None: ev.append(dict(t=t, inst='flute', pitch=f(deg, 1 if deg < 7 else 0), dur=d * .95, vel=vel, attack=.08, release=.45, pan=.15))
        t += d
def chime(t, deg=7, vel=.45, f=None): ev.append(dict(t=t, inst='hand_chimes', pitch=(f or sw)(deg, 1), dur=3, vel=vel, pan=(rng.random() - .5) * .8))
def drum(t, v='large', vel=.8): ev.append(dict(t=t, inst='frame_drum', pitch=v, vel=vel, pan=0))
def bell(t, p='D5', vel=.4): ev.append(dict(t=t, inst='tubular_bells', pitch=p, dur=4, vel=vel, pan=(rng.random() - .5) * .6))
V = lambda w: w + VO_AT   # voice time -> film time

# 1 hook (0-5.2): gong, low strings, a slow falling harp
ev.append(dict(t=.15, inst='gong2', pitch='big', vel=.5, pan=0)); ev.append(dict(t=.15, inst='timpani', pitch='D3', dur=2.5, vel=.6, pan=0))
pad(0, 5.4, [SA - 24, SA - 17, SA - 12], .26, 'cellos')
for k, d in enumerate([7, 5, 4, 3, 1, 0]): ev.append(dict(t=1.0 + k * .6, inst='harp', pitch=sw(d, -1), dur=3, vel=.34, pan=-.2 + .08 * k))
# 2 title (5.2-8.9): bell, harp rising, chime on Yam
bell(5.3, 'D5', .4); harp_arp(5.4, 8.8, [0, 3, 4, 7, 8, 7], .22, .34); pad(5.2, 9.0, [SA - 12, SA - 5, SA], .26, 'violins')
chime(V(7.44), 7, .5)
# 3 the first road (8.9-17.4): a slow heartbeat drum, lonely flute, strings
for k in range(7): drum(9.2 + k * 1.2, 'large', .42); drum(9.2 + k * 1.2 + .28, 'hand', .25)
pad(8.9, 17.5, [SA - 24, SA - 12, SA - 9], .24, 'cellos'); pad(12.5, 17.5, [SA - 5, SA], .2, 'violins')
flute(10.0, [(4, 1.0), (3, .5), (1, .5), (0, 1.4), (None, .4), (1, .6), (3, .6), (4, 1.6)], .42)
# 4 Yami, the endless day (17.4-28.4): lament on the flute, sparse harp, a chime on her name
flute(17.6, [(7, .8), (8, .4), (7, .4), (5, 1.0), (4, .5), (3, .5), (1, 1.4)], .44)
chime(V(21.68), 8, .45)
harp_arp(22.0, 28.2, [0, 3, 7, 3], .55, .26)
flute(24.4, [(3, .6), (4, .3), (5, .9), (4, .4), (3, .4), (1, .6), (0, 1.8)], .4)
pad(17.4, 22.9, [SA - 12, SA - 5], .22, 'violas'); pad(22.9, 28.5, [SA - 12, SA - 9, SA - 5], .2, 'violins')
# 5 the gods (28.4-34.0): warm strings; on her answer everything thins to one low note
pad(28.4, 32.0, [SA - 24, SA - 12, SA - 9, SA - 5], .28, 'violins'); harp_arp(28.5, 31.9, [0, 3, 7, 8, 7, 3], .26, .3)
pad(32.0, 34.1, [SA - 24], .3, 'cellos'); chime(V(32.24), 1, .3)
# 6 still today (34.0-39.9): a thin high tremolo and one repeated glockenspiel note, like a clock that never moves
pad(34.0, 40.0, [SA + 12, SA + 13], .14, 'violins_trem')
for k in range(7): ev.append(dict(t=34.3 + k * .82, inst='glockenspiel', pitch=sw(7, 0), dur=1.2, vel=.16 + .03 * (k % 2), pan=.2))
pad(34.0, 40.0, [SA - 24], .22, 'cellos')
# 7 the first night (39.9-44.3): cymbal swell, timpani roll, gong as night falls
ev.append(dict(t=39.95, inst='sus_cymbal', pitch='cresc', vel=.45, pan=0))
for k in range(10): ev.append(dict(t=40.1 + k * .12, inst='timpani', pitch='D3', dur=.5, vel=.25 + .05 * k, pan=0))
GONG = V(40.88); ev.append(dict(t=GONG, inst='gong2', pitch='big', vel=.6, pan=0)); drum(GONG, 'large', .8)
pad(39.9, 41.4, [SA - 12, SA - 11, SA - 5], .3, 'violins_trem'); pad(41.4, 44.4, [SA - 24, SA - 12, SA - 9, SA - 5], .3, 'cellos')
harp_arp(41.6, 44.2, [7, 5, 3, 1, 0], .35, .3)
# 8 the first morning (44.3-50.7): it turns major — harp climbing, flute, chime on "kal"
harp_arp(44.4, 50.6, [0, 2, 4, 7, 9, 7, 4, 2], .2, .36, -1, 0, mj)
pad(44.3, 47.0, [SA - 12, SA - 5, SA + 4], .26, 'violins'); pad(47.0, 50.8, [SA - 12, SA - 5, SA + 4, SA + 7], .3, 'violins')
KAL = V(46.4); chime(KAL, 7, .55, mj); chime(KAL + .14, 9, .4, mj); ev.append(dict(t=KAL, inst='glockenspiel', pitch=mj(11, 0), dur=2, vel=.25, pan=.3))
flute(47.4, [(4, .6), (5, .3), (7, .9), (9, .5), (7, 1.4)], .42, mj)
# 9 the Veda (50.7-55.7): temple bell, harp turning in a circle
bell(50.8, 'D5', .45); harp_arp(51.0, 55.6, [0, 4, 7, 4], .3, .3, -1, 0, mj); pad(50.7, 55.8, [SA - 12, SA - 5, SA], .24, 'violas')
chime(V(52.16), 7, .4, mj)
# 10 today (55.7-63.2): tender — slow harp, low strings, the flute only at the end
for k, d in enumerate([0, 3, 7, 8, 7, 3, 1, 0, 3, 5, 4, 3]): ev.append(dict(t=55.9 + k * .6, inst='harp', pitch=sw(d, -1), dur=3, vel=.3, pan=-.2 + .4 * (k % 2)))
pad(55.7, 63.3, [SA - 24, SA - 12, SA - 9], .22, 'cellos'); pad(59.0, 63.3, [SA - 5, SA], .18, 'violins')
flute(V(60.56), [(4, .5), (3, .3), (4, .9), (5, .4), (4, .4), (3, 1.4)], .38)
# 11 Ratri (63.2-69.1): warm strings, twinkling glockenspiel, chime on her name
pad(63.2, 69.2, [SA - 12, SA - 5, SA + 3, SA + 7], .28, 'violins')
for i in range(14): ev.append(dict(t=63.4 + i * .38, inst='glockenspiel', pitch=sw([7, 10, 11, 14, 11, 10, 8][i % 7], 0), dur=1.5, vel=.15, pan=-.6 + 1.2 * (i % 5) / 4))
RATRI = V(67.83); chime(RATRI, 7, .55); bell(RATRI, 'D5', .35)
# 12 end (69.1-76.6): gong, harp, back to the drone, fade
ev.append(dict(t=69.2, inst='gong2', pitch='big', vel=.4, pan=0))
harp_arp(69.3, 75.6, [0, 3, 7, 8, 7, 3], .3, .32); pad(69.1, 76.6, [SA - 24, SA - 12, SA - 5], .26, 'cellos')
chime(V(71.2), 7, .45); chime(75.2, 0, .3)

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
dim(39.9, 44.3, .55); dim(34.0, 39.9, .7)
music = music + drone * dmask[:, None]
music = S.room(music, size=.7, mix=.28)

# ---------------------------------------------------------------- foley
fx = np.zeros((N, 2), np.float32)
def scrape(t, g=.1):  # a soft brush on every new picture
    d = .45; x = bp(noise(d), 1800, 6000) * env_exp(d, .12) * (1 - np.exp(-t_(d) / .02)); place(fx, st(norm(x) * g, .2), t)
for t0 in T[2:]: scrape(t0 - .02)
def river(t0, t1, g=.05):
    d = t1 - t0; x = lp(bp(noise(d), 200, 3000), 1800); m = .6 + .4 * np.sin(2 * np.pi * .23 * t_(d)) ** 2
    f = np.minimum(1, np.minimum(t_(d) / .6, (d - t_(d)) / .6)); place(fx, st(norm(x * m * f) * g, -.15), t0)
for a, b in [(17.4, 39.9), (39.9, 50.7)]: river(a, b, .045)
def wind(t0, t1, g=.05):
    d = t1 - t0; x = bp(noise(d), 300, 1400) * (.5 + .5 * np.sin(2 * np.pi * .12 * t_(d) + 1) ** 2)
    f = np.minimum(1, np.minimum(t_(d) / 1.0, (d - t_(d)) / 1.0)); place(fx, st(norm(x * f) * g, .2), t0)
wind(8.9, 17.6, .06)
def night(t0, t1, g=.02):  # crickets
    d = t1 - t0; tt = t_(d); x = np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 28 * tt) > .6) * (.5 + .5 * np.sin(2 * np.pi * .7 * tt)); place(fx, st(x * g * np.minimum(1, np.minimum(tt / .8, (d - tt) / .8)), .3), t0)
for a, b in [(42.3, 46.0), (55.7, 63.4), (63.2, 69.2)]: night(a, b)
def bird(t, f0=3800, g=.04):
    d = .16; tt = t_(d); f = f0 + 1600 * np.sin(np.pi * tt / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2; place(fx, st(x * g, .4), t)
for k in range(9): bird(46.4 + k * .45 + rng.random() * .2, 3400 + rng.random() * 900)
place(fx, st(norm(lp(noise(2.5), 110) * env_exp(2.5, .9)) * .2), GONG)          # night falls
place(fx, st(norm(whoosh(1.4)) * .12), 44.4)                                        # the light comes back
def flame(t0, t1, g=.03):  # the diya
    d = t1 - t0; x = lp(noise(d), 600) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 1.7 * t_(d)))); place(fx, st(norm(x) * g * np.minimum(1, np.minimum(t_(d) / .5, (d - t_(d)) / .5)), -.3), t0)
flame(55.7, 63.2)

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
print('\n'.join(S.credits(['harp', 'flute', 'violas', 'violins', 'violins_trem', 'cellos', 'hand_chimes', 'glockenspiel', 'frame_drum', 'timpani', 'gong2', 'sus_cymbal', 'tubular_bells'])))
if os.environ.get('STEMS'):
    sf.write(f'{OUT}/stem_music.wav', music * .65 * duck[:, None], SR); sf.write(f'{OUT}/stem_fx.wav', fx * (.6 + .4 * duck[:, None]), SR); sf.write(f'{OUT}/stem_vo.wav', V, SR)

