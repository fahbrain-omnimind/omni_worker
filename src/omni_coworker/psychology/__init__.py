"""psychology — módulos psicológicos portados do sovereign (CPU/RAM) + Grafo Bio-Neuro de Faltas."""

from .bio_neuro_weights import (
    BioNeuroTelemetry,
    BioNeuroWeightResolver,
    SchmittHysteresisGate,
    parse_quantum_zz_correlation,
)
from .desire_engine import (
    Desire,
    DesireAsLackStructure,
    DesireAsStructuralImpossibility,
    DesireEngine,
    get_desire_engine,
)
from .lack_bridge import (
    observables_from_bundle,
    step_bundle_lack_graph,
    telemetry_from_bundle,
)
from .lack_graph import DimensionalLackGraph, LackGraphState
from .scars import TraumaIntegration, get_scars
from .state_envelope import SCHEMA_V1, StateEnvelope, wrap_lack_graph_state

__all__ = [
    "SCHEMA_V1",
    "BioNeuroTelemetry",
    "BioNeuroWeightResolver",
    "Desire",
    "DesireAsLackStructure",
    "DesireAsStructuralImpossibility",
    "DesireEngine",
    "DimensionalLackGraph",
    "LackGraphState",
    "SchmittHysteresisGate",
    "StateEnvelope",
    "TraumaIntegration",
    "get_desire_engine",
    "get_scars",
    "observables_from_bundle",
    "parse_quantum_zz_correlation",
    "step_bundle_lack_graph",
    "telemetry_from_bundle",
    "wrap_lack_graph_state",
]
