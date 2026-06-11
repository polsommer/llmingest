#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
python -m app.ingest_jsonl data/incoming/SwgAiLoadHumanTraining.jsonl
python -m app.improve_jsonl data/incoming/SwgAiLoadHumanTraining.jsonl
