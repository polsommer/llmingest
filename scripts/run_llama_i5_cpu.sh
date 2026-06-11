#!/usr/bin/env bash
set -euo pipefail

LLAMA_DIR="${LLAMA_DIR:-$HOME/llama.cpp-i5-cpu}"
MODEL="${MODEL:-/models/qwen2.5-3b-instruct-q4_k_m.gguf}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8080}"
THREADS="${THREADS:-4}"
CTX="${CTX:-4096}"
BATCH="${BATCH:-128}"

if [ ! -x "$LLAMA_DIR/build/bin/llama-server" ]; then
  echo "llama-server not found. Run: bash scripts/install_llama_cpp_i5_cpu.sh"
  exit 1
fi
if [ ! -f "$MODEL" ]; then
  echo "Model not found: $MODEL"
  echo "Recommended i5-6500 models: Qwen2.5-3B-Instruct Q4_K_M, Qwen2.5-1.5B-Instruct Q4_K_M, Phi-3.5-mini Q4_K_M"
  exit 1
fi

exec "$LLAMA_DIR/build/bin/llama-server" \
  -m "$MODEL" \
  --host "$HOST" \
  --port "$PORT" \
  -t "$THREADS" \
  -c "$CTX" \
  -b "$BATCH" \
  --parallel 1
