# Sound for the Family Link reel: the original voices with the same pauses trimmed as the picture, cleaned and levelled
# (voices even, gentle compression, light noise clean-up), four soft sound effects at the big moments only, and the
# soft fade at the end. Writes out/audio.wav.
import subprocess, edit
SRC = edit.GRADED if len(__import__('sys').argv) < 2 else __import__('sys').argv[1]
SFX = '../screen-time-talk/raw/sfx/'; PACK = '../../my-styles/reel-moves/sfx/sounds/'
def out_t(t): return t - sum(min(b, max(a, t)) - a for a, b in edit.REMOVE)
# each effect's loudest point lands exactly on its moment (PEAK = where the file is loudest)
PEAK = {'swoosh.mp3': .49, 'riser.mp3': 2.12, 'click.mp3': 1.05, 'swipe.wav': .07, 'whoosh-fast.wav': .12,
        'whoosh-deep.wav': .31, 'reverse-whoosh.wav': .34, 'pop.wav': .01, 'impact.wav': .02, 'punch.wav': .01, 'sparkle.wav': .11}
W_ = lambda n: (SFX if n.endswith('.mp3') else PACK) + n
EFFECTS = [  # (file, moment on the source clock, how loud)
    ('swoosh.mp3', edit.CT[1], .75),            # whip pan into her answer
    ('swoosh.mp3', edit.CT[2], .75),            # whip pan to Mummy ji
    ('whoosh-fast.wav', 16.85, .55),            # Udvir's clip drops in at the top
    ('whoosh-deep.wav', 19.3, .50),             # full-screen homework B-roll
    ('whoosh-fast.wav', 21.2, .45),             # back to her
    ('reverse-whoosh.wav', edit.CT[6], .55),    # soft blur cut into "don't worry"
    ('riser.mp3', edit.CT[8], .60),             # rises into the flash cut to Family Link
    ('pop.wav', edit.WALL_T0 + .1, .45),        # the Family Link screen appears behind them
    ('whoosh-deep.wav', edit.CT[9], .60),       # into the phone screens
    ('whoosh-deep.wav', edit.CT[11], .55),      # back out to the room
    ('impact.wav', edit.CT[12], .40),           # zoom-out punch
    ('whoosh-fast.wav', edit.CT[13], .50),      # light-leak sweep
    ('swipe.wav', 57.6, .45),                   # the QR codes drop in
    ('sparkle.wav', 57.9, .45),
    ('pop.wav', 57.75, .45),                    # 'Scan' pops in
] + [('click.mp3', t, .70) for t in edit.tap_times()] \
  + [('whoosh-fast.wav', s0, .28) for s0, _, _ in edit.SUBS if not edit.CT[9] <= s0 < edit.CT[11] and any(edit.CT[i - 1] + .3 <= s0 for i in [edit.scene_of(s0)])]   # light whoosh on each zoom punch
EFFECTS = [(W_(n), max(0., s - PEAK[n]), v) for n, s, v in EFFECTS]
keep, t = [], 0.
for a, b in edit.REMOVE: keep.append((t, a)); t = b
keep.append((t, 60.2))
parts = ''.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[k{i}];' for i, (a, b) in enumerate(keep))
voice = parts + ''.join(f'[k{i}]' for i in range(len(keep))) + f'concat=n={len(keep)}:v=0:a=1,' \
    'highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=8:release=200:makeup=2,' \
    'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,asplit=2[v][vr];' \
    '[vr]atrim=0:2.75,asetpts=PTS-STARTPTS,apad=pad_dur=1.2,aecho=0.0:1.0:70|140|230|350|500:0.40|0.32|0.24|0.16|0.10,highpass=f=180,volume=0.8[rv];'   # reverb on Mummy ji's opening line
fx = ''.join(f'[{i + 1}:a]aresample=48000,volume={v},adelay={int(out_t(s) * 1000)}|{int(out_t(s) * 1000)}[f{i}];' for i, (_, s, v) in enumerate(EFFECTS))
end = out_t(60.2)
mix = '[v][rv]' + ''.join(f'[f{i}]' for i in range(len(EFFECTS))) + f'amix=inputs={len(EFFECTS) + 2}:normalize=0:duration=first,alimiter=limit=0.84:level=false,' \
    f'apad=pad_dur={edit.TAIL},afade=t=out:st={end - .2}:d={edit.TAIL + .2}[a]'
cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', SRC] + sum([['-i', f] for f, _, _ in EFFECTS], []) + \
      ['-filter_complex', voice + fx + mix, '-map', '[a]', '-ac', '2', 'out/audio.wav']
subprocess.run(cmd, check=True); print('wrote out/audio.wav')
