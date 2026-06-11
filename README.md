# SWG+ AI JSONL Ingestion + Local LLM Memory

This project gives you a local Ubuntu 22.04 method for ingesting `.jsonl` AI training files, learning patterns from them, searching them with vector memory, and producing improved `.jsonl` output.

It is designed for files like `SwgAiLoadHumanTraining.jsonl`, where each line is a JSON object such as `human_behavior_sample`.

## What it does

- Validates every JSONL line.
- Stores raw records in SQLite.
- Converts records into searchable text.
- Embeds them into ChromaDB vector memory.
- Learns simple behavior statistics and rules:
  - stuck detection
  - idle/pause patterns
  - combat / non-combat behavior
  - route cell movement summaries
  - action and behavior frequencies
- Improves JSONL files safely by writing a new output file:
  - normalizes missing fields
  - adds derived fields
  - adds `ai_quality`
  - adds `ai_suggested_rule`
  - does not overwrite your original file
- Provides a local API for:
  - ingesting files
  - searching memory
  - asking a local LLM using retrieved context
  - improving JSONL files

## Folder layout

```text
swg_ai_ingestion_llm/
  app/
    config.py
    ingest_jsonl.py
    improve_jsonl.py
    llm_client.py
    memory.py
    server.py
    stats.py
  data/
    incoming/
    processed/
    improved/
  scripts/
    install_ubuntu_22_04.sh
    run_server.sh
    ingest_example.sh
  requirements.txt
  README.md
```

## Ubuntu 22.04 install

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip build-essential git curl sqlite3

cd swg_ai_ingestion_llm
bash scripts/install_ubuntu_22_04.sh
```

## Start a local LLM

This works with llama.cpp server, LM Studio, Ollama OpenAI-compatible mode, or any OpenAI-compatible local API.

Example with llama.cpp:

```bash
./llama-server \
  -m /models/qwen2.5-coder-14b-instruct-q4_k_m.gguf \
  --host 0.0.0.0 \
  --port 8081 \
  -c 8192 \
  -ngl 32
```

For your faster 7B model:

```bash
./llama-server \
  -m /models/Qwen2.5-7B-Instruct-Q4_K_M.gguf \
  --host 0.0.0.0 \
  --port 8081 \
  -c 8192 \
  -ngl 32
```

The app defaults to:

```bash
LLM_BASE_URL=http://127.0.0.1:8081/v1
LLM_MODEL=local-model
```

## Ingest a JSONL file

```bash
source .venv/bin/activate
python -m app.ingest_jsonl /path/to/SwgAiLoadHumanTraining.jsonl
```

## Improve a JSONL file

```bash
source .venv/bin/activate
python -m app.improve_jsonl /path/to/SwgAiLoadHumanTraining.jsonl
```

Output goes to:

```text
data/improved/<filename>.improved.jsonl
```

## Run the API

```bash
bash scripts/run_server.sh
```

API is then at:

```text
http://127.0.0.1:8099
```

## API examples

### Ingest file already on disk

```bash
curl -X POST http://127.0.0.1:8099/ingest \
  -H "Content-Type: application/json" \
  -d '{"path":"/home/swg/training/SwgAiLoadHumanTraining.jsonl"}'
```

### Search memory

```bash
curl "http://127.0.0.1:8099/search?q=player%20is%20stuck%20and%20not%20moving&limit=5"
```

### Ask the local LLM

```bash
curl -X POST http://127.0.0.1:8099/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What should the bot do when distanceMoved is low and action is stop?"}'
```

### Improve JSONL

```bash
curl -X POST http://127.0.0.1:8099/improve \
  -H "Content-Type: application/json" \
  -d '{"path":"/home/swg/training/SwgAiLoadHumanTraining.jsonl"}'
