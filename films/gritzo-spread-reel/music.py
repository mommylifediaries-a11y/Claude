"""Soft piano music bed for the Gritzo reel (v11), made in code with the lemo-opuscar sampler (Salamander piano, CC-BY).
Usage: ~/lemo-opuscar/.venv/bin/python music.py OUT.wav SECONDS
Warm D major, 80 bpm: Dmaj7 | Bm7 | Gmaj7 | A6sus - gentle broken chords, a low root on each bar, a quiet pad."""
import sys, os
sys.path.insert(0, os.path.expanduser('~/lemo-opuscar'))
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from core.audio import sampler as S
from core.audio.sfx import SR

out, dur = sys.argv[1], float(sys.argv[2])
BEAT = 60 / 80; BAR = 4 * BEAT
CH = [('D2', ['A3', 'D4', 'F#4', 'C#5', 'E5']), ('B1', ['F#3', 'B3', 'D4', 'A4', 'C#5']),
      ('G1', ['D3', 'G3', 'B3', 'F#4', 'A4']), ('A1', ['E3', 'A3', 'D4', 'F#4', 'B4'])]
PAT = [0, 1, 2, 3, 4, 3, 2, 1]                      # eighth-note broken chord, up and down
rng = np.random.default_rng(7)
notes = []
nbars = int(np.ceil(dur / BAR)) + 1
for b in range(nbars):
    root, tones = CH[b % 4]; t0 = b * BAR
    if t0 > dur - 0.5: break
    last = t0 + BAR > dur - 1.0
    notes.append((t0, 'piano', root, BAR * 1.2, 0.30, 0.0))
    notes.append((t0, 'piano', tones[0], BAR * 1.1, 0.22, -0.1))
    if last:                                          # end on one soft chord
        for j, p in enumerate(tones): notes.append((t0 + 0.04 * j, 'piano', p, BAR * 1.5, 0.22, 0.1 * j - 0.2))
        continue
    for k, ix in enumerate(PAT):
        t = t0 + k * BEAT / 2 + rng.normal(0, 0.008)
        v = (0.22 if k % 2 == 0 else 0.17) + rng.normal(0, 0.015)
        notes.append((max(0, t), 'piano', tones[ix], BEAT * 1.6, v, 0.25 if ix > 2 else -0.15))
mix = S.render(notes)
mix = np.asarray(mix, np.float32)
if mix.ndim == 1: mix = np.stack([mix, mix], 1)
n = int(dur * SR); mix = mix[:n] if len(mix) >= n else np.pad(mix, ((0, n - len(mix)), (0, 0)))
# a quiet warm pad under the piano: soft sine chord tones, low-passed, slow swell per bar
t = np.arange(n) / SR; pad = np.zeros(n)
mid = lambda p: S.midi(p) if hasattr(S, 'midi') else None
from core.audio.pluck import midi
for b in range(nbars):
    root, tones = CH[b % 4]; a0 = int(b * BAR * SR); a1 = min(n, int((b + 1) * BAR * SR) + int(0.3 * SR))
    if a0 >= n: break
    seg = t[a0:a1] - b * BAR; env = np.minimum(1, seg / 0.8) * np.minimum(1, (a1 / SR - b * BAR - seg) / 0.5)
    for p in tones[:3]:
        f = 440 * 2 ** ((midi(p) - 69) / 12)
        pad[a0:a1] += env * (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * 2 * f * seg + 0.5))
pad = sosfilt(butter(2, 1200, fs=SR, output='sos'), pad)
pad = pad / (np.abs(pad).max() + 1e-9) * 0.06
mix = mix + pad[:, None] * np.array([[1.0, 0.95]])
fade = np.ones(n); fl = int(1.5 * SR); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
mix = mix * fade[:, None]
mix = mix / (np.abs(mix).max() + 1e-9) * 0.7
sf.write(out, mix, SR)
print('ok', out, len(mix) / SR)
