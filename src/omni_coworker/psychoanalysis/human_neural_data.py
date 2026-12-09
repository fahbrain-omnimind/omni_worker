"""human_neural_data.py — Loaders for human neuroimaging datasets (fMRI perc-imag + REM EEG).

English: data layer for the empirical Markov blanket anchored in human data.
Provides deterministic segment ordering, float32 arrays, and aligned metadata.

pt-BR: camada de dados para o blanket empírico ancorado em dados humanos.
Fornece ordenação determinística de segmentos, arrays float32 e metadados alinhados.

Labels (OW-MATH-001): all loaders are [DADO] — they return measured/verified data.
"""

from __future__ import annotations

import glob
import logging
import os
from typing import Any

import numpy as np

try:
    import pyarrow.parquet as pq
except ImportError:
    pq = None

try:
    import pandas as pd
except ImportError:
    pd = None

log = logging.getLogger(__name__)

# Required fMRI nodes (7 RSNs + 10 poles = 17 nodes)
FMRI_RSN_NODES = (
    "rsn_VIS", "rsn_SMN", "rsn_DAN", "rsn_VAN",
    "rsn_LIM", "rsn_FPN", "rsn_DMN"
)
FMRI_POLE_NODES = (
    "pole_phi", "pole_psi", "pole_omega", "pole_theta",
    "pole_upsilon", "pole_xi", "pole_zeta", "pole_eta",
    "pole_kappa", "pole_lambda"
)
FMRI_ALL_NODES = FMRI_RSN_NODES + FMRI_POLE_NODES

# Required EEG features
EEG_FEATURES = (
    "p_delta", "p_theta", "p_alpha", "p_beta", "p_gamma",
    "lfp_mean", "emg", "rems_count", "state_code"
)

# Cache paths (Hugging Face datasets)
_FMRI_GLOB = (
    "/root/.cache/huggingface/hub/datasets--fabricioslv--omnimind-fmri-percimag-parquets/snapshots/*/fmri_perc_imag_10poles.parquet"
)
_EEG_GLOB = (
    "/root/.cache/huggingface/hub/datasets--fabricioslv--omnimind-rem-eeg-parquets/snapshots/*/rem_eeg_1hz_states.parquet"
)


def _resolve_latest_glob(pattern: str) -> str | None:
    """Resolve the latest snapshot via glob (no hardcoded hash)."""
    matches = glob.glob(pattern)
    if not matches:
        return None
    # Sort by mtime descending to get latest snapshot
    matches.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return matches[0]


def _read_parquet(path: str) -> Any:
    """Read parquet using pyarrow or pandas, whichever is available."""
    if pq is not None:
        return pq.read_table(path)
    if pd is not None:
        return pd.read_parquet(path)
    raise RuntimeError("Neither pyarrow nor pandas available to read parquet")


def _to_numpy(table: Any, columns: list[str]) -> dict[str, np.ndarray]:
    """Convert parquet table columns to numpy arrays."""
    if hasattr(table, "to_pandas"):
        df = table.to_pandas()
    elif hasattr(table, "columns"):
        df = table
    else:
        raise TypeError(f"Unsupported table type: {type(table)}")
    return {col: df[col].to_numpy() for col in columns}


def available_sources() -> dict[str, str]:
    """Resolve local paths of parquet files (HF cache → fallback glob).

    Raises:
        FileNotFoundError: If neither fMRI nor EEG parquet exists.

    Returns:
        Dict with keys 'fmri' and/or 'eeg' pointing to resolved paths.
    """
    result = {}
    fmri_path = _resolve_latest_glob(_FMRI_GLOB)
    eeg_path = _resolve_latest_glob(_EEG_GLOB)

    if fmri_path:
        result["fmri"] = fmri_path
    if eeg_path:
        result["eeg"] = eeg_path

    if not result:
        msg = (
            "No human neural data parquets found. "
            f"Checked fMRI: {_FMRI_GLOB}, EEG: {_EEG_GLOB}"
        )
        log.error(msg)
        raise FileNotFoundError(msg)

    return result


