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
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
    if mark: talk[i:i + len(x)] = 1
for a, b, t in VOICE_PIECES: put(load(voice, a, b), t, mark=True)
# her note: in her on-camera line the first phrase was recorded ~6 dB quieter than the next. Only a plain volume
# change per phrase (no compression, no clean-up) so every phrase sits at the same level as her voice-over.
_v = load(voice, VOICE_PIECES[0][0], VOICE_PIECES[0][1])
def _rms(x): return np.sqrt((x ** 2).mean())
_vf = _v[:len(_v) // 2400 * 2400].reshape(-1, 2400, 2); _vr = np.sqrt((_vf ** 2).mean(axis=(1, 2)))
_ref = np.sqrt((_vr[_vr > _vr.max() * .1] ** 2).mean())            # her voice-over's level while she speaks
# her on-camera line: the phrases join with 60 ms crossfades (room sound never jumps), then a slow fader ride
# (like moving the volume knob by hand, 0.35 s smooth, no compression, no clean-up) so every word sits at her VO level.
line = [(a, b, t) for src, a, b, t in LIVE if src == '686A1110.mp4']
if line:
    X = 0.03; t0 = line[0][2] - X; t1 = line[-1][2] + (line[-1][1] - line[-1][0]) + X
    buf = np.zeros((int((t1 - t0) * SR) + SR, 2), np.float32); f_ = int(2 * X * SR)
    # her note: "If you're looking for" sounded low even at the same loudness: it was recorded muffled
    # (its clear 1-8 kHz part ~14 dB weaker than her next words). Its tone is matched to her other phrases.
    def match(x, a, b):                       # tone match: less boom (300-900 Hz -5 dB), more clarity (+12 dB above ~1.5 kHz)
        n = len(x) + SR; f = np.fft.rfftfreq(n, 1 / SR); lf = np.log2(np.maximum(f, 1) / 520)
        curve = 10 ** ((12 / (1 + (1500 / np.maximum(f, 1)) ** 2) - 5 * np.exp(-lf ** 2 / (2 * .7 ** 2))) / 20)
        return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], n) * curve, n)[:len(x)] for c in range(2)], 1).astype(np.float32)
    for a, b, t in line:
        x = load(f'{RAW}/686A1110.mp4', max(0, a - X), b + X).copy()
        if (a, b) == (line[0][0], line[0][1]): x = match(x, a, b)
        x[:f_] *= np.linspace(0, 1, f_)[:, None]; x[-f_:] *= np.linspace(1, 0, f_)[:, None]
        i = int(round((t - X - t0) * SR)); buf[i:i + len(x)] += x
    # her note (point 10): the on-camera mic sounds different from her voice-over mic -> the whole line's tone is matched
    # to her voice-over (smooth third-octave curve, at most 6 dB either way); no noise removal, no compression
    def bands(y):
        f = np.fft.rfftfreq(len(y), 1 / SR); P = np.abs(np.fft.rfft(y.mean(1))) ** 2 / len(y)
        return np.array([P[(f >= lo) & (f < lo * 1.26)].mean() + 1e-12 for lo in ED])
    ED = 80 * 1.26 ** np.arange(22)                                          # 80 Hz - 13 kHz
    vo_all = np.concatenate([load(voice, a, b) for a, b, t in VOICE_PIECES[:4]])
    cdb = 10 * np.log10(bands(vo_all) / bands(buf)); cdb -= np.interp(1000, ED, cdb)
    cdb = np.clip(np.convolve(np.pad(cdb, 1, mode='edge'), np.ones(3) / 3, 'valid'), -6, 6)
    nn = len(buf); ff_ = np.fft.rfftfreq(nn, 1 / SR)
    tc_ = 10 ** (np.interp(np.log(np.maximum(ff_, 1)), np.log(ED * 1.12), cdb) / 20)
    buf = np.stack([np.fft.irfft(np.fft.rfft(buf[:, c]) * tc_, nn) for c in range(2)], 1).astype(np.float32)
    print('line->VO tone dB', np.round(cdb).astype(int).tolist())
    w = 2400; n = len(buf) // w; fr = np.sqrt((buf[:n * w].reshape(n, w, 2) ** 2).mean(axis=(1, 2)))
    sp = fr > fr.max() * .12                                             # frames where she is speaking
    gd = np.where(sp, _ref / np.maximum(fr, 1e-6), np.nan); gd = np.clip(gd, .5, 4.0)
    idx = np.arange(n); gd = np.interp(idx, idx[sp], gd[sp])             # hold the knob between words
    lg = np.log(gd); k = 7; lg = np.convolve(np.pad(lg, k, mode='edge'), np.ones(k) / k, 'same')[k:-k]
    gs = np.exp(np.interp(np.arange(len(buf)) / w - .5, idx, lg))
    buf *= gs[:, None]
    # then each phrase brought to her voice-over's loudness as the ear hears it (LUFS), joined with 0.12 s ramps
    def lufs(y):
        sf.write(f'{S}/out/_p.wav', y, SR)
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{S}/out/_p.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        return float(e.split('I:')[-1].split('LUFS')[0])
    target = lufs(_v) + 1.3; pg = np.ones(len(buf)); r_ = int(.06 * SR)
    for a, b, t in line:
        i0 = int((t - t0) * SR); i1 = i0 + int((b - a) * SR)
        pg[i0:i1] = 10 ** ((target + (2 if a == line[0][0] else 0) - lufs(buf[i0:i1])) / 20)   # first phrase +2 dB: her ear
    pg = np.convolve(np.pad(pg, 2 * r_, mode='edge'), np.ones(2 * r_) / (2 * r_), 'same')[2 * r_:-2 * r_]
    buf *= pg[:, None]; buf[-f_:] *= 0
    put(buf[:int((t1 - t0) * SR)], t0, mark=True)
