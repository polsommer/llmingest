from __future__ import annotations

import hashlib
import json
import os
import shutil
import time
from pathlib import Path
from typing import Any

from fastapi import Header, HTTPException, UploadFile

from .config import INCOMING_DIR, UPLOAD_TOKEN, MAX_UPLOAD_MB, CLIENT_UPLOAD_DIR

ALLOWED_EXTENSIONS = {".jsonl", ".log", ".txt", ".json"}


def require_upload_auth(authorization: str | None = Header(default=None), x_upload_token: str | None = Header(default=None)) -> None:
    """Accept either Authorization: Bearer TOKEN or X-Upload-Token: TOKEN."""
    if not UPLOAD_TOKEN:
        raise HTTPException(status_code=500, detail="UPLOAD_TOKEN is not set on the server")

    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
    elif x_upload_token:
        token = x_upload_token.strip()

    if not token or not _constant_time_equal(token, UPLOAD_TOKEN):
        raise HTTPException(status_code=401, detail="invalid upload token")


def _constant_time_equal(a: str, b: str) -> bool:
    return hashlib.sha256(a.encode()).digest() == hashlib.sha256(b.encode()).digest()


def safe_client_name(name: str | None) -> str:
    if not name:
        return "unknown-client"
    clean = "".join(c if c.isalnum() or c in ("-", "_", ".") else "_" for c in name.strip())
    return clean[:80] or "unknown-client"


def safe_filename(filename: str | None) -> str:
    if not filename:
        filename = "upload.jsonl"
    base = Path(filename).name.replace(" ", "_")
    clean = "".join(c if c.isalnum() or c in ("-", "_", ".") else "_" for c in base)
    if not clean:
        clean = "upload.jsonl"
    suffix = Path(clean).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"file type not allowed: {suffix}")
    return clean[:160]


def validate_jsonl(path: Path, max_errors: int = 20) -> dict[str, Any]:
    lines = 0
    bad = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for idx, line in enumerate(f, start=1):
            text = line.strip()
            if not text:
                continue
            lines += 1
            try:
                json.loads(text)
            except Exception as exc:
                bad.append({"line": idx, "error": str(exc)})
                if len(bad) >= max_errors:
                    break
    return {"valid": len(bad) == 0, "jsonl_records": lines, "errors": bad}


async def save_remote_upload(file: UploadFile, client_id: str | None, validate: bool = True) -> dict[str, Any]:
    client = safe_client_name(client_id)
    filename = safe_filename(file.filename)
    ext = Path(filename).suffix.lower()

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    digest_seed = hashlib.sha1(f"{client}:{filename}:{time.time_ns()}".encode()).hexdigest()[:10]
    out_dir = CLIENT_UPLOAD_DIR / client
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{timestamp}_{digest_seed}_{filename}"

    max_bytes = MAX_UPLOAD_MB * 1024 * 1024
    sha256 = hashlib.sha256()
    size = 0

    try:
        with out_path.open("wb") as out:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > max_bytes:
                    out.close()
                    out_path.unlink(missing_ok=True)
                    raise HTTPException(status_code=413, detail=f"upload too large; max {MAX_UPLOAD_MB} MB")
                sha256.update(chunk)
                out.write(chunk)
    finally:
        await file.close()

    result: dict[str, Any] = {
        "saved": True,
        "path": str(out_path),
        "client_id": client,
        "filename": filename,
        "bytes": size,
        "sha256": sha256.hexdigest(),
    }

    if validate and ext == ".jsonl":
        result["jsonl_validation"] = validate_jsonl(out_path)

    return result
