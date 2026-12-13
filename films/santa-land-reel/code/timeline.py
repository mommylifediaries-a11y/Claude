"""Santa Land reel v3 timeline: her on-camera line, entering Santa Land, then the voice-over story with
music breaks between sentences, where the music takes over and the editing moves of R4, R5 and R6 play.
All 66 clips are used. Blocks run one after another:
  ('live', clip, in, len)            the clip with its own sound (her line, the boy on the phone)
  ('music', len, [clips])            music only: quick cuts on the beat
  ('vo', vt0, vt1, [clips])          the voice-over from vt0 to vt1 (cut points sit in silences)
A clip is (file, in-point[, fixed length][, speed])."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
AIRIA = f'{HERE}/../../airia-3d-letters/closeup/airia-closeup-option-1.mp4'
V0 = 'video-output-'
BUS_IN, DON_BOX, DON_OPEN = V0 + '97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4', V0 + '9B66CAB0-50B4-4689-86EF-F54C3D81D0BC-1.mp4', V0 + '0F1B524E-E140-4698-AC11-92CF114DE20F-1.mp4'
BEAT = 60 / 128                      # cut length in the music breaks (about the beat of her track)

BLOCKS = [
    ('live', '686A1110.mp4', 0.0, 6.4),                                           # "If you are looking for a Christmas plan..."
    ('music', 6.2, [('686A1112.mp4', 0.3, 2.0), ('686A1114.mp4', 0.4, 1.8), ('686A1122.mp4', 0.6, 2.4)]),   # entering
    ('music', 8 * BEAT, [('686A1039.mp4', 0.3), ('686A1024.mp4', 0.3), ('686A1043.mp4', 0.3), ('686A1025.mp4', 1.0),
                          ('686A1026.mp4', 0.3), ('686A1053.mp4', 0.3), ('686A1049.mp4', 0.3), ('686A1052.mp4', 0.3)]),  # E41 beat montage
    ('vo', 1.30, 4.68, [(AIRIA, 0.0)]),                                            # "...right here at Aria Mall"
    ('vo', 4.68, 11.97, [('686A1042.mp4', 0.2, 1.6), ('STACK1', 0, 2.2), (BUS_IN, 0.3), ('686A1072.mp4', 0.0)]),   # London, bus
    ('music', 6 * BEAT, [('686A1071.mp4', 0.2), (BUS_IN, 3.5), ('686A1068.mp4', 4.5)]),   # Santa drives the bus
    ('vo', 11.97, 21.09, [('686A1035.mp4', 0.2), ('686A1036.mp4', 0.2), ('686A1030.mp4', 0.3), ('686A1031.mp4', None),
                          ('686A1033.mp4', -0.4), ('686A1038.mp4', 0.3), ('686A1080.mp4', 1.5)]),   # toy factory
    ('music', 7 * BEAT, [('686A1032.mp4', 0.2), ('686A1034.mp4', 0.2), ('686A1085.mp4', 0.8), ('686A1087.mp4', 1.0),
                          ('686A1088.mp4', 0.8), ('686A1090.mp4', 1.4), ('686A1090.mp4', 3.2)]),     # making toys
    ('vo', 21.09, 28.43, [('686A1081.mp4', 0.2), (DON_BOX, 2.4), ('686A1017.mp4', 0.2), ('686A1018.mp4', 0.3),
                          (DON_OPEN, 0.5), ('686A1022.mp4', 0.6)]),                  # donut factory
    ('music', 7 * BEAT, [('686A1016.mp4', 0.2), ('686A1019.mp4', 0.8), ('686A1021.mov', 0.3), ('686A1021.mp4', 0.2),
                          ('686A1023.mp4', 0.0), ('686A1019.mp4', 2.2), ('686A1022.mp4', 1.8)]),     # decorating donuts
    ('vo', 28.43, 36.44, [('686A1092.mp4', 0.6, 1.9), ('still:booth.png', 0, 0.35), ('686A1094.mp4', 0.3)]),   # calling Santa
    ('live', 'IMG_4174.MOV', 0.0, 4.9),                                            # "Hello Santa ... Merry Christmas. Bye!"
    ('vo', 36.44, 41.49, [('686A1048.mp4', 0.3), ('686A1053.mp4', 1.0), ('686A1054.mp4', 0.6), ('686A1108.mp4', 0.3)]),   # meet Santa
    ('music', 6 * BEAT, [('686A1108.mp4', 3.0), ('686A1115.mp4', 0.3), ('686A1109.mp4', 0.3)]),
    ('vo', 41.49, 44.80, [('686A1097.mp4', 0.0), ('686A1099.mp4', 0.8), ('686A1101.mp4', 0.5), ('686A1102.mp4', 0.6), ('686A1105.mp4', 0.3)]),
    ('vo', 44.80, 49.54, [('686A1076.mp4', 0.0, None, 1.8), ('686A1077.mp4', 0.3), ('686A1078.mp4', 0.5), ('686A1064.mp4', 0.3)]),  # sleigh (speed ramp)
    ('music', 6 * BEAT, [('STACK2', 0)]),                                          # the photo screen, three stacked
    ('vo', 49.54, 56.23, [('686A1095.mp4', 0.0), ('686A1066.mp4', 0.5), ('686A1096.mp4', None)]),   # polaroid
    ('vo', 56.23, 63.61, [('686A1112.mp4', 2.2), ('686A1122.mp4', 2.9), ('686A1114.mp4', 2.0), ('686A1245.mp4', 1.5)]),
    ('vo', 63.61, 66.40, [('686A1123.mp4', 0.0, None, .5)]),                        # tickets + end card
]
TAIL = 3.2
# three stacked screens (E34): (clip, in-point) per band, top to bottom
STACKS = {'STACK1': [('686A1042.mp4', 1.4), ('686A1066.mp4', 0.3), ('686A1068.mp4', 0.4)],
          'STACK2': [('686A1057.mp4', 0.2), ('686A1058.mp4', 0.2), ('686A1062.mp4', 0.2)]}

EDL, VOICE_PIECES, LIVE, BLK = [], [], [], []
t = 0.0
BOY = POLA = None
for b in BLOCKS:
    if b[0] == 'live':
        _, c, tin, d = b; EDL.append((t, c, tin, 1)); LIVE.append((c, tin, tin + d, t)); BLK.append(('live', t, t + d)); t += d; continue
    if b[0] == 'music': dur, clips = b[1], b[2]
    else: _, v0, v1, clips = b; dur = v1 - v0; VOICE_PIECES.append((v0, v1, t))
    fixed = sum(cl[2] for cl in clips if len(cl) > 2 and cl[2]); free = [cl for cl in clips if not (len(cl) > 2 and cl[2])]
    dd = (dur - fixed) / max(1, len(free)); s = t
    for cl in clips:
        c, tin = cl[:2]; d = cl[2] if len(cl) > 2 and cl[2] else dd; sp = cl[3] if len(cl) > 3 else 1
        if c == '686A1031.mp4': tin = 1.2 - d; BOY = (s + d, s + d + .6)
        if c == '686A1096.mp4': tin = 0.0; POLA = (s + 1.2, s + d)
        EDL.append((round(s, 3), c, tin, sp)); s += d
    BLK.append((b[0], t, t + dur)); t += dur
END = t + TAIL

def R(vt):
    for v0, v1, at in VOICE_PIECES:
        if v0 - 1e-6 <= vt <= v1 + 1e-6: return at + vt - v0
    raise ValueError(vt)

def start_of(clip, n=0):
    return [e[0] for e in EDL if e[1] == clip][n]
def cut_after(clip, n=0):
    s = start_of(clip, n); return min(e[0] for e in EDL if e[0] > s)

MOVES = []          # T25: next shot's subject enters, then the cut
for clip, cut, kind in [('686A1035.mp4', 'toy_cut.png', 'rise'), ('686A1081.mp4', 'donut_cut.png', 'fly'),
                        ('still:booth.png', 'booth_birefnet-general.png', 'grow'), ('686A1108.mp4', 'santa_cut.png', 'drop')]:
    s = start_of(clip); MOVES.append((s - .4, s, cut, kind))
ARCH = (cut_after('686A1122.mp4'), .5)                          # T26: the Santa Land arch flies off, next shot under its curve
ENTER = start_of('686A1112.mp4')
MONTAGE = (start_of('686A1039.mp4'), start_of(AIRIA))            # E41
# transitions at cuts: (time, kind, length)
TRANS = [(ENTER, 'flash', .5), (MONTAGE[1], 'flash', .5), (R(4.68), 'bokeh', .3),
         (start_of('686A1071.mp4'), 'leak', .6), (start_of('686A1036.mp4'), 'whip', .25),
         (start_of('686A1032.mp4'), 'band', .45), (start_of('686A1085.mp4'), 'xzoom', .4), (start_of('686A1088.mp4'), 'xzoom', .4),
         (start_of('686A1090.mp4', 1), 'bokeh', .3), (start_of(DON_BOX), 'xzoom', .4), (start_of(DON_OPEN), 'leak', .6),
         (start_of('686A1016.mp4'), 'numbers', .5), (start_of('686A1023.mp4'), 'bokeh', .3), (start_of('686A1092.mp4'), 'ink', .5),
         (start_of('IMG_4174.MOV'), 'leak', .6), (start_of('686A1048.mp4'), 'dip', .4), (start_of('686A1115.mp4'), 'bokeh', .3),
         (start_of('686A1097.mp4'), 'band', .45), (start_of('686A1102.mp4'), 'whip', .25), (start_of('686A1076.mp4'), 'leak', .6),
         (start_of('686A1064.mp4'), 'xzoom', .4), (start_of('STACK2'), 'leak', .6), (start_of('686A1095.mp4'), 'dip', .4),
         (start_of('686A1112.mp4', 1), 'flash', .6), (start_of('686A1245.mp4'), 'xzoom', .4), (start_of('686A1123.mp4'), 'leak', .7)]
# E36 bold block titles: (t0, t1, [words], y)
TITLES = [(R(4.75), R(6.2), ['FIRST', 'STOP', 'LONDON'], 230), (R(32.1), R(36.3), ['CALLING', 'SANTA'], 230),
          (R(39.4), R(41.4), ['MEET', 'SANTA'], 200), (start_of('686A1097.mp4') + .1, R(44.7), ['KIDS', 'ACTIVITY', 'AREA'], 230)]
STICKER = [(R(4.9), R(11.9))]                                     # E38 snowman while on the London bus
END_CARD = R(63.7)
SNOW_HEAVY = [(ENTER, MONTAGE[1] + 1), (R(63.6), 999)]

if __name__ == '__main__':
    for e in EDL: print(f'{e[0]:6.2f} {os.path.basename(e[1])[:30]:30s} in {e[2]} x{e[3]}')
    print('END', round(END, 2), 'BOY', BOY, 'POLA', POLA, 'ARCH', ARCH)
    print('VOICE', VOICE_PIECES); print('LIVE', LIVE)
    import glob
    used = {os.path.basename(e[1]) for e in EDL} | {c for v in STACKS.values() for c, _ in v}
    raw = {os.path.basename(p) for p in glob.glob('/tmp/claude-0/s/682109485492/scratchpad/raw/*') if p.lower().endswith(('.mp4', '.mov'))}
    print('missing clips:', sorted(raw - used))
