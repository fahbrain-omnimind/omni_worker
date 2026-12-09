"""soma.gpu_wear — Physical GPU thermal wear (Arrhenius + Rainflow) & hysteretic gate.

Ported from `omnimind-kilombo-sovereign` (`thermal.rs:1601-1666`,
`somatic_sensor.py:54-212,330-400`) and adapted for NVIDIA L4 GPU telemetry.

Separates physical degradation (thermal wear rate, duty cycle, thermal shocks,
cohesion with hysteresis) from static VRAM capacity (`vram_ratio`), preventing
false saturation when two models are resident on a cool GPU and catching
compute-bound thermal wear when VRAM is below 90%.
"""
from __future__ import annotations

import json
import logging
import math
import os
import threading
from collections import deque
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import median
from typing import Any, ClassVar

logger = logging.getLogger(__name__)

KB_EV = 8.617333262145e-5
WEAR_FLOOR = 0.05
DT_WEAR_CAP_S = 120.0
DT_ANNEAL_CAP_S = 60.0
GAP_RESET_S = 300.0
LAMBDA_THERMAL_MEM = 0.005
SHOCK_AMP_C = 20.0


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


@dataclass
class WearCalibration:
    """Empirical Arrhenius wear calibration (MetSuperCap INRIM + EDLC Brand1)."""
    k_ref_per_cycle: float = 4.190393e-5
    cycle_s: float = 155.0
    t_ref_k: float = 338.15
    t_base_c: float = 65.0
    ea_ev: float = 0.0201
    alpha: float = 0.269760
    recovery_deep: float = 0.10
    recovery_moderate: float = 0.025
    kb_ev: float = KB_EV

    @property
    def k_eff(self) -> float:
        return self.alpha * self.k_ref_per_cycle / self.cycle_s


class ThermalRainflowFatigue:
    """Online ASTM E1049-85 3-point rainflow cycle counter + Coffin-Manson/Norris-Landzberg."""

    def __init__(
        self,
        ea_ev: float = 0.65,
        q: float = 2.1,
        a_scale: float = 1e6,
        noise_filter_c: float = 1.0,
    ) -> None:
        self.ea_ev = ea_ev
        self.q = q
        self.a_scale = a_scale
        self.noise_filter_c = noise_filter_c
        self.reversals: list[float] = []
        self.cycles_total: int = 0
        self.damage_miner: float = 0.0
        self.max_amp_c: float = 0.0

    def reset_reversals(self) -> None:
        """Clear open reversals across telemetry gaps (> GAP_RESET_S) to avoid spurious shocks."""
        self.reversals.clear()

    def push(self, temp_c: float) -> tuple[float, list[float]]:
        """Push a temperature sample; returns (delta_miner_damage, closed_cycle_amplitudes)."""
        closed_amps: list[float] = []
        delta_damage = 0.0
        if not self.reversals:
            self.reversals.append(temp_c)
            return 0.0, closed_amps
        if abs(temp_c - self.reversals[-1]) < self.noise_filter_c:
            return 0.0, closed_amps
        if len(self.reversals) == 1:
            self.reversals.append(temp_c)
        else:
            slope_prev = self.reversals[-1] - self.reversals[-2]
            slope_curr = temp_c - self.reversals[-1]
            if slope_prev * slope_curr < 0.0:
                self.reversals.append(temp_c)
            else:
                self.reversals[-1] = temp_c

        while len(self.reversals) >= 3:
            s0, s1, s2 = self.reversals[-3], self.reversals[-2], self.reversals[-1]
            amp1 = abs(s1 - s0)
            amp2 = abs(s2 - s1)
            if amp1 <= amp2:
                t_max_k = max(s0, s1) + 273.15
                exp_arg = max(-700.0, min(700.0, -self.ea_ev / (KB_EV * t_max_k)))
                dmg = (amp1 ** self.q) * math.exp(exp_arg) / self.a_scale
                delta_damage += dmg
                self.damage_miner += dmg
                self.cycles_total += 1
                self.max_amp_c = max(self.max_amp_c, amp1)
                closed_amps.append(round(amp1, 3))
                # Close inner reversal pair (s0, s1), keep s2
                self.reversals.pop(-2)
                self.reversals.pop(-2)
            else:
                break
        return delta_damage, closed_amps

    def to_dict(self) -> dict[str, Any]:
        return {
            "cycles_total": self.cycles_total,
            "damage_miner": self.damage_miner,
            "reversals_open": len(self.reversals),
            "max_amp_c": round(self.max_amp_c, 3),
        }

    def state_dict(self) -> dict[str, Any]:
        return {
            "reversals": list(self.reversals[-16:]),
            "cycles_total": self.cycles_total,
            "damage_miner": self.damage_miner,
            "max_amp_c": self.max_amp_c,
        }

    def load_state(self, data: dict[str, Any]) -> None:
        if not isinstance(data, dict):
            return
        revs = data.get("reversals")
        if isinstance(revs, list):
            self.reversals = [float(x) for x in revs if isinstance(x, (int, float))][-16:]
        self.cycles_total = int(data.get("cycles_total") or 0)
        self.damage_miner = float(data.get("damage_miner") or 0.0)
        self.max_amp_c = float(data.get("max_amp_c") or 0.0)


