#!/usr/bin/env bash
# ──────────────────────────────────────────────
#  Arabic Morphology Engine — Run Server
# ──────────────────────────────────────────────
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"

# Activate virtual environment if it exists
if [ -d "$VENV_DIR" ]; then
    source "$VENV_DIR/bin/activate"
fi

# Parse optional arguments
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-5000}"

echo "══════════════════════════════════════════"
echo "  Arabic Morphology Engine"
echo "  http://${HOST}:${PORT}"
echo "  Game: http://${HOST}:${PORT}/game"
echo "  Press Ctrl+C to stop"
echo "══════════════════════════════════════════"
echo

python3 "$SCRIPT_DIR/web_gui.py"
