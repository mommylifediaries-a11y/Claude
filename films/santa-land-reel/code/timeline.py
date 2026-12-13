"""Santa Land reel v4 timeline (her notes: fast cuts, her fast music, no text, clear cut-outs, every clip once, in order).
- Music: her track tatamusic-christmas-641388 (160 bpm, full energy from the start). Cuts snap to its beat grid.
- 0-6.4 s: her on-camera line (686A1110, live sound) with B-roll cutaways; then the two entering shots.
- Then the voice-over story, group by group in the order of clip-groups/, with short music-only bursts of fast
  cuts, the boy's live phone call, and the cut-out moves.
Blocks: ('live', [(clip, in, len)]), ('music', [(clip, in, len[, speed])]), ('vo', vt0, vt1, [(clip, in[, len][, speed])])."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
AIRIA = os.path.normpath(f'{HERE}/../../airia-3d-letters/closeup/airia-closeup-option-1.mp4')
V0 = 'video-output-'
BUS_IN, DON_BOX, DON_OPEN = V0 + '97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4', V0 + '9B66CAB0-50B4-4689-86EF-F54C3D81D0BC-1.mp4', V0 + '0F1B524E-E140-4698-AC11-92CF114DE20F-1.mp4'
BPM, PHASE = 160.0, 0.023
BEAT = 60 / BPM
def snap(t): return PHASE + round((t - PHASE) / BEAT) * BEAT

# her line: "If you are looking for a Christmas plan | that you and your kids will love. | I have found it."
# her on-camera parts keep lip sync (in = reel time); B-roll cutaways in between
OPEN = [('686A1110.mp4', 0.0, 1.15), ('686A1039.mp4', 0.3, 0.75), ('686A1110.mp4', 1.9, 1.10), ('686A1043.mp4', 0.3, 0.75),
        ('686A1026.mp4', 0.3, 0.75), ('686A1110.mp4', 4.5, 1.90)]
B2 = 2 * BEAT
BLOCKS = [
    ('music', [('686A1112.mp4', 0.4, 4 * BEAT), ('686A1114.mp4', 0.6, 4 * BEAT)]),                      # entering (2 shots only)
    ('vo', 1.30, 4.68, [(AIRIA, 0.0)]),                                                                 # "...right here at Aria Mall"
    ('vo', 4.68, 11.97, [('686A1042.mp4', 0.2), ('686A1066.mp4', 0.3), ('686A1068.mp4', 3.6), (BUS_IN, 0.3),
                         ('686A1072.mp4', 0.0), ('686A1071.mp4', 0.3)]),                                # London bus
    ('music', [('686A1030.mp4', 0.0, 4 * BEAT, 1.3)]),                                                  # running to the toy factory
    ('vo', 11.97, 21.09, [('686A1035.mp4', 0.2), ('686A1036.mp4', 0.2), ('686A1031.mp4', 0), ('686A1033.mp4', 0.0),
                          ('686A1032.mp4', 0.2), ('686A1034.mp4', 0.0), ('686A1038.mp4', 0.3), ('686A1080.mp4', 1.2),
                          ('686A1085.mp4', 0.6)]),                                                      # toy factory
    ('music', [('686A1087.mp4', 1.0, B2), ('686A1088.mp4', 0.6, B2), ('686A1090.mp4', 1.2, B2)]),       # making toys
    ('vo', 21.09, 28.43, [('686A1081.mp4', 0.2), (DON_BOX, 2.4), ('686A1016.mp4', 0.2), ('686A1017.mp4', 0.2),
                          ('686A1018.mp4', 0.3), (DON_OPEN, 0.5), ('686A1022.mp4', 0.6)]),             # donut factory
    ('music', [('686A1019.mp4', 0.8, B2), ('686A1021.mov', 0.3, B2), ('686A1021.mp4', 0.2, B2), ('686A1023.mp4', 0.0, B2)]),
    ('vo', 28.43, 36.44, [('686A1092.mp4', 0.6, 1.9), ('still:booth.png', 0, 0.35), ('686A1094.mp4', 0.3), ('IMG_4174.MOV', 0, 3.2)]),
    ('live', [('IMG_4174.MOV', 3.2, 1.7)]),                                                             # "Merry Christmas. Bye!"
    ('vo', 36.44, 41.49, [('686A1048.mp4', 0.3, .4), ('686A1049.mp4', 0.3, .4), ('686A1052.mp4', 0.3, .4), ('686A1053.mp4', 0.3, .4),
                          ('686A1054.mp4', 0.6, .4), ('686A1024.mp4', 0.3, .4), ('686A1025.mp4', 1.0, .4),
                          ('686A1108.mp4', 0.3), ('686A1115.mp4', 0.3)]),                              # so much happening, meet Santa
    ('vo', 41.49, 44.80, [('686A1097.mp4', 0.0), ('686A1099.mp4', 0.8), ('686A1101.mp4', 0.5), ('686A1102.mp4', 0.6), ('686A1105.mp4', 0.3)]),
    ('vo', 44.80, 49.54, [('686A1076.mp4', 0.0, None, 1.6), ('686A1077.mp4', 0.3), ('686A1078.mp4', 0.5)]),   # sleigh
    ('music', [('686A1057.mp4', 0.2, B2), ('686A1058.mp4', 0.2, B2), ('686A1062.mp4', 0.2, B2)]),       # photo screen
    ('vo', 49.54, 56.23, [('686A1064.mp4', 0.0), ('686A1109.mp4', 0.3), ('686A1095.mp4', 0.0), ('686A1096.mp4', 0, 2.6)]),
    ('vo', 56.23, 63.61, [('686A1122.mp4', 1.2), ('686A1123.mp4', 0.0, None, .35)]),                    # moving out, arch at dusk
    ('vo', 63.61, 66.40, [('686A1245.mp4', 0.3)]),
]
TAIL = 1.6

EDL, VOICE_PIECES, LIVE = [], [], [('686A1110.mp4', 0.0, 6.4, 0.0)]
t = 0.0
for c, tin, d in OPEN: EDL.append((round(t, 3), c, tin, 1)); t += d
BOY = POLA = None
for b in BLOCKS:
    if b[0] == 'live':
        for c, tin, d in b[1]: EDL.append((round(t, 3), c, tin, 1)); LIVE.append((c, tin, tin + d, t)); t += d
        continue
    if b[0] == 'music': clips = b[1]; dur = sum(cl[2] for cl in clips)
    else: _, v0, v1, clips = b; dur = v1 - v0; VOICE_PIECES.append((v0, v1, t))
    has = lambda cl: len(cl) > 2 and cl[2]
    fixed = sum(cl[2] for cl in clips if has(cl)); nfree = sum(1 for cl in clips if not has(cl))
    dd = (dur - fixed) / max(1, nfree); s = t; t_end = t + dur
    for j, cl in enumerate(clips):
        c, tin = cl[:2]; d = cl[2] if has(cl) else dd; sp = cl[3] if len(cl) > 3 else 1
        e = t_end if j == len(clips) - 1 else s + d
        if b[0] == 'vo' and j < len(clips) - 1 and not has(cl) and snap(e) - s > .3: e = snap(e)   # free cuts land on the beat
        if c == '686A1031.mp4': tin = 1.2 - (e - s); BOY = (e, e + .7)
        if c == '686A1096.mp4': POLA = (s + 1.2, e)
        if c == 'IMG_4174.MOV': tin = max(0, 3.2 - (e - s))
        EDL.append((round(s, 3), c, tin, sp)); s = e
    t = t_end
END = t + TAIL

def R(vt):
    for v0, v1, at in VOICE_PIECES:
        if v0 - 1e-6 <= vt <= v1 + 1e-6: return at + vt - v0
    raise ValueError(vt)
def start_of(clip, n=0): return [e[0] for e in EDL if e[1] == clip][n]

# T25 cut-out moves, 0.65 s each so they read clearly: the next shot's subject enters over the current shot, then the cut
MOVES = []
for clip, cut, kind in [('686A1035.mp4', 'toy_cut.png', 'drop'), ('686A1081.mp4', 'donut_cut.png', 'fly'),
                        ('still:booth.png', 'booth_cut.png', 'corner'), ('686A1108.mp4', 'santa_cut.png', 'rise'),
                        ('686A1076.mp4', 'sleigh_cut.png', 'left'), ('686A1064.mp4', 'mom_cut.png', 'rise')]:
    s = start_of(clip); MOVES.append((s - .65, s, cut, kind))
MOVE_CUTS = {m[1] for m in MOVES}
# fast-cut transitions on every other cut (no text): whips, zoom punches, flashes, gold bokeh, light leaks, ink, cross-zoom
PLAN = {'686A1039.mp4': 'punch', '686A1043.mp4': 'whip', '686A1026.mp4': 'punch', '686A1112.mp4': 'whip', '686A1114.mp4': 'whip',
        AIRIA: 'flash', '686A1042.mp4': 'bokeh', '686A1066.mp4': 'whip', '686A1068.mp4': 'punch', BUS_IN: 'whip', '686A1072.mp4': 'punch',
        '686A1071.mp4': 'leak', '686A1030.mp4': 'whip', '686A1036.mp4': 'punch', '686A1032.mp4': 'whip', '686A1034.mp4': 'punch',
        '686A1038.mp4': 'whip', '686A1080.mp4': 'punch', '686A1085.mp4': 'whip', '686A1087.mp4': 'flash', '686A1088.mp4': 'punch',
        '686A1090.mp4': 'whip', DON_BOX: 'whip', '686A1016.mp4': 'punch', '686A1017.mp4': 'whip', '686A1018.mp4': 'punch',
        DON_OPEN: 'leak', '686A1022.mp4': 'punch', '686A1019.mp4': 'bokeh', '686A1021.mov': 'whip', '686A1021.mp4': 'punch',
        '686A1023.mp4': 'whip', '686A1092.mp4': 'ink', '686A1094.mp4': 'punch', '686A1048.mp4': 'flash', '686A1049.mp4': 'whip',
        '686A1052.mp4': 'punch', '686A1053.mp4': 'whip', '686A1054.mp4': 'punch', '686A1024.mp4': 'whip', '686A1025.mp4': 'punch',
        '686A1115.mp4': 'bokeh', '686A1097.mp4': 'leak', '686A1099.mp4': 'whip', '686A1101.mp4': 'punch', '686A1102.mp4': 'whip',
        '686A1105.mp4': 'punch', '686A1077.mp4': 'whip', '686A1078.mp4': 'punch', '686A1057.mp4': 'flash', '686A1058.mp4': 'whip',
        '686A1062.mp4': 'whip', '686A1109.mp4': 'punch', '686A1095.mp4': 'leak', '686A1122.mp4': 'flash', '686A1123.mp4': 'leak',
        '686A1245.mp4': 'xzoom'}
LEN = {'whip': .25, 'punch': .3, 'flash': .35, 'bokeh': .3, 'leak': .5, 'ink': .45, 'xzoom': .4}
TRANS = sorted((start_of(c), k, LEN[k]) for c, k in PLAN.items())
ARCH = None
SNOW = .3

if __name__ == '__main__':
    import glob, numpy as np
    for e in EDL: print(f'{e[0]:6.2f} {os.path.basename(e[1])[:30]:30s} in {e[2]:.2f} x{e[3]}')
    print('END', round(END, 2), 'BOY', BOY, 'POLA', POLA)
    print('VOICE', [(a, b, round(c, 2)) for a, b, c in VOICE_PIECES]); print('LIVE', LIVE)
    used = [os.path.basename(e[1]) for e in EDL if not e[1].startswith(('still', '/'))]
    raw = {os.path.basename(p) for p in glob.glob('/tmp/claude-0/s/682109485492/scratchpad/raw/*') if p.lower().endswith(('.mp4', '.mov'))}
    print('missing:', sorted(raw - set(used)), ' repeated:', sorted({u for u in used if used.count(u) > 1 and u not in ('686A1110.mp4', 'IMG_4174.MOV')}))
    d = np.diff([e[0] for e in EDL] + [END]); print('shots', len(EDL), 'mean %.2f s, longest %.2f s' % (d.mean(), d.max()), 'min %.2f' % d.min())
