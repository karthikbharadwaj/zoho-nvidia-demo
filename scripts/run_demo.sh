#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# Zoho × NVIDIA Nemotron — One-click demo launcher
# Run: bash scripts/run_demo.sh
# ─────────────────────────────────────────────────────────────────────────────

set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║   Zoho × NVIDIA Nemotron Multilingual Support Demo  ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# ── 1. Check Python ──────────────────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "❌  Python 3 not found. Install from https://python.org"
    exit 1
fi
PYTHON_VER=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅  Python $PYTHON_VER"

# ── 2. Check NVIDIA_API_KEY ──────────────────────────────────────────────────
if [ -z "$NVIDIA_API_KEY" ]; then
    echo ""
    echo "⚠️  NVIDIA_API_KEY not set."
    echo "    Get your free key at: https://build.nvidia.com → Get API Key"
    echo ""
    read -rp "    Paste your key now (nvapi-...): " NVIDIA_API_KEY
    export NVIDIA_API_KEY
fi
echo "✅  NVIDIA_API_KEY: ${NVIDIA_API_KEY:0:12}...${NVIDIA_API_KEY: -4}"

# ── 3. Create virtualenv (if not already) ────────────────────────────────────
if [ ! -d ".venv" ]; then
    echo ""
    echo "📦  Creating virtual environment …"
    python3 -m venv .venv
fi
source .venv/bin/activate

# ── 4. Install dependencies ──────────────────────────────────────────────────
echo ""
echo "📦  Installing dependencies …"
pip install -q --upgrade pip
pip install -q -r requirements.txt

# ── 5. Generate sample dataset ───────────────────────────────────────────────
echo ""
echo "📊  Generating sample dataset (500 customers) …"
mkdir -p data/synthetic data/processed
python3 - <<'EOF'
import sys; sys.path.insert(0, 'src')
from dataset.generator import MultilingualDatasetGenerator
gen = MultilingualDatasetGenerator("configs/project_config.yaml")
gen.generate(n=500, output_dir="data/synthetic")
EOF
echo "✅  Dataset ready."

# ── 6. Launch Jupyter notebook ───────────────────────────────────────────────
echo ""
echo "🚀  Launching Jupyter Lab …"
echo "    Open the notebook: notebooks/zoho_nvidia_demo.ipynb"
echo "    Then run cells top-to-bottom (Shift+Enter)"
echo ""

jupyter lab --no-browser --port=8888 \
    --notebook-dir="$ROOT" \
    --NotebookApp.token='' \
    --NotebookApp.password='' \
    2>&1 | grep -v "^[[:space:]]*$" &

sleep 3
JUPYTER_URL="http://localhost:8888/lab/tree/notebooks/zoho_nvidia_demo.ipynb"
echo "🌐  Opening: $JUPYTER_URL"

# Open in browser
if command -v open &>/dev/null; then
    open "$JUPYTER_URL"
elif command -v xdg-open &>/dev/null; then
    xdg-open "$JUPYTER_URL"
fi

echo ""
echo "Press Ctrl+C to stop the server when done."
wait
