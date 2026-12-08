# Gagan's "फ़ोन" (in the user's edit at 14.73 s) lost its soft "f": the speech levelling lifted the vowel but not the quiet "f"
# before it, so it sounds like "ओन". This puts the "f" back from the original recording (18.52-18.70 s there),
# lifted by the same amount as the vowel and timed so it runs straight into the vowel. Output: out/user-edit-fixed-audio.wav
import subprocess, numpy as np, soundfile as sf
SRC, USR = 'raw/video-output-1B6DA2D3-28E1-46B7-AD1B-AD364503CFA6-1.mp4', 'raw/user-edit-IMG_4096.mp4'
def load(path, ss=None, t=None, ch=2):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(ss), '-t', str(t)] if ss is not None else []) + ['-i', path, '-vn', '-ac', str(ch), '-ar', '48000', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, ch).copy()
SR = 48000
u = load(USR)
SRC_V, USR_V = 18.69, 14.73                     # vowel onsets (measured)
s = load(SRC, 18.40, .40)                       # 18.40-18.80 of the original
def rms(a): return np.sqrt((a ** 2).mean()) + 1e-9
g = rms(u[int((USR_V + .02) * SR):int((USR_V + .2) * SR)]) / rms(s[int((SRC_V - 18.40 + .02) * SR):int((SRC_V - 18.40 + .2) * SR)])
f = s[int((18.52 - 18.40) * SR):int((SRC_V - 18.40) * SR)] * g          # the "f" only
n = len(f); env = np.ones(n, np.float32)
env[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR)); env[-int(.012 * SR):] = np.linspace(1, 0, int(.012 * SR))
a = int((USR_V - n / SR) * SR)
u[a:a + n] += f * env[:, None]
print('gain', round(20 * np.log10(g), 1), 'dB; f placed', round(a / SR, 3), '-', round((a + n) / SR, 3), 'peak', round(float(np.abs(u).max()), 3))
sf.write('out/user-edit-fixed-audio.wav', np.clip(u, -1, 1), SR, subtype='PCM_24')
# before / after samples of the line for the user to hear
for name, x in (('before', load(USR)), ('after', u)):
    sf.write(f'out/phone-word-{name}.wav', x[int(13.4 * SR):int(16.4 * SR)], SR)
