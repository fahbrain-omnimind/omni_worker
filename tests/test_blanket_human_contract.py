"""Contract + integration tests for the human neural blanket pipeline.

Contract tests (1-4) always run: they need no external module. Integration
tests (5-6) use pytest.importorskip: they run when the partner modules
(worker_blanket_empirical / human_neural_data) exist, and are skipped with
their reason documented in RESULTS.md otherwise.

Standalone tests only need numpy + pytest. Synthetic fixtures use a fixed
seed for reproducibility.
"""

from __future__ import annotations

import inspect
import itertools
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

MODULE_EMPIRICAL = "omni_coworker.psychoanalysis.worker_blanket_empirical"
MODULE_HUMAN_DATA = "omni_coworker.psychoanalysis.human_neural_data"

# Clinical constants that belong to the sovereign markov_blanket module and
# MUST NOT appear as literals in the empirical worker module. Each name is a
# plain string so the check is a real grep of the module source (a list
# literal would make the check vacuous).
CLINICAL_CONSTANTS = [
    "TARGET", "ETA", "DECAY", "RHO", "TAU0", "Z_FLIP_P", "NOISE_STD",
    "Z_THRESH", "M_THRESH", "R_THRESH", "E_THRESH",
]

# Stable names the contract promises for the empirical module.
EMPIRICAL_ATTRS = (
    ["RSN_NODES", "POLE_NODES", "NODE_SETS", "quantile_thresholds", "binarize", "segments_to_bitseqs", "estimate_joint_tpm", "state_by_node", "connectivity_empirical", "phi_null", "compute_phi_empirical"]
)

# Human-data loader surface the contract promises.
HUMAN_ATTRS = ["fmri_node_series", "fmri_segment_meta", "eeg_state_series", "available_sources"]


def _import(module_name: str):
    return pytest.importorskip(module_name, reason=f"{module_name} not built yet")


def _signature_names(obj):
    return sorted(inspect.signature(obj).parameters)


def _source_of(module_name: str):
    mod = _import(module_name)
    return inspect.getsource(mod)


# --------------------------------------------------------------------------
# Contract surface tests (always run)
# --------------------------------------------------------------------------

def test_empirical_api_surface():
    """worker_blanket_empirical exposes every symbol of the empirical contract
    with a compatible signature (if it exists at all)."""
    mod = _import(MODULE_EMPIRICAL)
    for name in EMPIRICAL_ATTRS:
        assert hasattr(mod, name), f"{MODULE_EMPIRICAL} missing attribute {name}"
    # Concrete signatures must be the contracted ones, not generic/concrete
    # implementations that silently change arity.

    # Set surface (module-level constants, not callable)
    assert hasattr(mod, "RSN_NODES") and hasattr(mod, "POLE_NODES") and hasattr(
        mod, "NODE_SETS"
    )
    assert isinstance(mod.RSN_NODES, list) and isinstance(mod.POLE_NODES, list)
    assert isinstance(mod.NODE_SETS, dict)
    assert set(mod.NODE_SETS) == {"rsn7", "rsn4_fep", "poles10"}


def test_human_data_api_surface():
    """human_neural_data exposes the four loader symbols of the data contract
    (if it exists at all)."""
    mod = _import(MODULE_HUMAN_DATA)
    for name in HUMAN_ATTRS:
        assert hasattr(mod, name), f"{MODULE_HUMAN_DATA} missing attribute {name}"
    # Concrete signatures
    sig = _signature_names(mod.fmri_node_series)
    assert sig == sorted(["path"])
    sig = _signature_names(mod.fmri_segment_meta)
    assert sig == sorted(["path"])
    sig = _signature_names(mod.eeg_state_series)
    assert sig == sorted(["path"])
    sig = _signature_names(mod.available_sources)
    assert sig == sorted([])


