# Sound for the Family Link reel: the original voices with the same pauses trimmed as the picture, cleaned and levelled
# (voices even, gentle compression, light noise clean-up), four soft sound effects at the big moments only, and the
# soft fade at the end. Writes out/audio.wav.
import subprocess, edit
SRC = edit.GRADED if len(__import__('sys').argv) < 2 else __import__('sys').argv[1]
SFX = '../screen-time-talk/raw/sfx/'; PACK = '../../my-styles/reel-moves/sfx/sounds/'
def out_t(t): return t - sum(min(b, max(a, t)) - a for a, b in edit.REMOVE)
EFFECTS = [  # (file, source time it lands on, how loud) - soft, premium, never loud
    (SFX + 'swoosh.mp3', edit.CT[1] - .15, .35),       # the whip pan into her answer
    (SFX + 'swoosh.mp3', edit.CT[2] - .15, .30),       # whip pan from her to Mummy ji
    (PACK + 'punch.wav', 1.30, .22),                    # 'A Phone?' stamps in
    (PACK + 'pop.wav', 57.75, .25),                     # 'Scan' pops in
    (PACK + 'swipe.wav', 16.8, .22),                    # Udvir's clip drops in at the top
    (PACK + 'whoosh-fast.wav', 19.25, .18),             # full-screen homework B-roll
    (PACK + 'reverse-whoosh.wav', edit.CT[6] - .35, .20),  # soft blur cut into "don't worry"
    (SFX + 'riser.mp3', edit.CT[8] - 1.0, .30),         # rises into the flash cut to Family Link
    (PACK + 'pop.wav', edit.WALL_T0 + .05, .22),        # the Family Link screen appears behind them
    (PACK + 'whoosh-deep.wav', edit.CT[9] - .2, .22),   # into the phone screens
    (PACK + 'whoosh-deep.wav', edit.CT[11] - .2, .18),  # back out to the room
    (PACK + 'impact.wav', edit.CT[12], .18),            # zoom-out punch
    (PACK + 'whoosh-fast.wav', edit.CT[13] - .15, .16), # light-leak sweep
    (PACK + 'sparkle.wav', 57.55, .30),                 # the QR codes come in
] + [(SFX + 'click.mp3', t, .35) for t in edit.tap_times()]   # every button press on the phone
keep, t = [], 0.
for a, b in edit.REMOVE: keep.append((t, a)); t = b
keep.append((t, 60.2))
parts = ''.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[k{i}];' for i, (a, b) in enumerate(keep))
voice = parts + ''.join(f'[k{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,' \
    'highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=8:release=200:makeup=2,' \
    'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000[v];'
fx = ''.join(f'[{i + 1}:a]aresample=48000,volume={v},adelay={int(out_t(s) * 1000)}|{int(out_t(s) * 1000)}[f{i}];' for i, (_, s, v) in enumerate(EFFECTS))
end = out_t(60.2)
mix = '[v]' + ''.join(f'[f{i}]' for i in range(len(EFFECTS))) + f'amix=inputs={len(EFFECTS) + 1}:normalize=0:duration=first,' \
    f'apad=pad_dur={edit.TAIL},afade=t=out:st={end - .2}:d={edit.TAIL + .2}[a]'
cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', SRC] + sum([['-i', f] for f, _, _ in EFFECTS], []) + \
      ['-filter_complex', voice + fx + mix, '-map', '[a]', '-ac', '2', 'out/audio.wav']
subprocess.run(cmd, check=True); print('wrote out/audio.wav')
