#!/usr/bin/env python3
"""process_ledger.py — registro de processos da VM (padrão soberano i5).

A cada TICK_S segundos varre /proc e emite eventos JSONL:
  spawn    — pid novo (comm, cmdline completo truncado, ppid)
  exit     — pid desaparecido
  snapshot — tabela completa compacta a cada SNAP_S (heartbeat forense)

Cobre a lacuna da exterocepção (cli_mesh só detecta CLIs de agentes):
qualquer execução no container — git checkout, rm, curl — deixa rastro
aqui. Foi o que faltou na forense do revert das 00:46.

Saída: data/process_ledger.jsonl com rotação (3 arquivos × ~32MB).
PID-reuse é resolvido via start_time do /proc/<pid>/stat.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("OMNI_STATE_DIR") or ROOT / "data") / "process_ledger.jsonl"
TICK_S = float(os.environ.get("PROCESS_LEDGER_TICK_S", "2"))
SNAP_S = float(os.environ.get("PROCESS_LEDGER_SNAP_S", "300"))
MAX_BYTES = int(os.environ.get("PROCESS_LEDGER_MAX_BYTES", str(32 * 1024 * 1024)))
CMD_MAX = 400
KEEP = 3

INTERESTING = ("git", "rm", "mv", "cp", "curl", "wget", "ssh", "scp", "rsync",
               "dd", "chmod", "chown", "kill", "tar", "python", "pip",
               "cargo", "npm", "kilo", "hermes", "devin", "opencode",
               "sqlite3", "psql", "mysql")


def _scan() -> dict[tuple[int, int], dict]:
    """pid,start_time -> {comm, ppid, cmd}. lê /proc direto (sem psutil)."""
    procs: dict[tuple[int, int], dict] = {}
    for ent in os.listdir("/proc"):
        if not ent.isdigit():
            continue
        pid = int(ent)
        try:
            stat = Path(f"/proc/{ent}/stat").read_text(encoding="utf-8", errors="replace")
            # comm pode conter espaços/parênteses — pega após o último ')'
            rpar = stat.rfind(")")
            comm = stat[stat.index("(") + 1:rpar]
            rest = stat[rpar + 2:].split()
            ppid = int(rest[1])
            start_ticks = int(rest[19])
            try:
                cmd = Path(f"/proc/{ent}/cmdline").read_bytes().replace(b"\x00", b" ").decode("utf-8", "replace").strip()
            except OSError:
                cmd = ""
            procs[(pid, start_ticks)] = {
                "pid": pid, "ppid": ppid, "comm": comm,
                "cmd": cmd[:CMD_MAX] if cmd else comm,
            }
        except (OSError, ValueError, IndexError):
            continue  # processo morreu durante a leitura — normal
    return procs


def _rotate() -> None:
    if not OUT.exists() or OUT.stat().st_size < MAX_BYTES:
        return
    for i in range(KEEP - 1, 0, -1):
        src, dst = OUT.with_suffix(f".jsonl.{i}"), OUT.with_suffix(f".jsonl.{i + 1}")
        if src.exists():
            if i + 1 >= KEEP:
                src.unlink()
            else:
                src.replace(dst)
    OUT.replace(OUT.with_suffix(".jsonl.1"))


def _emit(fh, ev: str, **kw) -> None:
    fh.write(json.dumps({"ts": round(time.time(), 3), "ev": ev, **kw},
                        ensure_ascii=False, separators=(",", ":")) + "\n")


def run() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prev: dict[tuple[int, int], dict] = {}
    last_snap = 0.0
    with OUT.open("a", encoding="utf-8") as fh:
        while True:
            _rotate()
            now = time.time()
            cur = _scan()
            for key, info in cur.items():
                if key not in prev:
                    base = info["cmd"].split(" ", 1)[0].rsplit("/", 1)[-1]
                    tag = "!" if any(w in base for w in INTERESTING) else None
                    _emit(fh, "spawn", **info, **({"tag": tag} if tag else {}))
            for key, info in prev.items():
                if key not in cur:
                    _emit(fh, "exit", pid=info["pid"], comm=info["comm"])
            if now - last_snap >= SNAP_S:
                _emit(fh, "snapshot", n=len(cur),
                      procs=[{"pid": i["pid"], "c": i["comm"]} for i in cur.values()])
                last_snap = now
            prev = cur
            fh.flush()
            time.sleep(TICK_S)


if __name__ == "__main__":
    run()