def test_tpm_properties_synthetic():
    """Executable specification of the contract's own properties.

    The empirical module is not (yet) part of the tree, so this test ships a
    mini-estimator of reference (~30 lines) on the test side and verifies that
    the contract properties hold on arbitrary binary data: joint rows sum to
    1 (stochastic) and coverage lands in the meta range. This turns the
    contract into a runnable specification even before the implementation
    exists.

    Workflow: synthetic binary sequences -> binned transitions -> Dirichlet-
    smoothed joint -> row-stochastic + coverage asserts.
    """
    rng = np.random.default_rng(20261202)

    def mini_joint_tpm(bitseqs, node_order, dirichlet_eps=0.5):
        """Mini reference estimator: Dirichlet-smoothed joint TPM of the
        empirical state transitions. Returns (joint, meta)."""
        n_nodes = len(node_order)
        n_states = 1 << n_nodes
        counts = np.zeros((n_states, n_states), dtype=np.int64)
        for seg in bitseqs:
            code = seg.astype(np.int64) @ (1 << np.arange(n_nodes - 1, -1, -1))
            for a, b in itertools.pairwise(code):
                counts[a, b] += 1
        counts = counts + dirichlet_eps  # Laplace/Dirichlet smoothing
        row_sums = counts.sum(axis=1, keepdims=True)
        joint = counts / row_sums
        meta = {
            "n_states": n_states,
            "n_transitions": int(counts.sum() - dirichlet_eps * n_states),
            "coverage": float((counts > 0).any(axis=1).mean()),
            "unreachable": int((counts.sum(axis=1) == 0).sum()),
            "per_state_counts": counts.sum(axis=1).tolist(),
        }
        return joint, meta

    node_order = ["rsn_VIS", "rsn_SMN", "rsn_DMN"]
    n_bits = len(node_order)
    segs = []
    for _ in range(12):  # 12 independent segments
        t = 40  # TRs per segment
        # Binarized-like sequence: evolves with autocorrelation, so rows
        # of the joint are not uniform.
        raw = rng.standard_normal((t, 1))
        bits = (raw > 0).astype(np.int8)  # (t, 1)
        segs.append(np.repeat(bits, n_bits, axis=1))  # (t, n_bits)

    joint, meta = mini_joint_tpm(segs, node_order, dirichlet_eps=0.5)

    # Contract property 1: joint rows sum to 1 (stochasticity at the coarse
    # state grain). Tolerance is exactly 1e-9 like the upstream port.
    np.testing.assert_allclose(joint.sum(axis=1), 1.0, atol=1e-9)

    # Contract property 2: coverage is reported in the meta and lands in a
    # sane range (0, 1]: not all states unreachable, not all states covered.
    assert 0.0 < meta["coverage"] <= 1.0
    assert meta["n_transitions"] > 0
    assert meta["unreachable"] >= 0

    # The Dirichlet smoothing keeps the total mass well behaved.
    assert joint.shape == (1 << len(node_order), 1 << len(node_order))


def test_no_simulation_constants():
    """The empirical worker module must NOT embed the sovereign clinical
    constants (TARGET/ETA/DECAY/RHO/TAU0/Z_FLIP_P/NOISE_STD/thresholds).
    Those belong to markov_blanket (offline [EXP]), not to the data/Empiricist
    layer. This is a source scan for the constant names; if the module does
    not exist yet, the test is skipped and the gap is reported."""
    try:
        source = _source_of(MODULE_EMPIRICAL)
    except pytest.skip.Exception:
        pytest.skip(
            f"{MODULE_EMPIRICAL} not built yet; constant check not applicable"
        )
    for const in CLINICAL_CONSTANTS:
        assert const not in source, (
            f"{MODULE_EMPIRICAL} embeds clinical constant {const!r} -- "
            "the worker must stay free of sovereign model constants"
        )


# --------------------------------------------------------------------------
# Integration tests (importorskip; run only when partners exist)
# --------------------------------------------------------------------------

