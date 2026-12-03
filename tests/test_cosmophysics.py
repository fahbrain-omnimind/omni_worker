"""Unit tests for cosmophysics rendering, multimodal encoding, and sanitized export."""
from __future__ import annotations

from pathlib import Path

from omni_coworker.cosmophysics.export import export_sanitized_bundle, sanitize_text
from omni_coworker.cosmophysics.ingest import load_omnimind_sismico_snapshots
from omni_coworker.cosmophysics.observer import encode_image_data_url
from omni_coworker.cosmophysics.render import (
    render_orbital_dome_png,
    render_seismic_map_png,
)
from omni_coworker.server.erika_gguf_server import _extract_prompt_text


def test_extract_prompt_text_multimodal() -> None:
    assert _extract_prompt_text("hello") == "hello"
    parts = [
        {"type": "text", "text": "Inspect quasar"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAA"}},
        {"type": "text", "text": "3C 273"},
    ]
    assert _extract_prompt_text(parts) == "Inspect quasar\n3C 273"


def test_sanitize_text_redacts_paths_and_tokens() -> None:
    raw = "File at /content/omni_worker/secret.json and /home/user/k and token hf_abcdefghij123456"
    cleaned = sanitize_text(raw)
    assert "/content/" not in cleaned
    assert "/home/" not in cleaned
    assert "hf_abcdefghij" not in cleaned
    assert "[REDACTED]" in cleaned


def test_render_and_export_real_sismico_snapshots(tmp_path: Path) -> None:
    snap_dir = Path("/content/omni_worker/staging/omnimind-sismico/data")
    if not snap_dir.is_dir():
        return
    loaded = load_omnimind_sismico_snapshots(local_dir=snap_dir)
    snaps = loaded["snapshots"]
    seis_png = render_seismic_map_png(snaps["events_90d"], snaps["predictions"], out_path=tmp_path / "seis.png")
    orb_png = render_orbital_dome_png(snaps["orbital_signals"], out_path=tmp_path / "orb.png")
    assert seis_png.is_file() and seis_png.stat().st_size > 1000
    assert orb_png.is_file() and orb_png.stat().st_size > 1000
    assert encode_image_data_url(seis_png).startswith("data:image/png;base64,")

    bundle = export_sanitized_bundle(
        out_dir=tmp_path / "bundle",
        title="Test Bundle /content/omni_worker",
        analyses=[{"target": "3C 273", "reply": "Found /root/secret", "telemetry": {"mps_layer": {"chi_eff_mean": 10.5}}}],
        image_paths=[seis_png, orb_png],
    )
    readme_text = Path(bundle["readme"]).read_text(encoding="utf-8")
    assert "/content/" not in readme_text
    assert "/root/" not in readme_text
    assert len(bundle["images"]) == 2
