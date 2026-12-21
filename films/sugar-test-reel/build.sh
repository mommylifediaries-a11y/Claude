#!/bin/sh
# Builds the SugarFit reel: picture (edit.py) + her own sound with a few soft effects.
set -e; cd "$(dirname "$0")"; mkdir -p out
P=~/lemo-opuscar/.venv/bin/python
SRC=${SRC:-raw/couple-1080p.mp4}
$P edit.py render "$SRC" out/video.mp4
FX=$(find ~/.claude/plugins -path '*media-use/audio/assets/sfx' | head -1)
# whooshes on the two whips, a soft pop for "-25 kg" and the SugarFit card, a chime on "Done!"
ffmpeg -loglevel error -y -i "$SRC" -i "$FX/whoosh-short.mp3" -i "$FX/whoosh-short.mp3" -i "$FX/pop.mp3" -i "$FX/pop.mp3" -i "$FX/chime.mp3" -filter_complex \
 "[1]adelay=33150|33150,volume=0.35[a1];[2]adelay=70850|70850,volume=0.35[a2];[3]adelay=20300|20300,volume=0.4[a3];[4]adelay=94440|94440,volume=0.4[a4];[5]adelay=83060|83060,volume=0.25[a5];\
[0:a][a1][a2][a3][a4][a5]amix=inputs=6:normalize=0,afade=t=out:st=97.9:d=0.6[a]" -map "[a]" -c:a pcm_s16le out/audio.wav
ffmpeg -loglevel error -y -i out/video.mp4 -i out/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "sugarfit-${1:-draft}.mp4"
echo "wrote sugarfit-${1:-draft}.mp4"