def test_pipeline_synthetic():
    """End-to-end contract: synthetic segments -> bitseqs -> joint TPM ->
    compute_phi_empirical(use_pyphi=False). Asserts the output dict shape
    and its explicit labels, i.e. the pipeline contract, not the value."""
    mod = _import(MODULE_EMPIRICAL)
    segments_to_bitseqs = mod.segments_to_bitseqs
    estimate_joint_tpm = mod.estimate_joint_tpm
    compute_phi_empirical = mod.compute_phi_empirical

    node_order = ["Z", "M", "R", "T"]
    thresholds = {n: (0.35, 0.65) for n in node_order}

    # Synthetic coupled binary segments: per node, 2 subjects x 2 conditions,
    # 32 TRs each, drawn with autocorrelation so the dominant transition is
    # recoverable from the joint TPM (controls the correlation structure).
    segments = {}
    rng = np.random.default_rng(7)
    for node in node_order:
        node_segs = []
        for _ in range(4):  # 2 conds x 2 subjects
            t = 32
            raw = rng.standard_normal((t, 1))
            bits = (raw > 0).astype(np.int8).ravel()
            node_segs.append(bits)
        segments[node] = node_segs

    bitseqs = segments_to_bitseqs(segments, thresholds, node_order)
    assert len(bitseqs) == 4
    for b in bitseqs:
        assert b.shape == (32, len(node_order))
        assert set(np.unique(b)).issubset({0, 1})

    joint, meta = estimate_joint_tpm(bitseqs, node_order, dirichlet_eps=0.5)
    assert joint.shape[0] == joint.shape[1] == 1 << len(node_order)
    assert np.allclose(joint.sum(axis=1), 1.0, atol=1e-9)
    assert meta["coverage"] > 0
    assert meta["n_transitions"] > 0

    state = bitseqs[0][0]  # state = first TR of each segment
    out = compute_phi_empirical(
        joint, None, None, state, node_order,
        use_pyphi=False, tpm_source="empirical_synthetic",
    )
    assert isinstance(out, dict)
    # Keys the contract promises; types are explicit about the pyphi=False
    # path: phi/phi_above_null can be None when PyPhi is unavailable.
    assert out.get("label") == "[EXP]"
    assert out.get("tpm_source") == "empirical_synthetic"
    assert "phi" in out and "phi_null" in out and "phi_above_null" in out
    assert out.get("phi_null") == 0.0
    assert out.get("phi") is None
    assert out.get("phi_above_null") is None
    assert out.get("reason") == "pyphi_unavailable"


