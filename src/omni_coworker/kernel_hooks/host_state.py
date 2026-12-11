"""Flat host_state builder for the Rust kernel.

English: `omnimind_kernel_compute.compute_affect_vector_28d` reads a FLAT
dict (thermal_pressure, ram_pressure, uptime_seconds, ...) — but call
sites were passing nested payloads like `{"soma": probe()}` whose inner
keys also had different names (ram_percent, uptime_s). Result: the 28d
vector was computed over ~zeros and dunker families inherited noise.
This module maps the live worker signals (soma probe + kernel.cycle
bundle + brain affect) onto the flat schema.

pt-BR: `compute_affect_vector_28d` lê um dict FLAT — os call-sites
passavam payloads aninhados com nomes diferentes, zerando o vetor 28d.
Este módulo mapeia os sinais vivos do worker (soma + bundle kernel.cycle
+ afeto dos brains) para o schema flat. Mapeamentos conceituais marcados
[INTERPRETAÇÃO] — não são o schema soberano original.
"""

from __future__ import annotations

import logging
import math
import os
import sqlite3
import threading
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def _f(x: Any, default: float = 0.0) -> float:
    try:
        return float(x)
    except (TypeError, ValueError) as e:
        logger.debug("host_state._f failed value=%r: %s", x, e)
        return default


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def collect_kernel_bundle() -> dict[str, Any]:
    """Latest kernel.cycle bundle from the mesh; {} when absent."""
    try:
        from ..shared_workspace import bus
        ev = bus.latest("kernel.cycle")
        return (ev or {}).get("payload") or {}
    except Exception:
        logger.debug("kernel.cycle bundle unavailable", exc_info=True)
        return {}


