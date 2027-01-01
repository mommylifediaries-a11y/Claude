#!/bin/bash
# Installs all the extra video tools. Runs by itself when a session starts
# (SessionStart hook in .claude/settings.json) and is safe to run again:
# it skips what is already there. One tool failing does not stop the others.
#   sh tools/install-video-tools.sh           install what is missing
#   sh tools/install-video-tools.sh --check   only report what is ready
[ -n "$BASH_VERSION" ] || exec bash "$0" "$@"
REPO=$(cd "$(dirname "$0")/.." && pwd)
T=$HOME/tools
LOGS=$T/logs
STATUS=$LOGS/status.txt
mkdir -p "$LOGS" "$HOME/.claude/skills"

venv_has() { compgen -G "$T/$1/.venv/lib/python3.11/site-packages/$2" >/dev/null; }
plugin_has() { grep -q "\"$1\"" "$HOME/.claude/plugins/installed_plugins.json" 2>/dev/null; }
# Clone into a temporary name first, so a broken download is never mistaken for a finished one.
clone() { [ -d "$2" ] || { rm -rf "$2.part"; git clone -q --depth 1 "$1" "$2.part" && mv "$2.part" "$2"; }; }

has_hyperframes() { command -v hyperframes >/dev/null; }
do_hyperframes() { npm i -g hyperframes --no-audit --no-fund; }

has_plugins() { plugin_has hyperframes@hyperframes && plugin_has openscreen@openscreen; }
do_plugins() {
  plugin_has hyperframes@hyperframes || { claude plugin marketplace add heygen-com/hyperframes; claude plugin install hyperframes@hyperframes; }
  plugin_has openscreen@openscreen || { claude plugin marketplace add getopenscreen/openscreen; claude plugin install openscreen@openscreen; }
}

has_mmaudio() { venv_has MMAudio torch && venv_has MMAudio 'mmaudio*.dist-info'; }
do_mmaudio() {
  clone https://github.com/hkchengrex/MMAudio.git "$T/MMAudio" && cd "$T/MMAudio" &&
  uv venv -q --clear --python 3.11 .venv &&
  uv pip install -q --python .venv/bin/python torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu &&
  uv pip install -q --python .venv/bin/python -e .
}

