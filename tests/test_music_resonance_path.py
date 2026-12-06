from pathlib import Path

import pytest

from omni_coworker.brain.music_resonance import extract_spectral_stream_from_parquet


def test_parquet_path_rejects_parent_traversal() -> None:
    with pytest.raises(ValueError, match=r"\.\."):
        extract_spectral_stream_from_parquet(
            Path("../../outside.parquet"),
            allowed_root=Path("data"),
        )