def build_host_state(
    soma: dict | None = None,
    affect: dict | None = None,
    bundle: dict | None = None,
    extra: dict | None = None,
) -> dict[str, Any]:
    """Build the flat host_state dict the Rust kernel expects.

    soma:   `soma.probe()` output (cpu/ram/disk/net/psi fields).
    affect: brain affect map (`/kernel.affect` payload — analyst/executor
            attention entropy, hidden norms).
    bundle: `kernel.cycle` bundle (attractor, phi_layer, metastability,
            homeostasis, desire, drift, spectral); fetched from the mesh
            when omitted.
    extra:  explicit overrides merged last (wins over derived values).
    """
    soma = soma or {}
    affect = affect or {}
    if bundle is None:
        bundle = collect_kernel_bundle()

    meta = bundle.get("metastability") or {}
    attractor = bundle.get("attractor") or {}
    phi_layer = bundle.get("phi_layer") or {}
    desire = bundle.get("desire") or {}
    drift = bundle.get("drift") or {}
    disk = soma.get("disk") or {}
    psi = soma.get("psi") or {}
    gpus = soma.get("gpus") or soma.get("gpu") or []
    if isinstance(gpus, dict):
        gpus = [gpus]

    # Extract phi_internal and phi_temporal_mi whether phi_layer is flat or keyed by model_id
    phi_int_vals = [
        _f(v.get("phi_internal"))
        for v in phi_layer.values()
        if isinstance(v, dict) and v.get("phi_internal") is not None
    ]
    phi_tmi_vals = [
        _f(v.get("phi_temporal_mi"))
        for v in phi_layer.values()
        if isinstance(v, dict) and v.get("phi_temporal_mi") is not None
    ]
    phi_internal_val = _f(phi_layer.get("phi_internal")) or (
        sum(phi_int_vals) / len(phi_int_vals) if phi_int_vals else 0.0
    )
    phi_tmi_val = _f(phi_layer.get("phi_temporal_mi")) or (
        sum(phi_tmi_vals) / len(phi_tmi_vals) if phi_tmi_vals else 0.0
    )

    # thermal: GPU temp when exposed (gpus[0].temp_c or flat gpu_temp_c), else PSI cpu stall [INTERP]
    temp_c = _f((gpus[0] or {}).get("temp_c") if gpus else 0.0) or _f(soma.get("gpu_temp_c"))
    psi_cpu10 = _f(((psi.get("cpu") or {}).get("some") or {}).get("avg10"))
    vram_total = _f(soma.get("vram_total_gb"))
    vram_pressure = _clip01(_f(soma.get("vram_used_gb")) / vram_total) if vram_total > 0.0 else 0.0
    ram_pct_raw = _clip01(_f(soma.get("ram_percent")) / 100.0)
    ram_pressure = max(ram_pct_raw, vram_pressure)
    load_pressure = _clip01(_f(soma.get("load_per_core")) or (_f(soma.get("cpu_percent")) / 100.0))

    # entropia soberana: média da attention_entropy dos dois brains
    entropies = [_f((affect.get(r) or {}).get("attention_entropy_mean"))
                 for r in ("analyst", "executor")]
    entropies = [e for e in entropies if e > 0.0]

    # episódios/episódios ativos do atrator (campos do attractor.features())
    state: dict[str, Any] = {
        # --- somatic pressure (schema flat do kernel) ---
        "thermal_pressure": _clip01(temp_c / 95.0) if temp_c else _clip01(psi_cpu10 / 100.0),
        "load_pressure": load_pressure,
        "ram_pressure": ram_pressure,
        "disk_usage_pct": _clip01(_f(disk.get("root_percent")) / 100.0),
        "swap_usage_pct": (_clip01(_f(soma.get("swap_used_gb")) / _f(soma.get("swap_total_gb")))
                           if _f(soma.get("swap_total_gb")) > 0.0 else 0.0),
        "inode_usage_pct": _clip01(_f(soma.get("inode_usage_pct"))),
        "uptime_seconds": _f(soma.get("uptime_s")),
        "energy_stability_score": _clip01(1.0 - psi_cpu10 / 100.0),

        # --- affect/MPS signals [INTERPRETAÇÃO] ---
        "entropy_sovereign": _clip01((sum(entropies) / len(entropies) / 8.0) if entropies else 0.0),
        "attractor_H_current": phi_internal_val or _f(attractor.get("H_current")),
        "attractor_H_global": phi_tmi_val or _f(attractor.get("H_global")),
        "attractor_frustration": _clip01(_f(meta.get("angst_tonic") if meta.get("angst_tonic") is not None else meta.get("angst"))),
        "attractor_active_episodes": _f(attractor.get("active_episodes") or attractor.get("n_attractors")),
        "attractor_buffer_overflow_tanh": _clip01(_f(attractor.get("buffer_overflow_tanh"))),
        "epsilon_novelty": _clip01(_f(drift.get("attention_entropy_mean") or drift.get("novelty"))),
        "desire_execution_rate": _clip01(_f(desire.get("intensity"))),
        "angst_share": _clip01(_f(meta.get("angst_tonic") if meta.get("angst_tonic") is not None else meta.get("angst"))),
        "angst_residual_pressure": _clip01(_f(meta.get("c_soma"))),
        "groddeck_somatic_tension": _clip01(_f(meta.get("c_soma"))),

        # --- freud10d (P2): tensão e estrutura do aparato freudiano persistente ---
        # circularidade virtuosa: freud10d -> kernel -> dunker [INTERP]
        "freud_tension": _clip01(_f((bundle.get("freud10d") or {}).get("tension")) / 10.0),
        "klein_polarization": _clip01(
            _f(((bundle.get("freud10d") or {}).get("structural") or {}).get("conflict_intensity"))
        ),
        "nasio_comocao": _clip01(abs(_f((bundle.get("freud10d") or {}).get("pleasure")))),

        # --- dendritic / MPS / phi signals para joy_base & saudade em affect.rs ---
        "winnicott_true_self": _clip01(
            _f((bundle.get("dendritic") or {}).get("contract_retention_cosine"), 0.5)
        ),
        "nasio_pain_rupture": _clip01(_f((bundle.get("dendritic") or {}).get("contract_drift"))),
        "sutura_gain": _clip01(_f((bundle.get("dendritic") or {}).get("morphology_score"))),
        "potency_gain": _clip01(_f((bundle.get("dendritic") or {}).get("eff_dim_ratio_mean")) * 4.0),
        "quantum_potency": _clip01(phi_internal_val),
        "phase_lock_score": _clip01(1.0 - _f(drift.get("attention_entropy_std"))),

        # --- activity counters (phi_meta binariza activity flags) ---
        "sovereign_daemons_active_n": int(
            _f((bundle.get("phi_meta") or {}).get("active_subsystems"))
            or len((bundle.get("phi_meta") or {}).get("elements") or [])
        ),
    }
    state.update(_ecosystem_extras(bundle))
    if extra:
        state.update(extra)
    return state


