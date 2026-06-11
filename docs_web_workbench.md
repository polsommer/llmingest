# SWG+ AI Web Workbench

Open the dashboard at:

```text
http://AI_SERVER_IP:8090
```

## What it does

- Upload `.jsonl`, `.json`, `.log`, `.txt` files from browser or remote clients.
- Review and edit JSONL in the browser.
- Save edits as a new improved copy, never overwrite the original.
- Auto-improve JSONL with basic deterministic learning metadata.
- Run a multi-agent review team through your local CUDA LLM.
- Create commit snapshots inside `data/commits/`.

## Agent team

The workbench uses four roles:

1. `behavior_designer` — movement, exploration, human-like behavior.
2. `safety_validator` — validates safe/rate-limited/private-server bot behavior.
3. `memory_trainer` — learns stuck locations, route success/failure, repeated patterns.
4. `critic_refiner` — merges all agent outputs into one final plan.

## Start everything

Terminal 1, CUDA model server:

```bash
MODEL=/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf bash scripts/run_llama_cuda.sh
```

Terminal 2, web workbench:

```bash
export UPLOAD_TOKEN="make-a-long-secret-token"
export HOST=0.0.0.0
export PORT=8090
bash scripts/run_web_workbench.sh
```

## Browser flow

1. Go to `http://AI_SERVER_IP:8090`.
2. Upload training files.
3. Click `Review/Edit`.
4. Click `AI Improve` for automatic metadata improvements.
5. Click `Ask Agent Team` for multi-agent LLM review.
6. Go to `Commits` and create a review snapshot.

## Remote client upload still works

```bash
python scripts/upload_jsonl.py ./SwgAiLoadHumanTraining.jsonl \
  --server http://AI_SERVER_IP:8090 \
  --token YOUR_UPLOAD_TOKEN \
  --client-id swg-client-01
```

## Production note

Use a reverse proxy like Nginx with HTTPS before exposing this outside LAN. Keep `UPLOAD_TOKEN` private.
