"""state_envelope — Contrato portátil StateEnvelope v1 (puro Python, zero deps externas).

Compartilhado entre `omni_worker` e `i5`: encapsula estados operacionais
de psicodinâmica / malha bio-neuro com Contrato de Negativo Epistêmico
(`absent_fields`), proveniência verificável e estatuto explícito de não-diagnóstico.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

SCHEMA_V1: str = "omni.psychopathology.state/v1"
DEFAULT_STATUTE: str = "proxy operacional — não é diagnóstico; requer revisão humana"


@dataclass
class StateEnvelope:
    """Envelope JSON portátil para observabilidade de estado (não-diagnóstico)."""

    domain: str
    state: Dict[str, Any]
    confidence: float = 0.0
    provenance: Dict[str, Any] = field(default_factory=dict)
    absent_fields: List[str] = field(default_factory=list)
    statute: str = DEFAULT_STATUTE
    schema: str = SCHEMA_V1
    ts: float = field(default_factory=time.time)

    def __post_init__(self) -> None:
        self.confidence = max(0.0, min(1.0, float(self.confidence)))
        if not self.statute or not str(self.statute).strip():
            self.statute = DEFAULT_STATUTE
        if self.schema != SCHEMA_V1:
            raise ValueError(f"Unsupported StateEnvelope schema: {self.schema}")
        if not isinstance(self.absent_fields, list):
            self.absent_fields = list(self.absent_fields)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema": self.schema,
            "ts": round(float(self.ts), 3),
            "domain": str(self.domain),
            "state": dict(self.state),
            "confidence": round(self.confidence, 4),
            "provenance": dict(self.provenance),
            "absent_fields": list(self.absent_fields),
            "statute": self.statute,
        }


def wrap_lack_graph_state(
    lack_state: Any,
    sources: Optional[List[str]] = None,
    method: str = "dimensional_lack_graph_v1",
) -> StateEnvelope:
    """Empacota `LackGraphState` em `StateEnvelope v1` preservando ausências."""
    d = lack_state.to_dict() if hasattr(lack_state, "to_dict") else dict(lack_state)
    absent_nuclei = [f"nucleus.{n}" for n in d.get("absent_nuclei", [])]
    absent_bio = [f"bio.{b}" for b in d.get("absent_bio_fields", [])]
    all_absent = absent_nuclei + absent_bio
    present_ratio = max(0.0, 1.0 - (len(d.get("absent_nuclei", [])) / 8.0))
    return StateEnvelope(
        domain="lack_graph",
        state={
            "scalar_lack": d.get("scalar_lack"),
            "vector_4d": d.get("vector_4d"),
            "dominant_nucleus": d.get("dominant_nucleus"),
            "dominant_axis": d.get("dominant_axis"),
            "lyapunov_energy": d.get("lyapunov_energy"),
            "dendritic_coincidence_bonus": d.get("dendritic_coincidence_bonus"),
            "schmitt_states": d.get("schmitt_states"),
            "regime": d.get("regime"),
        },
        confidence=present_ratio,
        provenance={
            "sources": list(sources or ["kernel.freud10d", "kernel.dendritic", "kernel.sovereign_kuramoto"]),
            "method": method,
            "banach_contractive": (d.get("morphology_snapshot") or {}).get("banach_contractive"),
        },
        absent_fields=all_absent,
    )
