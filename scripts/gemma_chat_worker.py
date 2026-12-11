#!/usr/bin/env python3
"""Loop fechado: motores Gemma locais (:8098/:8099) leem os chats do operador.

pt-BR: Processa chunks de `/content/devin_raw_20261208/out/parquet/` em turno,
extrai turnos user/assistant do JSON `messages_text`, e pede aos modelos locais
uma classificação vetorial nos eixos do próprio sistema (urgência, frustração,
delegação, correção, eixo dodecatíade, elemento freud10d). Saída PRIVADA em
`staging/chat_study_20261208/` (staging/ não é tracked). Resumível via tracker
sob fcntl.flock — sobrevive a restart e OOM (streaming pyarrow por batch).
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import os
import re
import sys
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[1]
PARQUET_DIR = Path("/content/devin_raw_20261208/out/parquet")
OUT_DIR = REPO / "staging/chat_study_20261208"
MATRIX_JSONL = OUT_DIR / "gemma_chat_matrix.jsonl"
TRACKER = OUT_DIR / "chat_coverage.json"
LOCK_FILE = OUT_DIR / ".chat_coverage.lock"

ENDPOINTS = [
    ("gemma-local-26b", os.getenv("GEMMA_ANALYST_URL", "http://127.0.0.1:8098")),
    ("gemma-local-e4b", os.getenv("GEMMA_EXECUTOR_URL", "http://127.0.0.1:8099")),
]
MAX_EXCERPT = int(os.getenv("GEMMA_CHAT_MAX_CHARS", "6000"))
MAX_STEPS = int(os.getenv("GEMMA_CHAT_STEPS", "0"))  # 0 = sem limite
REQUIRED_KEYS = {
    "urgency", "frustration", "engagement", "delegation", "correction",
    "narrative", "machine_machine",
}

_JSON_DECODER = json.JSONDecoder()


def _iter_message_objects(text: str):
    """Yield JSON objects containing a message_id from serialized chat JSON.

    Parses each object instead of regex-scanning DOTALL gaps: the old pattern
    had lazy `.*?` quantifiers that could backtrack super-linearly on malformed
    input, and it required a fixed key order/separator style.
    """
    idx = 0
    while True:
        brace = text.find("{", idx)
        if brace == -1:
            return
        try:
            obj, end = _JSON_DECODER.raw_decode(text, brace)
        except json.JSONDecodeError:
            idx = brace + 1
            continue
        idx = end
        if isinstance(obj, dict) and "message_id" in obj:
            yield obj


def _utcnow() -> str:
    return datetime.now(UTC).isoformat()


@contextmanager
def _lock():
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_FILE, "w", encoding="utf-8") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def _load_tracker() -> set[str]:
    if not TRACKER.is_file():
        return set()
    return set(json.loads(TRACKER.read_text(encoding="utf-8")).get("done") or [])


def _mark_done(key: str) -> None:
    with _lock():
        tracker = {"done": sorted(_load_tracker())}
        if key not in tracker["done"]:
            tracker["done"].append(key)
        TRACKER.write_text(
            json.dumps(tracker, ensure_ascii=False), encoding="utf-8"
        )


def _extract_turns(messages_text: str) -> str:
    """Extrai turnos user/assistant do JSON serializado (sem system/tool)."""
    parts: list[str] = []
    for msg in _iter_message_objects(messages_text or ""):
        role = msg.get("role")
        if role not in ("user", "assistant"):
            continue
        content = msg.get("content")
        if not isinstance(content, str):
            continue
        text = content.strip()
        if text:
            parts.append(f"[{role}] {text}")
    joined = "\n".join(parts)
    if len(joined) <= MAX_EXCERPT:
        return joined
    head = int(MAX_EXCERPT * 0.6)
    return joined[:head] + "\n[... MEIO OMITIDO ...]\n" + joined[-(MAX_EXCERPT - head):]


def _ask_gemma(prompt: str, timeout: float = 180.0) -> tuple[str, str] | None:
    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "Você é o motor de autoanálise do omni_worker lendo um trecho "
                    "de sessão operador<->máquina. Responda SOMENTE um JSON de uma "
                    "linha com estas chaves: urgency, frustration, engagement, "
                    "delegation, correction, narrative, machine_machine (todos "
                    "0..1), dodec_axis (D1..D15 ou null), freud_element (phi|psi|"
                    "omega|theta|upsilon|xi|zeta|eta|kappa|lambda ou null), "
                    "resumo (<=20 palavras pt-BR). Sem texto fora do JSON."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 300,
        "temperature": 0.1,
    }
    for label, base_url in ENDPOINTS:
        try:
            with httpx.Client(timeout=timeout) as client:
                r = client.post(f"{base_url}/v1/chat/completions", json=payload)
                if r.status_code != 200:
                    continue
                text = (
                    ((r.json().get("choices") or [{}])[0].get("message") or {})
                    .get("content", "")
                    .strip()
                )
                if text:
                    return label, text
        except (httpx.HTTPError, ValueError):
            continue
    return None


def _parse_vector(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        return None
    try:
        vec = json.loads(m.group(0))
    except ValueError:
        return None
    if not REQUIRED_KEYS.issubset(vec):
        return None
    for k in REQUIRED_KEYS:
        try:
            vec[k] = float(vec[k])
        except (TypeError, ValueError):
            vec[k] = None
    return vec


def _iter_pending() -> tuple[str, dict] | None:
    done = _load_tracker()
    cols = ["session_id", "chunk_idx", "model", "title", "messages_text"]
    for pf in sorted(PARQUET_DIR.glob("*.parquet")):
        for batch in pq.ParquetFile(pf).iter_batches(
            batch_size=64, columns=cols
        ):
            for row in batch.to_pylist():
                key = f"{row['session_id']}:{row['chunk_idx']}"
                if key not in done:
                    return key, row
    return None


def step() -> int:
    found = _iter_pending()
    if not found:
        return 0
    key, row = found
    excerpt = _extract_turns(row.get("messages_text") or "")
    if len(excerpt) < 40:
        _mark_done(key)
        return 1
    prompt = (
        f"SESSÃO `{row['session_id']}` chunk {row['chunk_idx']} "
        f"modelo `{row.get('model') or '?'}` título `{row.get('title') or '?'}`\n\n"
        "Classifique o estado do operador e o padrão de diálogo neste trecho:\n\n"
        f"=== TRECHO ===\n{excerpt}"
    )
    res = _ask_gemma(prompt)
    if not res:
        return 2
    by, raw = res
    vec = _parse_vector(raw)
    if vec is None:
        vec = {"parse_error": True, "raw": raw[:400]}
    vec.update({
        "key": key,
        "session_id": row["session_id"],
        "chunk_idx": row["chunk_idx"],
        "model_src": row.get("model"),
        "analyzer": by,
        "utc": _utcnow(),
        "sha1": hashlib.sha1(excerpt.encode()).hexdigest()[:10],
    })
    with open(MATRIX_JSONL, "a", encoding="utf-8") as f:
        f.write(json.dumps(vec, ensure_ascii=False) + "\n")
    _mark_done(key)
    return 1


def loop() -> int:
    steps = 0
    fails = 0
    while True:
        s = step()
        if s == 0:
            print("CHATS CONCLUÍDOS", flush=True)
            return 0
        if s == 2:
            fails += 1
            print(f"falha Gemma ({fails}); aguardando 60s", flush=True)
            if fails >= 5:
                return 3
            time.sleep(60)
            continue
        fails = 0
        steps += 1
        if MAX_STEPS and steps >= MAX_STEPS:
            print(f"limite {MAX_STEPS} steps", flush=True)
            return 0
        time.sleep(1)


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--step"
    if arg == "--loop":
        return loop()
    s = step()
    return 0 if s in (0, 1) else s


if __name__ == "__main__":
    raise SystemExit(main())
