#!/bin/sh
# Rebuilds doctor-explainer-demo.mp4 and poster.jpg from source.
# Needs node + playwright, ffmpeg 7, and python with numpy + scipy (the lemo-opuscar venv has them).
set -e
cd "$(dirname "$0")"
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
PY="${PY:-$HOME/lemo-opuscar/.venv/bin/python}"
./unpack.sh
node render.js
"$PY" mix.py
ffmpeg -v error -y -i out/frames.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart -shortest doctor-explainer-demo.mp4
node render.js stills 21.8 && cp out/still-21.8.jpg poster.jpg
echo built doctor-explainer-demo.mp4
