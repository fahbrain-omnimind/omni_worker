"""Regression tests for CodeQL path-injection alerts #34/#36/#37.

User-controlled ``parquet_source`` must never reach a path expression:
escaping inputs are rejected during string containment checks and
per-component ``os.scandir`` resolution inside the allowed root.
"""

from pathlib import Path

import pytest


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _forbid_read_parquet(monkeypatch: pytest.MonkeyPatch) -> None:
    pd = pytest.importorskip("pandas")
    monkeypatch.setattr(
        pd,
        "read_parquet",
        lambda *_a, **_k: pytest.fail("escaping path reached read_parquet"),
    )


@pytest.mark.parametrize(
    "source",
    [
        "../../etc/passwd",
        "../../../etc/hostname",
        "data/../../etc/hostname",
        "/etc/passwd",
        "/etc/../etc/passwd",
        "nonexistent_dir/../../secret.parquet",
    ],
)
def test_parquet_source_escape_rejected_before_file_access(
    monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    pytest.importorskip("torch")
    pytest.importorskip("scipy")
    _forbid_read_parquet(monkeypatch)

    from omni_coworker.brain.music_resonance import (
        extract_spectral_stream_from_parquet,
    )

    with pytest.raises(ValueError):
        extract_spectral_stream_from_parquet(
            source,
            allowed_root=_repo_root() / "data",
        )


def test_parquet_source_absolute_outside_root_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pytest.importorskip("torch")
    pytest.importorskip("scipy")
    _forbid_read_parquet(monkeypatch)

    from omni_coworker.brain.music_resonance import (
        extract_spectral_stream_from_parquet,
    )

    with pytest.raises(ValueError):
        extract_spectral_stream_from_parquet(
            "/tmp/omni_path_test.parquet",
            allowed_root=_repo_root() / "data",
        )


def test_parquet_source_nested_inside_root_accepted(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Legitimate nested paths inside the allowed root still resolve."""
    pytest.importorskip("torch")
    pd = pytest.importorskip("pandas")
    pytest.importorskip("scipy")

    from omni_coworker.brain.music_resonance import (
        extract_spectral_stream_from_parquet,
    )

    data_dir = _repo_root() / "data" / ".path_test_tmp"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "clip.parquet").write_bytes(b"fake")
    try:
        df = pd.DataFrame(
            {"rms": [0.1, 0.2, 0.3, 0.4, 0.5], "centroid": [1.0] * 5}
        )
        monkeypatch.setattr(pd, "read_parquet", lambda *_a, **_k: df)

        stream = extract_spectral_stream_from_parquet(
            ".path_test_tmp/clip.parquet",
            allowed_root=_repo_root() / "data",
            max_frames=8,
        )
        assert stream is not None
    finally:
        (data_dir / "clip.parquet").unlink(missing_ok=True)
        data_dir.rmdir()


def test_allowed_root_outside_repo_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    pytest.importorskip("torch")
    pytest.importorskip("scipy")
    _forbid_read_parquet(monkeypatch)

    from omni_coworker.brain.music_resonance import (
        extract_spectral_stream_from_parquet,
    )

    with pytest.raises(ValueError, match="outside repository"):
        extract_spectral_stream_from_parquet(
            "anything.parquet",
            allowed_root=tmp_path,
        )
