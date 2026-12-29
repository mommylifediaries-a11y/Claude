#!/bin/sh
# Rebuild the film: voice timing, sound, picture, final file
set -e; cd "$(dirname "$0")"; P=$PWD; LIB=~/lemo-opuscar
(cd audio && ~/tools/librosa/.venv/bin/python tighten.py && $LIB/.venv/bin/python mix.py)
(cd $LIB && LEMO_ANGLE=swiftshader node core/render/video.mjs "$P" --fps 30 --workers 4 --size 1080x1920 --out "$P/out/video.mp4")
ffmpeg -v error -y -i out/video.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart bamboo-story.mp4