for src, a, b, t in LIVE:
    if src != '686A1110.mp4': put(load(f'{RAW}/{src}', a, b), t, mark=True)
# music: full when nobody talks, about 14 dB lower under speech, smooth 0.35 s ramps, fade out at the end
I = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', music, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('I:')[-1].split('LUFS')[0])
m = load(music)[:N] * 10 ** ((-13.6 - I) / 20);   # bring the track to the same loudness as the level settings below expect
m = np.pad(m, ((0, N - len(m)), (0, 0)))
pad = int(.3 * SR); talk2 = np.convolve(talk, np.ones(2 * pad + 1), 'same') > 0     # duck a little before and after each line
k = int(.3 * SR); env = np.convolve(np.pad(talk2.astype(np.float32), k, mode='edge'), np.ones(k) / k, 'same')[k:-k]   # edge-padded so the very start stays ducked
g = .5 - (.5 - .1) * np.clip(env, 0, 1)                      # her note: music too loud over her voice -> about 14 dB under speech
fo = int(2.0 * SR); g[-fo:] *= np.linspace(1, 0, fo)
sf.write(f'{S}/out/voice-stem.wav', mix, SR)
mix += m * g[:, None]
SFX = [(mv[0] + .05, 'pop' if mv[3] == 'pop' else 'whoosh-fast', .3) for mv in MOVES] + [(tc - .12, 'whoosh-fast', .18) for tc, k, d in TRANS if k == 'whip'] + [(tc - .1, 'zoom-in', .15) for tc, k, d in TRANS if k in ('punch', 'xzoom')] + [(tc - .25, 'whoosh-fast', .22) for tc, k, d in TRANS if k in ('zoomthru', 'spin', 'archfly')]   # her note: these were silent
for t, n, gg in SFX: put(load(f'{REEL}/sfx/sounds/{n}.wav'), t, gg)
peak = np.abs(mix).max()
if peak > .97: mix *= .97 / peak          # only if it would clip
sf.write(f'{S}/out/mix.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', f'{S}/out/mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
print('ok', out, 'peak', round(float(peak), 3))