# Transition idea library (prompts + 25 example videos), for reference only.
has_transitions() { [ -d "$T/ai-video-transition-prompts" ]; }
do_transitions() { clone https://github.com/yinxiaowai/awesome-ai-video-transition-prompts.git "$T/ai-video-transition-prompts"; }

has_autoeditor() { command -v auto-editor >/dev/null; }
do_autoeditor() { pip install -q auto-editor || pip install -q --break-system-packages auto-editor; }

has_gsap() { [ -d "$T/gsap/node_modules/gsap" ]; }
do_gsap() { mkdir -p "$T/gsap" && cd "$T/gsap" && { [ -f package.json ] || npm init -y >/dev/null; } && npm i -q gsap --no-audit --no-fund; }

has_blender() { command -v blender >/dev/null; }
do_blender() {
  cd "$T" || return 1
  B=https://download.blender.org/release
  V=$(curl -s $B/ | grep -o 'Blender[0-9.]*/' | sort -V | tail -1)
  F=$(curl -s "$B/$V" | grep -o 'blender-[0-9.]*-linux-x64.tar.xz' | sort -V | tail -1)
  [ -n "$F" ] && curl -sSfL -o blender.tar.xz "$B/$V$F" && tar xf blender.tar.xz && rm -f blender.tar.xz &&
  ln -sf "$T/${F%.tar.xz}/blender" /usr/local/bin/blender
}

has_realesrgan() { venv_has realesrgan realesrgan && [ -f "$T/realesrgan/.ready" ]; }
do_realesrgan() {
  mkdir -p "$T/realesrgan/weights" && cd "$T/realesrgan" && uv venv -q --clear --python 3.11 .venv &&
  uv pip install -q --python .venv/bin/python torch torchvision --index-url https://download.pytorch.org/whl/cpu &&
  uv pip install -q --python .venv/bin/python "setuptools<70" wheel cython "numpy<2" &&
  # basicsr's build needs torch; without this it downloads the huge graphics-card version just to build
  uv pip install -q --python .venv/bin/python --no-build-isolation realesrgan "numpy<2" opencv-python-headless &&
  sed -i 's/from torchvision.transforms.functional_tensor import/from torchvision.transforms.functional import/' .venv/lib/python3.11/site-packages/basicsr/data/degradations.py &&
  R=https://github.com/xinntao/Real-ESRGAN/releases/download &&
  curl -sSfL -o weights/RealESRGAN_x4plus.pth $R/v0.1.0/RealESRGAN_x4plus.pth &&
  curl -sSfL -o weights/realesr-general-x4v3.pth $R/v0.2.5.0/realesr-general-x4v3.pth && touch .ready
}

# Music beat timing.
has_librosa() { venv_has librosa librosa && venv_has librosa soundfile.py; }
do_librosa() { mkdir -p "$T/librosa" && cd "$T/librosa" && uv venv -q --clear --python 3.11 .venv && uv pip install -q --python .venv/bin/python librosa soundfile; }

# Robust Video Matting (GPL-3.0 model, used only as a tool): a steady person matte for things placed behind people.
# whisper: writes out speech (Hindi, English) for Reel Radar
has_whisper() { venv_has whisper faster_whisper; }
do_whisper() { mkdir -p "$T/whisper" && cd "$T/whisper" && uv venv -q --clear --python 3.11 .venv && uv pip install -q --python .venv/bin/python faster-whisper; }

has_rvm() { [ -s "$T/rvm/rvm_mobilenetv3_fp32.onnx" ]; }
do_rvm() { mkdir -p "$T/rvm" && curl -fsSL -o "$T/rvm/rvm_mobilenetv3_fp32.onnx" https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx; }

# rembg (MIT): cuts any object out of a photo (birefnet model), for cutout collages.
has_rembg() { venv_has rembg rembg && find "$HOME/.rembg" "$HOME/.u2net" -name 'birefnet-general-lite*' -size +100M 2>/dev/null | grep -q .; }
do_rembg() { mkdir -p "$T/rembg" && cd "$T/rembg" && uv venv -q --clear --python 3.11 .venv && uv pip install -q --python .venv/bin/python "rembg[cpu]" && .venv/bin/python -c "from rembg import new_session; new_session('birefnet-general-lite')"; }

# Remotion shot recipes (Apache-2.0), linked as a skill.
has_shotcraft() { [ -d "$T/video-shotcraft/template/node_modules/remotion" ] && [ -e "$HOME/.claude/skills/video-shotcraft" ]; }
do_shotcraft() {
  clone https://github.com/Vincentwei1021/video-shotcraft.git "$T/video-shotcraft" &&
  ln -sfn "$T/video-shotcraft" "$HOME/.claude/skills/video-shotcraft" &&
  cd "$T/video-shotcraft/template" && npm ci --no-audit --no-fund
}

# One-continuous-shot motion films (PolyForm Noncommercial: personal videos only, not brand work), linked as a skill.
# Its Python playwright must be the same version as the browser that comes with the cloud machine.
has_onetake() { venv_has onetake playwright && venv_has onetake scipy && venv_has onetake cv2 && [ -e "$HOME/.claude/skills/onetake" ]; }
do_onetake() {
  clone https://github.com/feitangyuan/onetake.git "$T/onetake" &&
  ln -sfn "$T/onetake" "$HOME/.claude/skills/onetake" && cd "$T/onetake" &&
  V=$(cd "$REPO" && node -p "require('playwright/package.json').version") &&
  uv venv -q --clear --python 3.11 .venv &&
  uv pip install -q --python .venv/bin/python "playwright==$V" numpy scipy Pillow matplotlib opencv-python-headless fonttools brotli
}

# Paper-collage b-roll made in code with HyperFrames (MIT, no paid tools), linked as a skill.
has_collage() { [ -d "$T/collage-skill/tools/node_modules/d3-geo" ] && [ -e "$HOME/.claude/skills/collage" ]; }
do_collage() {
  clone https://github.com/prakhar2603/collage-skill.git "$T/collage-skill" &&
  ln -sfn "$T/collage-skill" "$HOME/.claude/skills/collage" &&
  cd "$T/collage-skill/tools" && npm ci --no-audit --no-fund
}

# Speech noise remover used by tools/voice-cleaner/clean.py.
has_voicecleaner() { command -v deep-filter >/dev/null; }
do_voicecleaner() { ln -sf "$(sh "$REPO/tools/voice-cleaner/get-deep-filter.sh")" /usr/local/bin/deep-filter && deep-filter --version; }

# Remotion for the reel transitions (the Gritzo reel's project).
R=$REPO/films/gritzo-spread-reel/remotion
has_remotion() { [ -d "$R/node_modules/remotion" ] && ls "$R"/node_modules/.remotion/* >/dev/null 2>&1; }
do_remotion() { cd "$R" && npm ci --no-audit --no-fund && npx remotion browser ensure; }

# The user's saved styles, where lemo-opuscar looks for them.
has_styles() { [ -L "$HOME/lemo-my-styles" ]; }
do_styles() {
  if [ -d "$HOME/lemo-my-styles" ]; then cp -rn "$HOME/lemo-my-styles/." "$REPO/my-styles/" && rm -rf "$HOME/lemo-my-styles"; fi
  ln -s "$REPO/my-styles" "$HOME/lemo-my-styles"
}

ALL="styles hyperframes plugins autoeditor gsap librosa whisper rvm rembg voicecleaner shotcraft onetake collage transitions remotion blender mmaudio realesrgan"

if [ "$1" = --check ]; then
  bad=0
  for t in $ALL; do if "has_$t"; then echo "ready    $t"; else echo "MISSING  $t"; bad=1; fi; done
  exit $bad
fi

exec 9>"$LOGS/lock"
flock 9   # a second run waits for the first, then finds everything ready
: > "$STATUS"
one() {
  if "has_$1"; then echo "ready $1" >> "$STATUS"; return; fi
  s=$SECONDS
  for try in 1 2; do ( "do_$1" ) </dev/null >"$LOGS/$1.log" 2>&1; "has_$1" && break; done
  if "has_$1"; then echo "ready $1 ($((SECONDS-s))s)" >> "$STATUS"; else echo "FAILED $1 (see $LOGS/$1.log)" >> "$STATUS"; fi
}
for t in $ALL; do one "$t" & done
wait
echo "done in ${SECONDS}s" >> "$STATUS"
cat "$STATUS"
! grep -q FAILED "$STATUS"
