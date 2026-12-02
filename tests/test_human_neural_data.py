"""Tests for human neural data loaders (fMRI + EEG)."""

from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
    HAS_PYARROW = True
except ImportError:
    HAS_PYARROW = False

from omni_coworker.psychoanalysis.human_neural_data import (
    EEG_FEATURES,
    FMRI_ALL_NODES,
    available_sources,
    eeg_state_series,
    fmri_node_series,
    fmri_segment_meta,
)


@pytest.fixture
def synthetic_fmri_parquet(tmp_path: Path) -> str:
    """Create a small synthetic fMRI parquet for testing."""
    if not HAS_PYARROW:
        pytest.skip("pyarrow not available")

    # 2 subjects × 1 run × 2 directions × 2 conditions = 8 segment combos
    # Each with 5 TRs = 40 rows
    subjects = ["sub-01", "sub-01", "sub-01", "sub-01",
                "sub-02", "sub-02", "sub-02", "sub-02"]
    directions = ["up", "down"] * 4
    conditions = ["control", "control", "stim", "stim"] * 2
    run_ids = ["r01"] * 8

    rows_per_segment = 5
    data = {
        "subject": [],
        "direction": [],
        "condition": [],
        "run_id": [],
        "tr": [],
    }
    # Add all node columns
    for node in FMRI_ALL_NODES:
        data[node] = []

    for i in range(8):
        for tr in range(rows_per_segment):
            data["subject"].append(subjects[i])
            data["direction"].append(directions[i])
            data["condition"].append(conditions[i])
            data["run_id"].append(run_ids[i])
            data["tr"].append(tr)
            for node in FMRI_ALL_NODES:
                # Deterministic values based on segment and TR
                data[node].append(float(i * 100 + tr + hash(node) % 10))

    table = pa.Table.from_pydict(data)
    path = tmp_path / "synthetic_fmri.parquet"
    pq.write_table(table, path)
    return str(path)


@pytest.fixture
def synthetic_eeg_parquet(tmp_path: Path) -> str:
    """Create a small synthetic EEG parquet for testing."""
    if not HAS_PYARROW:
        pytest.skip("pyarrow not available")

    # 2 subjects, 10 time points each
    subjects = ["sub-01"] * 10 + ["sub-02"] * 10
    t_sec = list(range(10)) * 2
    state_code = [0, 1, 1, 2, 2, 1, 0, 1, 2, 2] * 2
    state_label = ["UNK", "WAKE", "WAKE", "NREM", "NREM", "WAKE", "UNK", "WAKE", "NREM", "NREM"] * 2
    lfp_mean = [100.0 + i * 10 for i in range(20)]
    lfp_std = [10.0 + i for i in range(20)]
    emg = [0.1 + i * 0.01 for i in range(20)]
    rems_count = [0, 0, 1, 0, 0, 1, 0, 0, 0, 1] * 2
    p_slow = [0.0] * 20
    p_delta = [1000.0 + i * 100 for i in range(20)]
    p_theta = [500.0 + i * 50 for i in range(20)]
    p_alpha = [300.0 + i * 30 for i in range(20)]
    p_beta = [200.0 + i * 20 for i in range(20)]
    p_gamma = [100.0 + i * 10 for i in range(20)]

    data = {
        "subject": subjects,
        "t_sec": t_sec,
        "state_code": state_code,
        "state_label": state_label,
        "lfp_mean": lfp_mean,
        "lfp_std": lfp_std,
        "emg": emg,
        "rems_count": rems_count,
        "p_slow": p_slow,
        "p_delta": p_delta,
        "p_theta": p_theta,
        "p_alpha": p_alpha,
        "p_beta": p_beta,
        "p_gamma": p_gamma,
    }

    table = pa.Table.from_pydict(data)
    path = tmp_path / "synthetic_eeg.parquet"
    pq.write_table(table, path)
    return str(path)


def test_fmri_node_series_keys(synthetic_fmri_parquet: str):
    """All required nodes present in output."""
    result = fmri_node_series(path=synthetic_fmri_parquet)
    assert set(result.keys()) == set(FMRI_ALL_NODES)
    for node in FMRI_ALL_NODES:
        assert isinstance(result[node], list)
        assert len(result[node]) > 0


