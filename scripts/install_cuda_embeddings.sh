#!/usr/bin/env bash
set -euo pipefail

if [ ! -d .venv ]; then
  echo "Missing .venv. Run: bash scripts/install_ubuntu_22_04.sh"
  exit 1
fi

source .venv/bin/activate
python -m pip install --upgrade pip
# CUDA PyTorch wheels. Use cu121 unless your driver is too old.
pip install torch --index-url https://download.pytorch.org/whl/cu121
python scripts/check_cuda.py

echo "CUDA embeddings ready. Use: export EMBED_DEVICE=auto  # or cuda"
