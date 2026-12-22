"""v46 sound design (her notes: 'one kind of SFX everywhere, no sense, not on the beat'; 'not a different sound for
every moment, too distracting; similar scenes the same sound, the rest 3-4 variations'). A small palette:
  whooshes (her own pack: zoom-in, reverse-whoosh, whoosh-fast, swipe, whoosh-deep) on the cuts, the loudest
  moment of each landing exactly on the cut; one soft pop for every caption; one sparkle for the brand; soft
  punches on her three words 'fresh, healthy, tasty'; and only the real sounds the picture makes (pack, tawa,
  spatula, steel lid, the stand set down). No sound on the batter (it makes none).
usage: python3 sfx_design.py out.wav seconds"""
import sys, os, subprocess, numpy as np, wave

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(HERE, 'sfx', name + '.wav'), '-ac', '1', '-ar',
                          str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32768


def env(x):
    n = len(x) // 2400 * 2400
    return np.sqrt((x[:n].reshape(-1, 2400) ** 2).mean(1)) if n else np.array([1e-4])


# (time on the reel, sound, level dB, how: 'peak' = its loudest 50 ms lands on the time, 'start' = begins there)
# cuts: her talking angles 2.10 5.10 6.93 10.67 16.40; Udvir 18.83; pack 22.13; idli making 27.03; split 36.30;
# tawa 39.43; lid 41.63; packing 44.30 46.30 48.90; tiffin close-up 50.13; sofa 57.40; the pack 65.33
CUES = [
    (2.10, 'zoom-in', -27, 'peak'), (5.10, 'reverse-whoosh', -25, 'peak'), (6.93, 'zoom-in', -27, 'peak'),
    (10.67, 'whoosh-fast', -25, 'peak'), (14.18, 'punch', -27, 'peak'), (14.73, 'punch', -27, 'peak'),
    (15.46, 'punch', -27, 'peak'), (16.40, 'rm-swipe', -27, 'peak'),
    (18.83, 'leak-whoosh', -26, 'peak'), (22.13, 'rm-swipe', -28, 'peak'), (27.03, 'rm-swipe', -29, 'peak'),
    (36.30, 'whoosh-fast', -26, 'peak'), (39.43, 'rm-swipe', -28, 'peak'), (44.30, 'leak-whoosh', -26, 'peak'),
    (46.30, 'rm-swipe', -30, 'peak'), (48.90, 'rm-swipe', -30, 'peak'), (50.13, 'whoosh-fast', -27, 'peak'),
    (57.40, 'rm-swipe', -29, 'peak'), (65.33, 'leak-whoosh', -25, 'peak'),
    # captions (as they pop in) and the brand
    *[(t, 'rm-pop', -29, 'peak') for t in (18.87, 20.33, 33.17, 34.43, 39.57, 49.00, 51.15, 54.13)],
    (22.38, 'rm-sparkle', -28, 'start'), (65.63, 'rm-sparkle', -27, 'start'),
    # the real sounds of what is on screen
    (24.03, 'pack-crinkle', -29, 'start'), (39.43, 'tawa-sizzle', -34, 'start'), (40.80, 'spatula-flip', -29, 'start'),
    (41.70, 'steel-lid', -26, 'start'), (43.60, 'steel-clink', -30, 'start'),
]
LEN = {'tawa-sizzle': 2.2, 'pack-crinkle': 1.9}

out, total = sys.argv[1], float(sys.argv[2])
track = np.zeros(int(total * SR) + SR)
for t, name, db, how in CUES:
    x = load(name)
    if name in LEN: x = x[:int(LEN[name] * SR)]
    e = env(x)
    x = x * 10 ** (db / 20) / max(np.percentile(e, 90) if len(e) > 4 else e.max(), 1e-4)
    pk, cap = np.abs(x).max(), 10 ** ((db + 13) / 20)        # no sharp click louder than 13 dB over its level
    if pk > cap: x = x * cap / pk
    tt = np.arange(len(x)) / SR
    x = x * np.minimum(1, np.minimum(tt / 0.01, (tt[-1] - tt) / 0.12 + 1e-9))
    st = t - (int(e.argmax()) * 2400 + 1200) / SR if how == 'peak' else t
    i = max(0, int(st * SR)); x = x[max(0, -int(st * SR)):]
    track[i:i + len(x)] += x[:len(track) - i]
track = track[:int(total * SR)]
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
print('cues', len(CUES), 'peak dB', round(20 * np.log10(np.abs(track).max() + 1e-9), 1))
