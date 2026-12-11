#!/usr/bin/env python3
"""blanket_human_analysis.py — Empirical Φ analysis over human fMRI and REM-EEG.

Standalone analysis script consuming `human_neural_data` and
`worker_blanket_empirical`, saving results to
`data/dashboard/blanket_human_analysis.json`.

Epistemic label (`AGENTS.md` / OW-MATH-001): `[EXP]` — IIT 3.0 over
coarse-grained human neuroimaging transitions, never a consciousness claim.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

DEFAULT_OUTPUT = REPO_ROOT / "data" / "dashboard" / "blanket_human_analysis.json"

try:
    from omni_coworker.psychoanalysis.human_neural_data import (
        eeg_state_series,
        fmri_node_series,
        fmri_segment_meta,
    )
except ImportError as exc:
    raise SystemExit(
        "ERROR: Missing required module "
        "'omni_coworker.psychoanalysis.human_neural_data'. "
        "It must exist before running blanket_human_analysis.py."
    ) from exc

from omni_coworker.psychoanalysis.worker_blanket_empirical import (
    NODE_SETS,
    compute_phi_empirical,
    connectivity_empirical,
    estimate_joint_tpm,
    phi_null,
    quantile_thresholds,
    segments_to_bitseqs,
    state_by_node,
)
from omni_coworker.security.paths import confine_path

# Verified state_code -> state_label mapping in rem_eeg_1hz_states.parquet
EEG_STATE_LABELS: dict[int, str] = {
    0: "UNKNOWN",
    1: "WAKE",
    2: "UNKNOWN",
    3: "NREM",
    5: "REM",
}
EEG_SLEEP_CATEGORIES: list[str] = ["WAKE", "NREM", "REM", "UNKNOWN"]
EEG_BAND_NODES: list[str] = ["p_delta", "p_theta", "p_alpha"]


def _aligned_meta_indices(
    series: dict[str, list[np.ndarray]],
    node_order: list[str],
) -> list[int]:
    """Return segment indices retained by segments_to_bitseqs (T >= 8, aligned, finite)."""
    n_segs = len(series[node_order[0]])
    kept: list[int] = []
    for idx in range(n_segs):
        cols = [np.asarray(series[n][idx], dtype=np.float64).ravel() for n in node_order]
        lengths = {c.shape[0] for c in cols}
        if len(lengths) != 1:
            continue
        t_len = next(iter(lengths))
        if t_len < 8:
            continue
        if not all(np.all(np.isfinite(c)) for c in cols):
            continue
        kept.append(idx)
    return kept


def _summarize_phi_values(values: list[dict[str, Any]]) -> dict[str, Any]:
    phis = [v["phi"] for v in values if v.get("phi") is not None]
    nulls = [v["phi_null"] for v in values if v.get("phi_null") is not None]
    aboves = [v["phi_above_null"] for v in values if v.get("phi_above_null") is not None]
    return {
        "n_segments": len(values),
        "n_phi_computed": len(phis),
        "phi_mean": round(float(np.mean(phis)), 6) if phis else None,
        "phi_std": round(float(np.std(phis)), 6) if phis else None,
        "phi_min": round(float(np.min(phis)), 6) if phis else None,
        "phi_max": round(float(np.max(phis)), 6) if phis else None,
        "phi_null_mean": round(float(np.mean(nulls)), 6) if nulls else None,
        "phi_above_null_mean": round(float(np.mean(aboves)), 6) if aboves else None,
    }


def analyze_fmri_nodeset(
    series: dict[str, list[np.ndarray]],
    meta: list[dict[str, Any]],
    nodeset_name: str,
    use_pyphi: bool = True,
    dirichlet_eps: float = 0.5,
) -> dict[str, Any]:
    """Run pooled-quantile empirical blanket Φ analysis for a named fMRI node set."""
    node_order = list(NODE_SETS[nodeset_name])
    thresholds = {
        node: quantile_thresholds(np.concatenate(series[node]), lo_q=0.35, hi_q=0.65)
        for node in node_order
    }
    bitseqs = segments_to_bitseqs(series, thresholds, node_order)
    kept_indices = _aligned_meta_indices(series, node_order)
    if len(kept_indices) != len(bitseqs):
        raise RuntimeError(
            f"Segment alignment mismatch for {nodeset_name}: "
            f"{len(kept_indices)} != {len(bitseqs)}"
        )

    joint, tpm_meta = estimate_joint_tpm(bitseqs, node_order, dirichlet_eps=dirichlet_eps)
    sbn = state_by_node(joint)
    cm = connectivity_empirical(node_order)
    null_val = float(phi_null(joint))

    state_cache: dict[tuple[int, ...], dict[str, Any]] = {}
    per_segment: list[dict[str, Any]] = []
    by_condition: dict[str, list[dict[str, Any]]] = {}

    for seg_pos, seq in enumerate(bitseqs):
        seg_meta = meta[kept_indices[seg_pos]]
        cond = str(seg_meta.get("condition", "unknown"))
        first_state = tuple(int(b) for b in seq[0])
        if first_state not in state_cache:
            res = compute_phi_empirical(
                joint=joint,
                sbn=sbn,
                cm=cm,
                state=first_state,
                node_order=node_order,
                use_pyphi=use_pyphi,
                tpm_source="empirical_fmri",
            )
            state_cache[first_state] = res
        cached = state_cache[first_state]
        entry = {
            "subject": str(seg_meta.get("subject", "")),
            "run_id": str(seg_meta.get("run_id", "")),
            "direction": str(seg_meta.get("direction", "")),
            "condition": cond,
            "first_state": list(first_state),
            **cached,
        }
        per_segment.append(entry)
        by_condition.setdefault(cond, []).append(entry)

    condition_summary = {
        cond: _summarize_phi_values(items)
        for cond, items in sorted(by_condition.items())
    }

    return {
        "label": "[EXP]",
        "tpm_source": "empirical_fmri",
        "nodeset": nodeset_name,
        "node_order": node_order,
        "thresholds": {n: [round(t[0], 6), round(t[1], 6)] for n, t in thresholds.items()},
        "tpm_meta": tpm_meta,
        "connectivity_shape": list(cm.shape),
        "connectivity_edges": int(cm.sum()),
        "unique_first_tr_states": len(state_cache),
        "phi_null_baseline": round(null_val, 6),
        "overall": _summarize_phi_values(per_segment),
        "by_condition": condition_summary,
        "sample_state_results": [
            {
                "state": list(st),
                "phi": r.get("phi"),
                "phi_null": r.get("phi_null"),
                "phi_above_null": r.get("phi_above_null"),
                "major_complex": r.get("major_complex"),
                "mip_cut": r.get("mip_cut"),
                "reason": r.get("reason"),
            }
            for st, r in sorted(state_cache.items())
        ],
    }


def analyze_eeg(
    eeg_series: dict[str, list[np.ndarray]],
    use_pyphi: bool = True,
    dirichlet_eps: float = 0.5,
) -> dict[str, Any]:
    """Analyze REM-EEG band powers (tertiles) and categorical sleep-state transitions."""
    # 1. Band powers (delta/theta/alpha) binarized in tertiles (1/3, 2/3)
    band_thresholds = {
        node: quantile_thresholds(
            np.concatenate(eeg_series[node]),
            lo_q=1.0 / 3.0,
            hi_q=2.0 / 3.0,
        )
        for node in EEG_BAND_NODES
    }
    band_bitseqs = segments_to_bitseqs(eeg_series, band_thresholds, EEG_BAND_NODES)
    band_joint, band_meta = estimate_joint_tpm(
        band_bitseqs, EEG_BAND_NODES, dirichlet_eps=dirichlet_eps
    )
    band_sbn = state_by_node(band_joint)
    band_cm = connectivity_empirical(EEG_BAND_NODES)

    band_cache: dict[tuple[int, ...], dict[str, Any]] = {}
    band_per_subj: list[dict[str, Any]] = []
    for subj_idx, seq in enumerate(band_bitseqs):
        st = tuple(int(b) for b in seq[0])
        if st not in band_cache:
            band_cache[st] = compute_phi_empirical(
                joint=band_joint,
                sbn=band_sbn,
                cm=band_cm,
                state=st,
                node_order=EEG_BAND_NODES,
                use_pyphi=use_pyphi,
                tpm_source="empirical_eeg",
            )
        band_per_subj.append({"subject_index": subj_idx, **band_cache[st]})

    # 2. Categorical state_code transitions (using verified labels WAKE/NREM/REM/UNKNOWN)
    code_seqs = eeg_series["state_code"]
    observed_codes = sorted({int(c) for seq in code_seqs for c in np.unique(seq)})
    max_code = max(observed_codes)
    code_lut = np.zeros(max_code + 1, dtype=np.int64)
    for idx, c in enumerate(observed_codes):
        code_lut[c] = idx
    k_codes = len(observed_codes)
    code_counts = np.zeros((k_codes, k_codes), dtype=np.int64)

    cat_to_idx = {cat: i for i, cat in enumerate(EEG_SLEEP_CATEGORIES)}
    cat_lut = np.full(max_code + 1, cat_to_idx["UNKNOWN"], dtype=np.int64)
    for c in observed_codes:
        cat_lut[c] = cat_to_idx[EEG_STATE_LABELS.get(c, "UNKNOWN")]
    k_cats = len(EEG_SLEEP_CATEGORIES)
    cat_counts = np.zeros((k_cats, k_cats), dtype=np.int64)

    # Also construct 1-hot binary sequences over the 4 sleep macro-categories
    onehot_bitseqs: list[np.ndarray] = []
    eye_cats = np.eye(k_cats, dtype=np.int64)
    for seq in code_seqs:
        arr = np.asarray(seq, dtype=np.int64).ravel()
        if arr.shape[0] < 2:
            continue
        c_idx = code_lut[arr]
        l_idx = cat_lut[arr]
        np.add.at(code_counts, (c_idx[:-1], c_idx[1:]), 1)
        np.add.at(cat_counts, (l_idx[:-1], l_idx[1:]), 1)
        onehot_bitseqs.append(eye_cats[l_idx])

    code_row_sums = code_counts.sum(axis=1, keepdims=True)
    code_tpm = np.divide(
        code_counts,
        code_row_sums,
        out=np.zeros_like(code_counts, dtype=float),
        where=code_row_sums > 0,
    )
    cat_row_sums = cat_counts.sum(axis=1, keepdims=True)
    cat_tpm = np.divide(
        cat_counts,
        cat_row_sums,
        out=np.zeros_like(cat_counts, dtype=float),
        where=cat_row_sums > 0,
    )

    onehot_nodes = [f"sleep_{c}" for c in EEG_SLEEP_CATEGORIES]
    onehot_joint, onehot_meta = estimate_joint_tpm(
        onehot_bitseqs, onehot_nodes, dirichlet_eps=dirichlet_eps
    )
    onehot_sbn = state_by_node(onehot_joint)
    onehot_cm = connectivity_empirical(onehot_nodes)
    onehot_phi_by_stage = {
        cat: compute_phi_empirical(
            joint=onehot_joint,
            sbn=onehot_sbn,
            cm=onehot_cm,
            state=tuple(1 if j == idx else 0 for j in range(k_cats)),
            node_order=onehot_nodes,
            use_pyphi=use_pyphi,
            tpm_source="empirical_eeg_sleep_states",
        )
        for idx, cat in enumerate(EEG_SLEEP_CATEGORIES)
    }

    return {
        "label": "[EXP]",
        "tpm_source": "empirical_eeg",
        "band_powers_tertiles": {
            "label": "[EXP]",
            "tpm_source": "empirical_eeg",
            "node_order": EEG_BAND_NODES,
            "thresholds_tertiles": {
                n: [round(t[0], 6), round(t[1], 6)] for n, t in band_thresholds.items()
            },
            "tpm_meta": band_meta,
            "overall": _summarize_phi_values(band_per_subj),
            "states": [
                {
                    "state": list(st),
                    "phi": r.get("phi"),
                    "phi_null": r.get("phi_null"),
                    "phi_above_null": r.get("phi_above_null"),
                    "major_complex": r.get("major_complex"),
                    "mip_cut": r.get("mip_cut"),
                    "reason": r.get("reason"),
                }
                for st, r in sorted(band_cache.items())
            ],
        },
        "sleep_state_transitions": {
            "label": "[EXP]",
            "tpm_source": "empirical_eeg_sleep_states",
            "observed_codes": observed_codes,
            "code_labels": {str(c): EEG_STATE_LABELS.get(c, "UNKNOWN") for c in observed_codes},
            "categorical_code_counts": code_counts.tolist(),
            "categorical_code_tpm": np.round(code_tpm, 6).tolist(),
            "sleep_categories": EEG_SLEEP_CATEGORIES,
            "categorical_label_counts": cat_counts.tolist(),
            "categorical_label_tpm": np.round(cat_tpm, 6).tolist(),
            "onehot_joint_meta": onehot_meta,
            "onehot_phi_by_stage": onehot_phi_by_stage,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Empirical Markov blanket Φ analysis over human fMRI and REM-EEG."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output JSON path.",
    )
    parser.add_argument(
        "--no-pyphi",
        action="store_true",
        help="Skip PyPhi IIT 3.0 computation (TPM & coverage only).",
    )
    parser.add_argument(
        "--rsn7-pyphi",
        action="store_true",
        help="Also run PyPhi major_complex on 7-node RSN (slow: minutes per state).",
    )
    args = parser.parse_args()

    try:
        output = confine_path(args.output, default=DEFAULT_OUTPUT)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    use_pyphi = not args.no_pyphi

    fmri_series = fmri_node_series()
    fmri_meta = fmri_segment_meta()
    eeg_series = eeg_state_series()

    rsn4_res = analyze_fmri_nodeset(
        fmri_series, fmri_meta, "rsn4_fep", use_pyphi=use_pyphi
    )
    rsn7_res = analyze_fmri_nodeset(
        fmri_series,
        fmri_meta,
        "rsn7",
        use_pyphi=(use_pyphi and args.rsn7_pyphi),
    )
    if use_pyphi and not args.rsn7_pyphi:
        rsn7_res["pyphi_note"] = (
            "[LIMITE] Skipped major_complex on 7-node rsn7 by default "
            "(>35s per state benchmarked on this host); pass --rsn7-pyphi to run offline."
        )

    eeg_res = analyze_eeg(eeg_series, use_pyphi=use_pyphi)

    payload: dict[str, Any] = {
        "label": "[EXP]",
        "tpm_source": "empirical_human_fmri_eeg",
        "generated_at": datetime.now(UTC).isoformat(),
        "epistemic_note": (
            "[EXP] Coarse-grained empirical IIT 3.0 metrics over human fMRI "
            "(perc-imag) and REM-EEG datasets; never a worker consciousness measure."
        ),
        "fmri": {
            "rsn4_fep": rsn4_res,
            "rsn7": rsn7_res,
        },
        "eeg": eeg_res,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # Console summary
    print("=== Empirical Human Blanket Analysis [EXP] ===")
    print(f"Output saved: {output}")
    for key in ("rsn4_fep", "rsn7"):
        block = payload["fmri"][key]
        tm = block["tpm_meta"]
        print(
            f"[fMRI:{key}] segments={block['overall']['n_segments']} "
            f"transitions={tm['n_transitions']} coverage={tm['coverage']:.4f} "
            f"unreachable={len(tm['unreachable'])}/{tm['n_states']}"
        )
        for cond, cstat in block["by_condition"].items():
            print(
                f"  condition={cond}: n={cstat['n_segments']} "
                f"phi_mean={cstat['phi_mean']} phi_null={cstat['phi_null_mean']} "
                f"phi_above_null={cstat['phi_above_null_mean']}"
            )
    bp = payload["eeg"]["band_powers_tertiles"]
    print(
        f"[EEG:band_powers] coverage={bp['tpm_meta']['coverage']:.4f} "
        f"transitions={bp['tpm_meta']['n_transitions']} "
        f"phi_mean={bp['overall']['phi_mean']} phi_above_null={bp['overall']['phi_above_null_mean']}"
    )
    st = payload["eeg"]["sleep_state_transitions"]
    print(
        f"[EEG:sleep_states] labels={st['code_labels']} "
        f"onehot_coverage={st['onehot_joint_meta']['coverage']:.4f} "
        f"transitions={st['onehot_joint_meta']['n_transitions']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
