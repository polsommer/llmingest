#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import requests


def main() -> int:
    ap = argparse.ArgumentParser(description="Upload SWG+ AI jsonl/log files to the remote ingestion server.")
    ap.add_argument("file", help="Path to .jsonl/.log/.txt/.json file")
    ap.add_argument("--server", required=True, help="Example: http://192.168.88.6:8090")
    ap.add_argument("--token", required=True, help="UPLOAD_TOKEN from server")
    ap.add_argument("--client-id", default="swg-client", help="Client/player/machine identifier")
    ap.add_argument("--no-auto-ingest", action="store_true", help="Upload only; do not ingest automatically")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"File not found: {path}", file=sys.stderr)
        return 2

    url = args.server.rstrip("/") + "/upload"
    headers = {"Authorization": f"Bearer {args.token}"}
    data = {"client_id": args.client_id, "auto_ingest": "0" if args.no_auto_ingest else "1"}

    with path.open("rb") as f:
        files = {"file": (path.name, f, "application/octet-stream")}
        r = requests.post(url, headers=headers, data=data, files=files, timeout=120)

    try:
        payload = r.json()
    except Exception:
        payload = {"text": r.text}

    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0 if r.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
