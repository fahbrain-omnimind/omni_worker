#!/usr/bin/env python3
"""agency.doctor — Medical/Watchdog de continuidade para o daemon principal.

pt-BR:
1. Verifica se `kernel_daemon` está ciclando (se `last_ts` ficou estagnado
   acima de `max(180s, 3 * interval_s)`).
2. Quando detecta parada/travamento:
   - Envia snapshot `/kernel/daemon` + últimas linhas de `worker_api_8081.log`
     para o Gemma local (`:8098` / `:8099`) diagnosticar a causa.
   - Publica o diagnóstico em `ops.doctor` e grava `runtime_config/doctor_latest.json`.
   - Opcionalmente (`OMNI_DOCTOR_DISPATCH=1`), despacha o diagnóstico do Gemma
     para o agente CLI (`devin` / `kilo`) agir.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

logger = logging.getLogger(__name__)

REPO = Path(__file__).resolve().parents[3]
LOG_PATH = REPO / "logs/worker_api_8081.log"
DOCTOR_LATEST = REPO / "runtime_config/doctor_latest.json"


def is_daemon_stalled(
    daemon_status: dict[str, Any],
    now: float | None = None,
    min_stale_s: float = 180.0,
) -> tuple[bool, float | None]:
    """Return (stalled, age_s) for /kernel/daemon status."""
    now = now if now is not None else time.time()
    last_ts = daemon_status.get("last_ts")
    interval_s = float(daemon_status.get("interval_s") or 60.0)
    threshold = max(min_stale_s, 3.0 * interval_s)
    if last_ts is None:
        return False, None
    age = max(0.0, now - float(last_ts))
    return age > threshold, round(age, 1)


def _tail_log(path: Path = LOG_PATH, n_lines: int = 40) -> str:
    if not path.is_file():
        return "(log ausente)"
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return "\n".join(lines[-n_lines:])


def ask_gemma_diagnosis(
    daemon_status: dict[str, Any],
    log_tail: str,
    gemma_urls: tuple[str, ...] = ("http://127.0.0.1:8098", "http://127.0.0.1:8099"),
) -> str:
    """Ask local Gemma to diagnose why kernel_daemon stopped cycling."""
    prompt = (
        "DIAGNÓSTICO MÉDICO DO DAEMON (`kernel_daemon` parou de ciclar):\n"
        f"- interval_s={daemon_status.get('interval_s')}, cycles={daemon_status.get('cycles')}, "
        f"errors={daemon_status.get('errors')}, last_ts={daemon_status.get('last_ts')}\n"
        "Últimas linhas do log (`worker_api_8081.log`):\n"
        f"{log_tail}\n\n"
        "Responda em português (máx 10 linhas): (1) causa provável; (2) ação imediata de preservação/restart."
    )
    payload = {
        "messages": [
            {"role": "system", "content": "Você é o módulo médico/doctor do omni_worker."},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 350,
        "temperature": 0.1,
        "mode": "doctor",
        "task": "stall_diagnosis",
    }
    for base in gemma_urls:
        try:
            with httpx.Client(timeout=60.0) as client:
                r = client.post(f"{base}/v1/chat/completions", json=payload)
                if r.status_code == 200:
                    txt = (((r.json().get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
                    if txt:
                        return txt
        except (httpx.RequestError, ValueError) as exc:
            logger.debug("Gemma endpoint %s indisponível: %s", base, exc)
            continue
    return "Gemma local indisponível para diagnóstico."


def dispatch_to_cli(diagnosis: str) -> str | None:
    """Dispatch Gemma's stall diagnosis to an available CLI agent."""
    prompt = (
        "ALERTA DOCTOR (`kernel_daemon` estagnado). Diagnóstico do Gemma:\n"
        f"{diagnosis}\n\n"
        "Verifique o processo `worker_api`, identifique o bloqueio e proponha/aplique correção."
    )
    for runner, cmd in (
        ("devin", ["devin", "--permission-mode", "dangerous", "--model", "swe-2-flash-high", "-p", prompt]),
        ("kilo", ["kilo", "run", "--auto", "-m", "openrouter/nvidia/nemotron-3.5-lightning:free", prompt]),
    ):
        try:
            r = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, timeout=300, check=False)
            if r.returncode == 0 and (r.stdout or "").strip():
                return f"{runner}:ok"
        except (OSError, subprocess.SubprocessError) as exc:
            logger.debug("CLI %s indisponível: %s", runner, exc)
            continue
    return None


def check_and_preserve(
    api_base: str = "http://127.0.0.1:8081",
    dispatch: bool | None = None,
) -> dict[str, Any]:
    """Inspect /kernel/daemon; if stalled, diagnose via Gemma, publish, and optionally dispatch."""
    if dispatch is None:
        dispatch = os.getenv("OMNI_DOCTOR_DISPATCH", "0") in ("1", "true", "yes")
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.get(f"{api_base}/kernel/daemon")
            r.raise_for_status()
            st = r.json()
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "stalled": False, "error": str(exc)}

    stalled, age_s = is_daemon_stalled(st)
    if not stalled:
        return {"ok": True, "stalled": False, "age_s": age_s, "cycles": st.get("cycles")}

    diagnosis = ask_gemma_diagnosis(st, _tail_log())
    dispatched = dispatch_to_cli(diagnosis) if dispatch else None
    report = {
        "utc": datetime.now(UTC).isoformat(),
        "ok": False,
        "stalled": True,
        "age_s": age_s,
        "cycles": st.get("cycles"),
        "diagnosis": diagnosis,
        "dispatched": dispatched,
    }
    try:
        DOCTOR_LATEST.parent.mkdir(parents=True, exist_ok=True)
        DOCTOR_LATEST.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError as exc:
        logger.warning("falha ao gravar doctor_latest.json: %s", exc)
    try:
        from ..shared_workspace import bus
        bus.publish("ops.doctor", report)
    except Exception as exc:  # noqa: BLE001 — boundary do barramento compartilhado
        logger.error("falha ao publicar ops.doctor no barramento: %s", exc)
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dispatch", action="store_true")
    args = ap.parse_args()
    res = check_and_preserve(dispatch=True if args.dispatch else None)
    print(json.dumps(res, ensure_ascii=False))
    return 1 if res.get("stalled") else 0


if __name__ == "__main__":
    raise SystemExit(main())
