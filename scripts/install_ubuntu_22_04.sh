#!/usr/bin/env bash
set -euo pipefail

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip wheel setuptools
pip install -r requirements.txt

mkdir -p data/incoming data/processed data/improved data/chroma

echo "Install complete."
echo "Activate with: source .venv/bin/activate"
