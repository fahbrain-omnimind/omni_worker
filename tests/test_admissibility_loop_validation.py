"""Testes de validação de ciclos no script de reprodução (S6680).

Garantem que ah_cycles vazio, não inteiro, fora de range ou excessivo
sejam rejeitados antes do laço de união.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "admissibility_audit" / "reproduce_yochanan_etapa_ii_rigorous.py"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def loop():
    return _load_module("admissibility_loop_under_test", SCRIPT)


def test_validate_ah_cycles_ok(loop):
    assert loop._validate_ah_cycles([1, 2, 3]) == [1, 2, 3]
    assert loop._validate_ah_cycles((4, 5)) == [4, 5]


def test_validate_ah_cycles_rejects_invalid(loop):
    for bad in ([], [-1], [loop.MAX_AH_CYCLE_VALUE + 1], [1.0], [True], "123", None, 123):
        with pytest.raises((TypeError, ValueError)):
            loop._validate_ah_cycles(bad)


def test_validate_ah_cycles_rejects_too_many(loop):
    with pytest.raises(ValueError):
        loop._validate_ah_cycles(list(range(loop.MAX_AH_CYCLES + 1)))