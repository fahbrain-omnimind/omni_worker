"""worker_blanket_empirical.py — Empirical Markov blanket binarization, TPM, and Φ.

English: pure-NumPy pipeline for binarizing continuous neural or telemetry
segments (via quantile dead-band hysteresis), estimating empirical 1-step joint
and state-by-node Transition Probability Matrices (TPMs) with Dirichlet
smoothing, constructing neuroscientifically grounded effective connectivity
matrices for RSNs under a Free Energy Principle (FEP) partition, and computing
IIT 3.0 integrated information (Φ) with mandatory marginal-independent null
control (`phi_null`) when PyPhi is available.

pt-BR: pipeline puro NumPy para binarização com histerese de banda morta por
quantis, estimação de TPM conjunta e estado-por-nó empírica com suavização de
Dirichlet, matriz de conectividade efetiva documentada na partição FEP para
RSNs e cálculo de Φ (IIT 3.0) com controle nulo marginal obrigatório
(`phi_null`) via PyPhi opcional.

Epistemic status (`AGENTS.md` / OW-MATH-001):
    Every output is tagged `"label": "[EXP]"` and `"tpm_source": "empirical_<fonte>"`.
    This module computes IIT 3.0 over coarse-grained empirical transitions and
    MUST NEVER be reported as a consciousness measure of the worker.
"""

from __future__ import annotations

import collections
import collections.abc
import itertools
import logging
import os
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)

# Canonical node orders
RSN_NODES: list[str] = [
    "rsn_VIS",
    "rsn_SMN",
    "rsn_DAN",
    "rsn_VAN",
    "rsn_LIM",
    "rsn_FPN",
    "rsn_DMN",
]

POLE_NODES: list[str] = [
    "pole_phi",
    "pole_psi",
    "pole_omega",
    "pole_theta",
    "pole_upsilon",
    "pole_xi",
    "pole_zeta",
    "pole_eta",
    "pole_kappa",
    "pole_lambda",
]

# FEP partition for 4-node RSN core: sensory (VIS) -> attention/salience (VAN)
# -> executive control (FPN) -> internal generative model (DMN).
NODE_SETS: dict[str, list[str]] = {
    "rsn7": list(RSN_NODES),
    "rsn4_fep": ["rsn_VIS", "rsn_VAN", "rsn_FPN", "rsn_DMN"],
    "poles10": list(POLE_NODES),
}

# Documented FEP effective connectivity edges (src -> dst) for Yeo 7-RSN:
# Sensory (VIS, SMN) -> Attention/Salience (DAN, VAN, LIM) -> Control (FPN) -> Internal (DMN),
# plus top-down predictive and active-inference feedback closing the FEP loop.
RSN_CONNECTIVITY_JUSTIFICATIONS: dict[tuple[str, str], str] = {
    ("rsn_VIS", "rsn_DAN"): "Visual cortex feeds dorsal attention for visuospatial orienting (Corbetta & Shulman 2002).",
    ("rsn_VIS", "rsn_VAN"): "Visual transients trigger ventral salience reorienting (Corbetta & Shulman 2002).",
    ("rsn_SMN", "rsn_VAN"): "Somatomotor/interoceptive signals engage ventral salience detection (Menon & Uddin 2010).",
    ("rsn_SMN", "rsn_LIM"): "Somatomotor and autonomic afferents inform limbic affective valuation (Craig 2009).",
    ("rsn_DAN", "rsn_FPN"): "Dorsal attention relays prioritized sensory states to frontoparietal control (Vincent et al. 2008).",
    ("rsn_VAN", "rsn_FPN"): "Ventral salience network switches engagement toward frontoparietal control (Sridharan et al. 2008).",
    ("rsn_LIM", "rsn_FPN"): "Limbic motivational value biases frontoparietal policy selection (Pessoa 2008).",
    ("rsn_VAN", "rsn_DMN"): "Ventral salience gating mediates switching between external task and DMN (Menon 2011).",
    ("rsn_LIM", "rsn_DMN"): "Limbic affective signals modulate internal self-referential processing in DMN (Andrews-Hanna et al. 2014).",
    ("rsn_FPN", "rsn_DAN"): "Frontoparietal control exerts top-down modulation over dorsal attention gain (Cole et al. 2013).",
    ("rsn_FPN", "rsn_VAN"): "Executive control regulates ventral salience filtering (Corbetta & Shulman 2002).",
    ("rsn_FPN", "rsn_SMN"): "Frontoparietal executive policy drives somatomotor active inference (Friston 2010).",
    ("rsn_FPN", "rsn_DMN"): "Frontoparietal control regulates DMN engagement during internal mentation (Spreng et al. 2010).",
    ("rsn_DMN", "rsn_FPN"): "Internal generative priors in DMN inform frontoparietal executive planning (Smallwood et al. 2021).",
    ("rsn_DMN", "rsn_LIM"): "Autobiographical contextual priors in DMN update limbic predictions (Barrett 2017).",
    ("rsn_DMN", "rsn_VIS"): "Top-down generative feedback from DMN modulates visual cortex during imagery (Dijkstra et al. 2017).",
}

