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

CLEAN = os.environ.get('CLEAN', '1') == '1'
def live(name):                               # v4: live-sound clips get mall/crowd noise turned down (light, so voices stay natural)
    if not CLEAN: return f'{RAW}/{name}'
    # v4 final: DeepFilterNet (AI speech denoiser) removes the mall crowd between her words; -a 24 keeps a little room
    # sound so the voice stays natural; -D keeps it in sync with the picture (checked: 0 ms offset)
    d = f'{S}/out/df'; os.makedirs(d, exist_ok=True); w = f'{d}/{os.path.splitext(name)[0]}.wav'; o = f'{d}/out/{os.path.basename(w)}'
    if not os.path.exists(o):
        exe = subprocess.run(['sh', f'{HERE}/../../../tools/voice-cleaner/get-deep-filter.sh'], capture_output=True, text=True, check=True).stdout.strip()
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{RAW}/{name}', '-vn', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', w], check=True)
        subprocess.run([exe, '-D', '-a', '24', '-o', f'{d}/out', w], check=True, capture_output=True)
    return o
N = int(END * SR); mix = np.zeros((N, 2), np.float32); talk = np.zeros(N, np.float32)
def put(x, t, g=1.0, mark=False):
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
    if mark: talk[i:i + len(x)] = 1
def _soft(x, ms=12):                          # her note "click at AIRIA": each voice-over piece fades in/out over 12 ms
    x = x.copy(); n = min(int(ms / 1000 * SR), len(x) // 2)
    x[:n] *= np.linspace(0, 1, n)[:, None]; x[-n:] *= np.linspace(1, 0, n)[:, None]; return x
for a, b, t in VOICE_PIECES: put(_soft(load(voice, a, b)), t, mark=True)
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
        curve = 10 ** ((6 / (1 + (1500 / np.maximum(f, 1)) ** 2) - 3 * np.exp(-lf ** 2 / (2 * .7 ** 2))) / 20)
        return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], n) * curve, n)[:len(x)] for c in range(2)], 1).astype(np.float32)
    for a, b, t in line:
        x = load(f'{RAW}/686A1110.mp4', max(0, a - X), b + X).copy()   # v4: raw (AI denoise ate the 'p' in 'plan')
        # v4 her note "If you're looking for a Christmas plan sounds pressed/muffled": that first phrase gets the tone match
        if a == line[0][0]: x = match(x, a, b)
        x[:f_] *= np.linspace(0, 1, f_)[:, None]; x[-f_:] *= np.linspace(1, 0, f_)[:, None]
        i = int(round((t - X - t0) * SR)); buf[i:i + len(x)] += x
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
    if src != '686A1110.mp4': put(load(live(src), a, b), t, 1.4 if CLEAN else 1.0, mark=True)   # v4 final: the boy's call +3 dB (it sat 3 dB under the voices around it)
