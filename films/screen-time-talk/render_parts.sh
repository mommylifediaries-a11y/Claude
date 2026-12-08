#!/bin/sh
# The 4K in 4 parts, two at a time (four at once ran out of memory), then joined with the sound: about half the time
# of one long render.
#   sh render_parts.sh short   -> screen-time-talk-short-4k.mp4
set -e
cut=${1:-short}; P=${PY:-python}
N=${N:-2257}                                  # the short cut's output frames (render_callouts.py NOUT)
q=$(( (N + 3) / 4 ))
for k in 0 1 2 3; do
  a=$((k * q)); b=$(( (k + 1) * q )); [ $b -gt $N ] && b=$N
  PART=$a:$b $P render_callouts.py final $cut > out/part-$k.log 2>&1 &
  [ $k = 1 ] && wait
done
wait
ls out/part-0*.mp4 | sort | sed "s/^out\//file '/; s/$/'/" > out/parts.txt
out=screen-time-talk-$cut-4k.mp4
ffmpeg -v error -y -f concat -safe 0 -i out/parts.txt -i out/$cut-audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart $out
echo built $out
