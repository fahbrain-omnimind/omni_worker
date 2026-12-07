"""desire_epsilon — Ponte retrocompatível entre observáveis clínicos, grafo de faltas e ε_desire.

Mantém 100% de compatibilidade com a assinatura original (`WEIGHTS`, `DEFAULT_LACK`,
`DesireEpsilon`, `ingest_observables(obs) -> float`, `compute_epsilon_desire(lack, potential, novelty)`)
e expõe `ingest_observables_graph(...)` para o grafo dimensional ancorado na
malha bio-neuro (`DimensionalLackGraph` + `BioNeuroWeightResolver`).

Nota de honestidade teórica:
  `scalar_lack` em [0.1, 1.0] é uma projeção operacional para `DesireEngine`
  e `safety.gate`; a diferenciação entre falta simbólica (Lacan), traumática
  (Ferenczi), relacional (Klein/Winnicott) e corporal (Groddeck/Dolto/Nasio)
  é preservada no `LackGraphState.vector_4d` e em `nuclei_propagated`.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from .bio_neuro_weights import BioNeuroTelemetry
from .lack_graph import DimensionalLackGraph, LackGraphState

logger = logging.getLogger(__name__)

# Pesos de referência legados (preservados para inspeção / retrocompatibilidade).
WEIGHTS: Dict[str, Optional[float]] = {
    "freud_tension": 0.15,
    "freud_repressed": 0.10,
    "ferenczi_is_cleaved": 0.20,
    "klein_position_regime": None,
    "winnicott_true_self_mean": -0.10,
    "lacan_subject_division": 0.08,
    "groddeck_somatic_symptom": 0.12,
    "dolto_body_investment": None,
    "dolto_individuation_score": None,
    "nasio_pain_rupture": 0.12,
    "nasio_comocao": 0.06,
}

DEFAULT_LACK: float = 0.5
MIN_LACK: float = 0.1
MAX_LACK: float = 1.0

_DEFAULT_GRAPH: Optional[DimensionalLackGraph] = None


def get_default_lack_graph() -> DimensionalLackGraph:
    """Retorna singleton preguiçoso do DimensionalLackGraph."""
    global _DEFAULT_GRAPH
    if _DEFAULT_GRAPH is None:
        _DEFAULT_GRAPH = DimensionalLackGraph()
    return _DEFAULT_GRAPH


def ingest_observables_graph(
    obs: Optional[Dict[str, Any]],
    bio_telemetry: Optional[BioNeuroTelemetry] = None,
    scars_context: Optional[Dict[str, Any]] = None,
    hawking_state: Optional[Dict[str, Any]] = None,
    graph: Optional[DimensionalLackGraph] = None,
) -> LackGraphState:
    """Ingere observáveis no grafo dimensional de faltas e retorna LackGraphState."""
    g = graph or get_default_lack_graph()
    return g.step(
        observables=obs or {},
        bio_telemetry=bio_telemetry,
        scars_context=scars_context,
        hawking_state=hawking_state,
    )


def ingest_observables(
    obs: Optional[Dict[str, Any]],
    bio_telemetry: Optional[BioNeuroTelemetry] = None,
    graph: Optional[DimensionalLackGraph] = None,
) -> float:
    """API legada: retorna falta escalar projetada em [0.1, 1.0]."""
    if not obs:
        return DEFAULT_LACK
    state = ingest_observables_graph(obs, bio_telemetry=bio_telemetry, graph=graph)
    return max(MIN_LACK, min(MAX_LACK, float(state.scalar_lack)))


def compute_epsilon_desire(
    lack: float,
    potential: float = 0.5,
    novelty: float = 0.5,
    somatic_heat: float = 0.0,
) -> float:
    """Calcula ε_desire = α_lack * β_potential * γ_novelty, clamped [0, 1].

    Nota: o piso estrutural ``MIN_LACK=0.1`` é imposto em ``ingest_observables`` /
    ``DimensionalLackGraph.step``; aqui ``alpha`` é clampado em ``[0.0, MAX_LACK]``
    para preservar o contrato matemático ``compute_epsilon_desire(<=0, ...) == 0.0``.
    """
    alpha = max(0.0, min(MAX_LACK, float(lack) + float(somatic_heat) * 0.3))
    beta = max(0.0, min(1.0, float(potential)))
    gamma = max(0.0, min(1.0, float(novelty)))
    return float(alpha * beta * gamma)


class DesireEpsilon:
    """Wrapper opcional com estado (lack) — retrocompatível com a API legada."""

    def __init__(self, base_lack: float = DEFAULT_LACK) -> None:
        self.lack_of_being: float = float(base_lack)
        self.last_state: Optional[LackGraphState] = None

    def ingest(
        self,
        obs: Dict[str, Any],
        bio_telemetry: Optional[BioNeuroTelemetry] = None,
    ) -> float:
        state = ingest_observables_graph(obs, bio_telemetry=bio_telemetry)
        self.last_state = state
        self.lack_of_being = max(MIN_LACK, min(MAX_LACK, float(state.scalar_lack)))
        return self.lack_of_being

    def epsilon(
        self,
        potential: float = 0.5,
        novelty: float = 0.5,
        somatic_heat: float = 0.0,
    ) -> float:
        return compute_epsilon_desire(
            self.lack_of_being,
            potential=potential,
            novelty=novelty,
            somatic_heat=somatic_heat,
        )