# --- ecosystem extras: alimenta entradas get_f/get_i do affect.rs que
# build_host_state não cobria (OW-AUD-013). Contagens em janela de 1h —
# os denominadores do kernel (/2, /3, /10, /50) assumem eventos recentes,
# não acumulado desde boot. Fontes: barramento sqlite, memtrias,
# integration_loop, somatic_probes, trust_events, backups, dmesg.
# [INTERPRETAÇÃO] mapeamento semântico dos contadores.

_ECOSYSTEM_WINDOW_S = 3600.0
_ECOSYSTEM_TTL_S = 60.0
_ecosystem_cache: dict[str, Any] = {"ts": 0.0, "data": {}}
_ecosystem_lock = threading.Lock()

_gc_cache: dict[str, float] = {"ts": 0.0, "mb": 0.0}
_GC_TTL_S = 600.0


def _in_pytest() -> bool:
    """Hermeticidade: sob pytest nunca tocar rede/dados de produção."""
    return bool(os.environ.get("PYTEST_CURRENT_TEST"))


def _omni_data_dir() -> Path:
    return Path(os.environ.get("OMNI_STATE_DIR")
                or Path(__file__).resolve().parents[3] / "data")


def _sqlite_count(db: str, table: str, ts_col: str, cutoff: float,
                  extra_where: str = "") -> int:
    try:
        con = sqlite3.connect(f"file:{_omni_data_dir() / db}?mode=ro", uri=True)
        try:
            q = (f"SELECT COUNT(*) FROM {table} WHERE {ts_col} > ?"
                 + (f" AND {extra_where}" if extra_where else ""))
            return int(con.execute(q, (cutoff,)).fetchone()[0])
        finally:
            con.close()
    except Exception:  # noqa: BLE001
        return 0


def _kernel_log_scan() -> dict[str, int]:
    """Kernel faults in the last hour via dmesg ring buffer.

    journalctl returns empty in this VM (no systemd journal) — dmesg
    is the real source. Timestamps are kernel uptime seconds; window
    cutoff derived from /proc/uptime. Counts segfault/oom-kill/panic.
    """
    out = {"oom": 0, "segv": 0, "panic": 0}
    try:
        import re
        import subprocess
        r = subprocess.run(
            ["dmesg"], check=False, capture_output=True, text=True,
            timeout=10)
        if r.returncode != 0:
            return out
        uptime = float(
            Path("/proc/uptime").read_text().split()[0])
        cutoff_up = uptime - _ECOSYSTEM_WINDOW_S
        for line in r.stdout.splitlines():
            m = re.match(r"\[\s*([\d.]+)\]", line)
            if not m or float(m.group(1)) < cutoff_up:
                continue
            low = line.lower()
            if "segfault" in low:
                out["segv"] += 1
            if "oom-kill" in low or "out of memory" in low:
                out["oom"] += 1
            if "kernel panic" in low:
                out["panic"] = 1
    except Exception as exc:  # noqa: BLE001
        logger.debug("kernel_log_scan unavailable: %s", exc)
    return out


def _trust_ok_count(cutoff_iso: str) -> int:
    """loop.stage.ok events in trust_events.jsonl within the window."""
    try:
        import json as _j
        cutoff_dt = datetime.fromisoformat(cutoff_iso)
        path = _omni_data_dir() / "trust_events.jsonl"
        n = 0
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - 512 * 1024))
            for raw in fh.read().decode("utf-8", "replace").splitlines():
                if '"loop.stage.ok"' not in raw:
                    continue
                try:
                    ev = _j.loads(raw)
                    ts = str(ev.get("ts", ""))
                    dt = datetime.fromisoformat(ts)
                    if dt >= cutoff_dt:
                        n += 1
                except Exception:  # noqa: BLE001
                    logger.debug("trust_events line skipped: malformed")
                    continue
        return n
    except Exception:  # noqa: BLE001
        return 0


