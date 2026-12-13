"""Mix: the user's voice untouched + Christmas music (ducked under the voice) + a few sound effects; then mux.
Usage: python mix.py video.mp4 voice.m4a out.mp4"""
import sys, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
REEL = f'{HERE}/../../../my-styles/reel-moves'
video, voice, out = sys.argv[1:4]
END = 69.0
MUSIC = f'{REEL}/music/christmas-1-jolly-swing.m4a'
SFX = [(12.30, 'whoosh-fast', .45), (21.20, 'whoosh-fast', .45), (29.40, 'whoosh-fast', .45), (39.00, 'whoosh-deep', .5),
       (16.50, 'pop', .35), (54.20, 'camera-shutter', .55), (3.20, 'sparkle', .3), (63.6, 'sparkle', .35)]
# music level: full before the voice and after it, about 14 dB under while she talks
LOW, HIGH = .19, .6
env = (f"if(lt(t,1.3),{HIGH},if(lt(t,1.8),{HIGH}-({HIGH}-{LOW})*(t-1.3)/0.5,if(lt(t,66.2),{LOW},"
       f"if(lt(t,66.8),{LOW}+({HIGH}-{LOW})*(t-66.2)/0.6,{HIGH}))))")
inp = ['-i', video, '-i', voice, '-i', MUSIC]
fc = [f"[2:a]atrim=0:{END},volume='{env}':eval=frame,afade=t=out:st={END-1.6}:d=1.6[m]"]
labels = ['[1:a]', '[m]']
for k, (t, name, g) in enumerate(SFX):
    inp += ['-i', f'{REEL}/sfx/sounds/{name}.wav']
    fc.append(f"[{3+k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g},adelay={int(t*1000)}:all=1[s{k}]"); labels.append(f'[s{k}]')
fc.append(''.join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{END},alimiter=limit=0.97:level=false[a]")
# voice is input 1 and is first in amix, so duration=first keeps the voice length; pad the voice to the end
fc[-1] = fc[-1].replace('[1:a]', '[v]', 1)
fc.insert(0, f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={END}[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', out], check=True)
print('ok', out)