_PYPHI_COLLECTIONS_SHIMS = (
    "Iterable",
    "Mapping",
    "MutableMapping",
    "Sequence",
    "MutableSequence",
    "Hashable",
    "Iterator",
    "Set",
    "MutableSet",
    "Callable",
    "Collection",
    "ItemsView",
    "KeysView",
    "ValuesView",
    "Generator",
    "Reversible",
    "Sized",
    "Container",
)


def _try_import_pyphi() -> Any | None:
    """Import PyPhi optionally with Python 3.10+ collections shims."""
    os.environ.setdefault("PYPHI_WELCOME_OFF", "yes")
    for attr in _PYPHI_COLLECTIONS_SHIMS:
        if not hasattr(collections, attr) and hasattr(collections.abc, attr):
            setattr(collections, attr, getattr(collections.abc, attr))
    try:
        import pyphi  # type: ignore[import-untyped]
    except Exception as exc:  # noqa: BLE001
        logger.debug("PyPhi unavailable: %s", exc)
        return None

    pyphi.config.PROGRESS_BARS = False
    pyphi.config.VALIDATE_CONDITIONAL_INDEPENDENCE = False
    pyphi.config.VALIDATE_SUBSYSTEM_STATES = False
    for cfg_attr in (
        "PARALLEL_CONCEPT_EVALUATION",
        "PARALLEL_CUT_EVALUATION",
        "PARALLEL_COMPLEX_EVALUATION",
    ):
        if hasattr(pyphi.config, cfg_attr):
            setattr(pyphi.config, cfg_attr, False)
    return pyphi


def quantile_thresholds(
    x: np.ndarray,
    lo_q: float = 0.35,
    hi_q: float = 0.65,
) -> tuple[float, float]:
    """Compute lower and upper quantile thresholds for dead-band binarization."""
    if not (0.0 <= lo_q <= hi_q <= 1.0):
        raise ValueError(
            f"Quantiles must satisfy 0 <= lo_q <= hi_q <= 1, got ({lo_q}, {hi_q})"
        )
    arr = np.asarray(x, dtype=np.float64).ravel()
    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        raise ValueError("Input array contains no finite values for quantile_thresholds")
    lo = float(np.quantile(finite, lo_q))
    hi = float(np.quantile(finite, hi_q))
    return lo, hi


