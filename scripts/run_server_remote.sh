#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate

: "${UPLOAD_TOKEN:?Set UPLOAD_TOKEN first, example: export UPLOAD_TOKEN=$(openssl rand -hex 32)}"
: "${HOST:=0.0.0.0}"
: "${PORT:=8090}"
: "${MAX_UPLOAD_MB:=128}"
: "${AUTO_INGEST_UPLOADS:=1}"

export UPLOAD_TOKEN HOST PORT MAX_UPLOAD_MB AUTO_INGEST_UPLOADS
uvicorn app.server:app --host "$HOST" --port "$PORT"
