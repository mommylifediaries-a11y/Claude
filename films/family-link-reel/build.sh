#!/bin/sh
# Builds the Family Link reel. Preview: sh build.sh  (540p from the low-res grade)
# 4K: GRADED=<4K graded video> sh build.sh final   (make it first with ../sofa-chat-grade/grade.py final)
set -e; cd "$(dirname "$0")"; mkdir -p out
P=~/lemo-opuscar/.venv/bin/python
IN=${GRADED:-../sofa-chat-grade/out/low.mp4}
$P edit.py render "$IN" out/video.mp4
$P audio.py "$IN"
NAME=${1:-preview}
ffmpeg -loglevel error -y -i out/video.mp4 -i out/audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "family-link-$NAME.mp4"
echo "wrote family-link-$NAME.mp4"
