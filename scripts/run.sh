#!/usr/bin/env bash
# Usage: ./scripts/run.sh  -> installs everything and starts the dashboard
set -euo pipefail

# always work from the repository root, wherever the script is called from
cd "$(dirname "$0")/.."

if [ ! -d .venv ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo "Starting MarketPulse on http://127.0.0.1:8050"
python src/dashboard.py
