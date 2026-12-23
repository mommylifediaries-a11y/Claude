"""Final sound: her cleaned voice (voice-cleaned.mp3, 98 ms late against the reel - trimmed) + the reel's sound effects
(out/fx-full.mp4: the parts rendered with NOVOICE=1, joined by tighten.py) + music.
Music (her pick 23 Dec: 1 Sweet September, Mixkit free licence) starts MOFF s into the track, chosen with librosa (152 BPM):
of every start point, 2.67 s puts the most scene changes on a beat (10 of 17 within 0.1 s; cuts are fixed by her words).
Music level copies her approved Santa Land reel (her note 23 Dec: 'as in my previous reels, not louder; raise our voice instead'):
under speech the voice sits ~19 dB above the music; in the gaps the music comes up to ~3.5 dB under the voice level;
it dips 0.15 s before each line and comes back 0.45 s after. Effects keep the balance she approved. Whole mix -14 LUFS.
Run: python final_mix.py out/fx-full.mp4 sugarfit-v14-full.mp4"""
import sys, re, subprocess, numpy as np
fx, dst = sys.argv[1], sys.argv[2]
SR = 48000; MUSIC, MOFF = 'music/lifestyle/1-sweet-september.mp3', 2.67
def load(p, ss=0.0, n=None):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    return x if n is None else np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
def lufs(y):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                       input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
f = load(fx); N = len(f)
v = load('voice-cleaned.mp3', 0.098, N) * 10 ** (13.0 / 20)          # her voice at the old voice's level: effects keep their balance
m = load(MUSIC, MOFF, N)
# where she speaks (voice envelope), held 0.15 s before and 0.45 s after each line
hop = int(.01 * SR); e = np.sqrt(np.add.reduceat(v.mean(1) ** 2, np.arange(0, N, hop)) / hop); e = 20 * np.log10(e + 1e-7)
talk = np.repeat(e > np.percentile(e, 95) - 30, hop)[:N]
pre, post = int(.15 * SR), int(.45 * SR)
held = np.convolve(talk.astype(np.float32), np.ones(pre + post + 1, np.float32), 'same') > 0; held = np.roll(held, (post - pre) // 2)
k = int(.25 * SR); env = np.convolve(np.pad(held.astype(np.float32), k, mode='edge'), np.ones(k, np.float32) / k, 'same')[k:-k]
VL = lufs(v[talk]) if talk.any() else lufs(v)
m *= 10 ** ((VL - 3.5 - lufs(m)) / 20)                               # gaps: music ~3.5 dB under the voice
g = 1.0 - (1.0 - 10 ** (-15.5 / 20)) * np.clip(env, 0, 1)            # under speech 15.5 dB further down: voice ~19 dB above it
fi, fo = int(.3 * SR), int(2.2 * SR); g[:fi] *= np.linspace(0, 1, fi); g[-fo:] *= np.linspace(1, 0, fo)
mix = v + f + m * g[:, None]
mix *= 10 ** ((-14 - lufs(mix)) / 20); pk = np.abs(mix).max()
if pk > .89: print('peak', round(float(pk), 2))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', fx, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-map', '0:v', '-map', '1:a',
                '-af', 'alimiter=limit=0.89:level=0', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '192k', '-movflags', '+faststart', dst],
               input=mix.astype(np.float32).tobytes(), check=True)
print('wrote', dst, 'voice', round(VL, 1), 'talk share', round(float(talk.mean()), 2))