def fmri_node_series(path: str | None = None) -> dict[str, list[np.ndarray]]:
    """fMRI perc-imag → series per node.

    Returns {node_name: [seg_0, seg_1, ...]} where each seg is np.ndarray
    float32 1-D (one segment per subject×run×direction×condition).
    Required nodes: rsn_VIS, rsn_SMN, rsn_DAN, rsn_VAN, rsn_LIM,
    rsn_FPN, rsn_DMN, pole_phi, pole_psi, pole_omega, pole_theta,
    pole_upsilon, pole_xi, pole_zeta, pole_eta, pole_kappa, pole_lambda.
    Segments sorted deterministically (sort by subject, run, direction, condition).

    Args:
        path: Optional explicit path to parquet. If None, resolves from cache.

    Returns:
        Dict mapping node name to list of 1-D float32 arrays (segments).
    """
    if path is None:
        sources = available_sources()
        path = sources.get("fmri")
        if path is None:
            raise FileNotFoundError("fMRI parquet not found in available_sources()")

    table = _read_parquet(path)
    data = _to_numpy(table, ["subject", "direction", "condition", "run_id"] + list(FMRI_ALL_NODES))

    # Build segment keys: (subject, run_id, direction, condition)
    n_rows = len(data["subject"])
    segment_keys = [
        (data["subject"][i], data["run_id"][i], data["direction"][i], data["condition"][i])
        for i in range(n_rows)
    ]

    # Deterministic ordering: sort by subject, run, direction, condition
    unique_segments = sorted(set(segment_keys))
    seg_to_indices: dict[tuple, list[int]] = {seg: [] for seg in unique_segments}
    for idx, key in enumerate(segment_keys):
        seg_to_indices[key].append(idx)

    # Build output: node -> list of segments (float32 1-D arrays)
    result: dict[str, list[np.ndarray]] = {node: [] for node in FMRI_ALL_NODES}
    for seg in unique_segments:
        indices = seg_to_indices[seg]
        for node in FMRI_ALL_NODES:
            vals = data[node][indices].astype(np.float32)
            result[node].append(vals)

    return result


def fmri_segment_meta(path: str | None = None) -> list[dict]:
    """Metadata aligned to the segment order of fmri_node_series.

    Returns [{subject, direction, condition, run_id, n_tr}, ...] in the
    same deterministic order as fmri_node_series segments.

    Args:
        path: Optional explicit path to parquet. If None, resolves from cache.

    Returns:
        List of metadata dicts, one per segment.
    """
    if path is None:
        sources = available_sources()
        path = sources.get("fmri")
        if path is None:
            raise FileNotFoundError("fMRI parquet not found in available_sources()")

    table = _read_parquet(path)
    data = _to_numpy(table, ["subject", "direction", "condition", "run_id"])

    n_rows = len(data["subject"])
    segment_keys = [
        (data["subject"][i], data["run_id"][i], data["direction"][i], data["condition"][i])
        for i in range(n_rows)
    ]

    unique_segments = sorted(set(segment_keys))
    seg_to_indices: dict[tuple, list[int]] = {seg: [] for seg in unique_segments}
    for idx, key in enumerate(segment_keys):
        seg_to_indices[key].append(idx)

    meta = []
    for seg in unique_segments:
        indices = seg_to_indices[seg]
        subject, run_id, direction, condition = seg
        meta.append({
            "subject": subject,
            "direction": direction,
            "condition": condition,
            "run_id": run_id,
            "n_tr": len(indices),
        })
    return meta


def eeg_state_series(path: str | None = None) -> dict[str, list[np.ndarray]]:
    """REM-EEG 1Hz → series per feature, one segment per subject.

    Keys: p_delta, p_theta, p_alpha, p_beta, p_gamma, lfp_mean,
    emg, rems_count, state_code (int).

    Args:
        path: Optional explicit path to parquet. If None, resolves from cache.

    Returns:
        Dict mapping feature name to list of 1-D arrays (one per subject).

    ESTRATO: experimental — não wireado em produção. A EEG real já chega ao
    ciclo vivo por `soma.real_noise.RealNoiseStream` (parquet REM → pool de
    inovações), consumido por `narrative.lalangue`,
    `narrative.phylogenetic_signature` e `psychoanalysis.markov_blanket`.
    Esta função é um leitor de baixo nível sem consumidor; wireá-la criaria
    um segundo caminho de leitura do mesmo parquet.
    """
    if path is None:
        sources = available_sources()
        path = sources.get("eeg")
        if path is None:
            raise FileNotFoundError("EEG parquet not found in available_sources()")

    table = _read_parquet(path)
    cols = ["subject"] + list(EEG_FEATURES)
    data = _to_numpy(table, cols)

    # One segment per subject
    subjects = np.unique(data["subject"])
    subjects.sort()  # deterministic

    result: dict[str, list[np.ndarray]] = {feat: [] for feat in EEG_FEATURES}
    for subj in subjects:
        mask = data["subject"] == subj
        for feat in EEG_FEATURES:
            vals = data[feat][mask]
            if feat == "state_code":
                result[feat].append(vals.astype(np.int32))
            else:
                result[feat].append(vals.astype(np.float32))

    return result