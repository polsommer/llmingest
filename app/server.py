from __future__ import annotations

from fastapi import Depends, FastAPI, File, Form, UploadFile
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from app.web_ui import router as web_router
from pathlib import Path

from .config import AUTO_INGEST_UPLOADS
from .ingest_jsonl import ingest
from .improve_jsonl import improve_file
from .memory import search_memory
from .llm_client import ask_llm
from .remote_upload import require_upload_auth, save_remote_upload

app = FastAPI(title="SWG+ AI JSONL Ingestion LLM Workbench", version="2.0.0")
app.mount("/static", StaticFiles(directory=str(Path(__file__).resolve().parent / "static")), name="static")
app.include_router(web_router)

class PathRequest(BaseModel):
    path: str
    output: str | None = None

class AskRequest(BaseModel):
    question: str
    limit: int = 6

@app.get("/health")
def health():
    return {"ok": True, "remote_upload": True, "auto_ingest_uploads": AUTO_INGEST_UPLOADS}

@app.post("/ingest")
def api_ingest(req: PathRequest):
    return ingest(req.path)

@app.post("/improve")
def api_improve(req: PathRequest):
    return improve_file(req.path, req.output)

@app.get("/search")
def api_search(q: str, limit: int = 5):
    return {"query": q, "results": search_memory(q, limit)}

@app.post("/ask")
def api_ask(req: AskRequest):
    ctx = search_memory(req.question, req.limit)
    answer = ask_llm(req.question, ctx)
    return {"question": req.question, "answer": answer, "context": ctx}

@app.post("/upload", dependencies=[Depends(require_upload_auth)])
async def api_upload(
    file: UploadFile = File(...),
    client_id: str = Form(default="unknown-client"),
    auto_ingest: bool = Form(default=True),
):
    saved = await save_remote_upload(file, client_id=client_id, validate=True)
    should_ingest = AUTO_INGEST_UPLOADS and auto_ingest and saved["filename"].lower().endswith(".jsonl")
    if should_ingest and saved.get("jsonl_validation", {}).get("valid", False):
        saved["ingest"] = ingest(saved["path"])
    elif should_ingest:
        saved["ingest"] = {"skipped": True, "reason": "jsonl validation failed"}
    return saved
