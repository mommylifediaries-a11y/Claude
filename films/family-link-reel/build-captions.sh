#!/bin/sh
# The user's re-cut (her Drive video, 2026-12-10) with running English captions instead of the old text lines.
# Rebuilds our edit without the old text, removes the 2.80-5.56 s she cut, and uses HER audio track.
# Usage: SRC=<her video> GRADED=<graded video> sh build-captions.sh <name>
set -e; cd "$(dirname "$0")"; mkdir -p out
P=~/lemo-opuscar/.venv/bin/python
[ -n "$SKIP_RENDER" ] || CAPTIONS=1 STICKERS=${STICKERS:-0} $P edit.py render "${GRADED:-../sofa-chat-grade/out/preview.mp4}" out/cap-video.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC")
ffmpeg -loglevel error -y -i out/cap-video.mp4 -i "$SRC" -filter_complex \
 "[0:v]trim=0:2.80,setpts=PTS-STARTPTS[a];[0:v]trim=start=5.56,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0,trim=0:$D,hqdn3d=1.5:1.5:6:6,format=yuv420p[v]" \
 -map "[v]" -map 1:a -c:v libx264 -crf 18 -preset medium -c:a copy -shortest "family-link-captions-${1:-1080p}.mp4"
echo "wrote family-link-captions-${1:-1080p}.mp4"
