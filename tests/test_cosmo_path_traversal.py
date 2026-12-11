"""Testes de validação de paths no queue do Cosmophysics (S2083).

Cobrem: image_path absoluto/relativo fora das raízes, symlink escapando,
batch_id fora do range, erika_mode não permitido e out_dir restrito.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "cosmo_queue_10k.py"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def cosmo():
    return _load_module("cosmo_queue_10k_under_test", SCRIPT)


def test_resolve_image_path_inside_queue(cosmo, tmp_path):
    root = tmp_path / "queue"
    img = root / "batch_01" / "images"
    img.mkdir(parents=True)
    f = img / "a.png"
    f.write_bytes(b"png")
    assert cosmo._resolve_image_path(str(f), allowed_roots=(root,)) == f.resolve()


def test_resolve_image_path_escape_absolute(cosmo, tmp_path):
    root = tmp_path / "queue"
    root.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        cosmo._resolve_image_path(str(outside), allowed_roots=(root,))


def test_resolve_image_path_escape_relative(cosmo, tmp_path):
    root = tmp_path / "queue"
    root.mkdir()
    with pytest.raises(ValueError):
        cosmo._resolve_image_path("../../etc/passwd", allowed_roots=(root,))


def test_resolve_image_path_symlink_escape(cosmo, tmp_path):
    root = tmp_path / "queue"
    root.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("x", encoding="utf-8")
    link = root / "link.png"
    link.symlink_to(outside)
    with pytest.raises(ValueError):
        cosmo._resolve_image_path(str(link), allowed_roots=(root,))


def test_batch_id_validation(cosmo):
    assert cosmo._validate_batch_id(1) == 1
    assert cosmo._validate_batch_id(cosmo._MAX_BATCH_ID) == cosmo._MAX_BATCH_ID
    for bad in (0, -1, cosmo._MAX_BATCH_ID + 1, "1", True, 1.0, None):
        with pytest.raises(ValueError):
            cosmo._validate_batch_id(bad)


def test_erika_mode_allowlist(cosmo):
    assert cosmo._validate_erika_mode("baseline") == "baseline"
    assert cosmo._validate_erika_mode("alternating_gate") == "alternating_gate"
    for bad in ("../x", "", "Baseline", None, 1):
        with pytest.raises(ValueError):
            cosmo._validate_erika_mode(bad)


def test_out_dir_allowed_and_opt_in(cosmo, tmp_path, monkeypatch):
    assert cosmo._validate_out_dir(None) is None
    assert cosmo._validate_out_dir(tmp_path / "bundle") == (tmp_path / "bundle").resolve()
    with pytest.raises(ValueError):
        cosmo._validate_out_dir(Path("/etc"))
    monkeypatch.setenv("OMNI_ALLOW_OUTSIDE_OUT_DIR", "1")
    assert cosmo._validate_out_dir(Path("/etc")) == Path("/etc").resolve()