def _instant_cohesion(temp_c: float) -> float:
    """Instantaneous thermal cohesion calibrated for L4 sustained inference (40-120 C)."""
    if temp_c <= 40.0:
        return 1.0
    if temp_c >= 120.0:
        return 0.0
    return 1.0 - (temp_c - 40.0) / 80.0


def _cohesion_regime(cohesion: float) -> str:
    if cohesion >= 0.70:
        return "green"
    if cohesion >= 0.50:
        return "yellow"
    return "red"


class GpuWearGate:
    """Hysteretic macro/temporal wear gate (green / yellow / red)."""

    PRESSURE_MAP: ClassVar[dict[str, float]] = {"green": 0.0, "yellow": 0.5, "red": 1.0}

    def __init__(self) -> None:
        self.state: str = "green"
        self.reason: str = "nominal"
        self.red_enter_streak: int = 0
        self.red_exit_streak: int = 0
        self.yellow_exit_streak: int = 0

    def evaluate(
        self,
        *,
        cohesion: float,
        homeostatic_alert: bool,
        acc_rate_norm_1h: float,
        thermal_duty_1h: float,
        shock_cycles_1h: int,
        excursion: bool,
    ) -> dict[str, Any]:
        sustained_rate_red = acc_rate_norm_1h >= 1.0 and thermal_duty_1h >= 0.8
        if sustained_rate_red:
            self.red_enter_streak += 1
        else:
            self.red_enter_streak = 0

        red_cond = False
        red_reason = ""
        if cohesion < 0.50:
            red_cond, red_reason = True, "cohesion<0.50"
        elif homeostatic_alert:
            red_cond, red_reason = True, "homeostatic_alert"
        elif self.red_enter_streak >= 3:
            red_cond, red_reason = True, "sustained_rate>=1.0_duty>=0.8"
        elif shock_cycles_1h >= 3:
            red_cond, red_reason = True, "shock_cycles_1h>=3"

        yellow_cond = False
        yellow_reason = ""
        if cohesion < 0.70:
            yellow_cond, yellow_reason = True, "cohesion<0.70"
        elif acc_rate_norm_1h >= 0.6:
            yellow_cond, yellow_reason = True, "acc_rate_norm_1h>=0.6"
        elif shock_cycles_1h >= 1:
            yellow_cond, yellow_reason = True, "shock_cycles_1h>=1"
        elif excursion:
            yellow_cond, yellow_reason = True, "rate_excursion_24h"

        if red_cond:
            self.state = "red"
            self.reason = red_reason
            self.red_exit_streak = 0
            self.yellow_exit_streak = 0
        elif self.state == "red":
            if cohesion >= 0.55:
                self.red_exit_streak += 1
            else:
                self.red_exit_streak = 0
            if self.red_exit_streak >= 10:
                self.red_exit_streak = 0
                if yellow_cond:
                    self.state = "yellow"
                    self.reason = yellow_reason
                else:
                    self.state = "green"
                    self.reason = "recovered"
        elif yellow_cond:
            self.state = "yellow"
            self.reason = yellow_reason
            self.yellow_exit_streak = 0
        elif self.state == "yellow":
            self.yellow_exit_streak += 1
            if self.yellow_exit_streak >= 5:
                self.state = "green"
                self.reason = "recovered"
                self.yellow_exit_streak = 0
        else:
            self.state = "green"
            self.reason = "nominal"

        streak = (
            self.red_exit_streak if self.state == "red"
            else (self.yellow_exit_streak if self.state == "yellow" else self.red_enter_streak)
        )
        return {
            "state": self.state,
            "pressure": self.PRESSURE_MAP[self.state],
            "reason": self.reason,
            "hyst_streak": streak,
        }

    def state_dict(self) -> dict[str, Any]:
        return {
            "state": self.state,
            "reason": self.reason,
            "red_enter_streak": self.red_enter_streak,
            "red_exit_streak": self.red_exit_streak,
            "yellow_exit_streak": self.yellow_exit_streak,
        }

    def load_state(self, data: dict[str, Any]) -> None:
        if not isinstance(data, dict):
            return
        st = str(data.get("state") or "green")
        self.state = st if st in self.PRESSURE_MAP else "green"
        self.reason = str(data.get("reason") or "nominal")
        self.red_enter_streak = int(data.get("red_enter_streak") or 0)
        self.red_exit_streak = int(data.get("red_exit_streak") or 0)
        self.yellow_exit_streak = int(data.get("yellow_exit_streak") or 0)


