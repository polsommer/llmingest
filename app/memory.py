from __future__ import annotations
import json
import sqlite3
import hashlib
from pathlib import Path
from typing import Any, Dict, List

import chromadb
from sentence_transformers import SentenceTransformer

from .config import CHROMA_DIR, SQLITE_PATH, EMBED_MODEL, EMBED_DEVICE, EMBED_BATCH_SIZE
from .stats import record_to_text

_model = None

def _resolve_embed_device() -> str:
    if EMBED_DEVICE.lower() != "auto":
        return EMBED_DEVICE
    try:
        import torch
        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        device = _resolve_embed_device()
        print(f"[swg-ai] Loading embedding model {EMBED_MODEL} on {device}")
        _model = SentenceTransformer(EMBED_MODEL, device=device)
    return _model

def init_sqlite() -> None:
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(SQLITE_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id TEXT PRIMARY KEY,
            file_name TEXT NOT NULL,
            line_no INTEGER NOT NULL,
            event TEXT,
            source TEXT,
            action TEXT,
            behavior TEXT,
            scene TEXT,
            route_cell TEXT,
            raw_json TEXT NOT NULL
        )
    """)
    con.execute("CREATE INDEX IF NOT EXISTS idx_records_action ON records(action)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_records_behavior ON records(behavior)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_records_scene ON records(scene)")
    con.commit()
    con.close()

def record_id(file_name: str, line_no: int, raw: str) -> str:
    h = hashlib.sha256()
    h.update(file_name.encode())
    h.update(str(line_no).encode())
    h.update(raw.encode())
    return h.hexdigest()[:32]

def get_collection():
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection("swg_ai_jsonl_memory")

def add_records(file_name: str, items: List[Dict[str, Any]]) -> int:
    init_sqlite()
    col = get_collection()
    con = sqlite3.connect(SQLITE_PATH)
    added = 0

    docs, ids, metas = [], [], []
    for item in items:
        rec = item["record"]
        raw = item["raw"]
        line_no = item["line_no"]
        rid = record_id(file_name, line_no, raw)

        con.execute("""
            INSERT OR REPLACE INTO records
            (id, file_name, line_no, event, source, action, behavior, scene, route_cell, raw_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            rid, file_name, line_no, rec.get("event"), rec.get("source"), rec.get("action"),
            rec.get("behavior"), rec.get("scene"), rec.get("routeCell"), json.dumps(rec, ensure_ascii=False)
        ))

        docs.append(record_to_text(rec))
        ids.append(rid)
        metas.append({
            "file_name": file_name,
            "line_no": line_no,
            "event": str(rec.get("event", "")),
            "action": str(rec.get("action", "")),
            "behavior": str(rec.get("behavior", "")),
            "scene": str(rec.get("scene", "")),
            "routeCell": str(rec.get("routeCell", "")),
        })
        added += 1

    if docs:
        embeddings = get_model().encode(docs, normalize_embeddings=True, batch_size=EMBED_BATCH_SIZE, show_progress_bar=True).tolist()
        col.upsert(ids=ids, documents=docs, embeddings=embeddings, metadatas=metas)

    con.commit()
    con.close()
    return added

def search_memory(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    col = get_collection()
    emb = get_model().encode([query], normalize_embeddings=True, batch_size=1).tolist()[0]
    res = col.query(query_embeddings=[emb], n_results=limit)
    out = []
    for i in range(len(res.get("ids", [[]])[0])):
        out.append({
            "id": res["ids"][0][i],
            "distance": res.get("distances", [[None]])[0][i],
            "document": res["documents"][0][i],
            "metadata": res["metadatas"][0][i],
        })
    return out
