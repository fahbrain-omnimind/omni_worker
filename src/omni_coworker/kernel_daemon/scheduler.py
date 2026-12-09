"""kernel_daemon.scheduler — loop de coleta com cadência curta.

Orquestração runtime / Runtime orchestration:
    `KernelDaemon.run()` executa um ciclo (collect→aggregate→publish)
    a cada `interval_s` (env OMNI_KERNEL_DAEMON_INTERVAL_S, default
    60s — denso o bastante para a janela ~24h da VM). Pode rodar como
    asyncio task dentro do FastAPI (lifespan hook em app.py) ou como
    processo standalone (`python -m ...scheduler --loop`). Ciclo que
    excede o intervalo é registrado; exceções não derrubam o loop.

Arquitetura / Architecture:
    Um único objeto `KernelDaemon` mantém `last_bundle`, `cycles`,
    `errors` — expostos via `status()` e `GET /kernel/daemon`.

pt-BR: loop asyncio (ou standalone) que executa o ciclo collect→
aggregate→publish a cada intervalo configurável.
"""

from __future__ import annotations

import asyncio
import logging
import os
import threading
import time
from typing import Any

logger = logging.getLogger(__name__)
INTERVAL_S = float(os.getenv("OMNI_KERNEL_DAEMON_INTERVAL_S", "60"))
_SELF_REVIEW_IDLE_S = float(os.getenv("OMNI_SELF_REVIEW_IDLE_S", "120"))
_SELF_REVIEW_MIN_INTERVAL_S = float(
    os.getenv("OMNI_SELF_REVIEW_MIN_INTERVAL_S", "600"))
_STATE: dict[str, Any] = {"cycles": 0, "errors": 0, "last_bundle": None,
                        "last_ts": None, "last_duration_s": None}
_HOMEOSTASIS: Any = None
_CYCLE_LOCK = threading.Lock()
_STATE_LOCK = threading.Lock()
_LAST_ACT_TS: float | None = None
_LAST_SELF_REVIEW_TS = 0.0
_MIN_ACT_TS = 946684800.0  # 2000-01-01: timestamps anteriores são inválidos
_BOOT_TS = time.time()


def _detect_code_version() -> str:
    try:
        import subprocess
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL, timeout=2,
        )
        return out.decode("utf-8", errors="replace").strip() or "unknown"
    except (OSError, subprocess.SubprocessError) as exc:
        logger.debug("git rev-parse indisponível: %s", exc)
        return "unknown"


_CODE_VERSION = _detect_code_version()


