"""Final sound: her cleaned voice (voice-cleaned.mp3, 98 ms late against the reel - trimmed) + the reel's sound effects
(out/fx-full.mp4: the parts rendered with NOVOICE=1, joined by tighten.py) + music.
Music (her pick 23 Dec: 1 Sweet September, Mixkit free licence) starts MOFF s into the track, chosen with librosa (152 BPM):
of every start point, 3.20 s puts the most scene changes on a beat (14 of 17 within 0.1 s; cuts are fixed by her words).
Her note 23 Dec ('Monday tak nahi pahunchta' cut short): part 2 now runs to 30.00; her cleaned voice was cut at the old
join, so the line's last 0.55 s (src 29.45-30.00, 'pahunchta') comes from the original 4K sound, matched in level.
Music level copies her approved Santa Land reel (her note 23 Dec: 'as in my previous reels, not louder; raise our voice instead'):
under speech the voice sits ~19 dB above the music; in the gaps the music comes up to ~3.5 dB under the voice level;
it dips 0.15 s before each line and comes back 0.45 s after. Effects keep the balance she approved. Whole mix -14 LUFS.
Run: python final_mix.py out/fx-full.mp4 sugarfit-v14-full.mp4"""
import sys, re, subprocess, numpy as np
fx, dst = sys.argv[1], sys.argv[2]
SR = 48000; MUSIC, MOFF = 'music/lifestyle/1-sweet-september.mp3', 3.20
SRC4K = '/tmp/claude-0/s/877951032138/scratchpad/dl/drive/drivefile'
def load(p, ss=0.0, n=None):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
    return x if n is None else np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
def lufs(y):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
                       input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
f = load(fx); N = len(f)
vo = load('voice-cleaned.mp3', 0.098)                                # her cleaned voice, on the old timeline (join at old film 26.16)
P0, P1 = int(25.84 * SR), int(26.16 * SR)                            # old film 25.84 = src 29.45 (just before 'pahunchta'); 26.16 = src 31.12
raw = load(SRC4K, 29.45 - .02)[:int(.57 * SR)]                       # src 29.43-30.00 from the original sound
ref_c, ref_r = vo[int(24.39 * SR):P0], load(SRC4K, 28.0)[:P0 - int(24.39 * SR)]   # the same words just before (src 28.00-29.45), to match the level
raw *= np.sqrt((ref_c ** 2).mean() / ((ref_r ** 2).mean() + 1e-12))
x = int(.02 * SR); r = np.linspace(0, 1, x, dtype=np.float32)[:, None]
head = vo[:P0].copy(); head[-x:] = head[-x:] * (1 - r) + raw[:x] * r
tail = raw[x:].copy(); fo_ = int(.03 * SR); tail[-fo_:] *= np.linspace(1, 0, fo_, dtype=np.float32)[:, None]
v = np.vstack([head, tail, vo[P1:]])
# her note 23 Dec: 'in 4 months' out - the same frames tighten.py cuts (src 22.10-23.30), cut in her voice with 10 ms fades (both ends sit in silence)
import tighten
# her note 24 Dec: the award line out too ('Aur toh aur' to 'presented the award', film 37.27-46.43)
xf = int(.01 * SR); r2 = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
VCUTS = [(1.5, 1.62), (1.88, 1.933), (3.733, 4.033), (5.0, 5.08), (5.82, 5.9), (7.6, 7.62), (7.92, 8.0), (8.9, 9.0), (9.58, 9.667), (10.9, 11.2), (12.1, 12.24), (12.78, 12.833), (16.2, 19.58), (22.1, 23.3), (25.267, 25.5), (25.78, 25.833), (37.27, 46.43), (51.067, 51.267), (60.567, 60.833), (66.767, 67.067), (68.833, 69.1)]   # her notes 24 Dec: Gagan's 'Haan haan' (16.20), 'in 4 months' (22.10), the award line (37.27), and the empty gaps
for A, B in VCUTS:
    _FA = int(round(A * 30)); _pre = sum(max(0, min(int(round(b * 30)), _FA) - int(round(a * 30))) for a, b in tighten.CUT if int(round(a * 30)) < _FA)   # all that is already out before A
    c0, c1 = int((int(round(A * 30)) - _pre) / 30 * SR), int((int(round(B * 30)) - _pre) / 30 * SR)
    v = np.vstack([v[:c0 - xf], v[c0 - xf:c0] * (1 - r2) + v[c1 - xf:c1] * r2, v[c1:]])
v = np.pad(v, ((0, max(0, N - len(v))), (0, 0)))[:N] * 10 ** (13.0 / 20)   # her voice at the old voice's level: effects keep their balance
m = load(MUSIC, MOFF, N)
# where she speaks (voice envelope), held 0.15 s before and 0.45 s after each line
hop = int(.01 * SR); e = np.sqrt(np.add.reduceat(v.mean(1) ** 2, np.arange(0, N, hop)) / hop); e = 20 * np.log10(e + 1e-7)
talk = np.repeat(e > np.percentile(e, 95) - 30, hop)[:N]
pre, post = int(.15 * SR), int(.45 * SR)
held = np.convolve(talk.astype(np.float32), np.ones(pre + post + 1, np.float32), 'same') > 0; held = np.roll(held, (post - pre) // 2)
k = int(.25 * SR); env = np.convolve(np.pad(held.astype(np.float32), k, mode='edge'), np.ones(k, np.float32) / k, 'same')[k:-k]
VL = lufs(v[talk]) if talk.any() else lufs(v)
m *= 10 ** ((VL - 2.0 - lufs(m)) / 20)                               # gaps: music ~2 dB under the voice (her note 23 Dec: music was too low)
g = 1.0 - (1.0 - 10 ** (-9.5 / 20)) * np.clip(env, 0, 1)             # under speech 9.5 dB further down: voice ~12 dB above it (was 19: too low)
fi, fo = int(.3 * SR), int(1.0 * SR)   # her note 23 Dec: the reel now ends on 'decided'; g[:fi] *= np.linspace(0, 1, fi); g[-fo:] *= np.linspace(1, 0, fo)
f = f * 10 ** (-4 / 20)                                               # her note 23 Dec: SFX a little lower, music a little higher, her voice the highest
mix = v + f + m * g[:, None]
if __import__('os').environ.get('VOICEOUT'): np.save(__import__('os').environ['VOICEOUT'], v.mean(1).astype(np.float32))   # her voice alone, to look for gaps
print("levels LUFS: voice", round(lufs(v[talk]), 1), "sfx", round(lufs(f), 1), "music under speech", round(lufs((m * g[:, None])[talk]), 1), "music in gaps", round(lufs((m * g[:, None])[~talk]), 1) if (~talk).any() else None)
e_ = int(.06 * SR); mix[-e_:] *= np.linspace(1, 0, e_, dtype=np.float32)[:, None]   # no click on the last frame
mix *= 10 ** ((-14 - lufs(mix)) / 20); pk = np.abs(mix).max()
if pk > .89: print('peak', round(float(pk), 2))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', fx, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-map', '0:v', '-map', '1:a',
                '-af', 'alimiter=limit=0.89:level=0', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-b:a', '192k', '-movflags', '+faststart', dst],
               input=mix.astype(np.float32).tobytes(), check=True)
print('wrote', dst, 'voice', round(VL, 1), 'talk share', round(float(talk.mean()), 2))
