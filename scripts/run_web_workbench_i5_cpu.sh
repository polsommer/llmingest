#!/usr/bin/env bash
set -euo pipefail
source .venv/bin/activate
export HOST="${HOST:-0.0.0.0}"
export PORT="${PORT:-8090}"
export LLM_API_URL="${LLM_API_URL:-http://127.0.0.1:8080/v1/chat/completions}"
export CPU_PROFILE="i5-6500"
export AGENT_MAX_RECORDS="${AGENT_MAX_RECORDS:-80}"
export AGENT_PARALLELISM="${AGENT_PARALLELISM:-1}"
export UPLOAD_TOKEN="${UPLOAD_TOKEN:-change-this-token}"
exec uvicorn app.web_ui:app --host "$HOST" --port "$PORT"