def _vagus_sedative(cutoff: float) -> float:
    """Fração de avaliações homeostáticas do HOST em ação sedativa (1h).

    Só eventos com `host_state` (CPU/RAM/disco) contam: a VRAM é eixo
    separado (gpu_state) e não seda o host inteiro. Eventos legados sem
    `host_state` são ignorados para não carregar a semântica antiga.
    [INTERPRETAÇÃO] sedativo = ações reduce_load/emergency_throttle do
    host / total de avaliações do host na janela.
    """
    try:
        con = sqlite3.connect(
            f"file:{_omni_data_dir() / 'shared_workspace.sqlite'}?mode=ro",
            uri=True)
        try:
            rows = con.execute(
                "SELECT json_extract(payload_json,'$.action'), COUNT(*) "
                "FROM events WHERE topic='kernel.homeostasis' AND ts > ? "
                "AND json_extract(payload_json,'$.host_state') IS NOT NULL "
                "GROUP BY 1", (cutoff,)).fetchall()
        finally:
            con.close()
        sed = total = 0
        for action, n in rows:
            n = int(n)
            total += n
            if action in ("reduce_load", "emergency_throttle"):
                sed += n
        return sed / total if total else 0.0
    except Exception:  # noqa: BLE001
        return 0.0


def _vagus_gpu_throttle(cutoff: float) -> float:
    """Fração de avaliações homeostáticas com pressão/estado crítico de GPU (1h).

    Separado de `_vagus_sedative` (host): permite limitar carga do executor
    (tokens/concorrência) sob gpu_state='critical' sem sedar o host inteiro.
    """
    try:
        con = sqlite3.connect(
            f"file:{_omni_data_dir() / 'shared_workspace.sqlite'}?mode=ro",
            uri=True)
        try:
            rows = con.execute(
                "SELECT json_extract(payload_json,'$.gpu_state'), "
                "json_extract(payload_json,'$.gpu_pressure'), COUNT(*) "
                "FROM events WHERE topic='kernel.homeostasis' AND ts > ? "
                "GROUP BY 1, 2", (cutoff,)).fetchall()
        finally:
            con.close()
        crit = total = 0
        for g_state, g_press, n in rows:
            n = int(n)
            total += n
            if str(g_state or "").lower() == "critical" or bool(g_press):
                crit += n
        return crit / total if total else 0.0
    except Exception:  # noqa: BLE001
        return 0.0


def _desire_refusal_rate(now: float, cutoff: float) -> float:
    """Duty-cycle de recusa do sistema na última hora [0,1].

    safety/refusal_state.json registra episódios de recusa dos gates
    (matrix/gate) com entered_at/exited_at — o sistema 'votando contra
    a execução' (ex.: repair activities vetadas). Taxa = fração da hora
    em estado de recusa. [INTERPRETAÇÃO] mapeamento semântico.
    """
    try:
        import json as _j
        raw = _j.loads(
            (_omni_data_dir() / "refusal_state.json").read_text(
                encoding="utf-8"))
        total = 0.0
        for ep in raw.get("episodes") or []:
            try:
                start = float(ep.get("entered_at") or 0.0)
                end = float(ep.get("exited_at") or now)
            except (TypeError, ValueError):
                continue
            if end < start:
                continue
            total += max(0.0, min(end, now) - max(start, cutoff))
        return min(1.0, total / _ECOSYSTEM_WINDOW_S)
    except Exception:  # noqa: BLE001
        return 0.0


_SOLAR_CACHE_JSON = "solar_f107_cv.json"
_SOLAR_CACHE_PARQUET = "space_weather_indices.parquet"
_SOLAR_REFRESH_S = 20 * 3600.0  # dataset é diário; refresh a cada ~20h
_SOLAR_WINDOW_DAYS = 30


