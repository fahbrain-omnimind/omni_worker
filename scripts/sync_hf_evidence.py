#!/usr/bin/env python3
"""Sync sanitized omni_worker evidence artifacts to a public Hugging Face dataset.

Reuses secret patterns from ``scripts/guard_sanitize.py`` (provider prefixes,
named assignments incl. HMAC/private/legacy, and encoded values), checkpoints
SQLite ledgers cleanly via ``sqlite3.Connection.backup``, redacts local absolute
paths, writes ``SANITIZE_REPORT.json`` + ``manifest.json`` + ``releases/<tag>/``,
and uploads + tags the release via ``huggingface_hub.HfApi`` (unless ``--dry-run``).
Any pattern hit aborts the sync instead of publishing the unmatched text.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import guard_sanitize

from omni_coworker.security.paths import confine_path, open_readonly_sqlite, runtime_dir

DEFAULT_STAGE_DIR = runtime_dir("hf_evidence_stage")

TEXT_EXTS = {".md", ".json", ".jsonl", ".py", ".txt", ".yaml", ".yml"}
ALLOWED_EXTS = {".npz", ".sqlite", ".json", ".jsonl", ".md", ".py"}

PATH_REDACTIONS = [
    (re.compile(r"/content/omni_worker/"), ""),
    (re.compile(r"/root/\.cache/huggingface/"), "<hf_cache>/"),
    (re.compile(r"/root/\.local/share/"), "<xdg_data>/"),
    (re.compile(r"/home/[^/\s]+/projects/"), "<host_projects>/"),
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _sanitize_text(raw: str) -> tuple[str, list[str]]:
    hits = [pat.pattern for pat in guard_sanitize.PATTERNS if pat.search(raw)]
    if hits:
        return raw, hits
    out = raw
    for pat, repl in PATH_REDACTIONS:
        out = pat.sub(repl, out)
    return out, []


def _collect_sources() -> list[tuple[Path, str]]:
    """Return list of (abs_src_path, rel_target_path_in_dataset)."""
    items: list[tuple[Path, str]] = []
    ret = ROOT / "staging" / "retomada_20261202"
    v4 = ROOT / "data" / "music_experiment_afro_real_v4"

    # 1. Music v4 (Afro + Satie + Bach + F0 balanced n=80)
    for fname in ("official_v3_report.md", "official_v3_summary.json", "f0_balance_75.json", "thinking_trace.jsonl"):
        p = v4 / fname
        if p.is_file():
            items.append((p, f"data/batteries/music_experiment_afro_real_v4/{fname}"))
    if (v4 / "npz").is_dir():
        for p in sorted((v4 / "npz").glob("*.npz")):
            items.append((p, f"data/batteries/music_experiment_afro_real_v4/npz/{p.name}"))

    # 2. Music smoke 10x summaries
    smoke_dir = ret / "music_smoke_10x"
    if smoke_dir.is_dir():
        for p in sorted(smoke_dir.glob("rep_*/smoke_summary.json")):
            rep_name = p.parent.name
            items.append((p, f"data/batteries/music_smoke_10x/{rep_name}/smoke_summary.json"))

    # 3. Akita hard_canary artifacts
    for fname in (
        "akita_hard_canary_26b_upstream.json",
        "akita_hard_canary_26b_with_afro_music.json",
        "run_akita_hard_canary_nobwrap.py",
    ):
        p = ret / fname
        if p.is_file():
            items.append((p, f"data/batteries/akita_hard_canary/{fname}"))

    # 4. SQLite ledgers (checkpointed cleanly via sqlite3.backup)
    for src, tgt in (
        (ROOT / "scripts" / "gemma4_diag_battery" / "diag_battery.sqlite", "data/ledgers/diag_battery.sqlite"),
        (ROOT / "scripts" / "coding_battery" / "coding_battery.sqlite", "data/ledgers/coding_battery.sqlite"),
    ):
        if src.is_file():
            items.append((src, tgt))

    # 5. Audit & benchmark reports
    for p in sorted(ret.glob("*.md")):
        items.append((p, f"data/reports/{p.name}"))
    for p in sorted(ret.glob("bench_*.json")):
        items.append((p, f"data/reports/{p.name}"))

    # 6. Governance / AGENTS.md + Working Paper reference
    if (ROOT / "AGENTS.md").is_file():
        items.append((ROOT / "AGENTS.md", "provenance/AGENTS.md"))
    wp = Path("/content/Computacao_Psicanalitica_v3.1.md")
    if wp.is_file():
        items.append((wp, "docs/working_paper/Computacao_Psicanalitica_v3.1.md"))

    return items


def _stage_tree(stage_dir: Path, repo_id: str, tag: str) -> dict[str, Any]:
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)
    if stage_dir.resolve() == DEFAULT_STAGE_DIR:
        try:
            stage_dir.chmod(0o700)
        except OSError:
            pass

    sources = _collect_sources()
    records: list[dict[str, Any]] = []
    scan_failures: list[str] = []

    for src, rel_tgt in sources:
        if src.suffix.lower() not in ALLOWED_EXTS:
            continue
        dst = stage_dir / rel_tgt
        dst.parent.mkdir(parents=True, exist_ok=True)

        if src.suffix.lower() in TEXT_EXTS:
            raw = src.read_text(encoding="utf-8", errors="replace")
            sanitized, hits = _sanitize_text(raw)
            if hits:
                scan_failures.append(rel_tgt)
                records.append({"target": rel_tgt, "status": "scan_failed", "hits": hits})
                continue
            dst.write_text(sanitized, encoding="utf-8")
        elif src.suffix.lower() == ".sqlite":
            with open_readonly_sqlite(src) as s_conn, sqlite3.connect(dst) as d_conn:
                s_conn.backup(d_conn)
        else:
            shutil.copy2(src, dst)

        records.append({
            "target": rel_tgt,
            "status": "included",
            "sha256": _sha256(dst),
            "size_bytes": dst.stat().st_size,
        })

    if scan_failures:
        raise RuntimeError(f"Secret scan failed on {len(scan_failures)} files: {scan_failures}")

    now = datetime.now(UTC).isoformat()
    git_sha = os.popen("git -C " + str(ROOT) + " rev-parse --short HEAD").read().strip() or "unknown"

    sanitize_report = {
        "generated_at": now,
        "repo_id": repo_id,
        "tag": tag,
        "source_git_sha": git_sha,
        "included_count": len(records),
        "scan_failed_count": 0,
        "files": records,
    }
    (stage_dir / "SANITIZE_REPORT.json").write_text(json.dumps(sanitize_report, indent=2), encoding="utf-8")

    rel_dir = stage_dir / "releases" / tag
    rel_dir.mkdir(parents=True, exist_ok=True)
    rel_manifest = {
        "tag": tag,
        "created_at": now,
        "source_git_sha": git_sha,
        "included_count": len(records),
        "total_bytes": sum(r["size_bytes"] for r in records),
    }
    (rel_dir / "manifest.json").write_text(json.dumps(rel_manifest, indent=2), encoding="utf-8")
    (stage_dir / "releases" / "latest.json").write_text(
        json.dumps({"latest_tag": tag, "updated_at": now}, indent=2), encoding="utf-8"
    )
    (stage_dir / "manifest.json").write_text(json.dumps(rel_manifest, indent=2), encoding="utf-8")
    (stage_dir / ".gitattributes").write_text("*.npz filter=lfs diff=lfs merge=lfs -text\n*.sqlite filter=lfs diff=lfs merge=lfs -text\n", encoding="utf-8")
    (stage_dir / "README.md").write_text(
        "---\n"
        "license: cc-by-nc-nd-4.0\n"
        "language:\n"
        "- pt\n"
        "- en\n"
        "pretty_name: OmniWorker Public Evidence\n"
        "size_categories:\n"
        "- 1K<n<10K\n"
        "task_categories:\n"
        "- other\n"
        "tags:\n"
        "- mechanistic-interpretability\n"
        "- gemma-4\n"
        "- matrix-product-states\n"
        "- computational-psychoanalysis\n"
        "- neuro-symbolic\n"
        "---\n\n"
        f"# OmniWorker Public Evidence (`{repo_id}`)\n\n"
        f"Sanitized experimental artifacts (`.npz`, `.sqlite`, `.json`, `.md`) mirrored from `omni_worker` (`{git_sha}`).\n\n"
        f"- **Latest release tag:** `{tag}` (`{now}`)\n"
        f"- **Files included:** `{len(records)}` (`{rel_manifest['total_bytes'] / (1024*1024):.2f} MiB`)\n"
        "- **Working & Inspirational Paper:** `docs/working_paper/Computacao_Psicanalitica_v3.1.md` + `data/reports/ADENDO_GEMMA4_20261202.md`\n"
        "- **Integrity & provenance:** see `SANITIZE_REPORT.json`, `manifest.json`, and `provenance/AGENTS.md`.\n",
        encoding="utf-8",
    )
    return rel_manifest


def _publish(stage_dir: Path, repo_id: str, tag: str, manifest: dict) -> None:
    from huggingface_hub import HfApi

    api = HfApi()
    who = api.whoami().get("name")
    print(f"Authenticated as: {who}")
    api.create_repo(repo_id=repo_id, repo_type="dataset", private=False, exist_ok=True)
    api.upload_folder(
        folder_path=str(stage_dir),
        repo_id=repo_id,
        repo_type="dataset",
        commit_message=f"release({tag}): sanitized omni_worker evidence ({manifest['source_git_sha']})",
    )
    api.create_tag(repo_id=repo_id, tag=tag, repo_type="dataset", exist_ok=True)
    print(f"PUBLISHED https://huggingface.co/datasets/{repo_id} @ {tag}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync sanitized evidence artifacts to Hugging Face Dataset")
    ap.add_argument("--repo-id", default="fabricioslv/omni-worker-evidence")
    ap.add_argument("--tag", default="v0.1.0")
    ap.add_argument("--stage-dir", default=DEFAULT_STAGE_DIR)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    try:
        stage_dir = confine_path(args.stage_dir, default=DEFAULT_STAGE_DIR)
    except ValueError as exc:
        print(f"[sync_hf_evidence] FALHA: {exc}", file=sys.stderr)
        return 2

    manifest = _stage_tree(stage_dir, args.repo_id, args.tag)
    print(json.dumps({"stage_dir": str(stage_dir), **manifest}, indent=2))

    if args.dry_run:
        print("DRY-RUN complete (no upload).")
        return 0

    try:
        _publish(stage_dir, args.repo_id, args.tag, manifest)
    except Exception as exc:  # noqa: BLE001
        print(f"[sync_hf_evidence] FALHA no publish: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
