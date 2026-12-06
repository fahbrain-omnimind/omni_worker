"""swap_scheduler — alocação inteligente entre os dois brains na GPU.

English: Periodically checks VRAM headroom and executor idleness. When
VRAM is tight (>= OMNI_SWAP_EVICT_THRESHOLD, default 0.9) and the
executor produced no new activations since the last check, it evicts
the executor (frees ~9-10GB for the analyst's longer windows); when
VRAM frees up (< OMNI_SWAP_RELOAD_THRESHOLD, default 0.75) or the
executor has been unloaded too long (OMNI_SWAP_MAX_UNLOADED_MIN,
default 30), it reloads — but a timed reload still requires VRAM
below the evict threshold, so it never loads a ~9GB model into a GPU
that is already saturated (e.g. by an analyst benchmark run). Never
evicts a busy executor.
pt-BR: Checa periodicamente a folga de VRAM e a ociosidade do executor.
Com VRAM apertada (>= OMNI_SWAP_EVICT_THRESHOLD, default 0.9) e sem
activations novas desde o último check, despeja o executor (libera
~9-10GB p/ janelas maiores do analyst); com folga (<
OMNI_SWAP_RELOAD_THRESHOLD, default 0.75) ou tempo máximo despejado
(OMNI_SWAP_MAX_UNLOADED_MIN, default 30), recarrega — mas o reload
temporizado ainda exige VRAM abaixo do threshold de despejo, para
nunca carregar ~9GB numa GPU já saturada (ex.: benchmark do analyst).
Nunca despeja executor ocupado.
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_EVENT_RETENTION_S = 24 * 3600.0


def _state_path() -> Path:
    base = os.environ.get("OMNI_STATE_DIR")
    root = Path(base) if base else Path(__file__).resolve().parents[3] / "data"
    return root / "swap_scheduler_state.json"


def _vram_ratio() -> float:
    from ..soma.probe import probe

    g = (probe().get("gpu") or {}).get("gpus") or [{}]
    used, total = g[0].get("vram_used_gb", 0.0), g[0].get("vram_total_gb", 1.0)
    return (used or 0.0) / (total or 1.0)


def _vram_free_gb() -> float | None:
    """Free VRAM in GiB from soma probe; None when unavailable."""
    try:
        from ..soma.probe import probe

        g = (probe().get("gpu") or {}).get("gpus") or [{}]
        used, total = g[0].get("vram_used_gb"), g[0].get("vram_total_gb")
        if used is None or total is None or float(total) <= 0:
            return None
        return max(0.0, float(total) - float(used))
    except Exception:  # noqa: BLE001
        return None


def _executor_activations() -> int | None:
    """Cumulative activations counter on the executor; None when unreachable."""
    import httpx

    try:
        from ..brain.server import _base_for_role

        r = httpx.get(f"{_base_for_role('executor')}/health", timeout=5.0)
        return int(r.json().get("activations_buffered", 0))
    except Exception:
        logger.debug("executor health check failed", exc_info=True)
        return None


class SwapScheduler:
    """VRAM-aware evict/reload loop with honest busy detection."""

    def __init__(self, interval_s: int = 600) -> None:
        self.interval_s = int(interval_s)
        self.state: dict[str, Any] = {"executor": "loaded",
                                      "last_evict": None, "last_reload": None,
                                      "checks": 0, "events": [],
                                      "last_activation_count": None}
        self.state_file = _state_path()
        self._load_events()

    def _load_events(self) -> None:
        """Restaura eventos persistidos (sobrevivem a restart do scheduler)."""
        try:
            d = json.loads(self.state_file.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return
        if not isinstance(d, dict):
            return
        evs = d.get("events") or []
        self.state["events"] = [e for e in evs if isinstance(e, dict)]
        if isinstance(d.get("last_evict"), (int, float)):
            self.state["last_evict"] = float(d["last_evict"])
        if isinstance(d.get("last_reload"), (int, float)):
            self.state["last_reload"] = float(d["last_reload"])

    def _persist(self) -> None:
        """Grava eventos (janela 24h) atomicamente p/ consumo do host_state."""
        try:
            now = time.time()
            self.state["events"] = [
                e for e in self.state["events"]
                if isinstance(e.get("t"), (int, float))
                and e["t"] > now - _EVENT_RETENTION_S]
            payload = {k: self.state.get(k) for k in
                       ("executor", "last_evict", "last_reload", "checks",
                        "vram_ratio", "events")}
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.state_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            os.replace(tmp, self.state_file)
        except Exception as exc:  # noqa: BLE001
            logger.debug("swap_scheduler persist failed: %s", exc)

    def _executor_active(self, current: int | None) -> bool:
        """True when the executor produced NEW activations since last tick.

        The upstream counter is cumulative — comparing against the count
        recorded on the previous tick is what makes busy detection honest
        (a single historical generation must not pin the executor forever).
        """
        last = self.state.get("last_activation_count")
        self.state["last_activation_count"] = current
        if current is None:
            return False
        if last is None:
            return current > 0
        return current > last

    def tick(self) -> dict[str, Any]:
        """One scheduler step; returns the new state."""
        import httpx

        from ..brain.server import _base_for_role

        self.state["checks"] += 1
        ratio = _vram_ratio()
        evict_at = float(os.getenv("OMNI_SWAP_EVICT_THRESHOLD", "0.9"))
        reload_at = float(os.getenv("OMNI_SWAP_RELOAD_THRESHOLD", "0.75"))
        min_free_gb = float(os.getenv("OMNI_SWAP_MIN_FREE_GB", "0.0"))
        free_gb = _vram_free_gb() if min_free_gb > 0.0 else None
        # feedback.loop modulation: swap_threshold_delta nudges evict_at
        # (unstable regime → evict earlier for headroom). Fail-open.
        try:
            from ..integration_loop.consumer import latest_modulation
            mod = latest_modulation() or {}
            delta = float(mod.get("swap_threshold_delta") or 0.0)
            evict_at = min(0.97, max(0.5, evict_at - delta))
            self.state["modulation"] = {"swap_threshold_delta": delta,
                                        "cycle_id": mod.get("cycle_id")}
        except Exception as e:  # noqa: BLE001
            logger.debug("modulation failed: %s", e)
            self.state["modulation"] = None
        max_unloaded = float(os.getenv("OMNI_SWAP_MAX_UNLOADED_MIN", "30")) * 60
        base = _base_for_role("executor")

        with httpx.Client(timeout=30.0) as client:
            if self.state["executor"] == "loaded":
                # external unload detection (fail-open)
                try:
                    acts = _executor_activations()
                except Exception:
                    logger.debug("executor health check failed", exc_info=True)
                    acts = None
                if acts is None:
                    self.state["executor"] = "unloaded"
                    self.state["last_evict"] = time.time()
                    self.state["events"].append({"t": time.time(), "evt": "externally_unloaded"})
                    self.state["vram_ratio"] = round(ratio, 3)
                    self._persist()
                    return dict(self.state)
                under_pressure = (
                    (free_gb is not None and free_gb < min_free_gb)
                    if min_free_gb > 0.0
                    else (ratio >= evict_at)
                )
                cooldown_s = float(os.getenv("OMNI_SWAP_COOLDOWN_S", "300"))
                last_reload = self.state.get("last_reload")
                in_cooldown = (
                    isinstance(last_reload, (int, float))
                    and (time.time() - float(last_reload)) < cooldown_s
                )
                if under_pressure and not self._executor_active(acts):
                    if in_cooldown:
                        logger.info("swap: evict suppressed during reload cooldown (vram_ratio=%.3f)", ratio)
                    else:
                        try:
                            r = client.post(f"{base}/erika/unload")
                            ok = r.json().get("status") in ("unloaded", "already_unloaded")
                        except Exception:
                            logger.warning("erika unload POST failed", exc_info=True)
                            ok = False
                        if ok:
                            self.state["executor"] = "unloaded"
                            self.state["last_evict"] = time.time()
                            self.state["events"].append({"t": time.time(), "evt": "evicted"})
                            logger.info("swap: executor evicted (vram_ratio=%.3f)", ratio)
            else:
                unloaded_for = (time.time() - (self.state["last_evict"] or time.time())) \
                    if self.state["last_evict"] else 0.0
                timed = unloaded_for >= max_unloaded and ratio < evict_at
                if ratio <= reload_at or timed:
                    try:
                        r = client.post(f"{base}/erika/reload")
                        ok = r.json().get("status") in ("loaded", "already_loaded")
                    except Exception:
                        logger.warning("erika reload POST failed", exc_info=True)
                        ok = False
                    if ok:
                        self.state["executor"] = "loaded"
                        self.state["last_reload"] = time.time()
                        self.state["events"].append({"t": time.time(), "evt": "reloaded"})
                        logger.info("swap: executor reloaded (vram_ratio=%.3f)", ratio)
        self.state["vram_ratio"] = round(ratio, 3)
        self._persist()
        return dict(self.state)

    def loop(self, once: bool = False) -> None:
        if not self._acquire_lock():
            return
        try:
            while True:
                st = self.tick()
                logger.info(
                    "swap tick checks=%s executor=%s vram=%s events=%d",
                    st.get("checks"), st.get("executor"),
                    st.get("vram_ratio"), len(st.get("events") or []))
                if once:
                    return
                time.sleep(self.interval_s)
        finally:
            self._release_lock()

    def _acquire_lock(self) -> bool:
        """Instância única: evita evict/reload concorrente no mesmo executor."""
        import fcntl
        self._lock_fh = open(  # noqa: SIM115
            self.state_file.with_suffix(".lock"), "w", encoding="utf-8")
        try:
            fcntl.flock(self._lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            self._lock_fh.close()
            self._lock_fh = None
            logger.warning("another swap_scheduler holds the lock — exiting")
            return False

    def _release_lock(self) -> None:
        if getattr(self, "_lock_fh", None) is None:
            return
        try:
            import fcntl
            fcntl.flock(self._lock_fh, fcntl.LOCK_UN)
        except Exception as exc:  # noqa: BLE001
            logger.debug("swap lock release failed: %s", exc)
        finally:
            self._lock_fh.close()
            self._lock_fh = None


if __name__ == "__main__":
    import argparse

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        force=True,
    )
    ap = argparse.ArgumentParser()
    ap.add_argument("--interval-s", type=int, default=600)
    ap.add_argument("--once", action="store_true")
    args = ap.parse_args()
    SwapScheduler(args.interval_s).loop(once=args.once)