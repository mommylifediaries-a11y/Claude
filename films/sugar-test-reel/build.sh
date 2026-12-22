#!/bin/sh
# Builds the SugarFit reel: picture (edit.py + gfx.py) + her own sound with a few soft effects at the big moments.
# Needs the Blender renders first: blender -b -P blender/trophy.py -- trophy out/blender ; ... -- digits out/blender
# Usage: sh build.sh draft        (LOW=1 sh build.sh low  -> a small 540p copy as well)
set -e; cd "$(dirname "$0")"; mkdir -p out; NAME=${1:-draft}
P=~/lemo-opuscar/.venv/bin/python
SRC=${SRC:-raw/couple-1080p.mp4}
[ -f out/scale/f12.png ] || blender -b -P blender/scale.py >/dev/null   # her 3D scale (25 kg)
[ -n "$SKIP_RENDER" ] || $P edit.py render "$SRC" out/video.mp4
FX=$(find ~/.claude/plugins -path '*media-use/audio/assets/sfx' | head -1)
# (sound, time in s, volume): each big moment gets its own sound, none on every cut
set -- whoosh-short 6.10 .3  pop 20.25 .35  click-soft 26.29 .4  click-soft 28.26 .35  click-soft 28.85 .35 \
       whoosh-short 33.24 .25  whoosh 48.94 .25  impact-bass-2 50.74 .3  whoosh-short 50.95 .25 \
       ping 73.45 .22  whoosh-short 81.6 .3  pop 94.44 .35 \
       whoosh 14.0 .3  impact-bass-1 24.60 .35  whoosh 38.18 .3  whoosh-short 47.45 .35  whoosh 50.6 .25  whoosh-short 64.66 .35  whoosh 69.9 .3  whoosh-short 73.33 .35  whoosh 80.05 .3  click-soft 81.61 .3  whoosh-short 82.2 .3 \
       typing 20.8 .16  ping 21.95 .22 \
       whoosh-short 83.5 .25  pop 83.75 .35 \
       click-soft 9.95 .3  whoosh-short 10.26 .3  click-soft 12.1 .3  whoosh-short 12.36 .3  impact-bass-1 22.02 .25  impact-bass-2 39.47 .22 \
       impact-bass-1 49.18 .25  click 52.75 .25  click 55.8 .25  click 57.66 .25  click-soft 58.57 .25  click-soft 59.26 .25  click-soft 60.1 .25 \
       impact-bass-1 70.64 .25  pop 74.3 .3  click-soft 75.2 .3  click-soft 76.31 .3  impact-bass-1 80.74 .25 \
       click-soft 86.91 .3  whoosh-short 87.55 .3  whoosh-short 87.98 .3  whoosh-short 88.6 .3  impact-bass-1 90.4 .22 \
       pop 23.55 .3  pop 37.3 .3  click-soft 95.89 .3  whoosh-short 97.05 .3  whoosh 97.95 .3  pop 98.5 .35
IN="-i $SRC"; FC=""; MIX="[0:a]"; n=1
while [ $# -gt 0 ]; do
  ms=$(echo "$2*1000/1" | bc); IN="$IN -i $FX/$1.mp3"
  FC="$FC[$n]adelay=$ms|$ms,volume=$3[s$n];"; MIX="$MIX[s$n]"; n=$((n+1)); shift 3
done
# her note: 29.78-30.88 (the push on Gagan) is cut out of picture and sound
ffmpeg -loglevel error -y $IN -filter_complex "${FC}${MIX}amix=inputs=$n:normalize=0,asplit[x][y];[x]atrim=0:29.78,asetpts=PTS-STARTPTS[p];[y]atrim=30.88,asetpts=PTS-STARTPTS[q];[p][q]acrossfade=d=0.04,afade=t=out:st=96.8:d=0.6,apad=pad_dur=1.3[a]" -map "[a]" -c:a pcm_s16le out/audio.wav
ffmpeg -loglevel error -y -i out/video.mp4 -i out/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "sugarfit-$NAME.mp4"
[ -z "$LOW" ] || ffmpeg -loglevel error -y -i "sugarfit-$NAME.mp4" -vf scale=540:-2 -c:v libx264 -crf 28 -preset fast -c:a aac -b:a 96k "sugarfit-$NAME-low.mp4"
echo "wrote sugarfit-$NAME.mp4"
