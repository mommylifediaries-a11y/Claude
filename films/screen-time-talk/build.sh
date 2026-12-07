#!/bin/sh
# Rebuilds screen-time-talk-4k.mp4 at full 4K (2160x3838) from raw/.
# Needs ffmpeg 7 and a python with opencv-python-headless, numpy, pillow, onnxruntime.
# The main video is not in git: download the user's Drive folder into raw/ first (README).
# Sound: the original recording with Udvir's clear line at the start and the silent gaps cut (audio.py),
# plus original music made in code that ducks under the voices (music.py, run with the lemo-opuscar venv).
set -e
cd "$(dirname "$0")"
PY="${PY:-python3}"
mkdir -p out
"$PY" audio.py
"${LEMO_PY:-$HOME/lemo-opuscar/.venv/bin/python}" music.py
"$PY" render.py
ffmpeg -v error -y -i out/frames.mp4 -i out/mix.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest screen-time-talk-4k.mp4
echo built screen-time-talk-4k.mp4
