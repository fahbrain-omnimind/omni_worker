"""Cosmophysical multimodal observer, real-data ingestion, rendering, benchmark, and sanitized HF export."""
from __future__ import annotations

from omni_coworker.cosmophysics.benchmark import (
    BenchmarkCase,
    circular_block_permutation_corr,
    run_benchmark_suite,
    score_response,
)
from omni_coworker.cosmophysics.export import (
    export_sanitized_bundle,
    sanitize_text,
    upload_bundle_to_hf,
)
from omni_coworker.cosmophysics.ingest import (
    CONTROL_CATALOG,
    PUBLIC_SPACE_WEATHER_IMAGES,
    QUASAR_CATALOG,
    fetch_hf_orbital_dataset,
    fetch_jpl_horizons_ephemeris,
    fetch_nasa_donki_space_weather,
    fetch_public_benchmark_pack,
    fetch_public_space_weather_image,
    fetch_skyview_quasar_image,
    load_omnimind_sismico_snapshots,
)
from omni_coworker.cosmophysics.observer import CosmoObserver, encode_image_data_url
from omni_coworker.cosmophysics.render import (
    render_orbital_dome_png,
    render_predictions_png,
    render_seismic_map_png,
)

__all__ = [
    "CONTROL_CATALOG",
    "PUBLIC_SPACE_WEATHER_IMAGES",
    "QUASAR_CATALOG",
    "BenchmarkCase",
    "CosmoObserver",
    "circular_block_permutation_corr",
    "encode_image_data_url",
    "export_sanitized_bundle",
    "fetch_hf_orbital_dataset",
    "fetch_jpl_horizons_ephemeris",
    "fetch_nasa_donki_space_weather",
    "fetch_public_benchmark_pack",
    "fetch_public_space_weather_image",
    "fetch_skyview_quasar_image",
    "load_omnimind_sismico_snapshots",
    "render_orbital_dome_png",
    "render_predictions_png",
    "render_seismic_map_png",
    "run_benchmark_suite",
    "sanitize_text",
    "score_response",
    "upload_bundle_to_hf",
]
