#!/usr/bin/env bash
set -euo pipefail

echo "[SWG AI] Installing CPU-only Intel i5-6500 profile for Ubuntu 22.04"
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git curl build-essential cmake unzip sqlite3 nginx

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip wheel setuptools

# CPU-safe packages. Avoid torch/CUDA unless user installs separately.
pip install \
  fastapi \
  uvicorn[standard] \
  aiofiles \
  python-multipart \
  jinja2 \
  requests \
  numpy \
  pandas \
  scikit-learn \
  chromadb \
  sentence-transformers \
  sqlalchemy \
  psutil

echo "Done. Run: bash scripts/run_web_workbench_i5_cpu.sh"
