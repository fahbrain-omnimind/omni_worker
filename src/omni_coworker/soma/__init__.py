"""Soma: somatic probe and telemetry.

English: Host telemetry (CPU/GPU/RAM/swap/PSI) + persisted probe store.
pt-BR: Telemetria do host (CPU/GPU/RAM/swap/PSI) + store persistido de
sondas.
"""

from __future__ import annotations

from . import somatic_store
from .probe import probe, probe_recorded, probe_with_brain
from .real_noise import RealNoiseError, RealNoiseStream
from .somatic_store import SomaticStore

__all__ = [
    "RealNoiseError",
    "RealNoiseStream",
    "SomaticStore",
    "probe",
    "probe_recorded",
    "probe_with_brain",
    "somatic_store",
]