def _build_coupling_snapshot(bundle: dict[str, Any], ts: float) -> dict[str, Any]:
    """Build a single time-aligned coupling snapshot per cycle for offline lag/correlation audits."""
    soma = bundle.get("soma") or {}
    homeo = bundle.get("homeostasis") or {}
    att = bundle.get("attractor") or {}
    meta = bundle.get("metastability") or {}
    affect = bundle.get("affect") or {}
    mod = bundle.get("modulation") or {}
    if not mod:
        try:
            from ..integration_loop.feedback import latest_modulation
            mod = latest_modulation() or {}
        except Exception as exc:  # noqa: BLE001 — feedback opcional ao ciclo
            logger.debug("latest_modulation indisponível: %s", exc)
            mod = {}

    vram_used = soma.get("gpu_vram_used_gb")
    vram_tot = soma.get("gpu_vram_total_gb")
    vram_ratio = (
        round(float(vram_used) / float(vram_tot), 4)
        if vram_used is not None and vram_tot and float(vram_tot) > 0
        else None
    )
    gpu_temp = soma.get("gpu_temp_c")
    temp_ratio = round(min(1.0, float(gpu_temp) / 85.0), 4) if gpu_temp is not None else None

    vagus_gpu: float | None = None
    vagus_sed: float | None = None
    try:
        from ..kernel_hooks.host_state import build_host_state
        hs = build_host_state(soma, affect, bundle)
        vagus_gpu = hs.get("vagus_gpu_throttle")
        vagus_sed = hs.get("vagus_sedative_modulator")
    except Exception as exc:  # noqa: BLE001 — boundary: vagus é opcional ao ciclo
        logger.warning("build_host_state falhou, vagus_gpu/sed=None: %s", exc)

    att_scores: dict[str, Any] = {}
    max_att = 0.0
    for k, v in att.items():
        if isinstance(v, dict) and v.get("attractor_score") is not None:
            sc = float(v["attractor_score"])
            max_att = max(max_att, sc)
            att_scores[k] = {
                "attractor_score": sc,
                "entropy_collapse": v.get("entropy_collapse"),
                "norm_drift_mean": v.get("norm_drift_mean"),
            }

    aff_summary: dict[str, Any] = {}
    ent_missing = True
    for role, av in affect.items():
        if isinstance(av, dict):
            ent = av.get("attention_entropy_mean")
            if ent is not None:
                ent_missing = False
            aff_summary[role] = {
                "attention_entropy_mean": ent,
                "entropy_source": av.get("entropy_source"),
            }

    s_meta = meta.get("s_meta")
    gw = bundle.get("gpu_wear") if isinstance(bundle.get("gpu_wear"), dict) else None
    gw_gate = (gw.get("gate") or {}) if gw else {}
    wear_summary = (
        {
            "model": gw.get("model"),
            "cumulative_wear": gw.get("cumulative_wear"),
            "thermal_memory": gw.get("thermal_memory"),
            "cohesion": gw.get("cohesion"),
            "cohesion_regime": gw.get("cohesion_regime"),
            "acc_rate_norm_1h": gw.get("acc_rate_norm_1h"),
            "thermal_duty_1h": gw.get("thermal_duty_1h"),
            "shock_cycles_1h": gw.get("shock_cycles_1h"),
            "excursion": gw.get("excursion"),
            "gate": gw_gate,
            "gap_s": gw.get("gap_s"),
        }
        if gw
        else None
    )
    return {
        "ts": ts,
        "code_version": _CODE_VERSION,
        "boot_ts": _BOOT_TS,
        "soma": {
            "vram_ratio": vram_ratio,
            "temp_ratio": temp_ratio,
            "gpu_temp_c": gpu_temp,
            "cpu_percent": soma.get("cpu_percent"),
            "ram_percent": soma.get("ram_percent"),
        },
        "homeostasis": {
            "state": homeo.get("state"),
            "host_state": homeo.get("host_state"),
            "gpu_state": homeo.get("gpu_state"),
            "gpu_pressure": homeo.get("gpu_pressure"),
            "action": homeo.get("action"),
        },
        "vagus": {
            "vagus_gpu_throttle": vagus_gpu,
            "vagus_sedative_modulator": vagus_sed,
        },
        "wear": wear_summary,
        "attractor": att_scores,
        "s_meta": s_meta,
        "affect": aff_summary,
        "modulation": {
            "recommendation": mod.get("recommendation"),
            "swap_threshold_delta": mod.get("swap_threshold_delta"),
            "prompt_suffix": mod.get("prompt_suffix"),
            "verify_trigger": mod.get("verify_trigger"),
            "verify_reason": mod.get("verify_reason"),
            "low_smeta_streak": mod.get("low_smeta_streak"),
        },
        "saturation": {
            "attractor_ceiling": max_att >= 0.399,
            "s_meta_low": s_meta is not None and float(s_meta) < 0.02,
            "vagus_gpu_saturated": vagus_gpu is not None and float(vagus_gpu) > 0.99,
            "wear_gate_active": bool(gw_gate and gw_gate.get("state") != "green"),
            "entropy_missing": ent_missing,
        },
    }


def _parse_act_ts(ts: Any) -> float | None:
    """Activation `ts` may be epoch seconds or an ISO-8601 string."""
    if ts is None:
        return None
    try:
        v = float(ts)
    except (TypeError, ValueError):
        v = None
    if v is not None:
        return v if v >= _MIN_ACT_TS else None
    try:
        from datetime import datetime
        v = datetime.fromisoformat(str(ts)).timestamp()
    except (TypeError, ValueError):
        return None
    return v if v >= _MIN_ACT_TS else None


