"""Testes de validacao de paths no queue do Cosmophysics (S2083).

Usam validators puros (stdlib) para nao exigir datasets/statsmodels em CI.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from omni_coworker.security.validators import (
    MAX_BATCH_ID,
    resolve_image_path,
    validate_batch_id,
    validate_erika_mode,
    validate_out_dir,
)


def test_resolve_image_path_inside_queue(tmp_path):
    root = tmp_path / "queue"
    img = root / "batch_01" / "images"
    img.mkdir(parents=True)
    f = img / "a.png"
    f.write_bytes(b"png")
    assert resolve_image_path(str(f), allowed_roots=(root,)) == f.resolve()


def test_resolve_image_path_escape_absolute(tmp_path):
    root = tmp_path / "queue"
    root.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        resolve_image_path(str(outside), allowed_roots=(root,))


def test_resolve_image_path_escape_relative(tmp_path):
    root = tmp_path / "queue"
    root.mkdir()
    with pytest.raises(ValueError):
        resolve_image_path("../../etc/passwd", allowed_roots=(root,))


def test_resolve_image_path_symlink_escape(tmp_path):
    root = tmp_path / "queue"
    root.mkdir()
    outside = tmp_path / "secret.txt"
    outside.write_text("x", encoding="utf-8")
    link = root / "link.png"
    link.symlink_to(outside)
    with pytest.raises(ValueError):
        resolve_image_path(str(link), allowed_roots=(root,))


def test_batch_id_validation():
    assert validate_batch_id(1) == 1
    assert validate_batch_id(MAX_BATCH_ID) == MAX_BATCH_ID
    for bad in (0, -1, MAX_BATCH_ID + 1, "1", True, 1.0, None):
        with pytest.raises(ValueError):
            validate_batch_id(bad)


def test_erika_mode_allowlist():
    assert validate_erika_mode("baseline") == "baseline"
    assert validate_erika_mode("alternating_gate") == "alternating_gate"
    for bad in ("../x", "", "Baseline", None, 1):
        with pytest.raises(ValueError):
            validate_erika_mode(bad)


def test_out_dir_allowed_and_opt_in(tmp_path, monkeypatch):
    assert validate_out_dir(None, (tmp_path,)) is None
    assert validate_out_dir(tmp_path / "bundle", (tmp_path,)) == (tmp_path / "bundle").resolve()
    with pytest.raises(ValueError):
        validate_out_dir(Path("/etc"), (tmp_path,))
    monkeypatch.setenv("OMNI_ALLOW_OUTSIDE_OUT_DIR", "1")
    assert validate_out_dir(Path("/etc"), (tmp_path,)) == Path("/etc").resolve()