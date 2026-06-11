#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export LLM_BASE_URL="${LLM_BASE_URL:-http://127.0.0.1:8081/v1}"
export LLM_MODEL="${LLM_MODEL:-local-model}"
uvicorn app.server:app --host 0.0.0.0 --port 8099
