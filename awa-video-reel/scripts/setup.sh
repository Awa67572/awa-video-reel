#!/usr/bin/env bash
# Check (and on first run, install) everything awa-video-reel needs. Prints READY, or a NEED_* line saying what is missing.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
FX="$SKILL/effects"; [ -d "$FX/scripts" ] || FX="$HOME/.claude/skills/effects"   # bundled engine, else a separate install

command -v ffmpeg > /dev/null && command -v ffprobe > /dev/null || { echo "NEED_FFMPEG: Windows: winget install Gyan.FFmpeg, Mac: brew install ffmpeg (then restart Claude Code so it is found)"; exit 1; }
command -v node > /dev/null || { echo "NEED_NODE: install Node.js 20+ from nodejs.org"; exit 1; }
[ "$(node -p 'parseInt(process.versions.node)')" -ge 20 ] || { echo "NEED_NODE: Node.js is too old ($(node -v)), install version 20 or newer from nodejs.org"; exit 1; }
[ -d "$HERE/../recorder/node_modules/puppeteer-core" ] && [ -d "$HERE/../recorder/node_modules/@xterm/xterm" ] || (cd "$HERE/../recorder" && npm install --silent)
[ -d "$FX/scripts" ] || { echo "NEED_EFFECTS: the effects folder is missing from this skill. Download awa-video-reel again and copy the whole folder."; exit 1; }
[ -f "$FX/scripts/fx_private.py" ] || { echo "NEED_ADAPTER: fx_private.py (the landscape adapter) is missing from $FX/scripts"; exit 1; }

# the effects skill's own setup.sh assumes .venv/bin; on Windows the venv keeps python in .venv/Scripts
PY="$FX/.venv/Scripts/python.exe"; [ -x "$PY" ] || PY="$FX/.venv/bin/python"
if ! [ -x "$PY" ] || ! "$PY" -c "import mediapipe, cv2, PIL, numpy, faster_whisper" 2> /dev/null; then
  if ! [ -x "$PY" ]; then
    # run each one to be sure: on Windows "python3" can be a shortcut to the Microsoft Store that isn't Python at all
    works() { "$@" -c "import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, $MAX) else 1)" > /dev/null 2>&1; }
    SYS=()
    for MAX in 12 13; do   # 3.11 and 3.12 first, a newer one only if that's all there is
      for v in "python3.12" "python3.11" "py -3.12" "py -3.11" "python3" "python" "py"; do
        read -r -a cmd <<< "$v"
        if [ ${#SYS[@]} -eq 0 ] && works "${cmd[@]}"; then SYS=("${cmd[@]}"); fi
      done
    done
    [ ${#SYS[@]} -gt 0 ] || { echo "NEED_PYTHON: install Python 3.12 (Windows: winget install Python.Python.3.12, Mac: brew install python@3.12)"; exit 1; }
    "${SYS[@]}" -m venv "$FX/.venv"
    PY="$FX/.venv/Scripts/python.exe"; [ -x "$PY" ] || PY="$FX/.venv/bin/python"
  fi
  "$PY" -m pip install -q -r "$FX/requirements.txt" faster-whisper
fi
# optional: draws the three space effects on the graphics card. Never stops the setup.
"$PY" -c "import moderngl" 2> /dev/null || "$PY" -m pip install -q --only-binary :all: moderngl 2> /dev/null || echo "NOTE: black-hole, clone-tunnel and glass-break will use a simpler look on this computer"
[ -d "$HERE/../remotion/node_modules" ] || (cd "$HERE/../remotion" && npm install --silent)
echo READY
