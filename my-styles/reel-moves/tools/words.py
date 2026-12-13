"""Word-by-word transcript of a voice-over or a raw clip (Hindi, English or both).
Install once:  python3 -m venv ~/.venv-reel && ~/.venv-reel/bin/pip install faster-whisper "rembg[cpu]" onnxruntime
Usage:  ~/.venv-reel/bin/python words.py clip.mp4 [hi|en] > clip-words.json
Prints JSON: [{"t": word, "s": start, "e": end}, ...]. Model large-v3-turbo, CPU int8 (about 0.4x real time)."""
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
audio = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
lang = sys.argv[2] if len(sys.argv) > 2 else None
m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
segs, info = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True)
out = [{"t": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
print(json.dumps(out, ensure_ascii=False, indent=0))
