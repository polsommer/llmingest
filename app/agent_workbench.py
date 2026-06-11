from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.llm_client import chat_complete

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
INCOMING_DIR = DATA_DIR / "incoming"
IMPROVED_DIR = DATA_DIR / "improved"
COMMITS_DIR = DATA_DIR / "commits"
AGENT_DIR = DATA_DIR / "agent_runs"
for d in [IMPROVED_DIR, COMMITS_DIR, AGENT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

AGENTS = [
    {
        "name": "behavior_designer",
        "display": "Behavior Designer",
        "role": "Turns raw human samples into smarter bot behavior states, goals, and steering rules.",
        "focus": "movement, stuck recovery, exploration, normal-player behavior",
    },
    {
        "name": "memory_trainer",
        "display": "Memory Trainer",
        "role": "Finds patterns that should become reusable memory, such as stuck places, successful paths, and target priorities.",
        "focus": "long-term memory, repeated failures, route learning, stuck detection",
    },
    {
        "name": "safety_validator",
        "display": "Safety Validator",
        "role": "Rejects unsafe automation, spammy behavior, invalid JSONL, impossible coordinates, and over-aggressive combat loops.",
        "focus": "rate limits, validation, ethical private-server bot use, anti-crash checks",
    },
    {
        "name": "critic_refiner",
        "display": "Critic Refiner",
        "role": "Compares the other agents and produces one final best improvement plan.",
        "focus": "merge suggestions, quality score, concrete patch plan",
    },
]


def list_files() -> List[Dict[str, Any]]:
    rows = []
    for base in [INCOMING_DIR, IMPROVED_DIR]:
        for p in sorted(base.rglob("*")):
            if p.is_file():
                rows.append({
                    "name": p.name,
                    "path": str(p.relative_to(ROOT)),
                    "kind": base.name,
                    "size": p.stat().st_size,
                    "modified": int(p.stat().st_mtime),
                })
    return rows


def load_jsonl(path: str, limit: int = 1000) -> List[Dict[str, Any]]:
    p = _safe_path(path)
    rows = []
    with p.open("r", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, start=1):
            if i > limit:
                break
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except Exception as e:
                item = {"_line": i, "_error": str(e), "raw": line[:500]}
            item.setdefault("_line", i)
            rows.append(item)
    return rows


def save_jsonl(path: str, rows: List[Dict[str, Any]], suffix: str = "edited") -> Path:
    source = _safe_path(path)
    out = IMPROVED_DIR / f"{source.stem}.{suffix}.{int(time.time())}.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for row in rows:
            row.pop("_line", None)
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    return out


def run_agents(path: str, max_rows: int = 40) -> Dict[str, Any]:
    rows = load_jsonl(path, max_rows)
    sample_text = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows[:max_rows])
    run_id = uuid.uuid4().hex[:12]
    outputs: List[Dict[str, Any]] = []
    transcript: List[Dict[str, Any]] = []

    def say(agent: str, message: str, kind: str = "message") -> None:
        transcript.append({"time": int(time.time()), "agent": agent, "kind": kind, "message": message})

    say("system", f"Started multi-agent review for {path}. Loaded {len(rows)} sample rows.", "system")

    for agent in AGENTS[:-1]:
        say(agent["display"], f"I am checking {agent['focus']}.", "thinking")
        prompt = f"""You are {agent['name']}. Role: {agent['role']}
Focus: {agent['focus']}

Analyze these SWG bot human-behavior JSONL samples. Return compact JSON with:
- agent
- findings: array
- proposed_rules: array of JSON-compatible bot learning rules
- risks: array
- quality_score: 0-100

Samples:\n{sample_text[:12000]}
"""
        content = chat_complete(prompt)
        outputs.append({"agent": agent["name"], "display": agent["display"], "content": content})
        say(agent["display"], _shorten_for_chat(content), "result")

    say("Critic Refiner", "I am comparing the other agents and creating one final safe plan.", "thinking")
    critic_prompt = """You are critic_refiner. Merge the agent outputs into the best final AI bot improvement plan.
Return JSON with keys: summary, final_rules, memory_updates, validation_checks, next_training_actions, quality_score.
Agent outputs:
""" + json.dumps(outputs, ensure_ascii=False)[:16000]
    final = chat_complete(critic_prompt)
    say("Critic Refiner", _shorten_for_chat(final), "final")
    say("system", "Agent run finished. Review the final plan before committing changes.", "system")

    result = {
        "run_id": run_id,
        "source": path,
        "created_at": int(time.time()),
        "agents": outputs,
        "final": final,
        "transcript": transcript,
        "status": "done",
    }
    out = AGENT_DIR / f"agent_run_{run_id}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def auto_improve_rows(path: str, max_rows: int = 5000) -> Dict[str, Any]:
    rows = load_jsonl(path, max_rows)
    improved = []
    changes = []
    for row in rows:
        new = dict(row)
        new.pop("_line", None)
        typ = str(new.get("type", ""))
        state = str(new.get("state", new.get("movementState", ""))).lower()
        distance = _num(new.get("distanceMoved", new.get("distance_moved")))
        stuck = (distance is not None and distance < 0.35) or "stuck" in state
        if typ == "human_behavior_sample" or "position" in new or "target" in new:
            ai = dict(new.get("ai_learning", {}))
            ai.setdefault("source", "i5_web_agent_auto_improve")
            ai.setdefault("confidence", 0.62)
            ai.setdefault("usable_for", ["navigation", "human_like_movement", "stuck_recovery"])
            if stuck:
                ai["stuck_recovery_hint"] = "reverse_turn_scan_open_side_then_retry"
                changes.append({"line": row.get("_line"), "change": "added stuck recovery hint"})
            if "target" in new and new.get("target"):
                ai.setdefault("target_policy", "approach_carefully_with_line_of_sight_check")
            new["ai_learning"] = ai
        improved.append(new)
    out = save_jsonl(path, improved, "ai_improved")
    return {"output": str(out.relative_to(ROOT)), "rows": len(improved), "changes": changes[:200]}


