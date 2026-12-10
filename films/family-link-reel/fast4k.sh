set -e
cd /home/user/Claude/films/family-link-reel; S=/tmp/claude-0/s/069041852599/scratchpad
TEST_FROM=31.8 TEST_TO=34.9 CAPTIONS=1 STICKERS=1 GRADED=../sofa-chat-grade/out/preview.mp4 ~/lemo-opuscar/.venv/bin/python compose.py $S/dl2/v.bin 1080 1920 $S/k4/title.mp4 | grep wrote
CAPTIONS=1 ~/lemo-opuscar/.venv/bin/python $S/k4/fast.py
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $S/k4/base1080.mp4
~/lemo-opuscar/.venv/bin/python -I whip.py $S/k4/base1080.mp4 $S/k4/family-link-4k.mp4 70,284 2160 3840
ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,nb_read_frames -of csv=p=0 $S/k4/family-link-4k.mp4
