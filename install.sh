#!/usr/bin/env bash
# ──────────────────────────────────────────────
#  Arabic Morphology Engine — Ubuntu Installer
# ──────────────────────────────────────────────
set -euo pipefail

echo "══════════════════════════════════════════"
echo "  Arabic Morphology Engine — Installation"
echo "══════════════════════════════════════════"
echo

# ── 1. System dependencies ───────────────────
echo "[1/4] Installing system dependencies..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3 python3-pip python3-venv > /dev/null
echo "  ✓ Python 3 and pip installed"

# ── 2. Virtual environment ───────────────────
VENV_DIR="$(cd "$(dirname "$0")" && pwd)/venv"

if [ ! -d "$VENV_DIR" ]; then
    echo "[2/4] Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
    echo "  ✓ Virtual environment created at $VENV_DIR"
else
    echo "[2/4] Virtual environment already exists — skipping"
fi

# ── 3. Activate and install Python packages ──
echo "[3/4] Installing Python dependencies..."
source "$VENV_DIR/bin/activate"
pip install --upgrade pip -q
pip install -r "$(dirname "$0")/requirements.txt" -q
echo "  ✓ Flask and pytest installed"

# ── 4. Verify ────────────────────────────────
echo "[4/4] Verifying installation..."
python3 -c "import flask; print(f'  ✓ Flask {flask.__version__}')"
python3 -c "import pytest; print(f'  ✓ pytest {pytest.__version__}')"

echo
echo "══════════════════════════════════════════"
echo "  ✓ Installation complete!"
echo ""
echo "  Run the app:    ./run.sh"
echo "  Run tests:      ./run_tests.sh"
echo "══════════════════════════════════════════"
