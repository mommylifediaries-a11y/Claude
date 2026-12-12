# Re-mix only the sound of a finished render (same video): runs the audio part of render_low.py.
import os,sys,re,subprocess,numpy as np,wave
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path.insert(0,HERE)
import sfx, razor3d as R3
FF='/usr/local/bin/ffmpeg'; FPS,SR=25,48000; SRC=os.path.join(ROOT,'source','carmesi-reference-1080p.mp4')
OUTV=os.path.join(HERE,sys.argv[1]); i='remix'
src=open(os.path.join(HERE,'render_low.py')).read()
block=src[src.index('# audio: original untouched'):]
exec(block)
