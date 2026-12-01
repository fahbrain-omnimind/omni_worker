"""Tests for omni_coworker.soma.real_noise (real noise & explicit error propagation)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from omni_coworker.soma.real_noise import RealNoiseError, RealNoiseStream


def test_soma_noise_stream_produces_nonconstant_finite_vectors() -> None:
    stream = RealNoiseStream(source="soma")
    assert stream.provenance == "soma:psi_proc"
    v1 = stream.next_vector(16, scale=0.05)
    v2 = stream.next_vector(16, scale=0.05)
    assert v1.shape == (16,)
    assert np.all(np.isfinite(v1))
    assert np.std(v1) > 0.0
    assert not np.allclose(v1, v2)


def test_auto_noise_stream_valid_provenance_and_list() -> None:
    stream = RealNoiseStream(source="auto")
    assert stream.provenance in ("neuro:rem_eeg_1hz", "soma:psi_proc")
    lst = stream.next_list(8, scale=0.1)
    assert len(lst) == 8
    assert all(isinstance(x, float) for x in lst)
    scalar = stream.sample_scalar(scale=0.1)
    assert isinstance(scalar, float)


def test_missing_neuro_source_raises_no_silent_fallback(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.parquet"
    with pytest.raises(RealNoiseError):
        RealNoiseStream(source="neuro", parquet_path=missing)


def test_missing_soma_sources_raises_no_silent_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("omni_coworker.soma.real_noise._psi_probe", lambda: None)
    orig_exists = Path.exists

    def fake_exists(self: Path) -> bool:
        if str(self) == "/proc/stat":
            return False
        return orig_exists(self)

    monkeypatch.setattr(Path, "exists", fake_exists)
    with pytest.raises(RealNoiseError):
        RealNoiseStream(source="soma")
