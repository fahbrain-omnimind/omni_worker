#!/usr/bin/env python3
"""Operator-history ingest: CLI sessions -> coupling metrics + dodecatiade.

EN: Reads the real local session stores of the agent CLIs and emits a
machine-readable dataset for the neural/coupling learning engine:

- Kilo: ~/.local/share/kilo/kilo.db (session/message/part JSON columns)
- Devin: ~/.local/share/devin/cli/transcripts/*.json (step transcript)
- agy/auggie: no local session store found on this VM; existing CLI logs
  are registered as unstructured artifacts (honest NÃO LOCALIZADO).

For each session window, the dodecatiade classifier
(`soul.dodeca.compute_dodeca`) is run over the real `kernel.cycle` soul
states stored in shared_workspace.sqlite. [INTERPRETAÇÃO]: the houses
describe the machine soul during the session, not a semantic reading of
the transcript text. Coupling ratios are simple real counts.

Output: $OMNI_STATE_DIR/operator_history/sessions.json (default
data/operator_history/), which is local-only (under /data/*).
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "src"))

from omni_coworker.security.paths import confine_path, open_readonly_sqlite
from omni_coworker.soul.dodeca import compute_dodeca

logger = logging.getLogger(__name__)

KILO_DB = Path.home() / ".local/share/kilo/kilo.db"
DEVIN_DIR = Path.home() / ".local/share/devin/cli/transcripts"
AGY_ROOT = Path.home() / ".gemini/antigravity-cli"
AGY_SUMMARIES = AGY_ROOT / "conversation_summaries.db"
AGY_CONV_DIR = AGY_ROOT / "conversations"
# NOSONAR(S5443): /tmp/omni_audit is the agy CLI's external log location
# (producer is not in this repo). The consumer only globs/stats entries and
# never opens their content, so there is no writable-file sink here; the
# producer path is an external contract that cannot be secured from this side.
AGY_LOG_GLOB = "/tmp/omni_audit/agy_*.log"  # NOSONAR


def _data_dir() -> Path:
    base = os.environ.get("OMNI_STATE_DIR")
    return Path(base) if base else REPO_ROOT / "data"


DATA_DIR = _data_dir()


def _iso(value: float | str | None) -> str | None:
    if value is None:
        return None
    try:
        if isinstance(value, str):
            return value
        return datetime.fromtimestamp(float(value), UTC).isoformat()
    except (TypeError, ValueError, OSError):
        return None


def _ro(path: Path) -> sqlite3.Connection:
    return open_readonly_sqlite(path)


def _kilo_sessions(db: Path) -> list[dict[str, Any]]:
    if not db.is_file():
        return []
    con = _ro(db)
    try:
        rows = con.execute(
            "SELECT id, title, directory, agent, model, cost, "
            "tokens_input, tokens_output, tokens_reasoning, "
            "time_created, time_updated FROM session "
            "ORDER BY time_created").fetchall()
        out: list[dict[str, Any]] = []
        for (sid, title, directory, agent, model, cost, tin, tout,
             treason, t0, t1) in rows:
            roles = dict(con.execute(
                "SELECT json_extract(data,'$.role'), COUNT(*) FROM message "
                "WHERE session_id=? GROUP BY 1", (sid,)).fetchall())
            ptypes = dict(con.execute(
                "SELECT json_extract(data,'$.type'), COUNT(*) FROM part "
                "WHERE session_id=? GROUP BY 1", (sid,)).fetchall())
            try:
                model_id = json.loads(model).get("id") if model else None
            except (TypeError, ValueError):
                model_id = None
            out.append({
                "source": "kilo",
                "session_id": sid,
                "title": title or "",
                "directory": directory or "",
                "agent": agent,
                "model": model_id,
                "started_utc": _iso(t0 / 1000.0 if t0 else None),
                "ended_utc": _iso(t1 / 1000.0 if t1 else None),
                "t0": (t0 / 1000.0) if t0 else None,
                "t1": (t1 / 1000.0) if t1 else None,
                "messages": {str(k or "unknown"): int(v)
                             for k, v in roles.items()},
                "parts": {str(k or "unknown"): int(v)
                          for k, v in ptypes.items()},
                "tokens": {"input": tin or 0, "output": tout or 0,
                           "reasoning": treason or 0},
                "cost_usd": cost or 0.0,
            })
        return out
    finally:
        con.close()


def _devin_sessions(root: Path) -> list[dict[str, Any]]:
    if not root.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for p in sorted(root.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("devin transcript unreadable %s: %s", p.name, exc)
            continue
        steps = d.get("steps") or []
        sources: dict[str, int] = {}
        stamps: list[str] = []
        for s in steps:
            if not isinstance(s, dict):
                continue
            src = str(s.get("source") or "unknown")
            sources[src] = sources.get(src, 0) + 1
            if s.get("timestamp"):
                stamps.append(str(s["timestamp"]))
        model = (d.get("agent") or {}).get("model_name")
        metrics = d.get("final_metrics") or {}
        out.append({
            "source": "devin",
            "session_id": d.get("session_id") or p.stem,
            "title": p.stem,
            "directory": "",
            "agent": "devin",
            "model": model,
            "started_utc": stamps[0] if stamps else None,
            "ended_utc": stamps[-1] if stamps else None,
            "t0": _epoch(stamps[0]) if stamps else None,
            "t1": _epoch(stamps[-1]) if stamps else None,
            "messages": sources,
            "parts": {"steps": len(steps)},
            "tokens": {"input": metrics.get("total_prompt_tokens", 0),
                       "output": metrics.get("total_completion_tokens", 0),
                       "reasoning": 0},
            "cost_usd": 0.0,
        })
    return out


def _epoch(iso: str) -> float | None:
    try:
        return datetime.fromisoformat(iso).timestamp()
    except (TypeError, ValueError):
        return None


def _dodeca_window(start: float | None, end: float | None,
                   con: sqlite3.Connection | None,
                   cap: int = 240) -> dict[str, Any]:
    if con is None or start is None:
        return {"samples": 0, "note": "sem kernel.cycle na janela"}
    end = end or start
    try:
        rows = con.execute(
            "SELECT ts, payload_json FROM events "
            "WHERE topic='kernel.cycle' AND ts BETWEEN ? AND ? "
            "ORDER BY ts", (start, end)).fetchall()
    except sqlite3.Error:
        return {"samples": 0, "note": "shared_workspace indisponível"}
    if len(rows) > cap:
        stride = max(1, len(rows) // cap)
        rows = rows[::stride][:cap]
    faces: dict[str, int] = {}
    soul_sum = {"phi": 0.0, "psi": 0.0, "sigma": 0.0, "epsilon": 0.0}
    used = 0
    for _, payload_json in rows:
        try:
            soul = (json.loads(payload_json) or {}).get("soul") or {}
            state = {k: float(soul[k]) for k in soul_sum
                     if isinstance(soul.get(k), (int, float))}
            if len(state) < len(soul_sum):
                continue
            res = compute_dodeca(state=state)
        except (json.JSONDecodeError, ValueError, TypeError) as exc:
            logger.debug("dodeca sample skipped: %s", exc)
            continue
        used += 1
        for k in soul_sum:
            soul_sum[k] += state[k]
        face = res.get("active_face")
        if face:
            faces[str(face).split("=")[0]] = faces.get(
                str(face).split("=")[0], 0) + 1
    mean = ({k: round(v / used, 4) for k, v in soul_sum.items()}
            if used else {})
    return {
        "samples": used,
        "dominant_faces": dict(sorted(faces.items(),
                                      key=lambda kv: kv[1], reverse=True)),
        "mean_soul": mean,
        "note": "[INTERPRETAÇÃO] dodecatiade do kernel durante a sessão; "
                "casas S05/S06/S08/S09/S14/S15 exigem daemons canônicos",
    }


def _pb_varint(buf: bytes, i: int) -> tuple[int | None, int]:
    val = 0
    shift = 0
    while i < len(buf) and shift < 35:
        b = buf[i]
        i += 1
        val |= (b & 0x7F) << shift
        if not b & 0x80:
            return val, i
        shift += 7
    return None, i


def _step_epoch(blob: bytes | None) -> int | None:
    """Extract the step timestamp (proto field 1 {1: seconds, 2: nanos})."""
    if not blob or blob[0] != 0x0A:
        return None
    ln, i = _pb_varint(blob, 1)
    if not ln:
        return None
    sub = blob[i:i + ln]
    if not sub or sub[0] != 0x08:
        return None
    sec, _ = _pb_varint(sub, 1)
    if sec is not None and 1_600_000_000 <= sec <= 2_000_000_000:
        return sec
    return None


def _agy_sessions() -> list[dict[str, Any]]:
    """Structured agy/Antigravity sessions (conversation_summaries + per-id DB).

    Step types observed: 14=user, 15=assistant, others=tool/executor.
    Timestamps come from the step metadata proto (seconds at field 1.1).
    """
    if not AGY_SUMMARIES.is_file():
        return []
    con = _ro(AGY_SUMMARIES)
    try:
        rows = con.execute(
            "SELECT conversation_id, title, step_count, last_modified_time, "
            "workspace_uris, status, agent_name, project_id "
            "FROM conversation_summaries ORDER BY last_modified_time").fetchall()
    finally:
        con.close()
    out: list[dict[str, Any]] = []
    for (cid, title, step_count, last_modified, uris, status,
         agent_name, project_id) in rows:
        user = assistant = tools = 0
        epochs: list[int] = []
        total_steps = int(step_count or 0)
        db = AGY_CONV_DIR / f"{cid}.db"
        if db.is_file():
            c = _ro(db)
            try:
                types = dict(c.execute(
                    "SELECT step_type, COUNT(*) FROM steps GROUP BY 1").fetchall())
                total_steps = sum(int(v) for v in types.values()) or total_steps
                user = int(types.get(14, 0))
                assistant = int(types.get(15, 0))
                tools = total_steps - user - assistant
                for (meta,) in c.execute(
                        "SELECT metadata FROM steps WHERE metadata IS NOT NULL"):
                    sec = _step_epoch(meta)
                    if sec is not None:
                        epochs.append(sec)
            finally:
                c.close()
        end_ts = epochs[-1] if epochs else _epoch(str(last_modified or ""))
        start_ts = epochs[0] if epochs else None
        try:
            ws = ", ".join(json.loads(uris)) if uris else ""
        except (TypeError, ValueError):
            ws = str(uris or "")
        out.append({
            "source": "agy",
            "store": "antigravity-cli",
            "session_id": cid,
            "title": title or "",
            "directory": ws,
            "agent": agent_name or "agy",
            "model": None,
            "status": status,
            "project_id": project_id,
            "started_utc": _iso(start_ts),
            "ended_utc": _iso(end_ts),
            "t0": start_ts,
            "t1": end_ts,
            "messages": {"user": user, "assistant": assistant},
            "parts": {"steps": total_steps, "tool_or_executor": tools},
            "tokens": {"input": 0, "output": 0, "reasoning": 0},
            "cost_usd": 0.0,
        })
    return out


def _agy_artifacts() -> list[dict[str, Any]]:
    import glob
    out: list[dict[str, Any]] = []
    for p in sorted(glob.glob(AGY_LOG_GLOB)):
        try:
            st = Path(p).stat()
        except OSError:
            continue
        out.append({
            "source": "agy",
            "session_id": Path(p).stem,
            "title": Path(p).name,
            "structured": False,
            "started_utc": _iso(st.st_mtime),
            "bytes": st.st_size,
            "note": "artefato residual de log CLI (sessões estruturadas "
                    "vêm do store Antigravity)",
        })
    return out


def _coupling(rec: dict[str, Any]) -> dict[str, Any]:
    msgs = rec.get("messages") or {}
    parts = rec.get("parts") or {}
    user = int(msgs.get("user", 0))
    assistant = int(msgs.get("assistant", 0))
    tools = int(parts.get("tool", 0))
    total_turns = user + assistant
    duration = None
    if rec.get("t0") and rec.get("t1"):
        duration = round(max(0.0, float(rec["t1"]) - float(rec["t0"])), 1)
    return {
        "operator_turns": user,
        "assistant_turns": assistant,
        "tool_calls": tools,
        "tool_per_assistant_turn": round(tools / assistant, 3) if assistant else 0.0,
        "operator_share": round(user / total_turns, 3) if total_turns else 0.0,
        "duration_s": duration,
        "note": "[INTERPRETAÇÃO] contagens reais; razões descrevem "
                "acoplamento operador-máquina, não conteúdo semântico",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kilo-db", default=str(KILO_DB))
    ap.add_argument("--devin-dir", default=str(DEVIN_DIR))
    ap.add_argument("--workspace-db",
                    default=str(DATA_DIR / "shared_workspace.sqlite"))
    ap.add_argument("--out", default=str(
        DATA_DIR / "operator_history" / "sessions.json"))
    args = ap.parse_args()

    try:
        kilo_db = confine_path(Path(args.kilo_db), default=str(KILO_DB))
        workspace_db = confine_path(
            Path(args.workspace_db),
            default=str(DATA_DIR / "shared_workspace.sqlite"),
        )
        out = confine_path(
            Path(args.out),
            default=str(DATA_DIR / "operator_history" / "sessions.json"),
        )
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    sessions = _kilo_sessions(kilo_db)
    sessions += _devin_sessions(Path(args.devin_dir))
    sessions += _agy_sessions()

    ws_path = workspace_db
    con = _ro(ws_path) if ws_path.is_file() else None
    try:
        for rec in sessions:
            rec["coupling"] = _coupling(rec)
            rec["dodeca"] = _dodeca_window(
                rec.get("t0"), rec.get("t1"), con)
            rec.pop("t0", None)
            rec.pop("t1", None)
    finally:
        if con is not None:
            con.close()

    agy = _agy_artifacts()
    consumers = sorted(sessions, key=lambda r: r.get("started_utc") or "")
    payload = {
        "generated_utc": datetime.now(UTC).isoformat(),
        "sources": {
            "kilo": sum(1 for s in sessions if s["source"] == "kilo"),
            "devin": sum(1 for s in sessions if s["source"] == "devin"),
            "agy_structured": sum(1 for s in sessions if s["source"] == "agy"),
            "agy_unstructured_logs": len(agy),
        },
        "sessions": consumers,
        "agy_artifacts": agy,
        "notes": [
            "[DADO] contagens extraídas dos stores locais listados.",
            "[INTERPRETAÇÃO] dodecatiade alinhada à janela temporal da sessão.",
            ("agy: store Antigravity localizado (~/.gemini/antigravity-cli); "
             "logs em /tmp são artefatos residuais, não sessões."),
        ],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                   encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("sources", "notes")},
                     indent=2, ensure_ascii=False))
    print(f"wrote {out} ({len(consumers)} sessions + {len(agy)} agy logs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())