def _idle_seconds(raw: dict[str, Any]) -> float:
    """Seconds since the last observed model activation.

    Tracks the newest activation timestamp across cycles (the collector
    only returns the incremental delta). With no activation evidence the
    system is not claimed idle — returns 0.0.
    """
    global _LAST_ACT_TS
    acts = raw.get("activations") or []
    ts = _parse_act_ts(acts[-1].get("ts")) if acts else None
    if ts is not None:
        _LAST_ACT_TS = ts
    if _LAST_ACT_TS is None:
        return 0.0
    return max(0.0, time.time() - _LAST_ACT_TS)


def _self_review_due(idle: float) -> bool:
    """True when idle long enough AND the review cooldown elapsed."""
    global _LAST_SELF_REVIEW_TS
    now = time.time()
    if idle < _SELF_REVIEW_IDLE_S:
        return False
    if now - _LAST_SELF_REVIEW_TS < _SELF_REVIEW_MIN_INTERVAL_S:
        return False
    _LAST_SELF_REVIEW_TS = now
    return True


def _homeostasis():
    global _HOMEOSTASIS
    if _HOMEOSTASIS is None:
        from .homeostasis import HomeostaticController
        _HOMEOSTASIS = HomeostaticController()
    return _HOMEOSTASIS


def run_cycle() -> dict[str, Any]:
    """Serialized collect→aggregate→publish pass; updates _STATE."""
    with _CYCLE_LOCK:
        return _run_cycle()


