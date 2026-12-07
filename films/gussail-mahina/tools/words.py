import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[3], device="cpu", compute_type="int8", cpu_threads=4)
import subprocess, numpy as np
aud = np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",sys.argv[1],"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout, dtype=np.float32)
segs, info = m.transcribe(aud, language="hi", word_timestamps=True, vad_filter=False, beam_size=5)
out = []
for s in segs:
    for w in s.words:
        out.append({"t": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
print(len(out))