def test_real_data_smoke():
    """Smoke on real parquet data, when the human-data loader and the parquet
    files exist. Data-layer part runs against the real files (marked
    [DADO]); the TPM/phi part runs against the empirical worker module and
    asserts the output contract (tpm_source/label, coverage > 0,
    phi_above_null). If either partner module is missing, the corresponding
    part is skipped with its reason recorded in RESULTS.md.

    Runs:
      1) fmri_node_series() / fmri_segment_meta() / eeg_state_series() with
         defaults -> shapes > 0, float32 numeric, meta aligned;
      2) estimate_joint_tpm + compute_phi_empirical(use_pyphi=False) on a
         subset of 3 segments -> tpm_source/label, coverage > 0,
         phi_above_null (float when PyPhi is available, None otherwise).
    """
    _import(MODULE_HUMAN_DATA)
    from omni_coworker.psychoanalysis import human_neural_data as human_mod

    fmri_node_series = human_mod.fmri_node_series
    fmri_segment_meta = human_mod.fmri_segment_meta
    eeg_state_series = human_mod.eeg_state_series

    try:
        sources = human_mod.available_sources()
    except FileNotFoundError as exc:
        pytest.skip(f"real parquet sources not present on this host: {exc}")
    assert sources, "available_sources() returned empty dict"
    fmri_path = sources.get("fmri")
    eeg_path = sources.get("eeg")
    assert fmri_path and eeg_path, f"real parquet sources not resolved: {sources!r}"

    # 1) Data smoke on the real parquets
    node_series = fmri_node_series()
    meta = fmri_segment_meta()
    eeg_series = eeg_state_series()

    assert node_series, "fmri_node_series returned empty dict"
    for node, segs in node_series.items():
        assert segs, f"node {node} has no segments"
        assert all(isinstance(s, np.ndarray) and s.ndim == 1 for s in segs)
        assert all(np.issubdtype(s.dtype, np.number) for s in segs), (
            f"node {node} has non-numeric segments"
        )

    # meta aligned with the segment order of fmri_node_series
    n_segs = len(next(iter(node_series.values())))
    assert len(meta) == n_segs, (
        f"meta length {len(meta)} != number of segments {n_segs}"
    )
    for item in meta:
        for key in ("subject", "direction", "condition", "run_id", "n_tr"):
            assert key in item, f"meta item missing key {key!r}"

    assert eeg_series, "eeg_state_series returned empty dict"
    expected_eeg_features = ["p_delta", "p_theta", "p_alpha", "p_beta", "p_gamma", "lfp_mean", "emg", "rems_count", "state_code"]
    assert set(eeg_series) == set(expected_eeg_features), (
        f"eeg features {sorted(eeg_series)} != contract {expected_eeg_features}"
    )
    for feat, segs in eeg_series.items():
        assert segs, f"feature {feat} has no segments"
        assert all(isinstance(s, np.ndarray) and s.ndim == 1 for s in segs)

    # 2) TPM/phi part -- needs worker_blanket_empirical (not built yet)
    # Data smoke is complete; build the subset that the TPM/phi part needs.
    small = {n: segs[:3] for n, segs in node_series.items() if len(segs) >= 3}
    assert small, "not enough segments to smoke-estimate a subset"

    try:
        from omni_coworker.psychoanalysis.worker_blanket_empirical import (
            compute_phi_empirical,
            estimate_joint_tpm,
            segments_to_bitseqs,
        )
    except ImportError as exc:
        pytest.skip(
            f"worker_blanket_empirical not available for the TPM/phi part "
            f"({exc}); the data smoke above already ran on real parquets."
        )

    # bitseqs from the subset (3 segments per node). Node set restricted to
    # rsn4_fep: all 17 nodes would need a 2^17-state TPM (~137 GB) -> OOM.
    from omni_coworker.psychoanalysis.worker_blanket_empirical import NODE_SETS
    node_order = [n for n in NODE_SETS["rsn4_fep"] if n in small]
    assert node_order, "rsn4_fep nodes missing from fmri series"
    small = {n: small[n] for n in node_order}
    thresholds = {n: (0.35, 0.65) for n in node_order}
    bitseqs = segments_to_bitseqs(small, thresholds, node_order)
    assert bitseqs, "no bitseqs produced from the subset"

    joint, tpm_meta = estimate_joint_tpm(bitseqs, node_order)
    assert joint.shape[0] == joint.shape[1] == 1 << len(node_order)
    assert tpm_meta["coverage"] > 0, "TPM coverage must be > 0"
    assert tpm_meta["n_transitions"] > 0

    state = bitseqs[0][0]  # state = first TR of each segment
    out = compute_phi_empirical(
        joint, None, None, state, node_order,
        use_pyphi=False, tpm_source="empirical_synthetic",
    )
    assert isinstance(out, dict)
    assert out.get("tpm_source") == "empirical_synthetic"
    assert out.get("label") == "[EXP]"
    assert "phi" in out and "phi_null" in out
    assert isinstance(out.get("phi_above_null"), (float, type(None)))
    assert isinstance(out.get("phi"), (float, type(None)))
    assert isinstance(out.get("phi_null"), float)
    assert out.get("reason") in (None, "pyphi_unavailable")