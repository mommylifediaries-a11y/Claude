# The user's "ते जो सिखदा है" (her edit, 33.86-34.70 s) was too fast to follow; only one take exists and her edit uses it unchanged.
# Fix: play 33.70-34.74 s at 80 % speed, the voice time-stretched with its pitch kept (rubberband), the picture slowed with it
# (render_callouts.py repeats frames by the same map), so the lips stay in sync. The film gets 0.26 s longer; everything after
# 34.74 s moves by that much (callout times are in the edit's own time and go through out_time()).
# Output: out/user-edit-final-audio.wav (from out/user-edit-fixed-audio.wav, made by fix_phone_word.py)
import subprocess, sys
SLOW = (33.70, 34.74, 0.80)            # source start, source end, speed
def out_time(t):
    a, b, sp = SLOW
    return t if t <= a else a + (t - a) / sp if t <= b else a + (b - a) / sp + (t - b)
def src_time(t):
    a, b, sp = SLOW; bo = out_time(b)
    return t if t <= a else a + (t - a) * sp if t <= bo else b + (t - bo)
if __name__ == '__main__':
    a, b, sp = SLOW
    fc = (f'[0:a]atrim=0:{a},asetpts=N/SR/TB[p];'
          f'[0:a]atrim={a}:{b},asetpts=N/SR/TB,rubberband=tempo={sp}:pitchq=quality:transients=smooth[s];'
          f'[0:a]atrim={b},asetpts=N/SR/TB[q];[p][s][q]concat=n=3:v=0:a=1[o]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'out/user-edit-fixed-audio.wav', '-filter_complex', fc, '-map', '[o]',
                    '-c:a', 'pcm_s24le', 'out/user-edit-final-audio.wav'], check=True)
    print('done')
