from __future__ import annotations
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from .memory import add_records
from .stats import summarize

def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    items = []
    bad = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line_no, line in enumerate(f, start=1):
            raw = line.strip()
            if not raw:
                continue
            try:
                rec = json.loads(raw)
                if not isinstance(rec, dict):
                    raise ValueError("Line is not a JSON object")
                items.append({"line_no": line_no, "raw": raw, "record": rec})
            except Exception as e:
                bad.append({"line_no": line_no, "error": str(e), "raw": raw[:200]})
    if bad:
        raise RuntimeError(f"Invalid JSONL lines found: {bad[:5]}")
    return items

def ingest(path: str) -> Dict[str, Any]:
    p = Path(path).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(str(p))
    items = load_jsonl(p)
    added = add_records(p.name, items)
    summary = summarize([x["record"] for x in items])
    return {"file": str(p), "records_loaded": len(items), "records_indexed": added, "summary": summary}

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python -m app.ingest_jsonl /path/to/file.jsonl")
        raise SystemExit(2)
    result = ingest(sys.argv[1])
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
