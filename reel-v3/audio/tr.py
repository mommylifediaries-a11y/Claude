import numpy as np, wave, json, sys
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=8)
for f in sys.argv[1:]:
    w = wave.open(f + '.16k.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(a, language='hi', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    words = []
    for s in segs:
        print(f'{s.start:6.1f}-{s.end:6.1f} {s.text}', flush=True)
        for x in s.words: words.append([x.word.strip(), round(x.start, 3), round(x.end, 3)])
    json.dump(words, open(f + '.words.json', 'w'), ensure_ascii=False)
    print('----', f, len(words))