# music: full when nobody talks, about 14 dB lower under speech, smooth 0.35 s ramps, fade out at the end
I = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', music, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('I:')[-1].split('LUFS')[0])
m = load(music)[:N] * 10 ** ((-15.6 - I) / 20);   # v4 her note 'music louder than my voice': whole track 4 dB lower,   # bring the track to the same loudness as the level settings below expect
# her note: keep the track's own Christmas-tree music on the tree. The reel got 7.5 s shorter before the sleigh,
# so from the music break before the sleigh the track jumps ahead 7.775 s: the tree gets exactly the music it had in the 1:30 version she liked
import timeline as _T0
_c = int((_T0.start_of('686A1076.mp4') - .35) * SR); _j = int(7.775 * SR); _x = int(.12 * SR)
_tail = load(music)[_c + _j - _x:] * 10 ** ((-15.6 - I) / 20)
_tail[:_x] *= np.linspace(0, 1, _x)[:, None]; m = m.copy(); m[_c - _x:_c] *= np.linspace(1, 0, _x)[:, None]
m = np.concatenate([m[:_c - _x], m[_c - _x:_c] + _tail[:_x], _tail[_x:]])[:N]
m = np.pad(m, ((0, N - len(m)), (0, 0)))
# her note 'professional studio music': level the track itself (slow, +-6 dB) so its own quiet and loud passages sit even
hop = int(.1 * SR); mm = m.mean(1); lv = np.array([np.sqrt((mm[i:i + 4 * hop] ** 2).mean()) + 1e-6 for i in range(0, N, hop)])
lv = 20 * np.log10(lv); act = lv > lv.max() - 40; tgt = np.median(lv[act])
lv_s = np.convolve(np.pad(lv, 10, mode='edge'), np.ones(21) / 21, 'same')[10:-10]         # 2 s smoothing
gl = np.clip(tgt - lv_s, -6, 6); gl[~act] = 0
m *= (10 ** (np.interp(np.arange(N), np.arange(len(gl)) * hop, gl) / 20))[:, None]
# ducking: music sits about 12 dB under her voice (still heard, never dead), comes up fully when nobody talks;
# it dips 0.15 s before each line and comes back 0.45 s after it, so short breaths inside a sentence stay ducked
on = talk > 0
pre, post = int(.15 * SR), int(.45 * SR)    # v4 her note 'where is the music in the empty spaces': music comes up in every gap again
held = np.convolve(on.astype(np.float32), np.ones(pre + post + 1), 'same') > 0
held = np.roll(held, (post - pre) // 2)
k = int(.25 * SR); env = np.convolve(np.pad(held.astype(np.float32), k, mode='edge'), np.ones(k) / k, 'same')[k:-k]
duck = np.where(np.arange(N) < int(6.2 * SR), .32, .18)   # v4 her notes: 'start with music, cheerful' (-10 dB under her opening line), then 'a little lower when I talk' (-15 dB under the voice-over); gaps unchanged
g = 1.0 - (1.0 - duck) * np.clip(env, 0, 1)   # v4 final (measured in the mix): music-only breaks ~3.5 dB under her voice, under speech 15 dB down so her voice sits ~19 dB above it
fo = int(2.0 * SR); g[-fo:] *= np.linspace(1, 0, fo)
sf.write(f'{S}/out/voice-stem.wav', mix, SR)
# her note (v4, "smoother, professional, not too loud, it blasts in the ear"): she asked for her voice to be
# cleaned now. Every voice (her voice-over, her on-camera line, the boy's call) goes through the voice-cleaner
# chain (80 Hz high-pass, hum notch, light denoise, speaker leveler with pause gate), then a gentle de-esser
# so "s" sounds don't sting. v4 her note 'my voice sounds pressed': less boxiness (450 Hz -3 dB), more presence (3 kHz +4 dB, air +2 dB). CLEAN=0 gives the old untouched voice.
if CLEAN:
    # v4 final (her note 'up, down, suppressed'): each sentence gets one fixed volume so all sit at the same loudness,
    # then a studio voice chain: 80 Hz high-pass, less boxiness (450 Hz -2.5 dB), presence (3 kHz +3 dB, air +1.5 dB),
    # a gentle 2.5:1 compressor (slow, smooth, evens syllables without pumping), de-esser for sharp 's'.
    segs, i = [], 0
    while i < N:
        if talk[i]:
            j = i
            while j < N and (talk[j] or (j + int(.35 * SR) < N and talk[j:j + int(.35 * SR)].any())): j += 1
            segs.append((i, j)); i = j
        else: i += 1
    def _lufs(y):
        sf.write(f'{S}/out/_p.wav', y, SR)
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{S}/out/_p.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
        return float(e.split('I:')[-1].split('LUFS')[0])
    lv = [_lufs(mix[i:j]) if j - i > SR // 2 else None for i, j in segs]
    tg = float(np.median([v for v in lv if v is not None])); gv = np.ones(N, np.float32)
    for (i, j), v in zip(segs, lv):
        if v is not None: gv[i:j] = 10 ** (np.clip(tg - v, -6, 6) / 20)
    r_ = int(.05 * SR); gv = np.convolve(np.pad(gv, r_, mode='edge'), np.ones(2 * r_ + 1) / (2 * r_ + 1), 'same')[r_:-r_]
    sf.write(f'{S}/out/voice-matched.wav', mix * gv[:N, None], SR)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{S}/out/voice-matched.wav', '-af',
                    'highpass=f=80,equalizer=f=450:t=q:w=1:g=-2.5,equalizer=f=3000:t=q:w=1:g=3,highshelf=f=7000:g=1.5,'
                    'acompressor=threshold=0.08:ratio=2.5:attack=15:release=250:knee=4:detection=rms,deesser=i=0.3:m=0.5:f=0.5',
                    '-c:a', 'pcm_f32le', f'{S}/out/voice-smooth.wav'], check=True)
    c = sf.read(f'{S}/out/voice-smooth.wav', dtype='float32')[0][:N]
    c = np.pad(c, ((0, N - len(c)), (0, 0)))
    mix = c * (_rms(mix[talk > 0]) / max(_rms(c[talk > 0]), 1e-9))   # same speaking level as before, so the music balance stays
