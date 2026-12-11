"""Validators leves (stdlib only) para paths/cycles.

Extracados dos scripts de audiencia para que os testes nao precisem de
dependencies pesadas (datasets/statsmodels) em CI leve.
"""

from __future__ import annotations

import numbers
import os
from pathlib import Path
from typing import Iterable

VALID_ERIKA_MODES = frozenset(
    {"baseline", "reflexive", "alternating", "cognitive_gate", "alternating_gate"}
)
MAX_BATCH_ID = 20
MAX_AH_CYCLES = 10_000
MAX_AH_CYCLE_VALUE = 10_000_000


def validate_batch_id(batch_id: int, max_batch_id: int = MAX_BATCH_ID) -> int:
    """Valida batch_id inteiro no range suportado (anti path traversal)."""
    if isinstance(batch_id, bool) or not isinstance(batch_id, int):
        raise ValueError("batch_id deve ser inteiro")
    if not (1 <= batch_id <= max_batch_id):
        raise ValueError(f"batch_id fora do range 1..{max_batch_id}")
    return batch_id


def validate_erika_mode(
    erika_mode: str,
    allowed_modes: frozenset[str] = VALID_ERIKA_MODES,
) -> str:
    """Allowlist de modos Erika (evita '..' em nomes de diretorio)."""
    if erika_mode not in allowed_modes:
        raise ValueError(f"erika_mode nao permitido: {erika_mode!r}")
    return erika_mode


def resolve_image_path(raw_path: str, allowed_roots: Iterable[Path]) -> Path:
    """Resolve image_path e exige que o alvo final fique sob uma raiz permitida.

    Symlinks fora da raiz sao resolvidos e rejeitados (resolve() segue links).
    """
    roots = tuple(Path(r) for r in allowed_roots)
    if not roots:
        raise ValueError("allowed_roots nao pode estar vazio")
    candidate = Path(raw_path)
    resolved = (
        candidate.resolve()
        if candidate.is_absolute()
        else (roots[0] / candidate).resolve()
    )
    for root in roots:
        try:
            resolved.relative_to(root.resolve())
            return resolved
        except ValueError:
            continue
    raise ValueError(f"image_path fora das raizes permitidas: {raw_path!r}")


def validate_out_dir(
    out_dir: Path | None,
    allowed_roots: Iterable[Path],
    allow_outside_env: str = "OMNI_ALLOW_OUTSIDE_OUT_DIR",
) -> Path | None:
    """Valida out_dir contra as raizes permitidas (opt-in explicito)."""
    if out_dir is None:
        return None
    resolved = Path(out_dir).resolve()
    roots = tuple(Path(r) for r in allowed_roots)
    if any(resolved == root or root in resolved.parents for root in roots):
        return resolved
    if os.getenv(allow_outside_env) == "1":
        return resolved
    raise ValueError(
        f"out_dir fora das raizes permitidas; defina {allow_outside_env}=1 "
        "para liberar explicitamente"
    )


def validate_ah_cycles(
    ah_cycles,
    max_cycles: int = MAX_AH_CYCLES,
    max_cycle_value: int = MAX_AH_CYCLE_VALUE,
) -> list[int]:
    """Valida ciclos vindos do arquivo antes de iterar/uni-los."""
    if isinstance(ah_cycles, (str, bytes, bytearray)):
        raise TypeError("ah_cycles deve ser uma sequencia de inteiros")
    try:
        values = list(ah_cycles)
    except TypeError as exc:
        raise TypeError("ah_cycles deve ser iteravel de inteiros") from exc
    if not values:
        raise ValueError("ah_cycles vazio")
    if len(values) > max_cycles:
        raise ValueError(f"ah_cycles excede o limite de {max_cycles} itens")
    validated: list[int] = []
    for ac in values:
        if isinstance(ac, bool) or not isinstance(ac, numbers.Integral):
            raise TypeError("cada ciclo em ah_cycles deve ser inteiro")
        value = int(ac)
        if not (0 <= value <= max_cycle_value):
            raise ValueError(f"ciclo fora do range 0..{max_cycle_value}: {value}")
        validated.append(value)
    return validated