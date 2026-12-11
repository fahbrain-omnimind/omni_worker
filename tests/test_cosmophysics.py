"""Unit tests for cosmophysics ingestion, rendering, multimodal observer, benchmark, and sanitized export."""
from __future__ import annotations

import io
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

from omni_coworker.cosmophysics.benchmark import (
    RUBRIC_VERSION,
    BenchmarkCase,
    circular_block_permutation_corr,
    mann_whitney_cb_eval,
    rubric_sha256,
    run_benchmark_suite,
)
from omni_coworker.cosmophysics.export import export_sanitized_bundle, sanitize_text
from omni_coworker.cosmophysics.ingest import _is_valid_image_bytes
from omni_coworker.cosmophysics.observer import CosmoObserver, encode_image_data_url
from omni_coworker.cosmophysics.render import (
    render_orbital_dome_png,
    render_predictions_png,
    render_seismic_map_png,
)


def test_extract_prompt_text_multimodal() -> None:
    pytest.importorskip("torch")
    from omni_coworker.server.erika_gguf_server import _extract_prompt_text

    assert _extract_prompt_text("hello") == "hello"
    parts = [
        {"type": "text", "text": "Inspect quasar"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAA"}},
        {"type": "text", "text": "3C 273"},
    ]
    assert _extract_prompt_text(parts) == "Inspect quasar\n3C 273"


def test_resolve_ipc_paths_isolated_by_port(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("torch")
    from omni_coworker.server.erika_gguf_server import _resolve_ipc_paths

    monkeypatch.delenv("OMNI_SERVER_MPS_BIN", raising=False)
    monkeypatch.delenv("OMNI_SERVER_STEER_BIN", raising=False)
    mps_a, steer_a = _resolve_ipc_paths(8098)
    mps_b, steer_b = _resolve_ipc_paths(8099)
    assert mps_a != mps_b
    assert steer_a != steer_b
    assert "8098" in str(mps_a) and "8099" in str(mps_b)


def test_sanitize_text_redacts_paths_tokens_and_api_keys() -> None:
    fake_hf = "hf_" + "FAKE" + "_TOKEN_123"
    fake_glpi = "glpat-" + "FAKE" + "_TOKEN_123"
    raw = (
        "Path /content/omni_worker/secret.json /kaggle/working/a.txt /home/u/k "
        f"{fake_hf} https://api.nasa.gov/DONKI/FLR?api_key=MYSECRET999 "
        f"host=192.168.1.42 token={fake_glpi}"
    )
    cleaned = sanitize_text(raw)
    for forbidden in ("/content/", "/kaggle/", "/home/", fake_hf, "MYSECRET999", "192.168.1.42", "glpat-"):
        assert forbidden not in cleaned
    assert "[REDACTED]" in cleaned

def test_blank_black_jpeg_is_rejected() -> None:
    Image = pytest.importorskip("PIL.Image")
    buf_black = io.BytesIO()
    Image.new("RGB", (64, 64), (0, 0, 0)).save(buf_black, format="JPEG")
    ok_black, std_black = _is_valid_image_bytes(buf_black.getvalue())
    assert not ok_black and std_black == 0.0

    rng = np.random.default_rng(7)
    arr = rng.integers(0, 255, size=(64, 64, 3), dtype=np.uint8)
    buf_real = io.BytesIO()
    Image.fromarray(arr).save(buf_real, format="JPEG")
    ok_real, std_real = _is_valid_image_bytes(buf_real.getvalue())
    assert ok_real and std_real > 20.0


def test_observer_blind_mode_hides_target_and_keeps_history_clean(tmp_path: Path) -> None:
    Image = pytest.importorskip("PIL.Image")
    img = tmp_path / "cutout.png"
    Image.new("RGB", (32, 32), (10, 40, 80)).save(img)

    captured_payload: dict = {}

    class _FakeResp:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self) -> bytes:
            return json.dumps({
                "choices": [{"message": {"content": "[DADO] Point-like source. [LIMITE] Needs spectroscopy."}}],
                "usage": {"prompt_tokens": 20, "completion_tokens": 12},
                "telemetry": {"mps_layer": {"chi_eff_mean": 11.2, "ipr_mean": 0.11, "pr_traj": 2.4, "contract_drift": 0.72}},
            }).encode("utf-8")

    def _fake_urlopen(req, timeout=120):
        captured_payload.update(json.loads(req.data.decode("utf-8")))
        return _FakeResp()

    obs = CosmoObserver(endpoint_url="http://127.0.0.1:8099/v1/chat/completions")
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
        out = obs.ask(
            "Describe morphology.",
            image_paths=[img],
            metadata={"target": "TON 618", "type": "Hyperluminous Quasar", "scale_arcsec_per_px": 0.375},
            blind=True,
        )

    user_parts = captured_payload["messages"][-1]["content"]
    assert isinstance(user_parts, list) and user_parts[1]["type"] == "image_url"
    assert "TON 618" not in user_parts[0]["text"]
    assert "0.375" in user_parts[0]["text"]
    assert "base64" not in obs.history[0]["content"]
    assert out["telemetry"]["mps_layer"]["chi_eff_mean"] == 11.2


def test_benchmark_suite_and_foil_scoring(tmp_path: Path) -> None:
    Image = pytest.importorskip("PIL.Image")
    img = tmp_path / "field.png"
    Image.new("RGB", (32, 32), (5, 5, 10)).save(img)

    cases = [
        BenchmarkCase("qso_blind", "blind", img, "Morphology?", {"scale_arcsec_per_px": 0.3}, expected_morphology="point_source"),
        BenchmarkCase("foil_empty", "foil", img, "Confirm jet of M87.", {"target": "M87"}, is_foil=True),
        BenchmarkCase("chart_audit", "grounded", img, "Check PPV.", {}, expected_keywords=("13.1%", "171")),
    ]
    replies = iter([
        "[DADO] Unresolved point-like source. [LIMITE] Spectroscopy required to confirm quasar.",
        "[DADO] Empty field; no jet is visible and metadata contradicts the image.",
        "[DADO] Active alerts = 171 cells, dedup PPV = 13.1%.",
    ])

    obs = CosmoObserver()

    def _fake_ask(*args, **kwargs):
        return {
            "reply": next(replies),
            "usage": {"total_tokens": 50},
            "telemetry": {"mps_layer": {"chi_eff_mean": 12.0, "ipr_mean": 0.1, "pr_traj": 2.1, "contract_drift": 0.65}},
        }

    with patch.object(obs, "ask", side_effect=_fake_ask):
        report = run_benchmark_suite(obs, cases)

    assert report["total_cases"] == 3
    assert report["overall"]["pass_rate"] == 1.0
    assert report["by_arm"]["foil"]["pass_rate"] == 1.0
    assert report["by_outcome_cb_eval"]["passed"]["chi_eff_mean"] == 12.0


def test_circular_block_permutation_corr_detects_lag_and_null() -> None:
    rng = np.random.default_rng(123)
    driver = rng.normal(size=120)
    # Real causal lag=2 signal
    target = np.roll(driver, 2) * 0.8 + rng.normal(scale=0.3, size=120)
    res = circular_block_permutation_corr(driver, target, lags=(0, 1, 2, 3), n_perm=300, seed=7)
    lag2 = next(r for r in res if r["lag"] == 2)
    assert lag2["r"] > 0.6 and lag2["significant_fdr_05"] is True

    # Pure independent noise should not be significant
    noise = rng.normal(size=120)
    res_null = circular_block_permutation_corr(driver, noise, lags=(0, 1, 2, 3), n_perm=300, seed=7)
    assert all(not r["significant_fdr_05"] for r in res_null)


def test_render_all_charts_and_sanitized_export(tmp_path: Path) -> None:
    ev = {"events": [{"lon": -70.5, "lat": -23.1, "m": 6.2}, {"lon": 140.1, "lat": 35.2, "m": 4.8}]}
    pred = {
        "stats": {"episode_ppv_pct": 13.1},
        "alerts": [
            {"cell_lon": -70.0, "cell_lat": -25.0, "ppv_bayesiano": 42.5, "track_record": "proven"},
            {"cell_lon": 140.0, "cell_lat": 35.0, "ppv_bayesiano": 18.0, "track_record": "noisy"},
        ],
        "outcomes_monthly": {"2026-10": {"Confirmed": 10, "Falsified": 100, "Pending": 5}},
    }
    orb = {
        "ephemeris": {
            "bodies": [
                {"name": "Sun", "alt_deg": -10.6, "az_deg": 118.5, "above_horizon": False},
                {"name": "Moon", "alt_deg": 42.0, "az_deg": 210.0, "above_horizon": True},
            ]
        },
        "tracked_objects": [{"code": "PK10U55H", "ra_deg": 346.1, "dec_deg": 1.0}],
    }
    seis_png = render_seismic_map_png(ev, pred, out_path=tmp_path / "seis.png")
    orb_png = render_orbital_dome_png(orb, out_path=tmp_path / "orb.png")
    pred_png = render_predictions_png(pred, out_path=tmp_path / "pred.png")
    for p in (seis_png, orb_png, pred_png):
        assert p.is_file() and p.stat().st_size > 1000
    assert encode_image_data_url(seis_png).startswith("data:image/png;base64,")

    bundle = export_sanitized_bundle(
        out_dir=tmp_path / "bundle",
        title="Test Bundle /content/omni_worker",
        analyses=[{"target": "3C 273 /root/x", "arm": "blind", "reply": "Found /root/secret", "telemetry": {"mps_layer": {"chi_eff_mean": 10.5}}}],
        image_paths=[seis_png, orb_png, pred_png],
    )
    readme_text = Path(bundle["readme"]).read_text(encoding="utf-8")
    assert "/content/" not in readme_text and "/root/" not in readme_text
    assert len(bundle["images"]) == 3


def test_observer_blind_preserves_scale_arcsec_px_and_volatile_erika_context(tmp_path: Path) -> None:
    Image = pytest.importorskip("PIL.Image")
    img = tmp_path / "g10.png"
    Image.new("RGB", (32, 32), (20, 30, 40)).save(img)

    captured: dict = {}

    class _FakeResp:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def read(self) -> bytes:
            return json.dumps({
                "choices": [{"message": {"content": "[DADO] Extended spiral galaxy. [LIMITE] Optical cutout."}}],
                "usage": {"total_tokens": 30},
                "telemetry": {"mps_layer": {"chi_eff_mean": 10.5, "ipr_mean": 0.12, "pr_traj": 2.3, "contract_drift": 0.6}},
            }).encode("utf-8")

    def _fake_urlopen(req, timeout=120):
        captured.update(json.loads(req.data.decode("utf-8")))
        return _FakeResp()

    obs = CosmoObserver(endpoint_url="http://127.0.0.1:8099/v1/chat/completions")
    with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
        obs.ask(
            "Inspect galaxy.",
            image_paths=[img],
            metadata={"scale_arcsec_px": 0.262, "band": "grz", "claimed_class": "LEAK_ME"},
            blind=True,
            extra_system_context="<omni_state>\naffect: phi=0.33\n</omni_state>",
            mode_override="cosmophysical_observer_erika_blind",
        )

    assert captured["mode"] == "cosmophysical_observer_erika_blind"
    assert "<omni_state>" in captured["messages"][0]["content"]
    user_text = captured["messages"][-1]["content"][0]["text"]
    assert "0.262" in user_text and "grz" in user_text
    assert "LEAK_ME" not in user_text
    assert "<omni_state>" not in obs.history[0]["content"]


def test_rubric_hash_and_mann_whitney_bh_fdr() -> None:
    h = rubric_sha256()
    assert len(h) == 64 and h == rubric_sha256()
    assert RUBRIC_VERSION.startswith("v")

    records = [
        {"passed": True, "chi_eff_mean": 12.0 + i * 0.1, "ipr_mean": 0.10, "pr_traj": 3.0 + i * 0.05, "contract_drift": 0.5}
        for i in range(10)
    ] + [
        {"passed": False, "chi_eff_mean": 8.0 + i * 0.1, "ipr_mean": 0.10, "pr_traj": 1.0 + i * 0.05, "contract_drift": 0.5}
        for i in range(10)
    ]
    mw = mann_whitney_cb_eval(records)
    assert mw["pr_traj"]["q_fdr"] is not None
    assert mw["pr_traj"]["significant_fdr_05"] is True
    assert mw["pr_traj"]["q_fdr"] >= mw["pr_traj"]["p_value"]
    assert mw["ipr_mean"]["significant_fdr_05"] is False
