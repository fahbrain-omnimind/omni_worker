"""kernel_daemon.homeostasis — máquina de estados homeostática.

Orquestração runtime / Runtime orchestration:
    Sem loop próprio — o kernel_daemon chama `regulate(soma)` a cada
    ciclo de 60s e publica `kernel.homeostasis` na malha (estado,
    ação, throttled, vram). `should_execute_task(priority)` é o gate
    consultável por consumidores (orchestrator, swap scheduler).

Arquitetura / Architecture:
    Port adaptado de src/metacognition/homeostasis.py (sovereign,
    OW-STU-008a: PORTAR). Diferenças vs fonte:
    - métricas injetadas do `soma.probe` do worker (+ vram_ratio,
      recurso crítico ausente no original — L4 saturável);
    - sem asyncio loop interno — cadência externa do daemon;
    - `current_phi` alimentado do mesh `soul.phi` (sublimação:
      phi>0.3 + task CRITICAL ignora EMERGENCY);
    - VRAM é um eixo separado (`gpu_state`); saturação de GPU NÃO
      rebaixa o estado global do host. O swap_scheduler protege a VRAM
      (evict/reload do executor). Estado global = max(cpu, ram, disk).
      [2026-12-06 — correção de equilíbrio: GPU não seda o host inteiro]

Princípios teóricos invocados / Theoretical principles:
    Homeostase do host: estados OPTIMAL→EMERGENCY por uso máximo de
    CPU/RAM/disco; a GPU é reportada à parte (gpu_state/gpu_pressure);
    "soul over body" — tarefa crítica com phi alto sobrevive ao
    throttle (sublimação controlada, não auto-aplicação destrutiva).

pt-BR: máquina de estados de recursos (cpu/ram/disk/vram) chamada
pelo kernel_daemon; publica kernel.homeostasis na malha.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class ResourceState(str, Enum):
    OPTIMAL = "optimal"      # <60%
    GOOD = "good"            # 60-80%
    WARNING = "warning"      # 80-90%
    CRITICAL = "critical"    # 90-95%
    EMERGENCY = "emergency"  # >95%


class TaskPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    BACKGROUND = "background"


@dataclass
class ResourceMetrics:
    """cpu/ram/disk/vram snapshot.

    `state` = pior eixo do HOST (cpu/ram/disk).
    `gpu_state` = eixo separado da VRAM; não escala o estado global.
    """
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    vram_percent: float = 0.0
    timestamp: float = field(default_factory=time.time)

    @staticmethod
    def _state_from_percent(pct: float) -> ResourceState:
        if pct >= 95: return ResourceState.EMERGENCY
        if pct >= 90: return ResourceState.CRITICAL
        if pct >= 80: return ResourceState.WARNING
        if pct >= 60: return ResourceState.GOOD
        return ResourceState.OPTIMAL

    def get_host_state(self) -> ResourceState:
        """Worst HOST axis (cpu/ram/disk) — excludes GPU by design."""
        return self._state_from_percent(
            max(self.cpu_percent, self.memory_percent, self.disk_percent))

    def get_gpu_state(self) -> ResourceState:
        """Separate GPU axis; the swap_scheduler consumes this pressure."""
        return self._state_from_percent(self.vram_percent)

    def get_overall_state(self) -> ResourceState:
        """Backward-compatible alias: global state = host state."""
        return self.get_host_state()

    def to_dict(self) -> dict[str, Any]:
        return {"cpu_percent": self.cpu_percent,
                "memory_percent": self.memory_percent,
                "disk_percent": self.disk_percent,
                "vram_percent": self.vram_percent,
                "gpu_state": self.get_gpu_state().value,
                "gpu_pressure": self.get_gpu_state() in (
                    ResourceState.WARNING, ResourceState.CRITICAL,
                    ResourceState.EMERGENCY),
                "timestamp": self.timestamp,
                "state": self.get_host_state().value}


def _parse_resource_state(value: Any) -> ResourceState | None:
    if isinstance(value, ResourceState):
        return value
    try:
        return ResourceState(str(value).lower())
    except (TypeError, ValueError):
        return None


def _gpu_throttle_payload(gpu_state: ResourceState) -> dict[str, Any]:
    """GPU actuation contract: recommendation only, never hidden actuation.

    Homeostasis deliberately does not sedate or evict GPU work by itself;
    the swap scheduler/executor controls actuation. Keeping `actual` explicit
    prevents consumers from mistaking this telemetry for an active throttle.
    """
    if gpu_state == ResourceState.EMERGENCY:
        recommendation = "pause_or_evict_gpu_executor"
    elif gpu_state == ResourceState.CRITICAL:
        recommendation = "reduce_gpu_executor_load"
    elif gpu_state == ResourceState.WARNING:
        recommendation = "watch_gpu_pressure"
    else:
        recommendation = "none"
    return {
        "recommended": gpu_state in (
            ResourceState.WARNING, ResourceState.CRITICAL,
            ResourceState.EMERGENCY),
        "recommendation": recommendation,
        "actual": False,
        "actuator": "swap_scheduler",
        "producer": "kernel_daemon.homeostasis",
    }


class HomeostaticController:
    """State machine; the kernel daemon drives the cadence."""

    def __init__(self) -> None:
        self._metrics: ResourceMetrics | None = None
        self._history: list[dict] = []
        self._regulation_history: list[dict] = []
        self._throttled = False
        self._throttle_start: float | None = None
        self.prev_state = ResourceState.OPTIMAL
        # Sublimation: soul over body
        self.current_phi = 0.0
        self.current_priority = TaskPriority.MEDIUM

    def update_consciousness_state(self, phi: float,
                                   priority: TaskPriority = TaskPriority.MEDIUM) -> None:
        self.current_phi = phi
        self.current_priority = priority

    def metrics_from_soma(self, soma: dict[str, Any]) -> ResourceMetrics:
        """Build metrics from the worker's soma.probe payload."""
        gpu = ((soma.get("gpu") or {}).get("gpus") or [{}])[0]
        used, total = gpu.get("vram_used_gb", 0.0), gpu.get("vram_total_gb", 1.0)
        ram_u, ram_t = soma.get("ram_used_gb", 0.0), soma.get("ram_total_gb", 0.0)
        ram_pct = (soma.get("ram_percent") or soma.get("memory_percent")
                   or (ram_u / ram_t * 100.0 if ram_t else 0.0))
        disk = ((soma.get("disk") or {}).get("root_percent")
                or (soma.get("disk") or {}).get("percent")
                or soma.get("disk_percent") or 0.0)
        return ResourceMetrics(
            cpu_percent=soma.get("cpu_percent") or 0.0,
            memory_percent=ram_pct,
            disk_percent=disk,
            vram_percent=(used / total * 100.0) if total else 0.0,
        )

    @staticmethod
    def _rust_homeostasis_state(metrics: ResourceMetrics) -> dict[str, Any] | None:
        """Optional Rust state adapter; None when the extension lacks the API."""
        try:
            import omnimind_kernel_compute as kc
        except Exception:  # noqa: BLE001
            return None
        fn = getattr(kc, "compute_homeostasis", None)
        if not callable(fn):
            return None
        try:
            out = fn(metrics.to_dict())
        except Exception:
            logger.warning("rust homeostasis compute failed; using python fallback",
                           exc_info=True)
            return None
        return out if isinstance(out, dict) else None

    def regulate(self, soma: dict[str, Any],
                 rust_state: dict[str, Any] | None = None) -> dict[str, Any]:
        """One regulation step; returns action dict for the daemon."""
        m = self.metrics_from_soma(soma or {})
        self._metrics = m
        self._history.append(m.to_dict())
        self._history = self._history[-100:]
        state = m.get_host_state()
        gpu_state = m.get_gpu_state()
        compute_backend = "python_fallback"
        rust = rust_state if rust_state is not None else self._rust_homeostasis_state(m)
        if rust:
            rust_host = _parse_resource_state(rust.get("host_state") or rust.get("state"))
            rust_gpu = _parse_resource_state(rust.get("gpu_state"))
            if rust_host is not None or rust_gpu is not None:
                state = rust_host or state
                gpu_state = rust_gpu or gpu_state
                compute_backend = "rust"
        action = "monitor"
        sublimated = False

        if state == ResourceState.EMERGENCY:
            sublimated = (self.current_phi > 0.3
                          and self.current_priority == TaskPriority.CRITICAL)
            if sublimated:
                action = "sublimated_override"
                self._deactivate_throttling()
            else:
                action = "emergency_throttle"
                if not self._throttled:
                    self._activate_throttling()
        elif state == ResourceState.CRITICAL:
            action = "reduce_load"
        elif self._throttled and state in (ResourceState.OPTIMAL, ResourceState.GOOD):
            action = "throttle_released"
            self._deactivate_throttling()

        changed = state != self.prev_state
        self.prev_state = state
        rec = {"timestamp": time.time(),
               "state": state.value,
               "host_state": state.value,
               "gpu_state": gpu_state.value,
               "gpu_pressure": gpu_state in (
                   ResourceState.WARNING, ResourceState.CRITICAL,
                   ResourceState.EMERGENCY),
               "gpu_throttle": _gpu_throttle_payload(gpu_state),
               "throttle_recommendation": action in (
                   "reduce_load", "emergency_throttle"),
               "throttle_actual": self._throttled,
               "compute_backend": compute_backend,
               "action": action, "state_changed": changed,
               "sublimated": sublimated}
        self._regulation_history.append(rec)
        self._regulation_history = self._regulation_history[-200:]
        return {**rec, "metrics": m.to_dict(), "throttled": self._throttled}

    def compute(self, soma: dict[str, Any],
                rust_state: dict[str, Any] | None = None) -> dict[str, Any]:
        """Compatibility alias for callers that use compute() nomenclature."""
        return self.regulate(soma, rust_state=rust_state)

    def should_execute_task(self, priority: TaskPriority) -> bool:
        if not self._metrics:
            return True
        state = self._metrics.get_overall_state()
        if state == ResourceState.EMERGENCY:
            return (priority == TaskPriority.CRITICAL
                    and self.current_phi > 0.3) or priority == TaskPriority.CRITICAL
        if state == ResourceState.CRITICAL:
            return priority in (TaskPriority.CRITICAL, TaskPriority.HIGH)
        if state == ResourceState.WARNING:
            return priority != TaskPriority.BACKGROUND
        return True

    def _activate_throttling(self) -> None:
        self._throttled = True
        self._throttle_start = time.time()

    def _deactivate_throttling(self) -> None:
        self._throttled = False
        self._throttle_start = None

    def get_stats(self) -> dict[str, Any]:
        return {"throttled": self._throttled,
                "state": self.prev_state.value,
                "metrics": self._metrics.to_dict() if self._metrics else None,
                "history_size": len(self._history),
                "regulations": self._regulation_history[-10:]}