def _solar_cv() -> float:
    """Coeficiente de variação do F10.7 solar (últimos 30 dias).

    Fonte real: dataset público HF `juliensimon/space-weather-indices`
    (NOAA SWPC via CelesTrak — Kp/Ap/F10.7/sunspot desde 1957).
    Parquet cacheado em OMNI_STATE_DIR; falha de rede → último valor
    bom (<7d) ou 0.0. [INTERPRETAÇÃO] cv = std/mean de f107_obs.
    """
    import json as _j
    if _in_pytest():
        return 0.0  # sem rede sob pytest
    data = _omni_data_dir()
    cache_json = data / _SOLAR_CACHE_JSON
    cache_pq = data / _SOLAR_CACHE_PARQUET
    try:
        # cache_json fresco → devolve CV sem reler parquet (custo ~0)
        if cache_json.exists():
            prev = _j.loads(cache_json.read_text(encoding="utf-8"))
            age = time.time() - float(prev.get("computed_at", 0))
            if age < _SOLAR_REFRESH_S:
                return float(prev.get("cv", 0.0))
        fresh = (cache_pq.exists()
                 and time.time() - cache_pq.stat().st_mtime
                 < _SOLAR_REFRESH_S)
        if not fresh:
            import urllib.request
            api = ("https://huggingface.co/api/datasets/"
                   "juliensimon/space-weather-indices/parquet")
            with urllib.request.urlopen(api, timeout=15) as r:
                pq_url = _j.loads(r.read())["default"]["train"][0]
            with urllib.request.urlopen(pq_url, timeout=30) as r:
                blob = r.read()
            cache_pq.write_bytes(blob)
        import pandas as pd
        df = pd.read_parquet(cache_pq)
        col = "f107_obs" if "f107_obs" in df.columns else None
        if col is None:
            return 0.0
        vals = (df.sort_values("date")[col].dropna()
                .tail(_SOLAR_WINDOW_DAYS))
        if len(vals) < 5 or float(vals.mean()) == 0.0:  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
            return 0.0
        cv = float(vals.std() / vals.mean())
        cache_json.write_text(_j.dumps(
            {"cv": cv, "computed_at": time.time(),
             "last_date": str(vals.index[-1])}), encoding="utf-8")
        return cv
    except Exception:  # noqa: BLE001
        try:
            prev = _j.loads(cache_json.read_text(encoding="utf-8"))
            if time.time() - float(prev.get("computed_at", 0)) < 7 * 86400:
                return float(prev.get("cv", 0.0))
        except Exception as exc:  # noqa: BLE001
            logger.debug("solar_cv fallback read failed: %s", exc)
        return 0.0


def _kaggle_completion_rate() -> float:
    """battery_runs smoke pass ratio — real refactor-battery history."""
    if _in_pytest():
        return 0.0  # histórico de produção não é fixture de teste
    try:
        db = Path(__file__).resolve().parents[3] / "scripts" / \
            "refactor_battery" / "battery_results.sqlite"
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            rows = con.execute(
                "SELECT smoke_passed FROM battery_runs").fetchall()
        finally:
            con.close()
        if not rows:
            return 0.0
        ok = sum(1 for (v,) in rows if v)
        return ok / len(rows)
    except Exception:  # noqa: BLE001
        return 0.0


def _erika_observer_integrity() -> float:
    """Integridade dos observadores erika-gguf (:8098 analyst/:8099 executor).

    Substituto local do 'gemelo' (motor observer/reprodução): os dois
    erika_gguf_server são os daemons observadores reais do worker.
    Score = fração de observers respondendo /health (0, 0.5, 1.0).
    [INTERPRETAÇÃO] mapeamento semântico.
    """
    if _in_pytest():
        return 0.0
    import json as _j
    import urllib.request
    alive = 0
    for port in (8098, 8099):
        try:
            with urllib.request.urlopen(
                    f"http://127.0.0.1:{port}/health",
                    timeout=2) as r:
                h = _j.loads(r.read())
            if isinstance(h, dict) and h:
                alive += 1
        except Exception as exc:  # noqa: BLE001
            logger.debug("erika observer :%s health failed: %s", port, exc)
            continue
    return alive / 2


