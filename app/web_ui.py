from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Form, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from app.agent_workbench import (
    ROOT, list_files, load_jsonl, auto_improve_rows, run_agents,
    create_commit, list_commits, list_agent_runs, save_jsonl, load_agent_run, AGENTS
)
from app.remote_upload import save_remote_upload

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent / "templates"))


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "files": list_files(),
        "commits": list_commits()[:10],
        "runs": list_agent_runs()[:10],
    })


@router.get("/files", response_class=HTMLResponse)
def files(request: Request):
    return templates.TemplateResponse("files.html", {"request": request, "files": list_files()})


@router.post("/web/upload")
async def web_upload(file: UploadFile = File(...), client_id: str = Form("web-ui")):
    saved = await save_remote_upload(file, client_id=client_id, validate=True)
    if saved.get("jsonl_validation", {}).get("valid") is False:
        raise HTTPException(status_code=400, detail=saved["jsonl_validation"].get("errors"))
    return RedirectResponse(url="/files", status_code=303)


@router.get("/review", response_class=HTMLResponse)
def review(request: Request, path: str, limit: int = 200):
    rows = load_jsonl(path, limit)
    text = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    return templates.TemplateResponse("review.html", {"request": request, "path": path, "rows": rows, "text": text})


@router.post("/review/save")
def review_save(path: str = Form(...), content: str = Form(...)):
    rows = []
    for i, line in enumerate(content.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Line {i} invalid JSON: {e}")
    out = save_jsonl(path, rows, "manual_edit")
    return RedirectResponse(url=f"/review?path={out.relative_to(ROOT)}", status_code=303)


@router.post("/improve")
def improve(path: str = Form(...)):
    res = auto_improve_rows(path)
    return RedirectResponse(url=f"/review?path={res['output']}", status_code=303)


@router.post("/agents/run")
def agents_run(path: str = Form(...)):
    res = run_agents(path)
    return RedirectResponse(url=f"/agents/{res['run_id']}", status_code=303)


@router.get("/agents", response_class=HTMLResponse)
def agents(request: Request):
    return templates.TemplateResponse("agents.html", {"request": request, "files": list_files(), "runs": list_agent_runs(), "agents": AGENTS})


@router.get("/agents/{run_id}", response_class=HTMLResponse)
def agent_run(request: Request, run_id: str):
    try:
        data = load_agent_run(run_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Agent run not found")
    return templates.TemplateResponse("agent_run.html", {"request": request, "run": data})


@router.get("/api/agents/{run_id}")
def agent_run_json(run_id: str):
    try:
        return JSONResponse(load_agent_run(run_id))
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Agent run not found")


@router.get("/commits", response_class=HTMLResponse)
def commits(request: Request):
    return templates.TemplateResponse("commits.html", {"request": request, "commits": list_commits(), "files": list_files()})


@router.post("/commits/create")
def commit_create(message: str = Form(...), files: str = Form("")):
    selected = [x.strip() for x in files.splitlines() if x.strip()] or None
    create_commit(message, selected)
    return RedirectResponse(url="/commits", status_code=303)
