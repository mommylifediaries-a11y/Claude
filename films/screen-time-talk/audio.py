# Builds the sound and the silence cuts for the edit.
# 1. Udvir's opening line ("Mamma, phone de do, homework karna hai") comes from his own clear recording
#    raw/udvir-line.mp3, placed where he speaks in the main video (the main mic barely caught him).
# 3. Every phrase is levelled to the same loudness (only where someone speaks) and lightly cleaned.
# 2. Every silent gap longer than a quarter second is cut down to a short natural pause (picture and sound
#    together). The cuts are saved to edit.json, which render.py reads, and the sound to out/voice.wav.
import json, subprocess, numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d

SR = 48000; FPS = 30
MAIN = 'raw/video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4'
LINE = 'raw/udvir-line.mp3'
LINE_AT = 0.095        # where his line starts in the main video (found by matching the two recordings)
TH, MIN_GAP = -38, .25  # silence: below -38 dB for at least 0.25 s
PAD_A, PAD_B = .10, .08  # pause kept after the last word / before the next one

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

main, line = load(MAIN), load(LINE)
dur = len(main) / SR

# --- 3b (used below). The user's note (v5): our voices must sound equally loud in every scene ---
def level(x, sr):
    """even out the voices: every phrase brought to the same loudness (only where someone speaks, so the
    room noise in the pauses is not lifted), max +/-7 dB, gain glides smoothly"""
    m = x.mean(1); w = int(.01 * sr); k = len(m) // w
    e = np.sqrt((m[:k * w].reshape(k, w) ** 2).mean(1)) + 1e-7
    db = 20 * np.log10(e)
    talk = minimum_filter1d(maximum_filter1d((db > -34).astype(float), 15), 9) > .5
    p = uniform_filter1d(np.where(talk, e ** 2, 0), 35) / np.maximum(uniform_filter1d(talk.astype(float), 35), 1e-3)
    loud = 10 * np.log10(p + 1e-12)                          # loudness of the speech around each moment (0.35 s)
    target = np.median(loud[talk])
    g = np.clip(target - loud, -7, 7); g[~talk] = 0           # pauses untouched: the room noise is not lifted
    idx = np.arange(k)
    g = uniform_filter1d(g, 8)                                # glide (80 ms)
    gl = np.interp(np.arange(len(m)), idx * w + w / 2, 10 ** (g / 20)).astype(np.float32)
    return x * gl[:, None]
# --- 1. replace the opening line ---
rms = lambda x: np.sqrt((x ** 2).mean())
n10 = SR // 100; mono = main.mean(1); k = len(mono) // n10
env = 20 * np.log10(np.sqrt((mono[:k * n10].reshape(k, n10) ** 2).mean(1)) + 1e-6)
speech = mono[:k * n10].reshape(k, n10)[env > -30]
line *= rms(speech) / rms(line[int(.03 * SR):int(2.5 * SR)])      # same loudness as the rest of the talk
f = int(.012 * SR); line[:f] *= np.linspace(0, 1, f)[:, None]
f = int(.12 * SR); line[-f:] *= np.linspace(1, 0, f)[:, None] ** 2  # soft tail (a breath)
a0 = int(LINE_AT * SR); a1 = a0 + len(line)
x = int(.03 * SR)
g = np.ones(len(main), np.float32); g[a0 - x:a0] = np.linspace(1, 0, x); g[a0:a1] = 0; g[a1:a1 + x] = np.linspace(0, 1, x)
voice = main * g[:, None]; voice[a0:a1] += line
line_end = a1 / SR

# --- 2. find the silent gaps (on the new sound) ---
mono = voice.mean(1); k = len(mono) // n10
env = 20 * np.log10(np.sqrt((mono[:k * n10].reshape(k, n10) ** 2).mean(1)) + 1e-6)
q = env < TH; cuts = []; i = 0
while i < k:
    if q[i]:
        j = i
        while j < k and q[j]: j += 1
        if (j - i) / 100 >= MIN_GAP:
            a = round((i / 100 + PAD_A) * FPS) / FPS; b = round((j / 100 - PAD_B) * FPS) / FPS
            if j >= k: b = dur
            if b - a >= .1: cuts.append((round(a, 4), round(b, 4)))
        i = j
    else: i += 1

# The opening is cut by eye, not by level (the user's note): keep her handing Udvir the phone (to 3.40 s),
# then go straight to the wide shot as she turns to Gagan (from 4.4667 s), so the move reads as one.
OPENING = (3.40, 4.4667)
cuts = [c for c in cuts if not (c[0] < 5.1 and c[1] > 1.5)] + [OPENING]
cuts.sort()

# --- 3. cut the sound the same way, with 10 ms crossfades ---
keep, last = [], 0.
for a, b in cuts: keep.append((last, a)); last = b
keep.append((last, dur))
x = int(.01 * SR); out = []
for s, e in keep:
    p = voice[int(s * SR):int(e * SR)].copy()
    if out:
        prev = out[-1]; r = np.linspace(0, 1, x)[:, None]
        prev[-x:] = prev[-x:] * (1 - r) + p[:x] * r; p = p[x:]
    out.append(p)
out = np.concatenate(out)
out = level(out, SR)
sf.write('out/voice-lev.wav', out, SR, subtype='PCM_24')
# a light clean: rumble below 75 Hz off, a little hiss reduction
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/voice-lev.wav', '-af', 'highpass=f=75,afftdn=nr=10:nf=-42,alimiter=limit=0.92:level=disabled',
                '-c:a', 'pcm_s24le', 'out/voice.wav'], check=True)
json.dump(dict(line_at=LINE_AT, line_end=round(line_end, 3), cuts=cuts), open('edit.json', 'w'), indent=1)
print(f'{len(cuts)} cuts, {sum(b - a for a, b in cuts):.2f} s of silence removed, {dur:.2f} s -> {len(out) / SR:.2f} s')
for a, b in cuts: print(f'  {a:6.2f} - {b:6.2f}  ({b - a:.2f})')
