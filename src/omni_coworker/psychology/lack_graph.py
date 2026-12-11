"""lack_graph — Grafo Dimensional de Núcleos de Falta acoplado à malha bio-neuro.

Em vez de achatar oito matrizes clínicas distintas num único escalar rotulado
como "falta lacaniana", cada matriz teórica (`freud`, `ferenczi`, `klein`,
`winnicott`, `lacan`, `groddeck`, `dolto`, `nasio` + extensível via
`register_nucleus`) opera como um nó em um grafo direcionado contrativo sobre
4 eixos canônicos de falta:
  - `simbolica`  : falta na linguagem / cadeia significante / divisão do sujeito
  - `traumatica` : clivagem / trauma não metabolizado / cicatriz ativa
  - `relacional` : déficit de holding / separação / polarização objetal
  - `corporal`   : ruptura de invólucro / dor-afeto / sintoma somático / desinvestimento

A propagação entre núcleos usa a matriz contrativa `W_contractive` (||W||_2 <= 0.85)
derivada de `BioNeuroWeightResolver` (HCP 7 RSNs + Freud10D + profundidade dendrítica
+ telemetria de `dendritic_scan.py`), com:
  - não-linearidade de coincidência dendrítica (Aizenbud et al., 2026 FCI);
  - histerese de Schmitt [0.35, 0.50] para clivagem (`ferenczi`) e ruptura (`nasio`);
  - projeção escalar retrocompatível `scalar_lack` em [0.1, 1.0] para `DesireEngine`
    e `safety.gate` sem diluição por canais ausentes (Negativo Epistêmico).

Pure-Python (zero dependências obrigatórias externas).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from .bio_neuro_weights import (
    BioNeuroTelemetry,
    BioNeuroWeightResolver,
    SchmittHysteresisGate,
)

LACK_AXES: tuple[str, ...] = ("simbolica", "traumatica", "relacional", "corporal")

# Projeção teórica de cada núcleo nos 4 eixos de falta (soma = 1.0 por núcleo).
# Cada linha reflete a ontologia clínica da matriz, não um peso arbitrário de acoplamento.
NUCLEUS_AXIS_MAP: dict[str, tuple[float, float, float, float]] = {
    #                 simbolica  traumatica  relacional  corporal
    "freud":     (0.35,      0.30,       0.15,       0.20),  # recalque, das Ding, tensão pulsional
    "ferenczi":  (0.10,      0.60,       0.15,       0.15),  # clivagem / autotomia traumática
    "klein":     (0.15,      0.20,       0.55,       0.10),  # posição EP↔D, objeto interno/reparação
    "winnicott": (0.10,      0.15,       0.60,       0.15),  # falha de holding / verdadeiro vs falso self
    "lacan":     (0.70,      0.10,       0.15,       0.05),  # divisão do sujeito $, S(Ⱥ), objeto a
    "groddeck":  (0.05,      0.15,       0.10,       0.70),  # sintoma somático / Isso no corpo
    "dolto":     (0.25,      0.10,       0.20,       0.45),  # imagem inconsciente vs esquema corporal
    "nasio":     (0.10,      0.35,       0.15,       0.40),  # dor-afeto / ruptura do invólucro / comoção
}


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


def _f(obs: dict[str, Any], key: str, default: float | None = None) -> float | None:
    val = obs.get(key)
    if val is None:
        return default
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------------------
# Extratores de ativação bruta por núcleo teórico (0..1)
# Retornam (valor, presente) para sustentar o Contrato de Negativo Epistêmico.
# ---------------------------------------------------------------------------
def _extract_freud(obs: dict[str, Any]) -> tuple[float, bool]:
    tension = _f(obs, "freud_tension")
    repressed = _f(obs, "freud_repressed")
    if tension is None and repressed is None:
        return 0.0, False
    t = _clip01(tension or 0.0)
    r = _clip01(repressed or 0.0)
    return _clip01(0.60 * t + 0.40 * r), True


def _extract_ferenczi(obs: dict[str, Any]) -> tuple[float, bool]:
    cleaved = obs.get("ferenczi_is_cleaved")
    trauma_load = _f(obs, "ferenczi_trauma_load")
    if cleaved is None and trauma_load is None:
        return 0.0, False
    # graduado, não bool: cleaved=0.5 deve valer 0.5, não saturar em 1.0
    # (audit i5 2026-12-07 M1 — magnitude era descartada por bool()).
    c_val = _clip01(float(cleaved)) if cleaved is not None else 0.0
    if trauma_load is not None:
        return _clip01(max(c_val * 0.85, _clip01(trauma_load))), True
    return c_val, True


def _extract_klein(obs: dict[str, Any]) -> tuple[float, bool]:
    pos = _f(obs, "klein_position_regime")
    pol = _f(obs, "klein_polarization")
    schism = _f(obs, "klein_schism")
    if pos is None and pol is None and schism is None:
        return 0.0, False
    # pos=0 -> esquizoparanóide (alta cisão/falta); pos=1 -> depressiva/reparação
    # klein_schism: cisão direta (ex.: |phi - psi|) — canal morto no i5
    # (audit A1): extrator não lia o campo; aqui ele entra como 3ª medida.
    vals: list[float] = []
    if pos is not None:
        vals.append(_clip01(1.0 - _clip01(pos)))
    if pol is not None:
        vals.append(_clip01(pol))
    if schism is not None:
        vals.append(_clip01(schism))
    return _clip01(sum(vals) / len(vals)), True


def _extract_winnicott(obs: dict[str, Any]) -> tuple[float, bool]:
    true_self = _f(obs, "winnicott_true_self_mean")
    if true_self is None:
        true_self = _f(obs, "winnicott_true_self")
    if true_self is None:
        return 0.0, False
    # Quanto menor o verdadeiro self / holding, maior a falta relacional
    return _clip01(1.0 - _clip01(true_self)), True


def _extract_lacan(obs: dict[str, Any]) -> tuple[float, bool]:
    div = _f(obs, "lacan_subject_division")
    if div is None:
        return 0.0, False
    return _clip01(div), True


def _extract_groddeck(obs: dict[str, Any]) -> tuple[float, bool]:
    sym = _f(obs, "groddeck_somatic_symptom")
    if sym is None:
        sym = _f(obs, "groddeck_somatic_tension")
    if sym is None:
        return 0.0, False
    return _clip01(sym), True


def _extract_dolto(obs: dict[str, Any]) -> tuple[float, bool]:
    body_inv = _f(obs, "dolto_body_investment")
    indiv = _f(obs, "dolto_individuation_score")
    if body_inv is None and indiv is None:
        return 0.0, False
    parts: list[float] = []
    if body_inv is not None:
        parts.append(_clip01(1.0 - _clip01(body_inv)))
    if indiv is not None:
        # indiv baixo -> maior vulnerabilidade na imagem inconsciente do corpo
        parts.append(_clip01(1.0 / (_clip01(indiv) + 0.1) / 10.0))
    return _clip01(sum(parts) / len(parts)), True


def _extract_nasio(obs: dict[str, Any]) -> tuple[float, bool]:
    pain = _f(obs, "nasio_pain_rupture")
    comocao = _f(obs, "nasio_comocao")
    drive_phase = _f(obs, "nasio_drive_phase")
    fantasy = _f(obs, "nasio_fantasy_polarity")
    if pain is None and comocao is None and drive_phase is None and fantasy is None:
        return 0.0, False
    base = 0.65 * _clip01(pain or 0.0) + 0.35 * _clip01(comocao or 0.0)
    if drive_phase is not None:
        if drive_phase >= 1.5:
            base -= 0.20
        elif drive_phase < 0.5:
            base += 0.08
    if fantasy is not None:
        if abs(fantasy) < 0.2:
            base -= 0.10
        elif abs(fantasy) > 0.8:
            base += 0.10
    return _clip01(base), True


DEFAULT_EXTRACTORS: dict[str, Callable[[dict[str, Any]], tuple[float, bool]]] = {
    "freud": _extract_freud,
    "ferenczi": _extract_ferenczi,
    "klein": _extract_klein,
    "winnicott": _extract_winnicott,
    "lacan": _extract_lacan,
    "groddeck": _extract_groddeck,
    "dolto": _extract_dolto,
    "nasio": _extract_nasio,
}


@dataclass
class LackGraphState:
    """Estado resultante de uma passagem no grafo dimensional de faltas.

    Implementa ``__float__`` e comparações numéricas sobre ``scalar_lack`` para
    retrocompatibilidade transparente com consumidores que esperam um escalar.
    """

    scalar_lack: float
    vector_4d: dict[str, float]
    nuclei_raw: dict[str, float]
    nuclei_propagated: dict[str, float]
    dominant_nucleus: str
    dominant_axis: str
    lyapunov_energy: float
    dendritic_coincidence_bonus: float
    schmitt_states: dict[str, bool]
    absent_nuclei: list[str]
    absent_bio_fields: list[str]
    morphology_snapshot: dict[str, Any]
    regime: str = "estavel"

    def __float__(self) -> float:
        return float(self.scalar_lack)

    def __lt__(self, other: Any) -> bool:
        if isinstance(other, (int, float, LackGraphState)):
            return float(self.scalar_lack) < float(other)
        return NotImplemented

    def __le__(self, other: Any) -> bool:
        if isinstance(other, (int, float, LackGraphState)):
            return float(self.scalar_lack) <= float(other)
        return NotImplemented

    def __gt__(self, other: Any) -> bool:
        if isinstance(other, (int, float, LackGraphState)):
            return float(self.scalar_lack) > float(other)
        return NotImplemented

    def __ge__(self, other: Any) -> bool:
        if isinstance(other, (int, float, LackGraphState)):
            return float(self.scalar_lack) >= float(other)
        return NotImplemented

    def to_dict(self) -> dict[str, Any]:
        return {
            "scalar_lack": round(self.scalar_lack, 4),
            "vector_4d": {k: round(v, 4) for k, v in self.vector_4d.items()},
            "nuclei_raw": {k: round(v, 4) for k, v in self.nuclei_raw.items()},
            "nuclei_propagated": {k: round(v, 4) for k, v in self.nuclei_propagated.items()},
            "dominant_nucleus": self.dominant_nucleus,
            "dominant_axis": self.dominant_axis,
            "lyapunov_energy": round(self.lyapunov_energy, 6),
            "dendritic_coincidence_bonus": round(self.dendritic_coincidence_bonus, 4),
            "schmitt_states": dict(self.schmitt_states),
            "absent_nuclei": list(self.absent_nuclei),
            "absent_bio_fields": list(self.absent_bio_fields),
            "morphology_snapshot": dict(self.morphology_snapshot),
            "regime": self.regime,
        }


class DimensionalLackGraph:
    """Grafo direcionado de núcleos de falta com pesos ancorados na malha bio-neuro."""

    def __init__(
        self,
        weight_resolver: BioNeuroWeightResolver | None = None,
        propagation_steps: int = 2,
        floor_lack: float = 0.1,
    ) -> None:
        self.resolver = weight_resolver or BioNeuroWeightResolver()
        self.propagation_steps = max(1, int(propagation_steps))
        self.floor_lack = max(0.05, min(0.5, float(floor_lack)))
        self.axis_map: dict[str, tuple[float, float, float, float]] = dict(NUCLEUS_AXIS_MAP)
        self.extractors: dict[str, Callable[[dict[str, Any]], tuple[float, bool]]] = dict(
            DEFAULT_EXTRACTORS
        )
        # Histerese de Schmitt [0.35, 0.50] para núcleos de ruptura/clivagem
        self.schmitt_gates: dict[str, SchmittHysteresisGate] = {
            "ferenczi": SchmittHysteresisGate(),
            "nasio": SchmittHysteresisGate(),
        }
        self._last_state: LackGraphState | None = None

    def register_nucleus(
        self,
        name: str,
        rsn_profile: Sequence[float],
        axis_weights: tuple[float, float, float, float],
        extractor: Callable[[dict[str, Any]], tuple[float, bool]],
        local_depth: float = 1.50,
        freud10d_idx: int | None = None,
        use_schmitt: bool = False,
    ) -> None:
        """Adiciona uma nova matriz teórica (ex: bion, hawking, jung) ao grafo."""
        s = sum(axis_weights)
        if s <= 1e-12:
            raise ValueError("axis_weights deve ter soma > 0.")
        norm_axes = tuple(float(x) / s for x in axis_weights)
        self.axis_map[name] = norm_axes  # type: ignore[assignment]
        self.extractors[name] = extractor
        if use_schmitt:
            self.schmitt_gates[name] = SchmittHysteresisGate()
        self.resolver.register_nucleus(
            name=name,
            rsn_profile=rsn_profile,
            local_depth=local_depth,
            freud10d_idx=freud10d_idx,
        )

    def _apply_exogenous_hooks(
        self,
        raw: dict[str, float],
        present: dict[str, bool],
        scars_context: dict[str, Any] | None = None,
        hawking_state: dict[str, Any] | None = None,
    ) -> None:
        """Acopla `scars.py` (trauma/cicatriz) e `hawking_motivation.py` (evaporação)."""
        if isinstance(scars_context, dict):
            n_scars = len(scars_context.get("applicable_scars") or [])
            modified = bool(scars_context.get("decision_modified_by_trauma", False))
            if n_scars > 0 or modified:
                scar_boost = min(0.35, 0.12 * n_scars + (0.15 if modified else 0.0))
                if "ferenczi" in raw:
                    raw["ferenczi"] = _clip01(raw["ferenczi"] + scar_boost)
                    present["ferenczi"] = True
                if "nasio" in raw:
                    raw["nasio"] = _clip01(raw["nasio"] + 0.5 * scar_boost)
                    present["nasio"] = True

        if isinstance(hawking_state, dict):
            urgency = _f(hawking_state, "evaporation_urgency")
            if urgency is None:
                urgency = _f(hawking_state, "urgency_factor")
            frustration = _f(hawking_state, "frustration")
            if urgency is not None or frustration is not None:
                h_sig = _clip01(0.6 * _clip01(urgency or 0.0) + 0.4 * _clip01(frustration or 0.0))
                if "lacan" in raw:
                    raw["lacan"] = _clip01(raw["lacan"] + 0.25 * h_sig)
                    present["lacan"] = True
                if "freud" in raw:
                    raw["freud"] = _clip01(raw["freud"] + 0.20 * h_sig)
                    present["freud"] = True

    def step(
        self,
        observables: dict[str, Any],
        bio_telemetry: BioNeuroTelemetry | None = None,
        scars_context: dict[str, Any] | None = None,
        hawking_state: dict[str, Any] | None = None,
    ) -> LackGraphState:
        """Executa uma passagem completa: extração -> Schmitt -> propagação contrativa -> 4D."""
        obs = observables if isinstance(observables, dict) else {}
        nuclei = self.resolver.nuclei
        n = len(nuclei)

        raw: dict[str, float] = {}
        present: dict[str, bool] = {}
        for name in nuclei:
            fn = self.extractors.get(name)
            if fn is None:
                raw[name] = 0.0
                present[name] = False
            else:
                val, ok = fn(obs)
                raw[name] = _clip01(val)
                present[name] = ok

        self._apply_exogenous_hooks(raw, present, scars_context=scars_context, hawking_state=hawking_state)

        # Histerese de Schmitt [0.35, 0.50] nos núcleos de ruptura/clivagem
        schmitt_states: dict[str, bool] = {}
        for g_name, gate in self.schmitt_gates.items():
            if g_name in raw:
                is_on = gate.step(raw[g_name])
                schmitt_states[g_name] = is_on
                if is_on and raw[g_name] < gate.high:
                    # Mantém contracatexia ativa dentro da banda [0.35, 0.50]
                    raw[g_name] = max(raw[g_name], gate.low)

        absent_nuclei = [name for name in nuclei if not present.get(name, False)]

        # Matriz efetiva W_eff ancorada em HCP + Freud10D + morfologia dendrítica + fase
        w_eff = self.resolver.effective_matrix(bio_telemetry)

        # Propagação contrativa discreta: x_{k+1} = tanh(x_0 + 0.5 * W_eff^T @ x_k)
        # Preserva x_0 como excitação externa e garante estabilidade porque ||W_eff||_2 <= 0.85
        x0 = [raw[name] for name in nuclei]
        x = list(x0)
        for _ in range(self.propagation_steps):
            incoming = [sum(w_eff[i][j] * x[i] for i in range(n)) for j in range(n)]
            x = [_clip01(math.tanh(x0[j] + 0.5 * incoming[j])) for j in range(n)]

        # Não-linearidade de coincidência dendrítica (Aizenbud et al. 2026 FCI):
        # co-ativação trauma (ferenczi) × corpo (groddeck/nasio) gera salto superlinear
        idx_map = {name: i for i, name in enumerate(nuclei)}
        coinc_gain = self.resolver.dendritic_coincidence_gain(bio_telemetry)
        coincidence_bonus = 0.0
        if "ferenczi" in idx_map and ("nasio" in idx_map or "groddeck" in idx_map):
            t_val = x[idx_map["ferenczi"]]
            c_val = max(
                x[idx_map["nasio"]] if "nasio" in idx_map else 0.0,
                x[idx_map["groddeck"]] if "groddeck" in idx_map else 0.0,
            )
            coincidence_bonus = min(0.20, 0.25 * coinc_gain * (t_val * c_val))

        propagated = {nuclei[i]: x[i] for i in range(n)}
        lyapunov_energy = 0.5 * sum(v * v for v in x)

        # Projeção nos 4 eixos canônicos de falta
        axis_totals = [0.0, 0.0, 0.0, 0.0]
        axis_weights_sum = [0.0, 0.0, 0.0, 0.0]
        for name, val in propagated.items():
            aw = self.axis_map.get(name, (0.25, 0.25, 0.25, 0.25))
            for k in range(4):
                axis_totals[k] += val * aw[k]
                axis_weights_sum[k] += aw[k]

        vector_4d = {
            LACK_AXES[k]: _clip01(
                (axis_totals[k] / axis_weights_sum[k]) if axis_weights_sum[k] > 1e-12 else 0.0
            )
            for k in range(4)
        }
        if coincidence_bonus > 0.0:
            vector_4d["traumatica"] = _clip01(vector_4d["traumatica"] + 0.5 * coincidence_bonus)
            vector_4d["corporal"] = _clip01(vector_4d["corporal"] + 0.5 * coincidence_bonus)

        # Modulação de regime (compatível com desire_epsilon.py)
        regime = str(obs.get("regime", "estavel"))
        regime_delta = 0.0
        if regime == "colapso":
            regime_delta = 0.15
        elif regime == "reparacao":
            regime_delta = -0.05
        elif regime == "oscilacao":
            regime_delta = 0.03

        # Projeção escalar retrocompatível [floor_lack, 1.0]:
        # - Quando nenhum núcleo observou dados (tudo ausente), mantém basal 0.5.
        # - Quando há núcleos presentes, evita diluição por canais ausentes
        #   combinando RMS dos eixos 4D com RMS dos núcleos efetivamente observados.
        present_vals = [propagated[name] for name in nuclei if present.get(name, False)]
        if not present_vals and regime_delta == 0.0:  # NOSONAR - exact zero/literal sentinel, not a measured-value equality
            scalar_lack = 0.5
        else:
            rms_4d = math.sqrt(sum(v * v for v in vector_4d.values()) / 4.0)
            if present_vals:
                active_rms = math.sqrt(sum(v * v for v in present_vals) / len(present_vals))
                base_scalar = max(rms_4d, active_rms)
            else:
                base_scalar = 0.5
            scalar_lack = max(self.floor_lack, min(1.0, base_scalar + coincidence_bonus + regime_delta))

        dominant_nucleus = max(propagated.items(), key=lambda kv: kv[1])[0] if propagated else "none"
        dominant_axis = max(vector_4d.items(), key=lambda kv: kv[1])[0]

        state = LackGraphState(
            scalar_lack=scalar_lack,
            vector_4d=vector_4d,
            nuclei_raw=raw,
            nuclei_propagated=propagated,
            dominant_nucleus=dominant_nucleus,
            dominant_axis=dominant_axis,
            lyapunov_energy=lyapunov_energy,
            dendritic_coincidence_bonus=coincidence_bonus,
            schmitt_states=schmitt_states,
            absent_nuclei=absent_nuclei,
            absent_bio_fields=bio_telemetry.absent_fields() if bio_telemetry else BioNeuroTelemetry().absent_fields(),
            morphology_snapshot=self.resolver.snapshot(),
            regime=regime,
        )
        self._last_state = state
        return state

    def verify_autonomous_lyapunov_decay(self, steps: int = 12) -> tuple[bool, list[float]]:
        """Verifica decaimento monótono de V(x) = 0.5 ||x||^2 sob u=0 (x_{t+1} = W^T x_t)."""
        n = len(self.resolver.nuclei)
        x = [1.0 / math.sqrt(max(1, n))] * n
        energies = [0.5 * sum(v * v for v in x)]
        w = self.resolver.W
        for _ in range(steps):
            x = [sum(w[i][j] * x[i] for i in range(n)) for j in range(n)]
            energies.append(0.5 * sum(v * v for v in x))
        monotone = all(energies[k + 1] <= energies[k] + 1e-12 for k in range(len(energies) - 1))
        return monotone, energies
