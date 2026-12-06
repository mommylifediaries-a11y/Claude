#!/bin/sh
# Rebuild the reel: music+voice mix, picture, then master to -14 LUFS.
set -e
LIB=${LIB:-$HOME/lemo-opuscar}; P=$(cd "$(dirname "$0")" && pwd); mkdir -p "$P/out"
LIB=$LIB "$LIB/.venv/bin/python" "$P/mix.py"
(cd "$LIB" && LEMO_ANGLE=swiftshader node core/render/video.mjs "$P" --fps 24 --workers 4 --size 1080x1920 --out "$P/out/video.mp4")
(cd "$LIB" && sh core/render/mux.sh "$P/out/video.mp4" "$P/out/mix.wav" "$P/mandeha-arghya.mp4" 24 0)
ffmpeg -v error -y -ss 31.5 -i "$P/mandeha-arghya.mp4" -frames:v 1 -q:v 3 "$P/poster.jpg"
