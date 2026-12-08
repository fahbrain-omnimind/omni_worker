"""psychology.desire_engine — Motor de Desejo com Grafo Dimensional de Faltas Bio-Neuro.

Preserva 100% da API legada do OmniMind Worker (`DesireAsLackStructure`,
`DesireAsStructuralImpossibility`, `Desire`, `DesireEngine.compute`,
`compute_desire`, `encounter_desire`, `get_compulsion_cycles`,
`detect_desire_instability`, `lack_of_being`, `epsilon_desire(potential, novelty)`,
publicação fail-open em `..shared_workspace.bus`) enquanto acopla o
`DimensionalLackGraph` ancorado em `BioNeuroWeightResolver` (HCP 7 RSNs +
Freud10D + `dendritic_morphology` + `dendritic_scan` + contração espectral de Banach).
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional

from . import desire_epsilon
from .bio_neuro_weights import (
    BioNeuroTelemetry,
    BioNeuroWeightResolver,
    parse_quantum_zz_correlation,
)
from .lack_graph import DimensionalLackGraph, LackGraphState

logger = logging.getLogger(__name__)


def _bus_publish(topic: str, payload: Dict[str, Any]) -> None:
    """Publica no shared_workspace.bus em modo fail-open (nunca quebra o runtime)."""
    try:
        from ..shared_workspace import bus  # type: ignore
        bus.publish(topic, payload)
    except Exception:  # noqa: BLE001, S110
        pass


@dataclass
class DesireAsLackStructure:
    """Estrutura de falta multidimensional (preserva campos legados + vetor 4D)."""

    lost_object: str = "Objeto perdido: unidade com o Outro"
    demand_to_other: str = "Demanda ao Outro: reconhecimento e completude"
    compulsion_pattern: str = "Compulsão inicial: primeira tentativa de satisfação"
    jouissance_type: str = "Gozo da falta: prazer em nunca alcançar"
    metonymic_sliding: str = "Deslizamento inicial"
    repressed_return: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    intensity: float = 0.0
    vector: Dict[str, float] = field(default_factory=dict)
    # Campos Bio-Neuro Lack-Graph
    lack_intensity: float = desire_epsilon.DEFAULT_LACK
    object_a_trace: str = "structural_gap"
    vector_4d: Dict[str, float] = field(
        default_factory=lambda: {
            "simbolica": 0.5,
            "traumatica": 0.0,
            "relacional": 0.0,
            "corporal": 0.0,
        }
    )
    dominant_nucleus: str = "lacan"
    dominant_axis: str = "simbolica"


class DesireAsStructuralImpossibility:
    """Impossibilidade estrutural de fechamento total (piso mínimo 0.1 + encontros legados)."""

    def __init__(
        self,
        floor_lack: float = desire_epsilon.MIN_LACK,
        residual_gap: float = desire_epsilon.DEFAULT_LACK,
    ) -> None:
        self.floor_lack: float = float(floor_lack)
        self.residual_gap: float = float(residual_gap)
        self.desire_encounters: List[DesireAsLackStructure] = []
        self.compulsion_cycles: List[str] = []

    def apply_satisfaction(self, satisfaction_level: float) -> float:
        sat = max(0.0, min(1.0, float(satisfaction_level)))
        self.residual_gap = max(self.floor_lack, 1.0 - sat)
        return self.residual_gap

    def encounter_desire(self, context: Dict[str, Any]) -> DesireAsLackStructure:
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

    def _identify_repressed_return(self, context: Dict[str, Any]) -> str:
        if "symptom" in str(context).lower():
            return "Retorno do reprimido: sintoma manifesto"
        return "Retorno do reprimido: latente"

    def _identify_lost_object(self, context: Dict[str, Any]) -> str:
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

    def _formulate_demand_to_other(self, context: Dict[str, Any]) -> str:
        interactions = context.get("recent_interactions", [])
        if interactions:
            demands = [i for i in interactions if "demand" in str(i).lower() or "want" in str(i).lower()]
            if demands:
                return f"Demanda ao Outro: {demands[-1]}"
            return "Demanda ao Outro: 'Me complete, me satisfaça'"
        return "Demanda ao Outro: reconhecimento e completude"

    def _track_compulsion_pattern(self, context: Dict[str, Any]) -> str:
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

    def get_compulsion_cycles(self) -> List[str]:
        patterns: Dict[str, int] = {}
        for desire in self.desire_encounters:
            pattern = desire.compulsion_pattern
            patterns[pattern] = patterns.get(pattern, 0) + 1
        cycles = [p for p, count in patterns.items() if count > 2]
        self.compulsion_cycles = cycles
        return cycles

    def detect_desire_instability(self) -> Optional[str]:
        if not self.desire_encounters:
            return None
        recent = self.desire_encounters[-5:]
        unique_losts = {e.lost_object for e in recent}
        if len(unique_losts) > 3:
            return f"Instabilidade desejante: {len(unique_losts)} objetos perdidos conflitantes"
        return None


@dataclass
class Desire:
    """Vetor de desejo emitido para decisão/agência (legado + bio-neuro 4D)."""

    target: Any = None
    current: Any = None
    intensity: float = 0.0
    vector: Dict[str, float] = field(default_factory=dict)
    description: str = ""
    dominant_axis: str = "simbolica"
    dominant_nucleus: str = "lacan"
    timestamp: float = field(default_factory=time.time)
    metadata: Dict[str, Any] = field(default_factory=dict)


class DesireEngine(DesireAsStructuralImpossibility):
    """Motor de Desejo acoplado ao DimensionalLackGraph e à malha bio-neuro."""

    def __init__(
        self,
        max_phi_theoretical: float = 1.0,
        lack_graph: Optional[DimensionalLackGraph] = None,
    ) -> None:
        super().__init__()
        self.max_phi: float = float(max_phi_theoretical)
        self.lack_graph: DimensionalLackGraph = lack_graph or DimensionalLackGraph()
        self.lack_structure = DesireAsLackStructure()
        self.impossibility = self
        self.lack_of_being: float = desire_epsilon.DEFAULT_LACK
        self.epsilon_desire_value: float = 0.0
        self.last_lack_state: Optional[LackGraphState] = None
        self.bio_telemetry: Optional[BioNeuroTelemetry] = None
        self.history: List[Dict[str, Any]] = []

    def attach_dendritic_telemetry(
        self,
        scan_or_telemetry: Optional[Any] = None,
        quantum_payload: Optional[Any] = None,
    ) -> BioNeuroTelemetry:
        """Anexa telemetria de `dendritic_scan.py`, Kuramoto e/ou JSON quântico |ZZ|."""
        if isinstance(scan_or_telemetry, BioNeuroTelemetry):
            tel = scan_or_telemetry
        elif isinstance(scan_or_telemetry, dict):
            tel = BioNeuroTelemetry.from_dict(scan_or_telemetry)
        else:
            tel = self.lack_graph.resolver.try_read_live_dendritic_scan() or BioNeuroTelemetry()

        if quantum_payload is not None:
            zz = parse_quantum_zz_correlation(quantum_payload)
            if zz is not None:
                tel.quantum_zz = zz

        self.bio_telemetry = tel
        return tel

    def update_bio_weights(
        self,
        empirical_pairs: Iterable[Dict[str, Any]],
        learning_rate: float = 0.15,
    ) -> float:
        """Atualiza pesos da malha de faltas com acoplamentos empíricos (mantendo ||W||_2 <= 0.85)."""
        return self.lack_graph.resolver.update_from_empirical_coupling(
            empirical_pairs,
            learning_rate=learning_rate,
        )

    def ingest_observables(
        self,
        observables: Dict[str, Any],
        bio_telemetry: Optional[BioNeuroTelemetry] = None,
        scars_context: Optional[Dict[str, Any]] = None,
        hawking_state: Optional[Dict[str, Any]] = None,
    ) -> LackGraphState:
        """Ingere observáveis das redes psicanalíticas no grafo dimensional de faltas.

        Retorna ``LackGraphState`` (que também implementa ``__float__`` e comparações
        numéricas contra ``float`` para retrocompatibilidade com código legado).
        """
        tel = bio_telemetry if bio_telemetry is not None else self.bio_telemetry
        state = desire_epsilon.ingest_observables_graph(
            obs=observables,
            bio_telemetry=tel,
            scars_context=scars_context,
            hawking_state=hawking_state,
            graph=self.lack_graph,
        )
        self.last_lack_state = state
        self.lack_of_being = float(state.scalar_lack)
        self.lack_structure.lack_intensity = self.lack_of_being
        self.lack_structure.vector_4d = dict(state.vector_4d)
        self.lack_structure.dominant_nucleus = state.dominant_nucleus
        self.lack_structure.dominant_axis = state.dominant_axis

        _bus_publish("agency.desire.lack", {"lack_of_being": self.lack_of_being})
        _bus_publish("agency.desire.lack_graph", state.to_dict())
        return state

    def update_lack(self, satisfaction_level: float) -> float:
        """Compatibilidade com DesireEngine legado / Rust kernel_compute."""
        self.lack_of_being = self.apply_satisfaction(satisfaction_level)
        self.lack_structure.lack_intensity = self.lack_of_being
        _bus_publish("agency.desire.lack", {"lack_of_being": self.lack_of_being})
        return self.lack_of_being

    def epsilon_desire(
        self,
        potential: Optional[float] = None,
        novelty: Optional[float] = None,
        *,
        current_phi: Optional[float] = None,
        explored_states: Optional[int] = None,
        total_possible_states: int = 100,
        somatic_heat: float = 0.0,
    ) -> float:
        """Calcula ε_desire = α_lack * β_potential * γ_novelty e publica no bus.

        Aceita tanto a assinatura legada ``epsilon_desire(potential=..., novelty=...)``
        quanto a assinatura bio-neuro ``epsilon_desire(current_phi=..., explored_states=..., total_possible_states=...)``.
        """
        if potential is None:
            if current_phi is not None:
                beta = max(0.0, min(1.0, 1.0 - (float(current_phi) / max(1e-9, self.max_phi))))
            else:
                beta = 0.5
        else:
            beta = max(0.0, min(1.0, float(potential)))

        if novelty is None:
            if explored_states is not None:
                gamma = max(0.0, min(1.0, 1.0 - (float(explored_states) / max(1, int(total_possible_states)))))
            else:
                gamma = 0.5
        else:
            gamma = max(0.0, min(1.0, float(novelty)))

        eps = desire_epsilon.compute_epsilon_desire(
            lack=self.lack_of_being,
            potential=beta,
            novelty=gamma,
            somatic_heat=somatic_heat,
        )
        self.epsilon_desire_value = float(eps)
        entry = {
            "lack_of_being": round(self.lack_of_being, 4),
            "beta": round(beta, 4),
            "gamma": round(gamma, 4),
            "epsilon": round(self.epsilon_desire_value, 4),
            "dominant_nucleus": self.lack_structure.dominant_nucleus,
            "dominant_axis": self.lack_structure.dominant_axis,
            "timestamp": time.time(),
        }
        self.history.append(entry)
        _bus_publish("agency.desire.epsilon", entry)
        return self.epsilon_desire_value

    def emit_desire(self, description: str) -> Desire:
        """Emite objeto Desire enriquecido com eixo e núcleo dominantes."""
        d = Desire(
            description=description,
            intensity=self.epsilon_desire_value or self.lack_of_being,
            dominant_axis=self.lack_structure.dominant_axis,
            dominant_nucleus=self.lack_structure.dominant_nucleus,
            metadata=self.last_lack_state.to_dict() if self.last_lack_state else {},
        )
        _bus_publish(
            "agency.desire",
            {
                "description": d.description,
                "intensity": round(d.intensity, 4),
                "dominant_axis": d.dominant_axis,
                "dominant_nucleus": d.dominant_nucleus,
            },
        )
        return d

    def compute(self, target: Any, current: Any, goals: Optional[List[str]] = None) -> Desire:
        """Computa falta estrutural (target vs current) → intensity + vector (API legada)."""
        goals = goals or []
        try:
            if isinstance(target, (int, float)) and isinstance(current, (int, float)):
                gap = abs(float(target) - float(current))
                intensity = max(0.0, min(1.0, gap))
            elif isinstance(target, dict):
                missing = [k for k in target if target.get(k) != (current or {}).get(k)]
                intensity = len(missing) / max(len(target), 1)
            else:
                intensity = 0.5 if str(target) != str(current) else 0.0
        except Exception as e:  # noqa: BLE001
            logger.warning("desire compute failed: %s", e)
            intensity = 0.0

        vector = {g: intensity for g in goals}
        desire = Desire(
            target=target,
            current=current,
            intensity=intensity,
            vector=vector,
            dominant_axis=self.lack_structure.dominant_axis,
            dominant_nucleus=self.lack_structure.dominant_nucleus,
            metadata=self.last_lack_state.to_dict() if self.last_lack_state else {},
        )
        try:
            self.encounter_desire({"target": target, "current": current})
            last = self.desire_encounters[-1]
            last.intensity = intensity
            last.vector = vector
        except Exception:  # noqa: BLE001, S110
            pass
        rd = None
        try:
            from ..kernel_hooks.compute import rust_desire_cycle
            _sat = max(0.0, 1.0 - float(intensity))
            _phi = float((current or {}).get("phi", 0.0) or 0.0) if isinstance(current, dict) else 0.0
            _sh = float((current or {}).get("somatic_heat", 0.0) or 0.0) if isinstance(current, dict) else 0.0
            rd = rust_desire_cycle(satisfaction_level=_sat, current_phi=_phi, somatic_heat=_sh)
        except Exception:  # noqa: BLE001, S110
            rd = None
        _bus_publish(
            "agency.desire",
            {
                "intensity": intensity,
                "goals": goals,
                "vector": vector,
                "dominant_axis": desire.dominant_axis,
                "dominant_nucleus": desire.dominant_nucleus,
                "lack_state": self.last_lack_state.to_dict() if self.last_lack_state else None,
                "rust_desire": rd,
            },
        )
        return desire

    def compute_desire(self, target: Any, current: Any, goals: Optional[List[str]] = None) -> Desire:
        """Alias retrocompatível para ``compute``."""
        return self.compute(target, current, goals)


_ENGINE_SINGLETON: Optional[DesireEngine] = None


def get_desire_engine() -> DesireEngine:
    """Retorna singleton do DesireEngine."""
    global _ENGINE_SINGLETON
    if _ENGINE_SINGLETON is None:
        _ENGINE_SINGLETON = DesireEngine()
    return _ENGINE_SINGLETON