def _run_cycle() -> dict[str, Any]:
    from .collector import collect_cycle
    from .features import aggregate
    from .feedback import _publish, publish_feedback

    t0 = time.time()
    try:
        raw = collect_cycle()
        bundle = aggregate(raw)
        # activation_beta: atratores sobre a janela de ativações (OW-STU-009)
        try:
            from ..activation_beta import attractor
            attractor.rehydrate()  # semeia a janela do tail do jsonl pós-restart
            attractor.push(raw.get("activations") or [])
            att = attractor.features()
            if att:
                bundle["attractor"] = att
                _publish("kernel.attractor", att)
            # phi_layer: proxies informacionais sobre a mesma janela (OW-STU-010)
            from ..activation_beta import phi_layer
            pl = phi_layer.features()
            if pl:
                bundle["phi_layer"] = pl
                _publish("kernel.phi_layer", pl)
        except Exception:
            logger.exception("attractor/phi_layer failed")
        # homeostasis: phi feeds sublimation; soma feeds the state machine
        homeo = _homeostasis()
        homeo.update_consciousness_state(
            ((bundle.get("soul") or {}).get("phi")) or 0.0)
        homeo_out = homeo.regulate(raw.get("soma") or {})
        homeo_out["producing"] = bool(bundle.get("producing"))
        bundle["homeostasis"] = homeo_out
        _publish("kernel.homeostasis", homeo_out)
        # gpu_wear: Arrhenius + rainflow thermal wear & hysteretic macro/temporal gate
        try:
            from ..soma.gpu_wear import get_tracker as _get_wear_tracker
            _raw_gpus = (((raw.get("soma") or {}).get("gpu") or {}).get("gpus") or [])
            _gpu = _raw_gpus[0] if (_raw_gpus and isinstance(_raw_gpus[0], dict)) else {}
            _gw = _get_wear_tracker().step(_gpu, t0)
            bundle["gpu_wear"] = _gw
            _publish("kernel.gpu_wear", _gw)
        except Exception:
            logger.exception("gpu_wear failed")
        # desire: falta estrutural = distância do ótimo homeostático;
        # compute() já publica agency.desire na malha + DesireEngine Rust
        try:
            from ..psychology.desire_engine import DesireEngine
            d = DesireEngine().compute(
                target={"homeostasis": "optimal"},
                current={"homeostasis": homeo_out.get("state")},
                goals=["homeostatic_optimum", "vram_headroom"])
            desire_payload: dict[str, Any] = {"intensity": d.intensity, "vector": d.vector}
            from ..kernel_hooks.compute import (
                psi_gaussian,
                rust_desire_cycle,
                sigma_operational_support,
            )
            _phi_val = float(((bundle.get("soul") or {}).get("phi")) or 0.0)
            _sigma_val = float(((bundle.get("soul") or {}).get("sigma")) or 0.0)
            rd = rust_desire_cycle(
                satisfaction_level=max(0.0, 1.0 - float(d.intensity)),
                current_phi=_phi_val,
                somatic_heat=float((raw.get("soma") or {}).get("cpu_percent", 0.0)) / 100.0,
            )
            if rd:
                desire_payload["rust_desire"] = rd
            bundle["psi_engine"] = {
                "psi_gaussian": round(psi_gaussian(_phi_val), 6),
                "sigma_support": round(sigma_operational_support(_phi_val, last_sigma=_sigma_val), 6),
            }
            bundle["desire"] = desire_payload
        except Exception:
            logger.exception("desire_engine failed")
        # exteroception: register external agent CLIs seen in /proc
        # (mesh.cli.* heartbeats) so coupling enters phi_meta/workspace
        try:
            from ..agency.cli_mesh import scan_register_active as _scan_clis

            bundle["external_clis"] = _scan_clis()
        except Exception:
            logger.exception("cli_mesh scan failed")
        # phi_meta: IIT-simplified over subsystem activity flags
        try:
            from .phi_meta import update as _phi_update
            pm = _phi_update(bundle)
            bundle["phi_meta"] = pm
            _publish("kernel.phi_meta", pm)
        except Exception:
            logger.warning("phi_meta failed", exc_info=True)
        # phi_iit: strict IIT 3.0 over 4-node Markov blanket (cached by state, alpha)
        try:
            from .phi_iit import compute_iit3_cached
            _soul_v = bundle.get("soul") or {}
            _psi_v = float(_soul_v.get("psi", 0.5) or 0.5)
            _phi_raw = float(_soul_v.get("phi", 0.0) or 0.0)
            _b_state = (
                1 if bool(bundle.get("producing")) else 0,
                1 if _psi_v >= 0.45 else 0,
                1 if float((bundle.get("desire") or {}).get("intensity", 0.0) or 0.0) >= 0.5 else 0,
                1 if bool(bundle.get("phi_meta", {}).get("phi_meta", 0.0) > 0.0) else 0,
            )
            _alpha_iit = round(min(0.85, max(0.30, 0.35 + 0.40 * _psi_v)), 2)
            _iit = compute_iit3_cached(alpha=_alpha_iit, state=_b_state, k=200, seed=42)
            _iit_pub = {
                **_iit,
                "phi": _iit["big_phi_iit3"],
                "phi_raw": round(_phi_raw, 6),
                "phi_contract_version": "2.1",
            }
            bundle["phi_iit"] = _iit_pub
            _publish("kernel.phi_iit", _iit_pub)
        except Exception:
            logger.exception("phi_iit failed")
        # regime: Page-Hinkley shift detection sobre sinais do bundle (D3)
        try:
            from . import regime
            reg = regime.cycle(bundle)
            if reg.get("events"):
                _publish("kernel.regime_shift", reg)
        except Exception:
            logger.warning("regime.cycle failed", exc_info=True)
        # proc soma: agregados do process_ledger (utime/stime → cpu_share
        # por pid) — bits_p, entropia do ensemble, share estranha, churn
        try:
            import json as _json
            from pathlib import Path as _Path
            _proc_path = _Path(os.getenv("OMNI_STATE_DIR", "data")) / "proc_soma.json"
            if _proc_path.exists():
                _proc = _json.loads(_proc_path.read_text(encoding="utf-8"))
                if time.time() - float(_proc.get("ts", 0)) < 30.0:
                    bundle["proc"] = _proc
        except Exception:
            logger.warning("proc_soma read failed", exc_info=True)
        # metastability: textura do regime — s_meta/m_t/c_soma/angst (D6)
        try:
            from . import metastability
            bundle["duration_s"] = _STATE.get("last_duration_s")
            meta = metastability.cycle(bundle)
            bundle["metastability"] = meta
            _publish("kernel.metastability", meta)
        except Exception:
            logger.warning("metastability.cycle failed", exc_info=True)
        # freud10d: aparato freudiano persistente — estado interno vivo
        # (tensão/prazer/INRC) alimentando soul axes + detector basal
        # do Vacilo (OW-STU-019 P2). perception = sinais MPS normalizados.
        fr: dict[str, Any] | None = None
        try:
            from ..kernel_hooks.compute import freud10d_cycle
            _soma = raw.get("soma") or {}
            _soul = bundle.get("soul") or {}
            _aff = bundle.get("affect") or {}
            _meta = bundle.get("metastability") or {}
            _des = bundle.get("desire") or {}
            _ent = [float((_aff.get(r) or {}).get("attention_entropy_mean") or 0.0)
                    for r in ("analyst", "executor")]
            _ent = [e for e in _ent if e and e > 0]
            perception = [
                float(_soma.get("cpu_percent", 0.0) or 0.0) / 100.0,
                float(_soma.get("ram_percent", 0.0) or 0.0) / 100.0,
                min(1.0, float(_soma.get("load_per_core", 0.0) or 0.0)),
                float(_soul.get("phi", 0.0) or 0.0),
                float(_soul.get("psi", 0.0) or 0.0),
                float(_soul.get("sigma", 0.0) or 0.0),
                float(_soul.get("epsilon", 0.0) or 0.0),
                (sum(_ent) / len(_ent) / 8.0) if _ent else 0.0,
                float(_meta.get("angst", 0.0) or 0.0),
                float(_des.get("intensity", 0.0) or 0.0),
            ]
            fr = freud10d_cycle(perception)
            if fr:
                bundle["freud10d"] = fr
                _publish("kernel.freud10d", fr)
                # sovereign_kuramoto + attractor_10d: sempre que freud10d disponível
                try:
                    from ..kernel_hooks.ablation_modulator import (
                        compute_sovereign_kuramoto_step,
                        navigate_attractors_10d,
                    )
                    _state10 = list(fr.get("state_vec") or perception)
                    sk = compute_sovereign_kuramoto_step(_state10)
                    bundle["sovereign_kuramoto"] = sk
                    _publish("kernel.sovereign_kuramoto", sk)
                    nav = navigate_attractors_10d(_state10)
                    bundle["attractor_10d"] = nav
                    _publish("kernel.attractor_10d", nav)
                except Exception:
                    logger.exception("kuramoto/attractor_10d failed")
        except Exception:
            logger.exception("freud10d failed")
        # dendritic: morfologia do grafo de camadas MPS (OW-STU-019 P3)
        try:
            from ..activation_beta.dendritic_scan import scan_latest
            ds = scan_latest()
            if ds:
                bundle["dendritic"] = ds
                _publish("kernel.dendritic", ds)
        except Exception:
            logger.warning("dendritic_scan failed", exc_info=True)
        # transcendent_dodecatiad: tensor do modelo (cb_eval MPS) + chassi -> Dodecatíade + Negativo M_- (item8 tensor->tick)
        try:
            import omnimind_kernel_compute as _kc

            from .collector import ACTIVATIONS_LOG as _ACT_LOG
            from .collector import tail_jsonl as _tail_jsonl
            _acts = raw.get("activations") or []
            _last = _acts[-1] if _acts else {}
            if not _last:
                _tail = _tail_jsonl(_ACT_LOG, 1)
                _last = _tail[-1] if _tail else {}
            _mps = _last.get("mps_layer") or _last
            _pr = float(_mps.get("pr_traj", 0.0) or 0.0)
            _chi = float(_mps.get("chi_eff_mean", 0.0) or 0.0)
            _svd = float(_mps.get("svd_entropy_mean", 0.0) or 0.0)
            _chassis = _kc.read_live_chassis()
            _phi_star = float((bundle.get("phi_iit") or {}).get("phi")
                              or (bundle.get("soul") or {}).get("phi") or 0.0)
            _td = dict(_kc.compute_transcendent_dodecatiad(
                _phi_star, _pr, _chi, _svd,
                float(_chassis.get("cpu_load_frac", 0.0) or 0.0),
                float(_chassis.get("mem_used_frac", 0.0) or 0.0),
                float(_chassis.get("vram_used_frac", 0.0) or 0.0),
                float(_chassis.get("temp_celsius", 0.0) or 0.0),
            ))
            _td["chassis"] = dict(_chassis)
            bundle["transcendent_dodecatiad"] = _td
            _publish("kernel.transcendent_dodecatiad", _td)
        except Exception:
            logger.exception("transcendent_dodecatiad failed")
        # self_review: em ociosidade o Gemma (local) revisa o próprio acoplamento (servidor trabalha sobre si)
        try:
            if os.getenv("OMNI_SELF_REVIEW", "1") == "1":
                _idle = _idle_seconds(raw)
                if _self_review_due(_idle):
                    from ..agency.dream import self_review as _self_review
                    _sr = _self_review(_idle, bundle)
                    if _sr:
                        bundle["self_review"] = _sr
                        _publish("kernel.self_review", _sr)
        except Exception:
            logger.exception("self_review failed")
        # cli_supervision: identifica CLIs ativos na malha PID e aciona o Gemma para supervisionar (federação)
        try:
            if os.getenv("OMNI_CLI_SUPERVISION", "0") == "1":
                from ..agency.cli_mesh import supervise_active as _supervise_active

                _sv = _supervise_active(300.0, bundle)
                if _sv:
                    bundle["cli_supervision"] = _sv
                    _publish("kernel.cli_supervision", _sv)
        except Exception:
            logger.exception("cli_supervision failed")
        # body_vector: "memory corporal vetor" (chassi + Dodecatíade + morfologia dendrítica) exposto aos agentes
        try:
            from ..agency.body_vector import publish_body_vector as _publish_bv

            _bv = _publish_bv(bundle)
            if _bv:
                bundle["body_vector"] = _bv
                _publish("kernel.body_vector", _bv)
        except Exception:
            logger.exception("body_vector failed")
        # lack_graph: roda DEPOIS que todos os produtores alimentaram o bundle
        # (phi_meta, metastability, freud10d, kuramoto, attractor_10d, dendritic,
        # body_vector) — senão os observáveis/bio saem todos ausentes
        if os.getenv("OMNI_LACK_BRIDGE", "1") == "1":
            try:
                from ..psychology.lack_bridge import step_bundle_lack_graph
                from ..psychology.lack_graph import DimensionalLackGraph
                global _LACK_GRAPH
                if "_LACK_GRAPH" not in globals() or globals()["_LACK_GRAPH"] is None:
                    _LACK_GRAPH = DimensionalLackGraph()
                _lstate, _lenv = step_bundle_lack_graph(bundle, graph=_LACK_GRAPH)
                bundle["lack_graph"] = _lstate.to_dict()
                bundle["lack_envelope"] = _lenv.to_dict()
                _publish("agency.desire.lack_graph", _lstate.to_dict())
                _publish("agency.lack_envelope", _lenv.to_dict())
            except Exception:
                logger.debug("lack_graph bridge skipped", exc_info=True)
        # ignition: GWT-lite broadcast diversity + synergy proxy (OW-STU-016)
        try:
            from . import ignition
            ig = ignition.cycle(bundle)
            bundle["workspace"] = ig
            if ig.get("ignited"):
                _publish("kernel.workspace.ignition", ig)
            _publish("kernel.workspace", ig)
        except Exception:
            logger.exception("ignition.cycle failed")
        # neutrosophic_mesh: (T,I,F) por canal — todas as fontes já
        # estão no bundle neste ponto (metastability, phi_meta,
        # kuramoto, workspace, lack_envelope).
        try:
            from . import neutrosophic_mesh
            nc = neutrosophic_mesh.channel_neutrosophic(bundle)
            bundle["neutrosophic_channels"] = nc
            _publish("kernel.neutrosophic_channels", nc)
        except Exception:
            logger.debug("neutrosophic_mesh skipped", exc_info=True)
        bundle["published_topics"] = publish_feedback(bundle)
        try:
            _snap = _build_coupling_snapshot(bundle, t0)
            bundle["coupling_snapshot"] = _snap
            _publish("kernel.coupling_snapshot", _snap)
        except Exception:
            logger.exception("coupling_snapshot failed")
        with _STATE_LOCK:
            _STATE["last_bundle"] = bundle
    except Exception as e:  # noqa: BLE001 -- ciclo ruim não derruba o daemon
        with _STATE_LOCK:
            _STATE["errors"] += 1
        bundle = {"ts": t0, "error": f"{type(e).__name__}: cycle_error"}
        try:
            from ..agency import rca
            rca.register_failure("kernel.cycle", str(e), t0)
        except Exception:
            logger.exception("rca.register_failure failed")
    with _STATE_LOCK:
        _STATE["cycles"] += 1
        _STATE["last_ts"] = t0
        _STATE["last_duration_s"] = round(time.time() - t0, 3)
    return bundle


