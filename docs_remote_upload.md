# Remote upload from SWG client machines

This adds a secure HTTP upload endpoint:

```text
POST /upload
Authorization: Bearer YOUR_UPLOAD_TOKEN
multipart/form-data:
  client_id=machine/player/server name
  auto_ingest=1
  file=@your_file.jsonl
```

Allowed files: `.jsonl`, `.json`, `.log`, `.txt`.
Default max size: `128 MB`.
JSONL uploads are validated before ingestion.

## Server

```bash
cd swg_ai_ingestion_llm
source .venv/bin/activate
export UPLOAD_TOKEN=$(openssl rand -hex 32)
export HOST=0.0.0.0
export PORT=8090
export MAX_UPLOAD_MB=128
export AUTO_INGEST_UPLOADS=1
bash scripts/run_server_remote.sh
```

Open firewall on Ubuntu:

```bash
sudo ufw allow 8090/tcp
```

For internet-facing use, put Nginx + HTTPS in front of it. Do not expose plain HTTP with a weak token.

## Upload from another Ubuntu client

```bash
cd swg_ai_ingestion_llm
source .venv/bin/activate
python scripts/upload_jsonl.py ./SwgAiLoadHumanTraining.jsonl \
  --server http://YOUR_SERVER_IP:8090 \
  --token YOUR_UPLOAD_TOKEN \
  --client-id test-client-01
```

Or with curl:

```bash
export SERVER=http://YOUR_SERVER_IP:8090
export UPLOAD_TOKEN=YOUR_UPLOAD_TOKEN
export CLIENT_ID=test-client-01
bash scripts/upload_jsonl_curl_example.sh ./SwgAiLoadHumanTraining.jsonl
```

## C++/game-client method

Best simple method: write training batches locally as JSONL, then upload every 30-120 seconds with a small sidecar uploader process. This is safer than uploading inside the render/game thread.

Recommended flow:

1. Client writes to `logs/ai_training/current.jsonl`.
2. Every minute, rotate to `logs/ai_training/pending/batch_YYYYMMDD_HHMMSS.jsonl`.
3. Sidecar uploader posts pending batches to `/upload`.
4. On success, move file to `logs/ai_training/sent/`.
5. On fail, keep it in `pending/` and retry later.

Never block the game client waiting for network I/O.