class GpuWearTracker:
    """Stateful physical GPU wear tracker with atomic JSON persistence."""

    def __init__(
        self,
        state_path: Path | None = None,
        calib_path: Path | None = None,
    ) -> None:
        root = Path(__file__).resolve().parents[3]
        self.state_path = state_path or (root / "data" / "gpu_wear_state.json")
        env_calib = os.getenv("OMNI_GPU_WEAR_CALIB_JSON")
        self.calib_path = calib_path or (
            Path(env_calib) if env_calib else (root / "runtime_config" / "gpu_wear_calibration.json")
        )
        self._calib_mtime: float = -1.0
        self.calib = WearCalibration()
        self.cumulative_wear: float = WEAR_FLOOR
        self.thermal_memory: float = 0.0
        self.last_ts: float | None = None
        self.rainflow = ThermalRainflowFatigue()
        self.gate = GpuWearGate()
        # 1h ring of (ts, gross_inc, hot_flag, shock_count) & 24h ring of (ts, acc_rate_norm_1h)
        self._samples_1h: deque[tuple[float, float, int, int]] = deque(maxlen=120)
        self._rates_24h: deque[tuple[float, float]] = deque(maxlen=1440)
        self._lock = threading.Lock()
        self._load_calibration()
        self._load_state()

    def _load_calibration(self) -> None:
        try:
            if not self.calib_path.is_file():
                return
            mt = self.calib_path.stat().st_mtime
            if mt == self._calib_mtime:
                return
            data = json.loads(self.calib_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                self.calib = WearCalibration(
                    k_ref_per_cycle=float(data.get("k_ref_per_cycle", self.calib.k_ref_per_cycle)),
                    cycle_s=float(data.get("cycle_s", self.calib.cycle_s)),
                    t_ref_k=float(data.get("t_ref_k", self.calib.t_ref_k)),
                    t_base_c=float(data.get("t_base_c", self.calib.t_base_c)),
                    ea_ev=float(data.get("ea_ev", self.calib.ea_ev)),
                    alpha=float(data.get("alpha", self.calib.alpha)),
                    recovery_deep=float(data.get("recovery_deep", self.calib.recovery_deep)),
                    recovery_moderate=float(data.get("recovery_moderate", self.calib.recovery_moderate)),
                    kb_ev=float(data.get("kb_ev", KB_EV)),
                )
                self._calib_mtime = mt
        except Exception:
            logger.debug("gpu_wear calibration reload failed; keeping defaults", exc_info=True)

    def _load_state(self) -> None:
        try:
            if not self.state_path.is_file():
                return
            data = json.loads(self.state_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return
            self.cumulative_wear = max(WEAR_FLOOR, min(1.0, float(data.get("cumulative_wear", WEAR_FLOOR))))
            self.thermal_memory = _clip01(float(data.get("thermal_memory", 0.0)))
            self.last_ts = float(data["last_ts"]) if data.get("last_ts") is not None else None
            self.rainflow.load_state(data.get("rainflow") or {})
            self.gate.load_state(data.get("gate") or {})
            for row in (data.get("samples_1h") or [])[-120:]:
                if isinstance(row, list) and len(row) == 4:
                    self._samples_1h.append((float(row[0]), float(row[1]), int(row[2]), int(row[3])))
            for row in (data.get("rates_24h") or [])[-1440:]:
                if isinstance(row, list) and len(row) == 2:
                    self._rates_24h.append((float(row[0]), float(row[1])))
        except Exception:
            logger.warning("gpu_wear state load failed; starting fresh", exc_info=True)

    def _persist(self) -> None:
        try:
            self.state_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "cumulative_wear": self.cumulative_wear,
                "thermal_memory": self.thermal_memory,
                "last_ts": self.last_ts,
                "rainflow": self.rainflow.state_dict(),
                "gate": self.gate.state_dict(),
                "samples_1h": [list(x) for x in self._samples_1h],
                "rates_24h": [list(x) for x in self._rates_24h],
            }
            tmp = self.state_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
            os.replace(tmp, self.state_path)
        except Exception:
            logger.warning("gpu_wear state persist failed", exc_info=True)

    def step(self, gpu: dict[str, Any], ts: float) -> dict[str, Any]:
        """Advance physical wear model by one probe sample (fail-open if temp_c missing)."""
        with self._lock:
            self._load_calibration()
            temp_raw = gpu.get("temp_c") if isinstance(gpu, dict) else None
            if temp_raw is None:
                temp_raw = gpu.get("gpu_temp_c") if isinstance(gpu, dict) else None
            vram_used = gpu.get("vram_used_gb") if isinstance(gpu, dict) else None
            vram_tot = gpu.get("vram_total_gb") if isinstance(gpu, dict) else None
            vram_ratio = (
                round(float(vram_used) / float(vram_tot), 4)
                if isinstance(vram_used, (int, float)) and isinstance(vram_tot, (int, float)) and vram_tot > 0
                else None
            )
            power_w = gpu.get("power_w") if isinstance(gpu, dict) else None
            util_pct = gpu.get("util_percent") if isinstance(gpu, dict) else None

            dt_raw = (ts - self.last_ts) if self.last_ts is not None else 60.0
            dt_raw = max(0.0, float(dt_raw))
            gap_s = round(dt_raw, 2) if dt_raw > GAP_RESET_S else 0.0

            if not isinstance(temp_raw, (int, float)):
                return {
                    "model": "gpu_wear_v1_arrhenius_empirical",
                    "ts": ts,
                    "gpu_temp_c": None,
                    "vram_ratio": vram_ratio,
                    "power_w": power_w,
                    "util_percent": util_pct,
                    "cumulative_wear": round(self.cumulative_wear, 6),
                    "thermal_memory": round(self.thermal_memory, 4),
                    "cohesion": None,
                    "cohesion_regime": self.gate.state,
                    "homeostatic_alert": False,
                    "wear_increment": 0.0,
                    "wear_recovery": 0.0,
                    "acc_rate_1h": 0.0,
                    "acc_rate_norm_1h": 0.0,
                    "thermal_duty_1h": 0.0,
                    "shock_cycles_1h": 0,
                    "rainflow": self.rainflow.to_dict(),
                    "excursion": False,
                    "gate": {
                        "state": self.gate.state,
                        "pressure": GpuWearGate.PRESSURE_MAP[self.gate.state],
                        "reason": "missing_temp_c",
                        "hyst_streak": 0,
                    },
                    "calibration": asdict(self.calib),
                    "gap_s": gap_s,
                }

            temp_c = float(temp_raw)
            temp_k = temp_c + 273.15
            dt_wear = min(DT_WEAR_CAP_S, dt_raw)
            dt_anneal = min(DT_ANNEAL_CAP_S, dt_raw)

            if dt_raw > GAP_RESET_S:
                self.rainflow.reset_reversals()

            # 1. Arrhenius factor f(T)
            exp_arg = max(-700.0, min(700.0, -(self.calib.ea_ev / self.calib.kb_ev) * (1.0 / temp_k - 1.0 / self.calib.t_ref_k)))
            f_t = math.exp(exp_arg)
            k_eff = self.calib.k_eff

            # 2. Gross wear increment + rainflow
            arrh_inc = (k_eff * f_t * dt_wear) if temp_c > self.calib.t_base_c else 0.0
            rf_dmg, closed_amps = self.rainflow.push(temp_c)
            wear_inc = arrh_inc + rf_dmg

            # 3. Annealing recovery in comfort zones (<= 50.5 C deep, <= 60.0 C moderate)
            if temp_c <= 50.5:
                wear_rec = self.calib.recovery_deep * k_eff * f_t * dt_anneal
            elif temp_c <= 60.0:
                wear_rec = self.calib.recovery_moderate * k_eff * f_t * dt_anneal
            else:
                wear_rec = 0.0

            self.cumulative_wear = max(WEAR_FLOOR, min(1.0, self.cumulative_wear + wear_inc - wear_rec))

            # 4. Thermal memory + cohesion
            stress = _clip01((temp_c - 45.0) / 55.0)
            self.thermal_memory = max(self.thermal_memory * math.exp(-LAMBDA_THERMAL_MEM * dt_anneal), stress)
            cohesion = _clip01(_instant_cohesion(temp_c) * (1.0 - 0.15 * self.cumulative_wear - 0.25 * self.thermal_memory))
            coh_regime = _cohesion_regime(cohesion)
            homeo_alert = cohesion < 0.55 and self.cumulative_wear > 0.45

            # 5. Rolling 1h & 24h windows
            shocks_now = sum(1 for a in closed_amps if a >= SHOCK_AMP_C)
            self._samples_1h.append((ts, wear_inc, 1 if temp_c > self.calib.t_base_c else 0, shocks_now))
            cutoff_1h = ts - 3600.0
            while self._samples_1h and self._samples_1h[0][0] < cutoff_1h:
                self._samples_1h.popleft()

            acc_rate_1h = sum(s[1] for s in self._samples_1h)
            ref_1h = k_eff * 3600.0
            acc_rate_norm_1h = (acc_rate_1h / ref_1h) if ref_1h > 0 else 0.0
            thermal_duty_1h = sum(s[2] for s in self._samples_1h) / len(self._samples_1h)
            shock_cycles_1h = sum(s[3] for s in self._samples_1h)

            self._rates_24h.append((ts, acc_rate_norm_1h))
            cutoff_24h = ts - 86400.0
            while self._rates_24h and self._rates_24h[0][0] < cutoff_24h:
                self._rates_24h.popleft()

            # Excursion vs 24h median (requires >= 6h of history to avoid cold-start noise)
            span_24h = (self._rates_24h[-1][0] - self._rates_24h[0][0]) if len(self._rates_24h) >= 2 else 0.0
            if span_24h >= 6.0 * 3600.0:
                med_24h = median(r[1] for r in self._rates_24h)
                excursion = acc_rate_norm_1h > max(0.5, 2.5 * med_24h)
            else:
                excursion = False

            gate_out = self.gate.evaluate(
                cohesion=cohesion,
                homeostatic_alert=homeo_alert,
                acc_rate_norm_1h=acc_rate_norm_1h,
                thermal_duty_1h=thermal_duty_1h,
                shock_cycles_1h=shock_cycles_1h,
                excursion=excursion,
            )

            self.last_ts = ts
            self._persist()

            return {
                "model": "gpu_wear_v1_arrhenius_empirical",
                "ts": ts,
                "gpu_temp_c": round(temp_c, 2),
                "vram_ratio": vram_ratio,
                "power_w": power_w,
                "util_percent": util_pct,
                "cumulative_wear": round(self.cumulative_wear, 6),
                "thermal_memory": round(self.thermal_memory, 4),
                "cohesion": round(cohesion, 4),
                "cohesion_regime": coh_regime,
                "homeostatic_alert": homeo_alert,
                "wear_increment": round(wear_inc, 9),
                "wear_recovery": round(wear_rec, 9),
                "acc_rate_1h": round(acc_rate_1h, 8),
                "acc_rate_norm_1h": round(acc_rate_norm_1h, 4),
                "thermal_duty_1h": round(thermal_duty_1h, 4),
                "shock_cycles_1h": shock_cycles_1h,
                "rainflow": self.rainflow.to_dict(),
                "excursion": excursion,
                "gate": gate_out,
                "calibration": asdict(self.calib),
                "gap_s": gap_s,
            }


_TRACKER: GpuWearTracker | None = None
_TRACKER_LOCK = threading.Lock()


def get_tracker() -> GpuWearTracker:
    global _TRACKER
    with _TRACKER_LOCK:
        if _TRACKER is None:
            _TRACKER = GpuWearTracker()
        return _TRACKER


def reset_tracker() -> None:
    global _TRACKER
    with _TRACKER_LOCK:
        _TRACKER = None
