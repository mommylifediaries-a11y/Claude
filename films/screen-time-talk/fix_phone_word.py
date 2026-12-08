# Gagan's "फ़ोन" (the user's edit, 14.62-15.14 s) is covered by the transition SFX (a boom at 14.7-14.9 s, louder than the voice).
# v3 (the user: v2 still mixed the SFX into "phone"): rebuild the word from Gagan's clean original recording.
#   - his raw take (video-output-1B6D...mp4) holds the same line 3.7536 s later; the user's edit is EQ'd, so the raw voice is passed
#     through a 512-tap filter fitted on 16.5-19.5 s (where both are the same recording) to sound exactly like the rest of the edit
#   - everything in the edit that is not his voice (the SFX and the music under it) is turned down to -20 dB on the word, then eased
#     back by 15.6 s; before 14.62 s ("हो गया") nothing changes, and where the gain is back to 1 the result is the edit as it was
# Output: out/user-edit-fixed-audio.wav (whole track) and out/phone-word-before/after.mp3 (the line, to compare)
import subprocess, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
from scipy.linalg import solve_toeplitz
USR = 'raw/user-edit-IMG_4096.mp4'; RAW = 'raw/video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4'; SR = 48000
def load(f, ch):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
u = load(USR, 2); r = load(RAW, 1)[:, 0]; orig = u.copy(); um = u.mean(1)
N, D = 512, 256
def window(off, a, b):
    o = int(round(off * SR)); return r[int(a * SR) + o - D:int(b * SR) + o + N]
# 1. the EQ of the edit: y[n] = sum h[k] x[n + 2D - k], least squares, on a stretch with no SFX
a, b = 16.5, 19.5; x = window(4.0302, a, b); y = um[int(a * SR):int(b * SR)]
xs = np.lib.stride_tricks.sliding_window_view(x, len(y))
X = fftconvolve(x, x[::-1])[len(x) - 1:len(x) - 1 + N]; X[0] *= 1.001
h = solve_toeplitz(X, np.array([np.dot(y, xs[2 * D - k]) for k in range(N)]))
# 2. his voice on the word, as the edit would have it
a, b = 14.40, 16.30; x = window(3.7536, a, b); n = int(b * SR) - int(a * SR)
voice = np.zeros(len(u)); voice[int(a * SR):int(a * SR) + n] = np.convolve(x, h)[2 * D:2 * D + n]
# 3. keep his voice, turn the rest down: out = voice + g * (edit - voice)
t = np.arange(len(u)) / SR; low = 10 ** (-20 / 20)
g = np.interp(t, [0, 14.62, 14.70, 15.05, 15.60, 1e9], [1, 1, low, low, 1, 1])
u = voice[:, None] + g[:, None] * (u - voice[:, None])
print('peak', round(float(np.abs(u).max()), 3))
sf.write('out/user-edit-fixed-audio.wav', np.clip(u, -1, 1).astype(np.float32), SR, subtype='PCM_24')
for name, z in (('before', orig), ('after', u)):
    sf.write(f'out/phone-word-{name}.wav', np.clip(z[int(13.4 * SR):int(16.4 * SR)], -1, 1).astype(np.float32), SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'out/phone-word-{name}.wav', '-b:a', '192k', f'out/phone-word-{name}.mp3'])
