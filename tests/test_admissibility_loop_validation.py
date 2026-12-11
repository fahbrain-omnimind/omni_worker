"""Testes de validacao de ciclos no script de reproducao (S6680).

Usam o validator puro (stdlib) para nao exigir statsmodels em CI.
"""

from __future__ import annotations

import pytest

from omni_coworker.security.validators import (
    MAX_AH_CYCLE_VALUE,
    MAX_AH_CYCLES,
    validate_ah_cycles,
)


def test_validate_ah_cycles_ok():
    assert validate_ah_cycles([1, 2, 3]) == [1, 2, 3]
    assert validate_ah_cycles((4, 5)) == [4, 5]


def test_validate_ah_cycles_rejects_invalid():
    for bad in ([], [-1], [MAX_AH_CYCLE_VALUE + 1], [1.0], [True], "123", None, 123):
        with pytest.raises((TypeError, ValueError)):
            validate_ah_cycles(bad)


def test_validate_ah_cycles_rejects_too_many():
    with pytest.raises(ValueError):
        validate_ah_cycles(list(range(MAX_AH_CYCLES + 1)))