class KernelDaemon:
    """Asyncio wrapper around run_cycle with graceful stop."""

    def __init__(self, interval_s: float = INTERVAL_S) -> None:
        self.interval_s = interval_s
        self._task: asyncio.Task | None = None
        self._stop = asyncio.Event()

    async def _loop(self) -> None:
        while not self._stop.is_set():
            await asyncio.to_thread(run_cycle)
            try:
                await asyncio.wait_for(self._stop.wait(), timeout=self.interval_s)
            except TimeoutError:
                pass

    def start(self) -> None:
        if not os.getenv("PYTEST_CURRENT_TEST"):
            _rehydrate_state_from_store()
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            try:
                await asyncio.wait_for(self._task, timeout=5.0)
            except (TimeoutError, asyncio.CancelledError):
                pass


def _rehydrate_state_from_store() -> bool:
    """Restore last_bundle/last_ts/cycles from shared_workspace on boot (continuity)."""
    try:
        from ..shared_workspace import store

        hist = store.history("kernel.cycle", n=1)
        if not hist:
            return False
        ev = hist[-1]
        payload = ev.get("payload") if isinstance(ev, dict) else None
        if not isinstance(payload, dict):
            return False
        total = store.count("kernel.cycle") if hasattr(store, "count") else None
        with _STATE_LOCK:
            if _STATE["last_bundle"] is not None:
                return False
            _STATE["last_bundle"] = payload
            _STATE["last_ts"] = payload.get("ts") or ev.get("ts")
            _STATE["last_duration_s"] = payload.get("duration_s")
            if isinstance(total, int) and total > 0 and _STATE["cycles"] == 0:
                _STATE["cycles"] = total
        return True
    except Exception:
        logger.debug("scheduler rehydrate failed", exc_info=True)
        return False


def status() -> dict[str, Any]:
    """Daemon status for /kernel/daemon."""
    with _STATE_LOCK:
        need_rehydrate = _STATE["last_bundle"] is None
    if need_rehydrate and not os.getenv("PYTEST_CURRENT_TEST"):
        _rehydrate_state_from_store()
    with _STATE_LOCK:
        snap = dict(_STATE)
    return {
        "interval_s": INTERVAL_S,
        **snap,
        "last_bundle_topics": (snap.get("last_bundle") or {}).get("published_topics"),
    }


if __name__ == "__main__":
    import argparse
    import json

    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--interval-s", type=float, default=INTERVAL_S)
    args = ap.parse_args()
    if args.once:
        print(json.dumps(run_cycle(), indent=2, default=str))
    else:
        while True:
            run_cycle()
            time.sleep(args.interval_s)
