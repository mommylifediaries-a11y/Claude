# Loudness for Instagram/brand delivery (the user approved): the edit's track was -8.5 LUFS with peaks above 0 dBFS (clipping on
# playback, and Instagram turns it down and squashes it). Target -14 LUFS integrated, true peak at or under -1 dBTP.
# The track is already tightly compressed (LRA 1.6), so one plain gain change reaches the target; nothing else is changed.
# In: out/user-edit-fixed-audio.wav (fix_phone_word.py)   Out: out/user-edit-master-audio.wav
import subprocess, json, re
IN, OUT, TARGET = 'out/user-edit-fixed-audio.wav', 'out/user-edit-master-audio.wav', -14.0
def measure(f):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=I=-14:TP=-1:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', e).group(0)); return float(j['input_i']), float(j['input_tp'])
i, tp = measure(IN); gain = TARGET - i
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', IN, '-af', f'volume={gain:.2f}dB', '-c:a', 'pcm_s24le', OUT], check=True)
i2, tp2 = measure(OUT)
print(f'before {i:.1f} LUFS, peak {tp:.1f} dBTP  ->  after {i2:.1f} LUFS, peak {tp2:.1f} dBTP (gain {gain:.2f} dB)')
assert tp2 <= -1.0
