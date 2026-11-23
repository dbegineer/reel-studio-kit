#!/bin/sh
# One-time setup in a fresh session. Clones the video library next to this kit and installs what it needs.
#   sh kit/setup.sh            → core (render) + voice (Kokoro TTS, ~350 MB)
#   sh kit/setup.sh novoice    → core only (music channels)
set -e
KIT=$(cd "$(dirname "$0")/.." && pwd)
LIB=${LIB:-/home/claude/lemomo-ai/lemo-opuscar}
if [ ! -d "$LIB/.git" ]; then GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/lemomo-ai/lemo-opuscar "$LIB"; fi
if [ "$1" = "novoice" ]; then sh "$LIB/plugin/skills/lemo-opuscar/scripts/setup.sh" deps; else sh "$LIB/plugin/skills/lemo-opuscar/scripts/setup.sh" deps voice; fi
"$LIB/.venv/bin/python" -c "import scipy, soundfile, PIL" 2>/dev/null && echo "python deps ok" || echo "missing python deps: run  uv pip install --python $LIB/.venv/bin/python scipy soundfile pillow"
echo "LIB=$LIB"
echo "KIT=$KIT"
echo "note: the library wants ffmpeg 7 only for its own loudnorm mux; kit/mix.py + the mux command in SKILL.md work with ffmpeg 6."
