#!/bin/sh
# Installs the extra video tools: HyperFrames, OpenScreen skills, MMAudio.
# Safe to run again; skips what is already there.
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
claude plugin list 2>/dev/null | grep -q 'hyperframes@hyperframes' || {
  claude plugin marketplace add heygen-com/hyperframes
  claude plugin install hyperframes@hyperframes; }
claude plugin list 2>/dev/null | grep -q 'openscreen@openscreen' || {
  claude plugin marketplace add getopenscreen/openscreen
  claude plugin install openscreen@openscreen; }
command -v hyperframes >/dev/null || npm i -g hyperframes
mkdir -p ~/tools
if [ ! -x ~/tools/MMAudio/.venv/bin/python ]; then
  [ -d ~/tools/MMAudio ] || git clone --depth 1 https://github.com/hkchengrex/MMAudio.git ~/tools/MMAudio
  cd ~/tools/MMAudio && uv venv -q --python 3.11 .venv && . .venv/bin/activate \
    && uv pip install -q torch torchvision torchaudio && uv pip install -q -e .
fi
# Transition idea library (prompts + 25 example videos), for reference only.
[ -d ~/tools/ai-video-transition-prompts ] || git clone -q --depth 1 \
  https://github.com/yinxiaowai/awesome-ai-video-transition-prompts.git ~/tools/ai-video-transition-prompts
# Added 2026-12-21: auto-editor, GSAP, Blender, Real-ESRGAN (CPU), Remotion.
command -v auto-editor >/dev/null || pip install -q auto-editor
[ -d ~/tools/gsap/node_modules/gsap ] || { mkdir -p ~/tools/gsap && cd ~/tools/gsap && npm init -y >/dev/null && npm i -q gsap --no-audit --no-fund; }
if ! command -v blender >/dev/null; then
  cd ~/tools && V=$(curl -s https://download.blender.org/release/ | grep -o 'Blender[0-9.]*/' | sort -V | tail -1)
  F=$(curl -s https://download.blender.org/release/$V | grep -o 'blender-[0-9.]*-linux-x64.tar.xz' | sort -V | tail -1)
  curl -sSL -o b.tar.xz https://download.blender.org/release/$V$F && tar xf b.tar.xz && rm b.tar.xz
  ln -sf ~/tools/${F%.tar.xz}/blender /usr/local/bin/blender
fi
if [ ! -x ~/tools/realesrgan/.venv/bin/python ]; then
  mkdir -p ~/tools/realesrgan/weights && cd ~/tools/realesrgan && uv venv -q --python 3.11 .venv
  uv pip install -q --python .venv/bin/python torch torchvision --index-url https://download.pytorch.org/whl/cpu
  uv pip install -q --python .venv/bin/python realesrgan "numpy<2" opencv-python-headless
  sed -i 's/from torchvision.transforms.functional_tensor import/from torchvision.transforms.functional import/' .venv/lib/python3.11/site-packages/basicsr/data/degradations.py
  R=https://github.com/xinntao/Real-ESRGAN/releases/download
  curl -sSL -o weights/RealESRGAN_x4plus.pth $R/v0.1.0/RealESRGAN_x4plus.pth
  curl -sSL -o weights/realesr-general-x4v3.pth $R/v0.2.5.0/realesr-general-x4v3.pth
fi
# Added 2026-12-22: librosa (music beat timing) and video-shotcraft (Remotion shot recipes, Apache-2.0).
if ! ls ~/tools/librosa/.venv/lib/python3.11/site-packages/librosa >/dev/null 2>&1; then
  mkdir -p ~/tools/librosa && cd ~/tools/librosa && uv venv -q --clear --python 3.11 .venv
  uv pip install -q --python .venv/bin/python librosa soundfile
fi
[ -d ~/tools/video-shotcraft ] || git clone -q --depth 1 https://github.com/Vincentwei1021/video-shotcraft.git ~/tools/video-shotcraft
mkdir -p ~/.claude/skills
[ -e ~/.claude/skills/video-shotcraft ] || ln -s ~/tools/video-shotcraft ~/.claude/skills/video-shotcraft
[ -d ~/tools/video-shotcraft/template/node_modules/remotion ] || (cd ~/tools/video-shotcraft/template && npm ci --no-audit --no-fund)
# Remotion (for the reel transitions): installs the Gritzo reel's project if it is missing.
R=$REPO/films/gritzo-spread-reel/remotion
[ -d "$R/node_modules/remotion" ] || (cd "$R" && npm ci --no-audit --no-fund && npx remotion browser ensure)
