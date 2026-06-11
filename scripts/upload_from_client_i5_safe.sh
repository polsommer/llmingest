#!/usr/bin/env bash
set -euo pipefail
FILE="${1:?Usage: $0 file.jsonl http://server:8090 token client-id}"
SERVER="${2:?server url required}"
TOKEN="${3:?token required}"
CLIENT_ID="${4:-swg-client-i5}"
source .venv/bin/activate 2>/dev/null || true
python scripts/upload_jsonl.py "$FILE" --server "$SERVER" --token "$TOKEN" --client-id "$CLIENT_ID"
