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
    """pid,start_time -> {comm, ppid, cmd, jiffies}. lê /proc direto."""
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
            utime, stime = int(rest[11]), int(rest[12])   # jiffies (campos 14-15)
            start_ticks = int(rest[19])
            try:
                cmd = Path(f"/proc/{ent}/cmdline").read_bytes().replace(b"\x00", b" ").decode("utf-8", "replace").strip()
            except OSError:
                cmd = ""
            procs[(pid, start_ticks)] = {
                "pid": pid, "ppid": ppid, "comm": comm,
                "jiffies": utime + stime,
                "cmd": cmd[:CMD_MAX] if cmd else comm,
            }
        except (OSError, ValueError, IndexError):
            continue  # processo morreu durante a leitura — normal
    return procs


def _is_omni(info: dict) -> bool | None:
    """O processo é do sistema? (análogo managed_by_omnimind soberano).

    None = indeterminado — sem cmdline legível (kernel threads, procs
    com permissão restrita): não é contra-evidência, é incerteza.
    """
    cmd = info.get("cmd") or ""
    if not cmd or cmd == info.get("comm"):
        return None
    s = cmd + " " + (info.get("comm") or "")
    return ("omni_worker" in s or "omni_coworker" in s
            or "llama-server" in s or "erika_" in s)


def _aggregates(cur: dict, prev_jif: dict[int, int], tick_s: float,
                ncpu: int, basal: dict[str, float]) -> dict:
    """Agregados da janela — contribuição em bits por processo.

    cpu_share_p = Δjiffies_p / (tick_s·ncpu·jiffy) — fração da CPU paralela.
    basal: EMA por comm (~20 ticks ≈ 40s) — a "memória basal" glial:
    desvio share/basal = candidato a contenção graduada (surveillance→
    baseline, camadas L0-L1 do estudo glia/vagus).
    """
    import math
    jiffy = os.sysconf("SC_CLK_TCK")
    denom = tick_s * ncpu * jiffy
    rows = []
    comm_share: dict[str, float] = {}
    for (pid, _st), info in cur.items():
        dj = info["jiffies"] - prev_jif.get(pid, info["jiffies"])
        share = max(0.0, dj / denom) if denom > 0 else 0.0
        if share > 0:
            comm = info["comm"]
            comm_share[comm] = comm_share.get(comm, 0.0) + share
            rows.append({"pid": pid, "comm": comm,
                         "cpu_share": round(share, 6),
                         "omni": _is_omni(info)})
    # EMA basal por comm (α=0.05 → horizonte ~20 ticks ≈ 40s)
    alpha = 0.05
    dev_max, dev_comm = 0.0, None
    for comm, share in comm_share.items():
        b = basal.get(comm)
        if b is None:
            basal[comm] = share
            continue
        dev = share / b if b > 1e-9 else (1.0 if share < 1e-9 else 20.0)
        if dev > dev_max:
            dev_max, dev_comm = dev, comm
        basal[comm] = alpha * share + (1.0 - alpha) * b
    # comm some do ensemble → basal decai para não ficar como ghost
    for comm in list(basal):
        if comm not in comm_share:
            basal[comm] *= (1.0 - alpha)
            if basal[comm] < 1e-6:
                del basal[comm]
    total = sum(r["cpu_share"] for r in rows)
    n = len(rows)
    ent = 0.0
    if n > 1 and total > 0:
        ent = -sum((r["cpu_share"] / total) * math.log2(r["cpu_share"] / total)
                   for r in rows) / math.log2(n)
    omni_bits = sum(r["cpu_share"] for r in rows if r["omni"] is True)
    unknown_bits = sum(r["cpu_share"] for r in rows if r["omni"] is None)
    return {
        "proc_bits_total": round(total, 6),
        "proc_bit_entropy": round(ent, 4),
        "proc_foreign_share": round(max(0.0, 1.0 - omni_bits / total - unknown_bits / total), 4) if total > 0 else 0.0,
        "proc_omni_share": round(omni_bits / total, 4) if total > 0 else 0.0,
        "proc_unknown_share": round(unknown_bits / total, 4) if total > 0 else 0.0,
        "proc_deviation_max": round(dev_max, 3),
        "proc_deviation_comm": dev_comm,
        "top": sorted(rows, key=lambda r: -r["cpu_share"])[:8],
        "n_active": n,
    }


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
    prev_jif: dict[int, int] = {}
    last_snap = 0.0
    ncpu = os.cpu_count() or 1
    state_path = OUT.parent / "proc_soma.json"
    churn_win: list[float] = []  # ts de spawn/exit — taxa móvel 60s
    basal: dict[str, float] = {}   # EMA por comm — basal glial
    with OUT.open("a", encoding="utf-8") as fh:
        while True:
            _rotate()
            now = time.time()
            cur = _scan()
            spawn_n = exit_n = 0
            for key, info in cur.items():
                if key not in prev:
                    spawn_n += 1
                    base = info["cmd"].split(" ", 1)[0].rsplit("/", 1)[-1]
                    tag = "!" if any(w in base for w in INTERESTING) else None
                    _emit(fh, "spawn", **{k: v for k, v in info.items() if k != "jiffies"},
                          **({"tag": tag} if tag else {}))
            for key, info in prev.items():
                if key not in cur:
                    exit_n += 1
                    _emit(fh, "exit", pid=info["pid"], comm=info["comm"])
            if now - last_snap >= SNAP_S:
                _emit(fh, "snapshot", n=len(cur),
                      procs=[{"pid": i["pid"], "c": i["comm"]} for i in cur.values()])
                last_snap = now
            # agregados proc_* — soma de processos para o bundle kernel
            churn_win.extend([now] * (spawn_n + exit_n))
            churn_win[:] = [t for t in churn_win if now - t <= 60.0]
            if prev:
                agg = _aggregates(cur, prev_jif, TICK_S, ncpu, basal)
                agg["proc_churn_per_min"] = len(churn_win)
                agg["ts"] = now
                try:
                    state_path.write_text(json.dumps(agg, ensure_ascii=False))
                except OSError:
                    pass
            prev_jif = {pid: i["jiffies"] for (pid, _st), i in cur.items()}
            prev = cur
            fh.flush()
            time.sleep(TICK_S)


if __name__ == "__main__":
    run()
