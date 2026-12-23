"""Her ask (23 Dec): the beat tool for the reel's music - librosa (~/tools/librosa) finds each track's tempo and beats,
so cuts and sound effects can land on a beat. Run: ~/tools/librosa/.venv/bin/python music_beats.py music/*.mp3
Writes music/<name>.beats.json (bpm, beat times, bar starts) next to each track."""
import sys, json, librosa, numpy as np
for p in sys.argv[1:]:
    y, sr = librosa.load(p, sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    bpm = float(np.atleast_1d(tempo)[0]); bars = beats[::4]
    json.dump({'bpm': round(bpm, 1), 'beats': [round(float(b), 3) for b in beats], 'bars': [round(float(b), 3) for b in bars],
               'loudness': round(float(np.mean(onset)), 2)}, open(p.rsplit('.', 1)[0] + '.beats.json', 'w'))
    print(f'{p}: {bpm:.0f} BPM, {len(beats)} beats, first beat {beats[0]:.2f}s')
