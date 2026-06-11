#!/usr/bin/env bash
set -euo pipefail
: "${UPLOAD_TOKEN:?Set UPLOAD_TOKEN first}"
: "${SERVER:=http://127.0.0.1:8090}"
: "${CLIENT_ID:=swg-client}"
FILE="${1:?Usage: $0 file.jsonl}"

curl -fS \
  -H "Authorization: Bearer ${UPLOAD_TOKEN}" \
  -F "client_id=${CLIENT_ID}" \
  -F "auto_ingest=1" \
  -F "file=@${FILE}" \
  "${SERVER%/}/upload"
