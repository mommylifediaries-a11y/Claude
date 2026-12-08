# Gagan's "फ़ोन" (the user's edit, about 14.95 s) was hard to hear: a deep transition boom (below 60 Hz, as loud as the voice)
# lands at 14.72 s, right on the cut, and covers the soft "f" at the start of the word (14.84-14.95 s).
# v2: turn the boom down by about 10 dB (only the deep part, only there) and lift the "f" a little so the word starts clearly.
# (v1 put an extra "f" from the original recording at 14.56 s; that was before the boom, so it is not used any more.)
# Output: out/user-edit-fixed-audio.wav (whole track) and out/phone-word-before/after.mp3 (the line, to compare)
import subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
USR = 'raw/user-edit-IMG_4096.mp4'; SR = 48000
u = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', USR, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
orig = u.copy()
def ramp(t0, t1, fade_in, fade_out):
    k = np.zeros(len(u)); t = np.arange(len(u)) / SR
    k = np.clip((t - t0) / fade_in, 0, 1) * np.clip((t1 - t) / fade_out, 0, 1)
    return k[:, None]
# 1. the boom: everything below 90 Hz from 14.68 to 15.45 s, 10 dB down (the voice sits above that)
low = sosfiltfilt(butter(4, 90, 'lowpass', fs=SR, output='sos'), u, axis=0)
u -= (1 - 10 ** (-10 / 20)) * low * ramp(14.68, 15.45, .02, .15)
# 2. the "f" of "फ़ोन": the hiss band 2.5-12 kHz, 5 dB up from 14.83 to 14.96 s
hiss = sosfiltfilt(butter(4, [2500, 12000], 'bandpass', fs=SR, output='sos'), u, axis=0)
u += (10 ** (5 / 20) - 1) * hiss * ramp(14.83, 14.96, .02, .02)
print('peak', round(float(np.abs(u).max()), 3))
sf.write('out/user-edit-fixed-audio.wav', np.clip(u, -1, 1).astype(np.float32), SR, subtype='PCM_24')
for name, x in (('before', orig), ('after', u)):
    sf.write(f'out/phone-word-{name}.wav', np.clip(x[int(13.4 * SR):int(16.4 * SR)], -1, 1).astype(np.float32), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'out/phone-word-{name}.wav', '-b:a', '192k', f'out/phone-word-{name}.mp3'])
