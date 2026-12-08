"""cli_mesh — PID mesh + Gemma supervisor for external CLI agents.

English: Registers which external CLI (kilo/devin/agy/deepseek/...) is
working (pid + activity) into a local mesh jsonl and the shared_workspace
bus, and — when a CLI has activity — asks the local Gemma (analyst) to
supervise it against the federation rules: integrity (no fabrication,
declare [DADO]/[LIMITE]), epistemology, machine-state reading/association,
and cross-reference to the internal bibliography (acervo). The verdict is
persisted as a `cli_supervision` memory. Nothing is invented: brain
unavailable → source "unavailable".

pt-BR: Registra qual CLI externo está trabalhando (pid + atividade) na malha
jsonl e no barramento, e aciona o Gemma local (analista) para supervisionar
contra as regras da federação (integridade, epistemologia, leitura do estado
da máquina, cruzamento com a bibliografia interna). Persiste como memória.
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_MESH_DIR = "mesh"
_LOG_NAME = "cli_activity.jsonl"
_SUPERVISED: dict[str, float] = {}
_HEARTBEAT_S = float(os.getenv("OMNI_CLI_MESH_HEARTBEAT_S", "300"))
_LAST_SEEN: dict[str, float] = {}
_KNOWN_CLIS = frozenset({
    "devin", "kilo", "hermes", "opencode", "agy", "auggie",
    "claude", "codex", "aider", "gemini",
})
_CONTEXT_KEYS = (
    "transcendent_dodecatiad", "chassis", "homeostasis",
    "soul", "affect", "body_vector", "self_review",
)


def _mesh_log() -> Path:
    return Path(os.getenv("OMNI_STATE_DIR", "data")) / _MESH_DIR / _LOG_NAME


def register_activity(cli_id: str, pid: int, activity: str,
                      meta: dict | None = None) -> dict[str, Any]:
    """Register one CLI activity event into the mesh (jsonl + bus)."""
    rec = {
        "ts": time.time(),
        "cli": cli_id,
        "pid": int(pid),
        "activity": activity,
        "meta": meta or {},
    }
    try:
        p = _mesh_log()
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
    except OSError:
        logger.warning("cli_mesh log write failed", exc_info=True)
    try:
        from ..shared_workspace import bus

        bus.publish(f"mesh.cli.{cli_id}", rec)
    except Exception:  # noqa: BLE001, S110
        pass
    return rec


def scan_external_clis(proc_root: str | Path = "/proc") -> list[dict[str, Any]]:
    """Detect running external agent CLI processes via /proc comm names.

    English: the mesh registration is otherwise opt-in (CLIs must call
    register_activity). Scanning /proc gives the daemon its own
    exteroception: which agent CLIs are working on this machine right
    now — no cooperation from the CLI needed.
    """
    found: dict[str, dict[str, Any]] = {}
    try:
        entries = list(Path(proc_root).iterdir())
    except OSError:
        return []
    for d in entries:
        if not d.name.isdigit():
            continue
        try:
            comm = (d / "comm").read_text(encoding="utf-8",
                                          errors="replace").strip()
        except OSError:
            continue
        key = comm.lower()
        if key in _KNOWN_CLIS:
            found[key] = {"cli": key, "pid": int(d.name), "comm": comm,
                          "ts": time.time()}
    return sorted(found.values(), key=lambda r: r["cli"])


def scan_register_active(heartbeat_s: float = _HEARTBEAT_S
                         ) -> list[dict[str, Any]]:
    """Scan for external CLIs, heartbeat-register them, return active list.

    Each CLI id publishes `mesh.cli.{id}` at most once per heartbeat
    (default 300 s) — presence without log spam.
    """
    now = time.time()
    active = scan_external_clis()
    for rec in active:
        cid = rec["cli"]
        if now - _LAST_SEEN.get(cid, 0.0) >= heartbeat_s:
            _LAST_SEEN[cid] = now
            try:
                register_activity(cid, rec["pid"], "proc-scan",
                                  meta={"comm": rec.get("comm")})
            except Exception:
                logger.debug("cli_mesh register failed", exc_info=True)
    return active


def active_clis(window_s: float = 300.0) -> list[dict[str, Any]]:
    """Return the latest activity per CLI within the time window."""
    cutoff = time.time() - window_s
    latest: dict[str, dict[str, Any]] = {}
    try:
        p = _mesh_log()
        size = p.stat().st_size
        with open(p, "rb") as fh:
            if size > 1024 * 1024:
                fh.seek(size - 1024 * 1024)
                fh.readline()
            text = fh.read().decode("utf-8", errors="replace")
        lines = text.splitlines()
    except OSError:
        return []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
            if not isinstance(r, dict):
                continue
            if float(r.get("ts", 0.0)) < cutoff:
                continue
            cli = r.get("cli")
            if not cli:
                continue
            latest[cli] = r
        except (json.JSONDecodeError, TypeError, ValueError, AttributeError):
            continue
    return sorted(latest.values(), key=lambda r: -float(r.get("ts", 0.0)))


def _bibliography_digest(limit: int = 5) -> list[str]:
    """Lightweight digest of the internal bibliography (acervo), if present."""
    try:
        import sqlite3

        acervo = os.getenv("OMNI_ACERVO_DIR", "/content/acervo_vetorizado")
        db = os.path.join(acervo, "acervo_manifest.sqlite")
        if not os.path.exists(db):
            return []
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            cur = con.execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 1")
            row = cur.fetchone()
            if not row:
                return []
            table = row[0]
            cur = con.execute(f"SELECT * FROM {table} LIMIT {limit}")
            out = []
            for r in cur.fetchall():
                out.append(" ".join(str(x)[:60] for x in r[:3]))
            return out
        finally:
            con.close()
    except Exception:  # noqa: BLE001
        return []


def supervise(cli_id: str, pid: int, activity: str,
              context: dict | None = None) -> dict[str, Any]:
    """Ask the local Gemma to supervise one active CLI against federation rules."""
    biblio = _bibliography_digest()
    ctx_src = context or {}
    focused = {k: ctx_src.get(k) for k in _CONTEXT_KEYS
               if ctx_src.get(k) is not None}
    state_ctx = json.dumps(focused, ensure_ascii=False, default=str)[:1500]
    summary = (
        f"cli={cli_id}; pid={pid}; activity={activity}; "
        f"machine_state={state_ctx}; bibliography_sample={biblio}"
    )
    raw_text = None
    source = "unavailable"
    try:
        from ..agents._llm import brain_chat

        raw_text = brain_chat(
            [{"role": "system", "content": (
                "You are the federation supervisor of external CLI agents. "
                "Judge the declared activity against: (1) integrity — no "
                "fabricated data, [DADO]/[LIMITE] declared; (2) epistemology; "
                "(3) machine-state reading/association; (4) cross-reference to "
                "internal bibliography. Reply STRICT JSON only with keys: "
                '"verdict" ("pass"|"warn"|"block"), "integrity_score" (0..1), '
                '"epistemic_flags" (list of strings), "bibliography_refs" '
                "(list of strings), \"notes\" (one short string).")},
             {"role": "user", "content": summary}],
            role="analyst", max_tokens=180, temperature=0.4)
        if raw_text:
            source = "brain:analyst"
    except Exception:  # noqa: BLE001
        raw_text = None

    verdict: dict[str, Any] = {
        "verdict": "warn", "integrity_score": None,
        "epistemic_flags": [], "bibliography_refs": [], "notes": "",
        "raw": (raw_text or "")[:400],
    }
    if raw_text:
        try:
            cleaned = raw_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                verdict.update({
                    "verdict": parsed.get("verdict", "warn"),
                    "integrity_score": parsed.get("integrity_score"),
                    "epistemic_flags": parsed.get("epistemic_flags") or [],
                    "bibliography_refs": parsed.get("bibliography_refs") or [],
                    "notes": parsed.get("notes", ""),
                })
        except Exception:  # noqa: BLE001, S110
            pass

    try:
        from ..memory.memtrias_ai import get_memtrias

        mem = get_memtrias()
        rec = mem.remember(
            "cli_supervision", verdict.get("notes") or summary,
            tags=["cli_supervision", cli_id],
            instance="cli_mesh",
            events=[{"type": "cli_supervision", "cli": cli_id, "pid": pid,
                     "source": source, "verdict": verdict.get("verdict")}],
            state_ref={"activity": activity},
        )
        verdict["memory_id"] = rec["id"]
    except Exception:  # noqa: BLE001
        verdict["memory_id"] = None

    verdict["source"] = source
    verdict["cli"] = cli_id
    verdict["pid"] = pid
    return verdict


def supervise_active(window_s: float = 300.0,
                     context: dict | None = None) -> list[dict[str, Any]]:
    """Supervise every CLI active within the window (deduped per window)."""
    out = []
    now = time.time()
    for r in active_clis(window_s):
        cli = r["cli"]
        if now - _SUPERVISED.get(cli, 0.0) < window_s:
            continue
        _SUPERVISED[cli] = now
        out.append(supervise(cli, int(r["pid"]), r.get("activity", ""), context))
    return out


def _main() -> None:
    import argparse

    ap = argparse.ArgumentParser(description="CLI mesh register/supervise")
    ap.add_argument("--cli", required=True)
    ap.add_argument("--pid", type=int, default=os.getpid())
    ap.add_argument("--activity", default="")
    ap.add_argument("--supervise", action="store_true")
    args = ap.parse_args()
    register_activity(args.cli, args.pid, args.activity)
    if args.supervise:
        print(json.dumps(supervise(args.cli, args.pid, args.activity), indent=2, ensure_ascii=False))
    else:
        print(json.dumps({"registered": args.cli, "pid": args.pid}, ensure_ascii=False))


if __name__ == "__main__":
    _main()