def create_commit(message: str, files: Optional[List[str]] = None) -> Dict[str, Any]:
    commit_id = time.strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
    cdir = COMMITS_DIR / commit_id
    cdir.mkdir(parents=True, exist_ok=True)
    selected = files or [str(p.relative_to(ROOT)) for p in IMPROVED_DIR.glob("*.jsonl")]
    copied = []
    for rel in selected:
        p = _safe_path(rel)
        dst = cdir / p.name
        dst.write_bytes(p.read_bytes())
        copied.append(str(dst.relative_to(ROOT)))
    manifest = {"commit_id": commit_id, "message": message, "created_at": int(time.time()), "files": copied}
    (cdir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def list_commits() -> List[Dict[str, Any]]:
    commits = []
    for m in sorted(COMMITS_DIR.glob("*/manifest.json"), reverse=True):
        try:
            commits.append(json.loads(m.read_text(encoding="utf-8")))
        except Exception:
            pass
    return commits


def list_agent_runs() -> List[Dict[str, Any]]:
    runs = []
    for p in sorted(AGENT_DIR.glob("agent_run_*.json"), reverse=True):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            runs.append({
                "run_id": d.get("run_id"),
                "source": d.get("source"),
                "created_at": d.get("created_at"),
                "status": d.get("status", "done"),
                "file": str(p.relative_to(ROOT)),
            })
        except Exception:
            pass
    return runs


def load_agent_run(run_id: str) -> Dict[str, Any]:
    p = AGENT_DIR / f"agent_run_{run_id}.json"
    if not p.exists():
        raise FileNotFoundError(run_id)
    return json.loads(p.read_text(encoding="utf-8"))


def _safe_path(path: str) -> Path:
    raw = Path(path)
    p = raw.resolve() if raw.is_absolute() else (ROOT / raw).resolve()
    if not str(p).startswith(str(ROOT.resolve())):
        raise ValueError("Unsafe path")
    if not p.exists():
        raise FileNotFoundError(path)
    return p


def _num(v: Any) -> Optional[float]:
    try:
        if v is None:
            return None
        return float(v)
    except Exception:
        return None


def _shorten_for_chat(text: str, max_len: int = 1400) -> str:
    text = str(text).strip()
    return text if len(text) <= max_len else text[:max_len] + "\n..."
