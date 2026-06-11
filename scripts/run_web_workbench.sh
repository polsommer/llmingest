#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export HOST="${HOST:-0.0.0.0}"
export PORT="${PORT:-8090}"
export AUTO_INGEST_UPLOADS="${AUTO_INGEST_UPLOADS:-1}"
python -m uvicorn app.server:app --host "$HOST" --port "$PORT"
