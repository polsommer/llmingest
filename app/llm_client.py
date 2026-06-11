from __future__ import annotations
import requests
from typing import List, Dict, Any

from .config import LLM_BASE_URL, LLM_MODEL

SYSTEM_PROMPT = """You are the SWG+ AI ingestion assistant.
You help improve uploaded JSONL behavior-training files for a Star Wars Galaxies private server project.
Rules:
- Never invent facts that are not in the retrieved context.
- Prefer safe reviewable suggestions.
- Do not overwrite live files.
- When suggesting bot behavior, use normal player-like behavior: pause, look, scan, path around obstacles, avoid spammy actions.
"""

def ask_llm(question: str, contexts: List[Dict[str, Any]]) -> str:
    context_text = "\n\n".join(
        f"[memory {i+1}] {c.get('document','')}" for i, c in enumerate(contexts)
    )
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Retrieved JSONL behavior context:\n{context_text}\n\nQuestion:\n{question}"}
        ],
        "temperature": 0.2,
        "max_tokens": 1200,
    }
    url = LLM_BASE_URL.rstrip("/") + "/chat/completions"
    r = requests.post(url, json=payload, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data["choices"][0]["message"]["content"]


def chat_complete(prompt: str, system: str | None = None, temperature: float = 0.2, max_tokens: int = 1600) -> str:
    """Small helper for the agent workbench. Uses the same OpenAI-compatible local endpoint."""
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system or SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    url = LLM_BASE_URL.rstrip("/") + "/chat/completions"
    try:
        r = requests.post(url, json=payload, timeout=180)
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"]
    except Exception as exc:
        return (
            "LLM endpoint was not reachable, so this is a fallback workbench response. "
            f"Start llama.cpp CUDA server and check LLM_BASE_URL. Error: {exc}"
        )
