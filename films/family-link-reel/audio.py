# Sound for the Family Link reel: the original voices with the same pauses trimmed as the picture, cleaned and levelled
# (voices even, gentle compression, light noise clean-up), four soft sound effects at the big moments only, and the
# soft fade at the end. Writes out/audio.wav.
import subprocess, edit
SRC = edit.GRADED if len(__import__('sys').argv) < 2 else __import__('sys').argv[1]
SFX = '../screen-time-talk/raw/sfx/'; PACK = '../../my-styles/reel-moves/sfx/sounds/'
def out_t(t): return t - sum(min(b, max(a, t)) - a for a, b in edit.REMOVE)
EFFECTS = [  # (file, source time it lands on, how loud, start offset: negative = ends on the moment)
    (SFX + 'swoosh.mp3', edit.CT[1] - .15, .35),      # the whip pan into her answer
    (SFX + 'riser.mp3', edit.CT[8] - 1.0, .30),        # rises into the flash cut to Family Link
    (SFX + 'click.mp3', edit.CT[10] + .02, .40),       # the phone screen appears
    (PACK + 'sparkle.wav', 57.55, .30),                # the QR codes come in
]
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
