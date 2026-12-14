#!/bin/sh
# Installs the extra video tools: HyperFrames, OpenScreen skills, MMAudio.
# Safe to run again; skips what is already there.
set -e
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
