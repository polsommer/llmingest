#!/usr/bin/env bash
set -euo pipefail

# Builds llama.cpp with CUDA on Ubuntu 22.04.
# Requires NVIDIA driver + CUDA toolkit/nvcc.
# Check first: nvidia-smi && nvcc --version

LLAMA_DIR="${LLAMA_DIR:-$HOME/llama.cpp}"

sudo apt update
sudo apt install -y git cmake build-essential curl pkg-config

if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "ERROR: nvidia-smi not found. Install NVIDIA driver first."
  exit 1
fi

if ! command -v nvcc >/dev/null 2>&1; then
  echo "ERROR: nvcc not found. Install CUDA toolkit first, then rerun."
  echo "Ubuntu package option: sudo apt install -y nvidia-cuda-toolkit"
  exit 1
fi

if [ ! -d "$LLAMA_DIR/.git" ]; then
  git clone https://github.com/ggml-org/llama.cpp "$LLAMA_DIR"
else
  git -C "$LLAMA_DIR" pull --ff-only
fi

cmake -S "$LLAMA_DIR" -B "$LLAMA_DIR/build" -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release
cmake --build "$LLAMA_DIR/build" --config Release -j"$(nproc)"

BIN="$LLAMA_DIR/build/bin/llama-server"
if [ ! -x "$BIN" ]; then
  echo "Could not find $BIN"
  exit 1
fi

echo "llama.cpp CUDA server built: $BIN"
echo "Test with: $BIN -m /models/Qwen2.5-7B-Instruct-Q4_K_M.gguf --host 0.0.0.0 --port 8081 -c 8192 -ngl 999"
