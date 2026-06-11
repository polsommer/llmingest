#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -lt 1 ]; then
  echo "Usage: SERVER=http://IP:8090 UPLOAD_TOKEN=secret CLIENT_ID=my-client $0 file.jsonl" >&2
  exit 2
fi
SERVER="${SERVER:-http://127.0.0.1:8090}"
CLIENT_ID="${CLIENT_ID:-swg-client}"
: "${UPLOAD_TOKEN:?Set UPLOAD_TOKEN first}"
python3 "$(dirname "$0")/upload_jsonl.py" "$1" --server "$SERVER" --token "$UPLOAD_TOKEN" --client-id "$CLIENT_ID"