```

## Recommended SWG+ workflow

1. Client/plugin records human behavior samples into `.jsonl`.
2. Upload or copy `.jsonl` into `data/incoming`.
3. Run ingestion.
4. Search/ask the AI about behavior.
5. Run improvement to generate a cleaner `.improved.jsonl`.
6. Review the improved file.
7. Feed improved file back into your bot/plugin/rule system.

## Important safety rule

The AI should not directly overwrite live server/client files. It should generate patch files or improved copies first. You review, then apply.

## CUDA mode on Ubuntu 22.04

The project now supports CUDA in two places:

1. **LLM generation on GPU** using `llama.cpp` CUDA build.
2. **Embedding/vector ingestion on GPU** using PyTorch CUDA for `sentence-transformers`.

### 1. Check NVIDIA driver

```bash
nvidia-smi
```

If this command does not work, install the NVIDIA driver first. On Ubuntu 22.04 you can usually do:

```bash
sudo ubuntu-drivers autoinstall
sudo reboot
```

### 2. Install normal project

```bash
bash scripts/install_ubuntu_22_04.sh
```

### 3. Enable CUDA embeddings

This makes `.jsonl` ingestion faster because embeddings run on GPU:

```bash
bash scripts/install_cuda_embeddings.sh
```

Then use one of these:

```bash
export EMBED_DEVICE=auto   # use CUDA if available, else CPU
# or force it:
export EMBED_DEVICE=cuda
```

Test it:

```bash
python scripts/check_cuda.py
```

### 4. Build llama.cpp with CUDA

```bash
bash scripts/install_llama_cpp_cuda.sh
```

If `nvcc` is missing:

```bash
sudo apt install -y nvidia-cuda-toolkit
```

Then rerun the installer.

### 5. Run Qwen on CUDA

For your fast 7B model:

```bash
MODEL=/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf bash scripts/run_llama_cuda.sh
```

For the coder 14B model:

```bash
MODEL=/models/qwen2.5-coder-14b-instruct-q4_k_m.gguf CTX=8192 GPU_LAYERS=999 bash scripts/run_llama_cuda.sh
```

`GPU_LAYERS=999` means offload as many layers as possible to the GPU. If you run out of VRAM, lower it:

```bash
GPU_LAYERS=32 MODEL=/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf bash scripts/run_llama_cuda.sh
```

### 6. Run the SWG AI API against the CUDA LLM

In another terminal:

```bash
source .venv/bin/activate
export LLM_BASE_URL=http://127.0.0.1:8081/v1
export LLM_MODEL=local-model
export EMBED_DEVICE=auto
bash scripts/run_server.sh
```

Now ingestion, search, and `/ask` can use GPU acceleration.

### Good settings for GTX 1660 Super

For your CUDA machine with GTX 1660 Super, start with:

```bash
MODEL=/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf \
CTX=8192 \
GPU_LAYERS=999 \
bash scripts/run_llama_cuda.sh
```

If VRAM is too high, use:

```bash
GPU_LAYERS=28 CTX=4096 MODEL=/models/Qwen2.5-7B-Instruct-Q4_K_M.gguf bash scripts/run_llama_cuda.sh
```

For 14B, start lower:

```bash
GPU_LAYERS=20 CTX=4096 MODEL=/models/qwen2.5-coder-14b-instruct-q4_k_m.gguf bash scripts/run_llama_cuda.sh
```

---

## Remote uploads from SWG/client machines

Start the remote upload server:

```bash
export UPLOAD_TOKEN=$(openssl rand -hex 32)
export HOST=0.0.0.0
export PORT=8090
bash scripts/run_server_remote.sh
```

Upload from another machine:

```bash
python scripts/upload_jsonl.py ./your_training_file.jsonl \
  --server http://YOUR_SERVER_IP:8090 \
  --token YOUR_UPLOAD_TOKEN \
  --client-id swg-client-01
```

See `docs_remote_upload.md` for the full remote client method.

---

# Web UI + Agent Workbench

This build includes a full browser UI.

Start the web dashboard:

```bash
export UPLOAD_TOKEN="make-a-long-secret-token"
export HOST=0.0.0.0
export PORT=8090
bash scripts/run_web_workbench.sh
```

Open:

```text
http://AI_SERVER_IP:8090
```

Use the UI to upload files, review/edit JSONL, run AI improvements, run the multi-agent team, and create commit snapshots.

See `docs_web_workbench.md` for the full guide.

## i5-6500 Web UI with Agent Talk

This CPU edition includes a lightweight web dashboard for older Intel i5-6500 machines.

Start the CPU model first in one terminal:

```bash
MODEL=/models/qwen2.5-3b-instruct-q4_k_m.gguf bash scripts/run_llama_i5_cpu.sh
```

Start the web UI in another terminal:

```bash
export UPLOAD_TOKEN="make-a-long-secret-token"
bash scripts/run_web_workbench_i5_cpu.sh
```

Open:

```text
http://SERVER_IP:8090
```

Pages:

- Dashboard: upload files and start improvements
- Files: see uploaded/incoming/improved files
- Review/Edit: edit JSONL and save a new copy
- Agent Talk: run the multi-agent team and watch the agents discuss the data
- Commits: create commit snapshots after human review

Agent team:

- Behavior Designer: movement, stuck recovery, exploration, human-like behavior
- Memory Trainer: reusable memory, repeated failures, route learning
- Safety Validator: JSON validity, rate limits, impossible states, bad loops
- Critic Refiner: merges the other agents into one final plan

For i5-6500, use a small quantized model like Qwen2.5 3B Q4_K_M. Larger 7B models can work but will be much slower. 14B models are not recommended on this CPU.
