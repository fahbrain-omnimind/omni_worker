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
from .lack_graph import DimensionalLackGraph, LackGraphState
from .scars import TraumaIntegration, get_scars

__all__ = [
    "BioNeuroTelemetry",
    "BioNeuroWeightResolver",
    "Desire",
    "DesireAsLackStructure",
    "DesireAsStructuralImpossibility",
    "DesireEngine",
    "DimensionalLackGraph",
    "LackGraphState",
    "SchmittHysteresisGate",
    "TraumaIntegration",
    "get_desire_engine",
    "get_scars",
    "parse_quantum_zz_correlation",
]
