#!/bin/sh
# Rebuild the ledger reel: frames (Chromium) -> sound (numpy) -> mp4 (ffmpeg 7).
set -e
D=$(cd "$(dirname "$0")" && pwd); O=$D/out; R=$(cd "$D/../.." && pwd)
mkdir -p $O/f
node $D/render.js cues $O/cues.json
for r in "0 17" "17 34" "34 51" "51 66.8"; do set -- $r; node $D/render.js $1 $2 24 $O/f & done; wait
python3 $D/sound.py $R/voice/take1.mp3 $O/cues.json $O/mix.wav
ffmpeg -y -v error -framerate 24 -i $O/f/f%05d.jpg -i $O/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 22 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -movflags +faststart \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -shortest $R/moolank-1-december.mp4
ffmpeg -y -v error -ss 5.9 -i $R/moolank-1-december.mp4 -frames:v 1 -q:v 2 $R/poster.jpg
