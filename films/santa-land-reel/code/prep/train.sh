# Train part source prep (her fixes 2, 6, 7). Run with S=<scratch dir>.
V=$S/raw/video-output-97D2C38D-9063-425E-9FEF-808DA27BD5DC-1.mp4
$S/venv/bin/python -I "$(dirname "$0")/upscale_santa.py" $S $S/raw/686A1071.mp4 $S/cut/santa_drive_hd.mp4
ffmpeg -v error -y -ss 3.3 -t 2.0 -i $V -vf "crop=1700:3022:458:200,scale=1080:1920:flags=lanczos,fps=25" -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p -an $S/cut/train_screen.mp4
# her pick: the elf painting close-up from her own video 3 (720p upload 74fa9723...), 4.62-5.62 s, sharpened with Real-ESRGAN
# ELF_SRC=<that upload>; ffmpeg -ss 4.62 -t 1.0 -i "$ELF_SRC" -vf fps=25 -c:v libx264 -crf 8 -an $S/cut/elf_src.mp4
# python ../../airia-3d-letters/code/closeup/upscale_hd.py $S/cut/elf_src.mp4 $S/cut/elf_hd.mp4 25