def binarize(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Binarize a 1-D series into {0, 1} using a Schmitt dead-band [lo, hi]."""
    if lo > hi:
        raise ValueError(f"Lower threshold lo ({lo}) must be <= hi ({hi})")
    arr = np.asarray(x, dtype=np.float64).ravel()
    n = arr.shape[0]
    if n == 0:
        return np.empty(0, dtype=np.int64)
    if lo == hi:
        return (arr > hi).astype(np.int64)

    out = np.empty(n, dtype=np.int64)
    mid = 0.5 * (lo + hi)
    state = 1 if arr[0] >= mid else 0
    for t in range(n):
        v = arr[t]
        if v >= hi:
            state = 1
        elif v <= lo:
            state = 0
        out[t] = state
    return out


def segments_to_bitseqs(
    segments: dict[str, list[np.ndarray]],
    thresholds: dict[str, tuple[float, float]],
    node_order: list[str],
) -> list[np.ndarray]:
    """Convert per-node segment lists into aligned (T, n_nodes) binary matrices.

    Segments with T < 8, mismatched lengths across nodes, or non-finite values
    are discarded (logged at DEBUG).
    """
    if not node_order:
        raise ValueError("node_order must be non-empty")
    for node in node_order:
        if node not in segments:
            raise KeyError(f"Missing node {node!r} in segments")
        if node not in thresholds:
            raise KeyError(f"Missing node {node!r} in thresholds")

    n_segs = len(segments[node_order[0]])
    for node in node_order[1:]:
        if len(segments[node]) != n_segs:
            raise ValueError(
                f"Segment count mismatch for {node!r}: {len(segments[node])} != {n_segs}"
            )

    bitseqs: list[np.ndarray] = []
    for seg_idx in range(n_segs):
        raw_cols = [
            np.asarray(segments[node][seg_idx], dtype=np.float64).ravel()
            for node in node_order
        ]
        lengths = {col.shape[0] for col in raw_cols}
        if len(lengths) != 1:
            logger.debug("Discarding segment %d with unaligned node lengths %s", seg_idx, sorted(lengths))
            continue
        t_len = next(iter(lengths))
        if t_len < 8:
            logger.debug("Discarding short segment %d (T=%d < 8)", seg_idx, t_len)
            continue
        if not all(np.all(np.isfinite(col)) for col in raw_cols):
            logger.debug("Discarding segment %d containing non-finite values", seg_idx)
            continue

        bin_cols = [
            binarize(col, thresholds[node][0], thresholds[node][1])
            for node, col in zip(node_order, raw_cols)
        ]
        bitseqs.append(np.column_stack(bin_cols).astype(np.int64))
    return bitseqs


def estimate_joint_tpm(
    bitseqs: list[np.ndarray],
    node_order: list[str],
    dirichlet_eps: float = 0.5,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Estimate 1-step joint TPM P(S_{t+1} | S_t) with Dirichlet smoothing.

    Uses PyPhi little-endian state indexing: index = sum((bit_i & 1) << i).
    Transitions are counted strictly within each segment (never across boundaries).
    """
    if not node_order:
        raise ValueError("node_order must be non-empty")
    if dirichlet_eps < 0.0:
        raise ValueError(f"dirichlet_eps must be >= 0, got {dirichlet_eps}")

    n_nodes = len(node_order)
    n_states = 1 << n_nodes
    counts = np.zeros((n_states, n_states), dtype=np.float64)
    powers = 1 << np.arange(n_nodes, dtype=np.int64)

    for seq_idx, seq in enumerate(bitseqs):
        arr = np.asarray(seq, dtype=np.int64)
        if arr.ndim != 2 or arr.shape[1] != n_nodes:
            raise ValueError(
                f"bitseqs[{seq_idx}] must have shape (T, {n_nodes}), got {arr.shape}"
            )
        if arr.shape[0] < 2:
            logger.debug("Skipping sequence %d with T=%d (< 2) during TPM counting", seq_idx, arr.shape[0])
            continue
        if np.any((arr != 0) & (arr != 1)):
            raise ValueError(f"bitseqs[{seq_idx}] must contain only 0 and 1 bits")

        codes = arr @ powers
        np.add.at(counts, (codes[:-1], codes[1:]), 1.0)

    per_state_counts = counts.sum(axis=1)
    n_transitions = int(per_state_counts.sum())
    coverage = float(np.mean(per_state_counts > 0))
    unreachable = [int(s) for s in range(n_states) if per_state_counts[s] == 0.0]  # NOSONAR - exact zero/literal sentinel, not a measured-value equality

    smoothed = counts + float(dirichlet_eps)
    row_sums = smoothed.sum(axis=1, keepdims=True)
    joint = np.zeros_like(smoothed)
    nonzero_rows = row_sums[:, 0] > 0.0
    joint[nonzero_rows] = smoothed[nonzero_rows] / row_sums[nonzero_rows]
    # Fallback when dirichlet_eps == 0.0 and a state has zero outgoing counts.
    for s in range(n_states):
        if not nonzero_rows[s]:
            joint[s, s] = 1.0

    dirichlet_conc = float(dirichlet_eps) * float(n_states)
    alpha_0_per_state = [float(c + dirichlet_conc) for c in per_state_counts]
    row_precision = [
        round(float(c / (c + dirichlet_conc)), 6) if (c + dirichlet_conc) > 0.0 else 0.0
        for c in per_state_counts
    ]
    obs_precisions = [p for c, p in zip(per_state_counts, row_precision, strict=True) if c > 0.0]
    mean_row_precision = round(float(sum(obs_precisions) / len(obs_precisions)), 6) if obs_precisions else 0.0
    single_obs_rows = sum(1 for c in per_state_counts if 0.0 < c <= 1.0)
    two_or_fewer_obs_rows = sum(1 for c in per_state_counts if 0.0 < c <= 2.0)

    meta: dict[str, Any] = {
        "coverage": coverage,
        "n_transitions": n_transitions,
        "unreachable": unreachable,
        "per_state_counts": [int(c) for c in per_state_counts],
        "n_states": n_states,
        "n_nodes": n_nodes,
        "dirichlet_eps": float(dirichlet_eps),
        "dirichlet_concentration": dirichlet_conc,
        "alpha_0_per_state": alpha_0_per_state,
        "row_precision": row_precision,
        "mean_row_precision": mean_row_precision,
        "single_obs_rows": single_obs_rows,
        "two_or_fewer_obs_rows": two_or_fewer_obs_rows,
    }
    return joint, meta


def evaluate_tpm_heldout(
    bitseqs: list[np.ndarray],
    node_order: list[str],
    train_frac: float = 0.7,
    dirichlet_eps: float = 0.5,
) -> dict[str, Any]:
    """Strict temporal held-out evaluation (default 70/30) for Dirichlet TPMs ([F-13]).

    Splits each segment chronologically without boundary leakage, fits the
    Dirichlet-smoothed TPM on the training prefix, and evaluates out-of-sample
    negative log-likelihood (nats), Brier score, top-1 accuracy, and comparison
    against a marginal null baseline.
    """
    if not (0.1 <= train_frac <= 0.95):
        raise ValueError(f"train_frac must be in [0.1, 0.95], got {train_frac}")
    n_nodes = len(node_order)
    n_states = 1 << n_nodes
    powers = 1 << np.arange(n_nodes, dtype=np.int64)

    train_seqs: list[np.ndarray] = []
    test_pairs: list[tuple[int, int]] = []
    for seq in bitseqs:
        arr = np.asarray(seq, dtype=np.int64)
        if arr.ndim != 2 or arr.shape[1] != n_nodes or arr.shape[0] < 4:
            continue
        split_idx = max(2, min(arr.shape[0] - 1, int(arr.shape[0] * train_frac)))
        train_seqs.append(arr[:split_idx])
        test_arr = arr[split_idx - 1 :]
        codes = test_arr @ powers
        for a, b in itertools.pairwise(codes):
            test_pairs.append((int(a), int(b)))

    if not train_seqs or not test_pairs:
        return {
            "evaluated": False,
            "reason": "insufficient_samples",
            "train_transitions": 0,
            "test_transitions": 0,
        }

    train_joint, train_meta = estimate_joint_tpm(train_seqs, node_order, dirichlet_eps=dirichlet_eps)
    train_counts = np.asarray(train_meta["per_state_counts"], dtype=np.float64)
    # Marginal null baseline over destination states in training data
    dst_counts = np.zeros(n_states, dtype=np.float64)
    for seq in train_seqs:
        codes = seq @ powers
        np.add.at(dst_counts, codes[1:], 1.0)
    null_probs = (dst_counts + float(dirichlet_eps)) / (dst_counts.sum() + float(dirichlet_eps) * n_states)

    nll_sum = 0.0
    null_nll_sum = 0.0
    brier_sum = 0.0
    hits = 0
    unseen = 0
    test_precs: list[float] = []
    row_prec = train_meta["row_precision"]

    for src, dst in test_pairs:
        row = train_joint[src]
        p = max(1e-12, float(row[dst]))
        p_null = max(1e-12, float(null_probs[dst]))
        nll_sum += -float(np.log(p))
        null_nll_sum += -float(np.log(p_null))
        brier_sum += float(np.sum(row ** 2) - 2.0 * row[dst] + 1.0)
        if int(np.argmax(row)) == dst:
            hits += 1
        if train_counts[src] <= 0.0:
            unseen += 1
        test_precs.append(float(row_prec[src]))

    n_test = len(test_pairs)
    heldout_nll = nll_sum / n_test
    null_nll = null_nll_sum / n_test
    return {
        "evaluated": True,
        "train_frac": float(train_frac),
        "dirichlet_eps": float(dirichlet_eps),
        "train_transitions": int(train_meta["n_transitions"]),
        "test_transitions": n_test,
        "heldout_mean_nll_nats": round(heldout_nll, 6),
        "null_mean_nll_nats": round(null_nll, 6),
        "nll_improvement_nats": round(null_nll - heldout_nll, 6),
        "heldout_brier": round(brier_sum / n_test, 6),
        "heldout_top1_acc": round(hits / n_test, 6),
        "unseen_state_rate": round(unseen / n_test, 6),
        "mean_test_row_precision": round(float(sum(test_precs) / len(test_precs)), 6),
    }


def _infer_n_nodes(n_states: int) -> int:
    """Return n such that n_states == 2**n, raising ValueError otherwise."""
    if n_states < 2 or (n_states & (n_states - 1)) != 0:
        raise ValueError(f"joint dimension {n_states} is not a power of 2 (>= 2)")
    return n_states.bit_length() - 1


def state_by_node(joint: np.ndarray) -> np.ndarray:
    """Convert a (2^n, 2^n) little-endian joint TPM to (2^n, n) state-by-node."""
    j_arr = np.asarray(joint, dtype=np.float64)
    if j_arr.ndim != 2 or j_arr.shape[0] != j_arr.shape[1]:
        raise ValueError(f"joint must be square (2^n, 2^n), got shape {j_arr.shape}")
    n_states = j_arr.shape[0]
    n_nodes = _infer_n_nodes(n_states)

    states = np.arange(n_states, dtype=np.int64)
    sbn = np.zeros((n_states, n_nodes), dtype=np.float64)
    for j in range(n_nodes):
        on_mask = ((states >> j) & 1) == 1
        sbn[:, j] = j_arr[:, on_mask].sum(axis=1)
    return np.clip(sbn, 0.0, 1.0)


def connectivity_empirical(node_order: list[str]) -> np.ndarray:
    """Build directed effective connectivity matrix cm[i][j] = 1 (i -> j).

    For RSN subsets (such as `rsn7` and `rsn4_fep`), returns the documented
    FEP hierarchy (sensory -> attention/salience -> control -> DMN plus
    predictive/active-inference feedback and self-loops). For other node sets
    (e.g., `poles10` or custom/EEG features without an anatomical RSN prior),
    returns an all-to-all matrix ones(n, n).
    """
    if not node_order:
        raise ValueError("node_order must be non-empty")
    n = len(node_order)
    if all(node in RSN_NODES for node in node_order):
        cm = np.eye(n, dtype=float)
        idx_map = {node: idx for idx, node in enumerate(node_order)}
        for (src, dst) in RSN_CONNECTIVITY_JUSTIFICATIONS:
            if src in idx_map and dst in idx_map:
                cm[idx_map[src], idx_map[dst]] = 1.0
        return cm

    return np.ones((n, n), dtype=float)


def _normalize_state(state: Any, n_nodes: int) -> tuple[int, ...]:
    """Validate and convert state sequence into an n-bit tuple of 0/1 ints."""
    seq = tuple(int(b) for b in state)
    if len(seq) != n_nodes or any(b not in (0, 1) for b in seq):
        raise ValueError(f"state must have {n_nodes} binary elements, got {state!r}")
    return seq


def _normalize_tpm_source(tpm_source: str) -> str:
    """Ensure tpm_source follows the epistemic prefix 'empirical_<fonte>'."""
    src = str(tpm_source).strip() or "empirical_data"
    if not src.startswith("empirical_"):
        return f"empirical_{src}"
    return src


def phi_null(joint: np.ndarray) -> float:
    """Compute Φ over the 1-step marginal-independent null TPM (tiled mean row).

    In a tiled state-independent TPM P(S_{t+1} | S_t) = P(S_{t+1}), the current
    state exerts zero causal constraint on the next state, so IIT 3.0 Φ is 0.0.
    When PyPhi is importable and n <= 6, verifies via `pyphi.compute.major_complex`.
    """
    j_arr = np.asarray(joint, dtype=np.float64)
    if j_arr.ndim != 2 or j_arr.shape[0] != j_arr.shape[1]:
        raise ValueError(f"joint must be square (2^n, 2^n), got shape {j_arr.shape}")
    n_states = j_arr.shape[0]
    n_nodes = _infer_n_nodes(n_states)

    mean_row = j_arr.mean(axis=0)
    null_joint = np.tile(mean_row, (n_states, 1))
    null_sbn = state_by_node(null_joint)

    pyphi = _try_import_pyphi() if n_nodes <= 6 else None
    if pyphi is None:
        return 0.0

    cm = np.ones((n_nodes, n_nodes), dtype=float)
    net = pyphi.Network(null_sbn, cm=cm)
    sia = pyphi.compute.major_complex(net, (0,) * n_nodes)
    return round(float(sia.phi), 6)


def compute_phi_empirical(
    joint: np.ndarray,
    sbn: np.ndarray | None,
    cm: np.ndarray | None,
    state: Any,
    node_order: list[str],
    use_pyphi: bool = True,
    tpm_source: str = "empirical_data",
) -> dict[str, Any]:
    """Compute IIT 3.0 Φ via PyPhi major_complex with marginal-null baseline.

    If `use_pyphi` is False or PyPhi cannot be imported, gracefully returns
    `phi=None`, `reason="pyphi_unavailable"`, `phi_null=0.0`, and
    `phi_above_null=None` without raising.
    """
    n_nodes = len(node_order)
    if n_nodes == 0:
        raise ValueError("node_order must be non-empty")

    j_arr = np.asarray(joint, dtype=np.float64)
    sbn_arr = state_by_node(j_arr) if sbn is None else np.asarray(sbn, dtype=np.float64)
    cm_arr = connectivity_empirical(node_order) if cm is None else np.asarray(cm, dtype=float)
    state_tuple = _normalize_state(state, n_nodes)
    src_tag = _normalize_tpm_source(tpm_source)

    pyphi = _try_import_pyphi() if use_pyphi else None
    if pyphi is None:
        return {
            "label": "[EXP]",
            "tpm_source": src_tag,
            "phi": None,
            "big_phi_iit3": None,
            "major_complex": [],
            "mip_cut": None,
            "phi_null": 0.0,
            "phi_above_null": None,
            "state": list(state_tuple),
            "node_order": list(node_order),
            "reason": "pyphi_unavailable",
        }

    null_val = float(phi_null(j_arr))
    net = pyphi.Network(sbn_arr, cm=cm_arr, node_labels=list(node_order))
    sia = pyphi.compute.major_complex(net, state_tuple)
    phi_val = round(float(sia.phi), 6)
    mc_nodes = [node_order[idx] for idx in sia.subsystem.node_indices]
    cut_val = str(sia.cut) if getattr(sia, "cut", None) is not None else None
    above_null = round(float(phi_val - null_val), 6)

    return {
        "label": "[EXP]",
        "tpm_source": src_tag,
        "phi": phi_val,
        "big_phi_iit3": phi_val,
        "major_complex": mc_nodes,
        "mip_cut": cut_val,
        "phi_null": null_val,
        "phi_above_null": above_null,
        "state": list(state_tuple),
        "node_order": list(node_order),
        "reason": None,
    }
