from pathlib import Path

import pytest


@pytest.mark.parametrize("source", ["../../../etc/passwd", str(Path("/etc/passwd"))])
def test_parquet_path_must_stay_inside_allowed_root(monkeypatch, source):
    pytest.importorskip("torch")
    pandas = pytest.importorskip("pandas")
    pytest.importorskip("scipy")

    from omni_coworker.brain.music_resonance import extract_spectral_stream_from_parquet

    repo_root = Path(__file__).resolve().parents[1]
    allowed_root = repo_root / "data"
    monkeypatch.setattr(
        pandas,
        "read_parquet",
        lambda *_args, **_kwargs: pytest.fail("outside path must be rejected before reading"),
    )

    with pytest.raises(ValueError, match="escapes allowed directory"):
        extract_spectral_stream_from_parquet(
            source,
            allowed_root=allowed_root,
        )