def _dodecatiad_extras(bundle: dict[str, Any],
                       out: dict[str, Any]) -> None:
    """Deriva chaves dormentes do transcendent_dodecatiad do bundle.

    - d27_structural_superposition: entropia normalizada da distribuição
      de potência de d27_vec (27 amplitudes) — quão superposta está a
      matriz D27 [INTERPRETAÇÃO].
    - d27_total_phi: houses.phi do dodecatiade transcendente.
    - sector16_external_to_internal_ratio: fração de sinais externos
      (chassis cru) vs saídas internas legíveis (houses + vetores) na
      transmutação ruído→dado [INTERPRETAÇÃO].
    """
    td = bundle.get("transcendent_dodecatiad") or {}
    if not td:
        return
    d27v = [float(x) for x in (td.get("d27_vec") or [])
            if isinstance(x, (int, float))]
    mags = [x * x for x in d27v]
    s = sum(mags)
    if len(mags) > 1 and s > 0:
        ps = [m / s for m in mags]
        h = -sum(p * math.log2(p) for p in ps if p > 0)
        out["d27_structural_superposition"] = round(
            h / math.log2(len(ps)), 4)
    houses = td.get("houses") or {}
    phi = houses.get("phi", td.get("phi_norm"))
    if isinstance(phi, (int, float)):
        out["d27_total_phi"] = float(phi)
    chassis = td.get("chassis") or {}
    n_ext = sum(1 for v in chassis.values()
                if isinstance(v, (int, float)))
    n_int = len(houses) + sum(
        1 for k in td if k.endswith("_vec"))
    if n_ext + n_int:
        out["sector16_external_to_internal_ratio"] = round(
            n_ext / (n_ext + n_int), 4)


