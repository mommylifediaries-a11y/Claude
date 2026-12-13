"""Sound for the Santa Land reel: her voice-over and live lines untouched (only cut between sentences),
her chosen music under them (lower while anyone talks), a few sound effects; then mux.
Usage: python mix.py video.mp4 voice.m4a music.mp3 out.mp4"""
import sys, os, subprocess
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from timeline import END, LIVE, VOICE_PIECES, MOVES, BOY, POLA, R, TRANS
S = os.environ.get('S', '/tmp/claude-0/s/682109485492/scratchpad'); RAW = f'{S}/raw'
SR = 48000
REEL = f'{HERE}/../../../my-styles/reel-moves'
video, voice, music, out = sys.argv[1:5]

def load(path, a=0, b=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(b - a)] if b else []) + ['-i', path, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)

N = int(END * SR); mix = np.zeros((N, 2), np.float32); talk = np.zeros(N, np.float32)
def put(x, t, g=1.0, mark=False):
    i = int(round(t * SR)); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
    if mark: talk[i:i + len(x)] = 1
for a, b, t in VOICE_PIECES: put(load(voice, a, b), t, mark=True)
# her note: in her on-camera line the first phrase was recorded ~6 dB quieter than the next. Only a plain volume
# change per phrase (no compression, no clean-up) so every phrase sits at the same level as her voice-over.
_v = load(voice, VOICE_PIECES[0][0], VOICE_PIECES[0][1]); _ref = np.sqrt((_v ** 2).mean())
for src, a, b, t in LIVE:
    x = load(f'{RAW}/{src}', a, b)
    if src == '686A1110.mp4':
        g_ = _ref / max(np.sqrt((x ** 2).mean()), 1e-6); f_ = int(.02 * SR)
        x = x * g_; x[:f_] *= np.linspace(0, 1, f_)[:, None]; x[-f_:] *= np.linspace(1, 0, f_)[:, None]
    put(x, t, mark=True)
# music: full when nobody talks, about 14 dB lower under speech, smooth 0.35 s ramps, fade out at the end
I = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', music, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('I:')[-1].split('LUFS')[0])
m = load(music)[:N] * 10 ** ((-13.6 - I) / 20);   # bring the track to the same loudness as the level settings below expect
m = np.pad(m, ((0, N - len(m)), (0, 0)))
pad = int(.3 * SR); talk2 = np.convolve(talk, np.ones(2 * pad + 1), 'same') > 0     # duck a little before and after each line
k = int(.3 * SR); env = np.convolve(talk2.astype(np.float32), np.ones(k) / k, 'same')
g = .5 - (.5 - .1) * np.clip(env, 0, 1)                      # her note: music too loud over her voice -> about 14 dB under speech
fo = int(2.0 * SR); g[-fo:] *= np.linspace(1, 0, fo)
mix += m * g[:, None]
SFX = [(mv[0] + .05, 'pop' if mv[3] == 'pop' else 'whoosh-fast', .3) for mv in MOVES] + [(tc - .12, 'whoosh-fast', .18) for tc, k, d in TRANS if k == 'whip'] + [(tc - .1, 'zoom-in', .15) for tc, k, d in TRANS if k in ('punch', 'xzoom')]
for t, n, gg in SFX: put(load(f'{REEL}/sfx/sounds/{n}.wav'), t, gg)
peak = np.abs(mix).max()
if peak > .97: mix *= .97 / peak          # only if it would clip
sf.write(f'{S}/out/mix.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', f'{S}/out/mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
print('ok', out, 'peak', round(float(peak), 3))
