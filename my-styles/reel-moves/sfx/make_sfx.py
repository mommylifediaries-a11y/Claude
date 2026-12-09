"""Reel Moves sound pack: CapCut-style reel sounds, all made in code (no downloads, no AI).
Run:  ~/lemo-opuscar/.venv/bin/python make_sfx.py   ->  writes sounds/*.wav (48 kHz mono)
Builds on lemo-opuscar's core/audio/sfx.py helpers."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.expanduser('~/lemo-opuscar/core/audio'))
from sfx import (SR, t_, env_exp, bp, lp, hp, noise, norm, brown, whoosh, thump, ding, pop, click)

rng = np.random.default_rng(11)

def sweep_sine(f0, f1, d, curve=1.0):
    tt = t_(d); f = f0 + (f1 - f0) * (tt / d) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)

def fade(x, a=.003, b=.01):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x

def mix(*parts):
    n = max(len(p) for p in parts); out = np.zeros(n)
    for p in parts: out[:len(p)] += p
    return out

def pad(x, at): return np.concatenate([np.zeros(int(at * SR)), x])

def swept_noise(d, f0, f1, width=.35, shape=None):
    n = noise(d + .05); out = np.zeros(int(round(d * SR))); blk = 480
    for i in range(0, len(out), blk):
        hi = min(len(out), i + blk); p = i / len(out)
        f = f0 * (f1 / f0) ** p if shape is None else shape(p)
        seg = bp(n[max(0, i - 2000):hi], max(30, f * (1 - width)), min(SR / 2 - 100, f * (1 + width)))[-(hi - i):]
        out[i:hi] = seg
    return out

# ---------- transitions ----------
def whoosh_fast():       # quick swoosh for whip pans (T3, T20)
    return norm(whoosh(.28)) * .9

def whoosh_deep():       # bigger, lower whoosh for section changes
    d = .6; tt = t_(d); x = swept_noise(d, 200, 1800, .4) * np.sin(np.pi * tt / d) ** 2
    return norm(x + lp(brown(d), 150) * np.sin(np.pi * tt / d) ** 2 * .6)

def swipe():             # short airy swipe, like swiping a phone screen
    d = .16; tt = t_(d); return norm(swept_noise(d, 2500, 7000, .3) * np.sin(np.pi * tt / d) ** 1.5) * .8

def riser():             # build-up before a reveal
    d = 1.8; tt = t_(d); e = (tt / d) ** 2.2
    tone = sum(sweep_sine(f, f * 4, d, 2) * a for f, a in [(110, .5), (165, .3), (220, .25)])
    return norm(fade(swept_noise(d, 300, 9000, .3) * e + tone * e * .5, .01, .02))

def reverse_whoosh():    # sucks in toward the cut
    return norm(whoosh_deep()[::-1] * np.linspace(.3, 1, len(whoosh_deep())))

def zoom_in():           # crash zoom (T11, T17, T22)
    d = .35; tt = t_(d)
    return norm(fade(sweep_sine(200, 1400, d, 1.5) * (tt / d) * .4 + swept_noise(d, 500, 6000, .3) * np.sin(np.pi * tt / d)))

# ---------- hits ----------
def impact():            # cinematic boom on a big cut
    d = 1.4; tt = t_(d)
    sub = sweep_sine(90, 38, d, .4) * env_exp(d, .35)
    crack = hp(noise(d), 1500) * env_exp(d, .015)
    body = lp(noise(d), 500) * env_exp(d, .12)
    return norm(np.tanh(2 * (sub + crack * .6 + body * .7)))

def bass_drop():         # 808 drop for the beat moment
    d = 1.2; tt = t_(d); return norm(np.tanh(1.6 * sweep_sine(160, 40, d, .3) * env_exp(d, .45)))

def punch():             # tight thud for text slams
    return norm(thump(1, 85) + hp(noise(.35), 2000) * env_exp(.35, .008) * .4)

def flash_hit():         # bright camera-flash sting (T4, T21)
    d = .7; tt = t_(d)
    return norm(hp(noise(d), 4000) * env_exp(d, .09) + sum(np.sin(2 * np.pi * f * tt) * env_exp(d, .25) * a for f, a in [(2093, .3), (3136, .2)]))

# ---------- UI / pops ----------
def pop_up():            # text / sticker pop
    return norm(pop()) * .9

def bubble():            # water-drop bubble
    d = .12; tt = t_(d); return norm(fade(sweep_sine(350, 1600, d, .5) * env_exp(d, .03)))

def click_ui():          # soft tap
    return norm(click(1.3)) * .7

def notification():      # two-note phone ding
    d = .9; tt = t_(d)
    a = sum(np.sin(2 * np.pi * f * tt) * env_exp(d, .25) * w for f, w in [(1568, 1), (3136, .3)])
    b = pad(sum(np.sin(2 * np.pi * f * tt) * env_exp(d, .35) * w for f, w in [(2093, 1), (4186, .3)]), .12)
    return norm(mix(a, b))

def ding_bell():         # clean bell for a key point
    return norm(ding()) * .9

def sparkle():           # magic shimmer
    d = 1.2; out = np.zeros(int(d * SR))
    for k in range(22):
        f = rng.uniform(2500, 7000); s = int(rng.uniform(0, .7) * SR); g = t_(.4)
        tone = np.sin(2 * np.pi * f * g) * env_exp(.4, .08) * rng.uniform(.3, 1)
        out[s:s + len(tone)] += tone[:len(out) - s]
    return norm(out * np.linspace(1, .6, len(out)))

def typing():            # keyboard typing burst
    d = 1.0; out = np.zeros(int(d * SR)); at = 0.0
    while at < .9:
        c = click(rng.uniform(.8, 1.2), rng.uniform(.4, 1)); s = int(at * SR); out[s:s + len(c)] += c[:len(out) - s]
        at += rng.uniform(.06, .13)
    return norm(out) * .8

def camera_shutter():
    d = .3; a = hp(noise(.04), 1500) * env_exp(.04, .006); b = hp(noise(.06), 1000) * env_exp(.06, .01)
    return norm(mix(a, pad(b, .09), pad(click(.7) * .5, .02)))

def cash():              # ka-ching
    d = 1.1; tt = t_(d)
    bell = sum(np.sin(2 * np.pi * f * tt) * env_exp(d, .3) * w for f, w in [(2637, 1), (3520, .6), (5274, .3)])
    rattle = hp(noise(.25), 2500) * env_exp(.25, .05)
    return norm(mix(rattle * .6, pad(bell, .08)))

# ---------- funny / glitch ----------
def boing():
    d = .6; tt = t_(d); f = 180 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, .2))

def glitch():
    d = .5; out = np.zeros(int(d * SR)); i = 0
    while i < len(out):
        n = int(rng.uniform(.01, .05) * SR); kind = rng.integers(3); tt = t_(n / SR)
        seg = [np.sign(np.sin(2 * np.pi * rng.uniform(80, 900) * tt)), hp(noise(n / SR), 3000), np.zeros(n)][kind]
        out[i:i + n] = seg[:len(out) - i] * rng.uniform(.3, 1); i += n
    return norm(out) * .8

def record_scratch():
    d = .45; tt = t_(d); f = 900 + 700 * np.sin(2 * np.pi * 2.2 * tt)
    return norm(fade(bp(noise(d), 300, 3000) * (.5 + .5 * np.sin(np.cumsum(f) * 2 * np.pi / SR)) * np.sin(np.pi * tt / d)))

def wrong_buzz():        # error buzzer
    d = .5; tt = t_(d); sq = np.sign(np.sin(2 * np.pi * 110 * tt)) + np.sign(np.sin(2 * np.pi * 116 * tt))
    return norm(fade(lp(sq, 2500), .005, .05)) * .7

def correct():           # rising two-note "yes"
    d = .5; tt = t_(d); a = np.sin(2 * np.pi * 1047 * tt) * env_exp(d, .15); b = pad(np.sin(2 * np.pi * 1568 * tt) * env_exp(d, .25), .1)
    return norm(mix(a, b))

SOUNDS = [
    ('whoosh-fast', whoosh_fast), ('whoosh-deep', whoosh_deep), ('swipe', swipe), ('riser', riser),
    ('reverse-whoosh', reverse_whoosh), ('zoom-in', zoom_in),
    ('impact', impact), ('bass-drop', bass_drop), ('punch', punch), ('flash-hit', flash_hit),
    ('pop', pop_up), ('bubble', bubble), ('click', click_ui), ('notification', notification), ('ding', ding_bell),
    ('sparkle', sparkle), ('typing', typing), ('camera-shutter', camera_shutter), ('cash', cash),
    ('boing', boing), ('glitch', glitch), ('record-scratch', record_scratch), ('wrong-buzz', wrong_buzz), ('correct', correct),
]

def write(path, x, peak=.89):
    y = (norm(x, peak) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, 'sounds'); os.makedirs(out, exist_ok=True)
    for name, fn in SOUNDS:
        write(os.path.join(out, name + '.wav'), fn()); print('ok', name)