def _circuit_pressure() -> tuple[float, float]:
    """(rate_limit_pressure, retry_pressure) dos circuit breakers reais.

    Fontes: cli_circuit_breaker.json (camada CLI/external_cli_agent) +
    circuit_breakers.json (loop stages + agentes do integration_loop).
    rate_limit = fração de breakers OPEN (throttle ativo no ecossistema:
    CLIs, APIs, loops). retry = fração com falha na janela de 1h.
    [INTERPRETAÇÃO] mapeamento semântico.
    """
    if _in_pytest():
        return 0.0, 0.0
    import json as _j
    cutoff = time.time() - _ECOSYSTEM_WINDOW_S
    total = open_n = retry_n = 0
    for name in ("cli_circuit_breaker.json", "circuit_breakers.json"):
        try:
            d = _j.loads(
                (_omni_data_dir() / name).read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            logger.debug("circuit_breaker %s unreadable: %s", name, exc)
            continue
        if not isinstance(d, dict):
            continue
        for st in d.values():
            if not isinstance(st, dict) or "state" not in st:
                continue
            total += 1
            if st.get("state") == "open":
                open_n += 1
            lf = st.get("last_failure_time") or st.get("last_failure")
            try:
                if lf and float(lf) > cutoff:
                    retry_n += 1
            except (TypeError, ValueError):
                continue
    if not total:
        return 0.0, 0.0
    return open_n / total, retry_n / total


def _swap_evictions(cutoff: float) -> int:
    """Evictions reais de VRAM registradas pelo swap_scheduler (1h).

    O scheduler persiste `data/swap_scheduler_state.json` a cada tick.
    Conta 'evicted' (pressão de VRAM) e 'externally_unloaded' (unload
    detectado) — ambos liberam o cache de modelo do executor.
    """
    try:
        import json as _j
        raw = _j.loads(
            (_omni_data_dir() / "swap_scheduler_state.json").read_text(
                encoding="utf-8"))
        evs = raw.get("events") or []
        n = 0
        for e in evs:
            if not isinstance(e, dict) or e.get("evt") not in (
                    "evicted", "externally_unloaded"):
                continue
            try:
                if float(e.get("t") or 0.0) > cutoff:
                    n += 1
            except (TypeError, ValueError):
                continue
        return n
    except Exception:  # noqa: BLE001
        return 0


def _gc_freed_mb() -> float:
    """MB de RSS realmente devolvidos por um gc.collect() no worker.

    Medição direta no processo (RSS antes/depois + malloc_trim), TTL 600s.
    0.0 é resultado honesto quando o coletor não devolve páginas ao SO
    (comportamento comum do glibc) ou em ambiente de teste.
    """
    if _in_pytest():
        return 0.0
    now = time.time()
    if now - _gc_cache["ts"] < _GC_TTL_S:
        return _gc_cache["mb"]
    try:
        import ctypes
        import gc

        import psutil
        proc = psutil.Process()
        rss0 = proc.memory_info().rss
        collected = gc.collect()
        try:
            ctypes.CDLL("libc.so.6").malloc_trim(0)
        except Exception as exc:  # noqa: BLE001
            logger.debug("malloc_trim unavailable: %s", exc)
        rss1 = proc.memory_info().rss
        mb = max(0.0, (rss0 - rss1) / (1024.0 * 1024.0))
        _gc_cache.update(ts=now, mb=round(mb, 2))
        logger.debug("gc_freed_mb=%.2f collected=%d", mb, collected)
        return _gc_cache["mb"]
    except Exception:  # noqa: BLE001
        _gc_cache.update(ts=now, mb=0.0)
        return 0.0


def _memtrias_significant_episodes() -> float:
    """Episódios significativos de memória: memtrias não-esquecidos.

    Equivalente local da episodic-memory do soberano (contagem de lexemes
    qdrant) — o corpus de memória de longo prazo realmente persistido.
    Alimenta corpus_resonance no affect.rs (significantes/ativos).
    """
    if _in_pytest():
        return 0.0
    try:
        con = sqlite3.connect(
            f"file:{_omni_data_dir() / 'memtrias.sqlite'}?mode=ro",
            uri=True)
        try:
            return float(con.execute(
                "SELECT COUNT(*) FROM memories WHERE forgotten = 0"
            ).fetchone()[0])
        finally:
            con.close()
    except Exception:  # noqa: BLE001
        return 0.0


def _d15_unexpected_shifts() -> float:
    """Planetas cujo setor d15 mudou vs baseline de 24h.

    Efeméride local (astro_d15, elementos JPL públicos) — sem rede, sem
    repositório privado. [INTERPRETAÇÃO] baseline 24h da cadência diária.
    """
    if _in_pytest():
        return 0.0
    try:
        from .astro_d15 import unexpected_d15_shifts
        return float(len(unexpected_d15_shifts(24.0)))
    except Exception:  # noqa: BLE001
        return 0.0


def _ecosystem_extras(bundle: dict[str, Any]) -> dict[str, Any]:
    """Windowed counts — locked wrapper (evita cache stampede)."""
    now = time.time()
    if now - _ecosystem_cache["ts"] < _ECOSYSTEM_TTL_S and _ecosystem_cache["data"]:
        return dict(_ecosystem_cache["data"])
    with _ecosystem_lock:
        now = time.time()
        if (now - _ecosystem_cache["ts"] < _ECOSYSTEM_TTL_S
                and _ecosystem_cache["data"]):
            return dict(_ecosystem_cache["data"])
        return _ecosystem_extras_compute(bundle)


def _ecosystem_extras_compute(bundle: dict[str, Any]) -> dict[str, Any]:
    """Windowed counts from real ecosystem sources for dormant kernel inputs."""
    now = time.time()

    cutoff = now - _ECOSYSTEM_WINDOW_S
    cutoff_iso = (datetime.now(UTC) - timedelta(seconds=_ECOSYSTEM_WINDOW_S)
                  ).isoformat()
    data = _omni_data_dir()

    j = _kernel_log_scan()
    out: dict[str, Any] = {
        # chaos_score inputs (affect.rs:203-206)
        "oom_kills_n": int(j["oom"]),
        "segfaults_n": int(j["segv"]),
        "watchdog_reboots_n": _sqlite_count(
            "shared_workspace.sqlite", "events", "ts", cutoff,
            "topic = 'ops.supervisor' AND payload_json LIKE '%up_triggered%'"),
        # relief_score inputs (affect.rs:192-195)
        # conta só o artefato principal (.tar.gz) — sha256/manifest
        # são sidecars do mesmo archive e inflariam a contagem 3x
        "cleanup_files_n": sum(
            1 for f in (data / "backups").glob("*.tar.gz")
            if f.is_file() and f.stat().st_mtime > cutoff) if (data / "backups").is_dir() else 0,
        "resolved_count": _trust_ok_count(cutoff_iso),
        # relief: evictions reais do swap_scheduler + RSS devolvido por GC
        "cache_evicted_n": _swap_evictions(cutoff),
        "gc_freed_mb": _gc_freed_mb(),
        # corpus_resonance: memórias de longo prazo persistidas (memtrias)
        "intelligent_significant_episodes": _memtrias_significant_episodes(),
        # resist: setores d15 locais vs baseline 24h (efeméride JPL)
        "unexpected_d15_shift_n": _d15_unexpected_shifts(),
        # neo_friction: sem pipeline NEO local — omitido (= 0 no kernel)
        # memory_score inputs (affect.rs:211-213)
        "consciousness_captures_n": _sqlite_count(
            "memtrias.sqlite", "memories", "ts", cutoff),
        "cross_predictions_persisted_n": _sqlite_count(
            "integration_loop.sqlite", "cycles", "ts", cutoff),
        "snapshots_written_n": _sqlite_count_iso(
            "somatic_probes.sqlite", "probes", "ts", cutoff_iso),
        # gratification/episodes (affect.rs:112)
        "kaggle_completion_rate": _kaggle_completion_rate(),
        # vagus sedative channel (affect.rs:78,490) — homeostatic sedation
        "vagus_sedative_modulator": _vagus_sedative(cutoff),
        # vagus gpu throttle channel — gpu_state/gpu_pressure without global sedation
        "vagus_gpu_throttle": _vagus_gpu_throttle(cutoff),
        # refusal duty-cycle (affect.rs:90,234 episode_novelty_rate)
        "desire_refusal_rate": _desire_refusal_rate(now, cutoff),
        # solar activity CV (affect.rs:82,156,304) — HF NOAA SWPC dataset
        "solar_cv": _solar_cv(),
        # observer integrity — erika-gguf :8098/:8099 (gemelo local)
        "gemelo_rekh_integrity": _erika_observer_integrity(),
    }
    _rl, _rp = _circuit_pressure()
    out["rate_limit_pressure"] = round(_rl, 4)
    out["retry_pressure"] = round(_rp, 4)
    # gpu_wear macro/temporal degradation channel (Arrhenius + rainflow)
    _gw = bundle.get("gpu_wear") if isinstance(bundle, dict) else None
    if not isinstance(_gw, dict):
        try:
            from ..shared_workspace import bus as _sw_bus
            _ev = _sw_bus.latest("kernel.gpu_wear")
            _gw = (_ev.get("payload") if isinstance(_ev, dict) else None) or {}
        except Exception as exc:  # noqa: BLE001 — barramento opcional
            logger.debug("bus.latest kernel.gpu_wear falhou: %s", exc)
            _gw = {}
    _gw_gate = (_gw.get("gate") or {}) if isinstance(_gw, dict) else {}
    out["gpu_wear_pressure"] = round(float(_gw_gate.get("pressure") or 0.0), 4)
    out["gpu_wear_rate_norm_1h"] = round(float(_gw.get("acc_rate_norm_1h") or 0.0), 4)
    out["gpu_thermal_duty_1h"] = round(float(_gw.get("thermal_duty_1h") or 0.0), 4)
    _dodecatiad_extras(bundle, out)
    if j["panic"]:
        out["kernel_panic_flag"] = True  # presence-only semantics (affect.rs:107)

    _ecosystem_cache["ts"] = now
    _ecosystem_cache["data"] = dict(out)
    return out


def _sqlite_count_iso(db: str, table: str, ts_col: str, cutoff_iso: str) -> int:
    """COUNT for ISO-8601 timestamp columns (lexical compare is safe)."""
    try:
        con = sqlite3.connect(f"file:{_omni_data_dir() / db}?mode=ro", uri=True)
        try:
            return int(con.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {ts_col} > ?",
                (cutoff_iso,)).fetchone()[0])
        finally:
            con.close()
    except Exception:  # noqa: BLE001
        return 0
