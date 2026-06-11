from __future__ import annotations
import json
import sys
from pathlib import Path
from typing import Any, Dict

from .config import IMPROVED_DIR
from .ingest_jsonl import load_jsonl
from .stats import normalize_record, quality_and_rule, summarize

def improve_file(path: str, output: str | None = None) -> Dict[str, Any]:
    p = Path(path).expanduser().resolve()
    items = load_jsonl(p)

    IMPROVED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = Path(output).expanduser().resolve() if output else IMPROVED_DIR / f"{p.stem}.improved.jsonl"

    improved_count = 0
    with out_path.open("w", encoding="utf-8") as out:
        for item in items:
            rec = item["record"]
            if rec.get("event") == "human_behavior_sample":
                improved = normalize_record(rec)
                improved.update(quality_and_rule(improved))
                improved["ai_ingestion_version"] = "swg_ai_ingestion_v1"
                improved_count += 1
            else:
                improved = dict(rec)
                improved["ai_ingestion_version"] = "swg_ai_ingestion_v1"
            out.write(json.dumps(improved, ensure_ascii=False, separators=(",", ":")) + "\n")

    summary = summarize([x["record"] for x in items if x["record"].get("event") == "human_behavior_sample"])
    return {
        "input": str(p),
        "output": str(out_path),
        "records": len(items),
        "improved_behavior_records": improved_count,
        "summary": summary,
    }

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python -m app.improve_jsonl /path/to/file.jsonl [output.jsonl]")
        raise SystemExit(2)
    output = sys.argv[2] if len(sys.argv) > 2 else None
    print(json.dumps(improve_file(sys.argv[1], output), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
