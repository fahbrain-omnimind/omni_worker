#!/usr/bin/env python3
"""Query the worker's dual code index (fast 384D + precision 768D).

Usage:
  python scripts/code_index_search.py "onde o host_state conta OOM" -k 5
  python scripts/code_index_search.py "swap scheduler evict" --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.store.code_index import index_dir, search


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("-k", "--top-k", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--index-dir", default=None)
    args = ap.parse_args()

    hits = search(args.query, args.index_dir or index_dir(), k=args.top_k)
    if args.json:
        print(json.dumps(hits, indent=2, ensure_ascii=False))
        return 0
    if not hits:
        print("NÃO LOCALIZADO: índice vazio ou inexistente", file=sys.stderr)
        return 1
    for i, h in enumerate(hits, 1):
        print(f"{i}. [{h['kind']}] {h['path']}::{h['name']} "
              f"score={h.get('score')} rrf={h.get('rrf')}")
        print(f"   {h['text'][:220].replace(chr(10), ' ')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())