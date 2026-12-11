#!/usr/bin/env python3
"""Download verified CC0/PD/CC-BY/CC-BY-SA liturgical & Afro-Brazilian audio tracks."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "liturgical_open_audio_manifest.json"
DEFAULT_OUT = HERE.parents[1] / "data" / "music_liturgical_open"
REPO_ROOT = HERE.parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.security.paths import confine_path

USER_AGENT = "OmniMind-AudioCatalog/1.0 (https://github.com/fahbrain-omnimind/omni_worker; research)"

logger = logging.getLogger(__name__)


def download_file(url: str, dest: Path, max_retries: int = 4) -> tuple[int, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(max_retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        h = hashlib.sha256()
        n = 0
        tmp = dest.with_suffix(dest.suffix + ".part")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as f:
                while chunk := resp.read(65536):
                    f.write(chunk)
                    h.update(chunk)
                    n += len(chunk)
            tmp.replace(dest)
            return n, h.hexdigest()
        except urllib.error.HTTPError as e:
            tmp.unlink(missing_ok=True)
            if e.code == 429 and attempt + 1 < max_retries:
                wait = int(e.headers.get("Retry-After") or (10 * (2 ** attempt)))
                print(f"[429] {dest.name}: sleeping {wait}s...")
                time.sleep(wait)
                continue
            raise
    raise RuntimeError(f"Exhausted retries for {url}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--matrix", default="", help="Optional matrix prefix filter (e.g. afro_brazilian)")
    parser.add_argument("--max-mb", type=float, default=25.0, help="Skip files larger than this (MB); 0 = no limit")
    parser.add_argument("--delay", type=float, default=3.0, help="Polite delay between requests (seconds)")
    args = parser.parse_args()

    try:
        manifest = confine_path(args.manifest, default=DEFAULT_MANIFEST)
        out_dir = confine_path(args.out_dir, default=DEFAULT_OUT)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    data = json.loads(manifest.read_text(encoding="utf-8"))
    records = data.get("records", [])
    max_bytes = int(args.max_mb * 1024 * 1024) if args.max_mb > 0 else 0

    downloaded = skipped_size = skipped_exists = failed = 0
    for r in records:
        if args.matrix and not r["matrix"].startswith(args.matrix):
            continue
        size = int(r.get("size_bytes") or 0)
        if max_bytes and size > max_bytes:
            skipped_size += 1
            print(f"[SKIP >{args.max_mb}MB] {r['filename']} ({size / (1024*1024):.1f} MB)")
            continue
        dest = out_dir / r["matrix"] / r["submatrix"] / r["filename"]
        if dest.is_file() and dest.stat().st_size == size:
            skipped_exists += 1
            continue
        try:
            n, sha = download_file(r["url"], dest)
            downloaded += 1
            print(f"[OK] {dest.relative_to(out_dir)} ({n} B, sha256={sha[:12]})")
            time.sleep(args.delay)
        except (urllib.error.URLError, OSError) as e:
            failed += 1
            logger.warning("Download failed for %s: %s", r['filename'], e)
            print(f"[ERR] {r['filename']}: {e}")

    print(f"Summary: downloaded={downloaded} exists={skipped_exists} skipped_size={skipped_size} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
