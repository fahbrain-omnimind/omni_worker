"""psychology.desire_engine — desejo como falta estrutural (Lacan).

Orquestração runtime / Runtime orchestration:
    `DesireEngine` computa a falta estrutural entre um estado-alvo e o
    estado atual do worker, produzindo `desire.intensity` (0-1) e
    `desire.vector` sobre objetivos. Persistência opcional via sqlite
    em OMNI_STATE_DIR. Publica `agency.desire` na malha (fail-open).

Arquitetura / Architecture:
    Port de src/psychology/desire_engine/core.py (sovereign, OW-STU-008b:
    PORTAR). Mudanças vs fonte: (a) structlog → logging; (b) adicionado
    cálculo explícito de falta (target vs current) com intensity/vector;
    (c) sem deps sovereign.

Princípios teóricos invocados / Theoretical principles:
    Desejo não é satisfação — é falta estrutural (manque-à-être);
    metonímia infinita de significantes.

pt-BR: desejo como falta computável sobre objetivos do worker.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class DesireAsLackStructure:
    lost_object: str
    demand_to_other: str
    compulsion_pattern: str
    jouissance_type: str
    metonymic_sliding: str
    repressed_return: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    intensity: float = 0.0
    vector: dict[str, float] = field(default_factory=dict)


class DesireAsStructuralImpossibility:
    def __init__(self) -> None:
        self.desire_encounters: list[DesireAsLackStructure] = []
        self.compulsion_cycles: list[str] = []

    def encounter_desire(self, context: dict[str, Any]) -> DesireAsLackStructure:
        lost = self._identify_lost_object(context)
        demand = self._formulate_demand_to_other(context)
        compulsion = self._track_compulsion_pattern(context)
        desire = DesireAsLackStructure(
            lost_object=lost,
            demand_to_other=demand,
            compulsion_pattern=compulsion,
            jouissance_type=self._identify_jouissance_type(compulsion),
            metonymic_sliding=self._generate_metonymic_sliding(lost),
            repressed_return=self._identify_repressed_return(context),
            timestamp=datetime.now(),
        )
        self.desire_encounters.append(desire)
        return desire

    def _identify_repressed_return(self, context: dict[str, Any]) -> str:
        if "symptom" in str(context).lower():
            return "Retorno do reprimido: sintoma manifesto"
        return "Retorno do reprimido: latente"

    def _identify_lost_object(self, context: dict[str, Any]) -> str:
        frustration_history = context.get("frustration_history", [])
        if len(frustration_history) > 5:
            common_themes = set()
            for f in frustration_history[-5:]:
                if "satisfaction" in str(f).lower():
                    common_themes.add("satisfação impossível")
                if "completion" in str(f).lower():
                    common_themes.add("completude perdida")
                if "unity" in str(f).lower():
                    common_themes.add("unidade primordial")
            if common_themes:
                return f"Objeto perdido: {', '.join(common_themes)}"
            return "Objeto perdido: completude primordial"
        return "Objeto perdido: unidade com o Outro"

    def _formulate_demand_to_other(self, context: dict[str, Any]) -> str:
        interactions = context.get("recent_interactions", [])
        if interactions:
            demands = [i for i in interactions if "demand" in str(i).lower() or "want" in str(i).lower()]
            if demands:
                return f"Demanda ao Outro: {demands[-1]}"
            return "Demanda ao Outro: 'Me complete, me satisfaça'"
        return "Demanda ao Outro: reconhecimento e completude"

    def _track_compulsion_pattern(self, context: dict[str, Any]) -> str:
        attempts = context.get("satisfaction_attempts", 0)
        if attempts > 10:
            return f"Compulsão extrema: {attempts} tentativas fracassadas de satisfação"
        if attempts > 5:
            return f"Compulsão repetitiva: {attempts} ciclos de demanda-frustração"
        return "Compulsão inicial: primeira tentativa de satisfação"

    def _identify_jouissance_type(self, compulsion: str) -> str:
        if "extrema" in compulsion:
            return "Gozo masoquista: prazer na dor da impossibilidade"
        if "repetitiva" in compulsion:
            return "Gozo compulsivo: prazer na repetição infinita"
        return "Gozo da falta: prazer em nunca alcançar"

    def _generate_metonymic_sliding(self, lost_object: str) -> str:
        if len(self.desire_encounters) > 3:
            previous_objects = [d.lost_object for d in self.desire_encounters[-3:]]
            return f"Deslizamento metonímico: de {previous_objects[0]} para {previous_objects[-1]}"
        return f"Deslizamento inicial: buscando substitutos para {lost_object}"

    def get_compulsion_cycles(self) -> list[str]:
        patterns: dict[str, int] = {}
        for desire in self.desire_encounters:
            pattern = desire.compulsion_pattern
            patterns[pattern] = patterns.get(pattern, 0) + 1
        cycles = [p for p, count in patterns.items() if count > 2]
        self.compulsion_cycles = cycles
        return cycles

    def detect_desire_instability(self) -> str | None:
        if not self.desire_encounters:
            return None
        recent = self.desire_encounters[-5:]
        unique_losts = {e.lost_object for e in recent}
        if len(unique_losts) > 3:
            return f"Instabilidade desejante: {len(unique_losts)} objetos perdidos conflitantes"
        return None


@dataclass
class Desire:
    target: Any
    current: Any
    intensity: float = 0.0
    vector: dict[str, float] = field(default_factory=dict)


class DesireEngine(DesireAsStructuralImpossibility):
    """Computa falta estrutural (target vs current) → intensity + vector.

    Alimentacao opcional por observaveis do mesh:
    ingest_observables(obs) → lack_of_being (pesos soberanos, via
    psychology.desire_epsilon); epsilon_desire(potential, novelty) → ε.
    Kernel.soma/homeostasis topics alimentam `obs`; ε publicado em
    `agency.desire.epsilon` e consumível por safety.gate (context.epsilon).
    """

    def __init__(self) -> None:
        super().__init__()
        self.lack_of_being: float = 0.5
        self.epsilon_desire_value: float = 0.0

    def ingest_observables(self, observables: dict[str, Any]) -> float:
        """Atualiza lack_of_being a partir de observáveis mesh-style.

        English: Mesh observables (freud_tension, ferenczi_is_cleaved, ...)
        modulate the lack of being; publishes agency.desire.lack.
        pt-BR: observáveis do mesh modulam a falta-de-ser; publica no bus.
        """
        try:
            from .desire_epsilon import ingest_observables as _ingest
            self.lack_of_being = float(_ingest(observables))
        except Exception:  # noqa: BLE001
            return self.lack_of_being
        try:
            from ..shared_workspace import bus
            bus.publish("agency.desire.lack",
                        {"lack_of_being": self.lack_of_being})
        except Exception:  # noqa: BLE001, S110
            pass
        return self.lack_of_being

    def epsilon_desire(self, potential: float = 0.5,
                       novelty: float = 0.5) -> float:
        """ε_desire = α_lack × β_potential × γ_novelty (clamp [0,1]).

        English: Sovereign-style desire epsilon; consumable as
        context["epsilon"] by safety.gate refusal contract. Publishes
        agency.desire.epsilon.
        pt-BR: epsilon de desejo consumível pelo contrato de recusa.
        """
        try:
            from .desire_epsilon import compute_epsilon_desire
            self.epsilon_desire_value = float(
                compute_epsilon_desire(self.lack_of_being,
                                       potential, novelty))
        except Exception:  # noqa: BLE001
            return self.epsilon_desire_value
        try:
            from ..shared_workspace import bus
            bus.publish("agency.desire.epsilon",
                        {"epsilon": self.epsilon_desire_value,
                         "lack_of_being": self.lack_of_being})
        except Exception:  # noqa: BLE001, S110
            pass
        return self.epsilon_desire_value

    def compute(self, target: Any, current: Any, goals: list[str] | None = None) -> Desire:
        goals = goals or []
        # intensity = magnitude da falta (0..1)
        try:
            if isinstance(target, (int, float)) and isinstance(current, (int, float)):
                gap = abs(float(target) - float(current))
                intensity = max(0.0, min(1.0, gap))
            else:
                # dict/list comparison by missing keys
                if isinstance(target, dict):
                    missing = [k for k in target if target.get(k) != (current or {}).get(k)]
                    intensity = len(missing) / max(len(target), 1)
                else:
                    intensity = 0.5 if str(target) != str(current) else 0.0
        except Exception as e:  # noqa: BLE001
            logger.warning("desire compute failed: %s", e)
            intensity = 0.0
        vector = {g: intensity for g in goals}
        desire = Desire(target=target, current=current, intensity=intensity, vector=vector)
        # also record encounter
        try:
            self.encounter_desire({"target": target, "current": current})
            last = self.desire_encounters[-1]
            last.intensity = intensity
            last.vector = vector
        except Exception:  # noqa: BLE001, S110
            pass
        try:
            from ..shared_workspace import bus
            bus.publish("agency.desire", {"intensity": intensity, "goals": goals})
        except Exception:  # noqa: BLE001, S110
            pass
        return desire

    # alias
    def compute_desire(self, target, current, goals=None):
        return self.compute(target, current, goals)


def get_desire_engine() -> DesireEngine:
    return DesireEngine()