def test_fmri_node_series_dtype_and_shape(synthetic_fmri_parquet: str):
    """Segments are float32 1-D arrays."""
    result = fmri_node_series(path=synthetic_fmri_parquet)
    for segments in result.values():
        for seg in segments:
            assert isinstance(seg, np.ndarray)
            assert seg.dtype == np.float32
            assert seg.ndim == 1
            assert len(seg) == 5  # 5 TRs per segment


def test_fmri_segment_meta_alignment(synthetic_fmri_parquet: str):
    """Metadata aligns with segment order and counts."""
    series = fmri_node_series(path=synthetic_fmri_parquet)
    meta = fmri_segment_meta(path=synthetic_fmri_parquet)

    # Same number of segments
    n_segments = len(next(iter(series.values())))
    assert len(meta) == n_segments

    # Each meta entry has required keys
    for m in meta:
        assert set(m.keys()) == {"subject", "direction", "condition", "run_id", "n_tr"}
        assert m["n_tr"] == 5

    # Segment lengths match meta n_tr
    for segments in series.values():
        for seg, m in zip(segments, meta):
            assert len(seg) == m["n_tr"]


def test_fmri_deterministic_ordering(synthetic_fmri_parquet: str):
    """Calling twice yields identical segment ordering."""
    series1 = fmri_node_series(path=synthetic_fmri_parquet)
    series2 = fmri_node_series(path=synthetic_fmri_parquet)

    for node in FMRI_ALL_NODES:
        for seg1, seg2 in zip(series1[node], series2[node]):
            assert np.array_equal(seg1, seg2)

    meta1 = fmri_segment_meta(path=synthetic_fmri_parquet)
    meta2 = fmri_segment_meta(path=synthetic_fmri_parquet)
    assert meta1 == meta2


def test_eeg_state_series_keys(synthetic_eeg_parquet: str):
    """All required EEG features present."""
    result = eeg_state_series(path=synthetic_eeg_parquet)
    assert set(result.keys()) == set(EEG_FEATURES)
    for feat in EEG_FEATURES:
        assert isinstance(result[feat], list)
        assert len(result[feat]) == 2  # 2 subjects


def test_eeg_state_series_dtypes(synthetic_eeg_parquet: str):
    """EEG segments have correct dtypes."""
    result = eeg_state_series(path=synthetic_eeg_parquet)
    for feat, segments in result.items():
        for seg in segments:
            assert isinstance(seg, np.ndarray)
            assert seg.ndim == 1
            if feat == "state_code":
                assert seg.dtype == np.int32
            else:
                assert seg.dtype == np.float32


def test_eeg_deterministic_ordering(synthetic_eeg_parquet: str):
    """Calling twice yields identical subject ordering."""
    series1 = eeg_state_series(path=synthetic_eeg_parquet)
    series2 = eeg_state_series(path=synthetic_eeg_parquet)

    for feat in EEG_FEATURES:
        for seg1, seg2 in zip(series1[feat], series2[feat]):
            assert np.array_equal(seg1, seg2)


def test_available_sources_file_not_found(tmp_path: Path, monkeypatch):
    """available_sources raises FileNotFoundError when no parquets exist."""
    # Mock the glob patterns to point to empty directory
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()

    def mock_glob(pattern: str):
        return []

    with patch("glob.glob", side_effect=mock_glob):
        with pytest.raises(FileNotFoundError) as exc_info:
            available_sources()
        assert "No human neural data parquets found" in str(exc_info.value)


def test_available_sources_returns_paths(synthetic_fmri_parquet: str, synthetic_eeg_parquet: str, monkeypatch):
    """available_sources returns resolved paths when files exist."""
    # Mock glob to return our synthetic files
    def mock_glob(pattern: str):
        if "fmri" in pattern:
            return [synthetic_fmri_parquet]
        if "eeg" in pattern:
            return [synthetic_eeg_parquet]
        return []

    with patch("glob.glob", side_effect=mock_glob):
        sources = available_sources()
        assert "fmri" in sources
        assert "eeg" in sources
        assert Path(sources["fmri"]).exists()
        assert Path(sources["eeg"]).exists()