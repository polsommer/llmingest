#!/usr/bin/env bash
set -euo pipefail

# Example:
# MODEL=/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf bash scripts/run_llama_cuda.sh

LLAMA_SERVER="${LLAMA_SERVER:-$HOME/llama.cpp/build/bin/llama-server}"
MODEL="${MODEL:-/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8081}"
CTX="${CTX:-8192}"
GPU_LAYERS="${GPU_LAYERS:-999}"
THREADS="${THREADS:-$(nproc)}"
PARALLEL="${PARALLEL:-2}"

if [ ! -x "$LLAMA_SERVER" ]; then
  echo "llama-server not found at $LLAMA_SERVER"
  echo "Run: bash scripts/install_llama_cpp_cuda.sh"
  exit 1
fi

if [ ! -f "$MODEL" ]; then
  echo "Model not found: $MODEL"
  echo "Set MODEL=/path/to/model.gguf"
  exit 1
fi

exec "$LLAMA_SERVER" \
  -m "$MODEL" \
  --host "$HOST" \
  --port "$PORT" \
  -c "$CTX" \
  -ngl "$GPU_LAYERS" \
  -t "$THREADS" \
  --parallel "$PARALLEL"
