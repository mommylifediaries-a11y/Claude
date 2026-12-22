#!/bin/bash
# Starts the video tools installer in the background, so the user never waits for it.
# What this prints is shown to Claude at the start of the session.
[ "${CLAUDE_CODE_REMOTE:-}" = true ] || exit 0
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" || exit 0
if bash tools/install-video-tools.sh --check >/dev/null 2>&1; then
  echo "All video tools are installed and ready."
else
  mkdir -p "$HOME/tools/logs"
  setsid nohup bash tools/install-video-tools.sh </dev/null >"$HOME/tools/logs/install.log" 2>&1 &
  echo "The user's video tools are installing in the background (a few minutes). Before using one, run 'sh tools/install-video-tools.sh' (in the background if long): it waits for this install, retries anything that failed and prints what is ready."
fi
echo "The user's saved motion effects, transitions, text styles and reference reels: my-styles/reel-moves/MOVES.md (R = references, T = transitions, E = effects and text styles). Read it before planning or editing any video."
exit 0
