#!/usr/bin/env python3
"""Worker local Gemma (:8098 / :8099) para síntese do corpus .pdf.txt.

pt-BR: Lê arquivos pendentes em `corpus` do `review_coverage.json` usando os
servidores Gemma locais da VM (sem gastar cota externa), gera fichas estruturadas
em `data/runtime/corpus_cards/`, atualiza o tracker sob lock (`fcntl.flock`)
e anexa sínteses compactas em `data/runtime/ACERVO_SYNTHESIS_2026-12-06.md`.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import httpx

REPO = Path(__file__).resolve().parents[1]
RUNTIME = REPO / "data" / "runtime"
TRACKER = RUNTIME / "review_coverage.json"
LOCK_FILE = RUNTIME / ".coverage.lock"
CARDS_DIR = RUNTIME / "corpus_cards"
ACERVO = RUNTIME / "ACERVO_SYNTHESIS_2026-12-06.md"

ENDPOINTS = [
    ("gemma-local-26b", os.getenv("GEMMA_ANALYST_URL", "http://127.0.0.1:8098")),
    ("gemma-local-e4b", os.getenv("GEMMA_EXECUTOR_URL", "http://127.0.0.1:8099")),
]
DEADLINE = os.getenv("REVIEW_DEADLINE_UTC", "2026-12-06T22:30:00+00:00")
MAX_CHARS = int(os.getenv("GEMMA_CORPUS_MAX_CHARS", "12000"))
COMMIT_EVERY = int(os.getenv("GEMMA_COMMIT_EVERY", "10"))


def _utcnow() -> str:
    return datetime.now(UTC).isoformat()


@contextmanager
def _coverage_lock():
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_FILE, "w", encoding="utf-8") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def _slug(path_str: str) -> str:
    stem = re.sub(r"[^a-zA-Z0-9._-]+", "_", Path(path_str).stem)[:64].strip("_")
    h = hashlib.sha1(path_str.encode("utf-8")).hexdigest()[:8]
    return f"{stem}_{h}"


def _sample_text(path: Path, max_chars: int = MAX_CHARS) -> str:
    txt = path.read_text(encoding="utf-8", errors="replace").strip()
    if len(txt) <= max_chars:
        return txt
    head = int(max_chars * 0.6)
    tail = max_chars - head
    return (
        txt[:head]
        + "\n\n[... TRECHO INTERMEDIÁRIO OMITIDO ...]\n\n"
        + txt[-tail:]
    )


def _ask_gemma(prompt: str, timeout: float = 180.0) -> tuple[str, str] | None:
    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "Você é um pesquisador sintetizando literatura científica para o "
                    "sistema omni_worker. Responda em português (pt-BR), markdown "
                    "conciso (máx 35 linhas), marcando [DADO] e [INTERPRETAÇÃO]. "
                    "Não invente equações nem citações ausentes."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 900,
        "temperature": 0.2,
    }
    for label, base_url in ENDPOINTS:
        try:
            with httpx.Client(timeout=timeout) as client:
                r = client.post(f"{base_url}/v1/chat/completions", json=payload)
                if r.status_code != 200:
                    continue
                data = r.json()
                text = (
                    ((data.get("choices") or [{}])[0].get("message") or {})
                    .get("content", "")
                    .strip()
                )
                if len(text) >= 80:
                    return label, text
        except (httpx.HTTPError, ValueError):
            continue
    return None


def _next_pending_corpus() -> str | None:
    if not TRACKER.is_file():
        return None
    with _coverage_lock():
        tracker = json.loads(TRACKER.read_text(encoding="utf-8"))
        for p, meta in (tracker.get("corpus") or {}).items():
            if meta.get("status") == "pending" and Path(p).is_file():
                return p
    return None


def _mark_corpus_reviewed(path_str: str, by: str, card_rel: str) -> None:
    with _coverage_lock():
        tracker = json.loads(TRACKER.read_text(encoding="utf-8"))
        now = _utcnow()
        tracker.setdefault("corpus", {})[path_str] = {
            "status": "reviewed",
            "by": by,
            "utc": now,
            "card": card_rel,
        }
        tracker["updated_utc"] = now
        TRACKER.write_text(json.dumps(tracker, indent=1, ensure_ascii=False),
                           encoding="utf-8")


def _git_sync(count: int) -> None:
    try:
        subprocess.run(["git", "add", "data/runtime"], cwd=str(REPO),
                       capture_output=True, timeout=60, check=False)
        staged = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=str(REPO), capture_output=True, text=True, timeout=60, check=False,
        ).stdout.strip()
        if not staged:
            return
        subprocess.run(
            ["git", "commit", "-m",
             f"docs(corpus): +{count} fichas sintetizadas via Gemma local"],
            cwd=str(REPO), capture_output=True, timeout=60, check=False)
        subprocess.run(["git", "push", "origin", "master"], cwd=str(REPO),
                       capture_output=True, timeout=120, check=False)
        subprocess.run(["git", "push", "gitlab", "master"], cwd=str(REPO),
                       capture_output=True, timeout=120, check=False)
    except (subprocess.SubprocessError, OSError) as exc:
        print(f"git sync falhou (continua local): {exc}", flush=True)


def step() -> int:
    target = _next_pending_corpus()
    if not target:
        return 0
    excerpt = _sample_text(Path(target))
    prompt = (
        f"ARQUIVO: `{target}`\n\n"
        "Extraia em até 35 linhas:\n"
        "1. **Tema & Tese** (`[DADO]`)\n"
        "2. **Conceitos/Equações/Métricas-chave** (`[DADO]`)\n"
        "3. **Aplicação ao `omni_worker`** (`[INTERPRETAÇÃO]`): como conecta com "
        "`affect 28D`, `homeostase (host != gpu_state)`, `vagus`, `metaestabilidade`, "
        "`desire/refusal` ou `kernel.self_review`.\n\n"
        f"=== TRECHO ===\n{excerpt}"
    )
    res = _ask_gemma(prompt)
    if not res:
        return 2
    by, card_body = res
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    card_path = CARDS_DIR / f"{_slug(target)}.md"
    card_path.write_text(
        f"# Ficha Corpus — `{Path(target).name}`\n\n"
        f"- **fonte:** `{target}`\n"
        f"- **modelo:** `{by}`\n"
        f"- **utc:** `{_utcnow()}`\n\n"
        + card_body + "\n",
        encoding="utf-8",
    )
    card_rel = str(card_path.relative_to(REPO))
    _mark_corpus_reviewed(target, by, card_rel)
    summary_lines = "\n".join(card_body.splitlines()[:10])
    with open(ACERVO, "a", encoding="utf-8") as f:
        f.write(
            f"\n\n### Corpus Card — `{Path(target).name}` ({by})\n"
            f"- ficha: `{card_rel}`\n\n{summary_lines}\n"
        )
    return 1


def loop() -> int:
    deadline = datetime.fromisoformat(DEADLINE)
    done_since_commit = 0
    fails = 0
    while datetime.now(UTC) < deadline:
        s = step()
        if s == 0:
            if done_since_commit > 0:
                _git_sync(done_since_commit)
            print("CORPUS CONCLUÍDO", flush=True)
            return 0
        if s == 2:
            fails += 1
            print(f"falha Gemma local ({fails}); aguardando 60s", flush=True)
            if fails >= 5:
                return 3
            time.sleep(60)
            continue
        fails = 0
        done_since_commit += 1
        if done_since_commit >= COMMIT_EVERY:
            _git_sync(done_since_commit)
            done_since_commit = 0
        time.sleep(2)
    if done_since_commit > 0:
        _git_sync(done_since_commit)
    return 4


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--step"
    if arg == "--loop":
        return loop()
    return step()


if __name__ == "__main__":
    raise SystemExit(main())
