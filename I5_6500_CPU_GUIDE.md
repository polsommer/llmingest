# SWG AI Ingestion LLM - Intel i5-6500 CPU Build

This build is for an older Intel Core i5-6500 machine with no NVIDIA CUDA GPU.
It can run the web UI, upload API, ingestion, memory search, review/commit system, and small local LLM agents.

## Recommended hardware

Minimum:
- Intel i5-6500 / 4 cores
- 16 GB RAM
- SSD
- Ubuntu 22.04 LTS

Better:
- 32 GB RAM
- NVMe SSD

Do not use big 14B models on this CPU. They will be too slow.

## Recommended models

Use one of these GGUF models:

- Qwen2.5-1.5B-Instruct Q4_K_M: fastest
- Qwen2.5-3B-Instruct Q4_K_M: best balanced
- Phi-3.5-mini-instruct Q4_K_M: good small reasoning model
- TinyLlama / 1B models: testing only

Best default for i5-6500:

```bash
/models/qwen2.5-3b-instruct-q4_k_m.gguf
```

## Install

```bash
sudo apt update
sudo apt install unzip -y
unzip swg_ai_ingestion_llm_i5_6500_cpu.zip
cd swg_ai_ingestion_llm
bash scripts/install_ubuntu_22_04_i5_6500_cpu.sh
```

## Build llama.cpp CPU

```bash
bash scripts/install_llama_cpp_i5_cpu.sh
```

## Put model in /models

```bash
sudo mkdir -p /models
sudo chown $USER:$USER /models
```

Copy your GGUF model there.

Example:

```bash
ls /models
```

Should show something like:

```text
qwen2.5-3b-instruct-q4_k_m.gguf
```

## Start CPU LLM

Terminal 1:

```bash
cd swg_ai_ingestion_llm
MODEL=/models/qwen2.5-3b-instruct-q4_k_m.gguf bash scripts/run_llama_i5_cpu.sh
```

Default CPU settings:

```text
threads: 4
context: 4096
batch: 128
parallel: 1
```

For lower RAM, run:

```bash
THREADS=4 CTX=2048 BATCH=64 MODEL=/models/qwen2.5-1.5b-instruct-q4_k_m.gguf bash scripts/run_llama_i5_cpu.sh
```

## Start web UI and upload server

Terminal 2:

```bash
cd swg_ai_ingestion_llm
export UPLOAD_TOKEN="make-a-long-secret-token"
bash scripts/run_web_workbench_i5_cpu.sh
```

Open:

```text
http://SERVER_IP:8090
```

Example:

```text
http://192.168.88.6:8090
```

## Upload JSONL from a client

From another machine:

```bash
python scripts/upload_jsonl.py ./SwgAiLoadHumanTraining.jsonl \
  --server http://SERVER_IP:8090 \
  --token make-a-long-secret-token \
  --client-id swg-client-01
```

## What this i5 build is good for

Good:
- ingesting jsonl files
- browsing memory
- reviewing AI improvements
- committing improved training data
- small agent tasks
- testing bot behavior rules
- acting as a remote upload box

Not good:
- huge model inference
- 14B or 32B models
- many agents running at once
- high-speed live bot control

## Best production setup

Use the i5-6500 as:

```text
Client Upload + Web Review + Memory Node
```

Use the CUDA server as:

```text
Main LLM Brain + Heavy Multi-Agent Reasoning
```

The i5 can upload and prepare data, then the CUDA server can improve it faster.
