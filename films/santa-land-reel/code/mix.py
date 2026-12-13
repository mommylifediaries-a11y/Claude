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
for src, a, b, t in LIVE: put(load(f'{RAW}/{src}', a, b), t, mark=True)
# music: full when nobody talks, about 7 dB lower under speech, smooth 0.35 s ramps, fade out at the end
I = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', music, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('I:')[-1].split('LUFS')[0])
m = load(music)[:N] * 10 ** ((-13.6 - I) / 20);   # bring the track to the same loudness as the level settings below expect
m = np.pad(m, ((0, N - len(m)), (0, 0)))
k = int(.35 * SR); env = np.convolve(talk, np.ones(k) / k, 'same')
g = .62 - (.62 - .28) * np.clip(env * 1.6, 0, 1)
fo = int(2.0 * SR); g[-fo:] *= np.linspace(1, 0, fo)
mix += m * g[:, None]
SFX = [(mv[0], 'whoosh-fast' if mv[3] != 'drop' else 'whoosh-deep', .45) for mv in MOVES] + \
      [(BOY[0], 'pop', .35), (POLA[0], 'camera-shutter', .55), (R(3.3), 'sparkle', .3)] + \
      [(tc - .1, 'swipe', .18) for tc, k, d in TRANS if k in ('whip', 'ink')] + [(tc - .05, 'sparkle', .2) for tc, k, d in TRANS if k == 'bokeh'] + \
      [(tc, 'sparkle', .3) for tc, k, d in TRANS if k in ('comet', 'streak', 'glow')] + [(tc - .1, 'whoosh-fast', .2) for tc, k, d in TRANS if k == 'streak'] + \
      [(tc - .15, 'glitch', .18) for tc, k, d in TRANS if k == 'glitch']
for t, n, gg in SFX: put(load(f'{REEL}/sfx/sounds/{n}.wav'), t, gg)
peak = np.abs(mix).max()
if peak > .97: mix *= .97 / peak          # only if it would clip
sf.write(f'{S}/out/mix.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', f'{S}/out/mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
print('ok', out, 'peak', round(float(peak), 3))