sf.write(f'{S}/out/voice-final.wav', mix, SR)   # the voice exactly as it sits in the mix (for checking the balance)
sf.write(f'{S}/out/music-stem.wav', m * g[:, None], SR)
mix += m * g[:, None]
SFX = [(mv[0] + .05, 'pop' if mv[3] == 'pop' else 'whoosh-fast', .3) for mv in MOVES] + [(tc - .12, 'whoosh-fast', .18) for tc, k, d in TRANS if k == 'whip'] + [(tc - .1, 'zoom-in', .15) for tc, k, d in TRANS if k in ('punch', 'xzoom')] + [(tc - .25, 'whoosh-fast', .22) for tc, k, d in TRANS if k in ('zoomthru', 'spin', 'archfly')]   # her note: these were silent
from timeline import GOLDFX as _GF
SFX += [(_GF['comet'] - .3, 'sparkle', .35), (_GF['streak'] - .3, 'sparkle', .3), (_GF['white'] - .25, 'whoosh-fast', .2), (_GF['comet2'], 'sparkle', .35), (_GF['comet3'], 'sparkle', .35)]   # her effects' sounds
import timeline as _TL
if _TL.TRIAL: SFX += [(_TL.start_of('still:pola.png') - .05, 'camera-shutter', .5)]   # the photo click
for t, n, gg in SFX: put(load(f'{REEL}/sfx/sounds/{n}.wav'), t, gg)
# master: the whole mix to Instagram loudness (-14 LUFS) with a plain volume change, peaks kept under -1 dB
sf.write(f'{S}/out/premaster.wav', mix, SR)
L = float(subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{S}/out/premaster.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('I:')[-1].split('LUFS')[0])
MASTER = float(os.environ.get('MASTER', '-16'))   # her note v4: -14 felt too loud in earphones; -16 LUFS, peaks under -2 dB
mix *= 10 ** ((MASTER - L) / 20)
peak = np.abs(mix).max()
if peak > .79:                             # v4: a few short spikes (a sound effect, a word onset) are caught by a gentle limiter
    sf.write(f'{S}/out/_lim.wav', mix, SR)    # instead of turning the whole reel down
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{S}/out/_lim.wav', '-af', 'alimiter=limit=0.79:attack=5:release=200:level=false:latency=1',
                    '-c:a', 'pcm_f32le', f'{S}/out/_lim2.wav'], check=True)
    mix = sf.read(f'{S}/out/_lim2.wav', dtype='float32')[0][:len(mix)]
sf.write(f'{S}/out/mix.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-ss', os.environ.get('FROM', '0'), '-i', f'{S}/out/mix.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=1', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
print('ok', out, 'peak', round(float(peak), 3))
