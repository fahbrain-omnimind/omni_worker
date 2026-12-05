# Admissibility & 12-House Audit Reproducibility Scripts

Self-contained scripts reproducing the analyses referenced in the Active Inference Institute audit response directly from the public Hugging Face dataset [`fabricioslv-omnimind/omnimind-admissibility-experiment-data`](https://huggingface.co/datasets/fabricioslv-omnimind/omnimind-admissibility-experiment-data):

- `run_12_houses_full_scan.py` -> `d12_full_houses_empirical_scan_latest.json`: extracts all 12 Dodecatíade houses from `payload_json` (using a single consistent `log10(max(1.0, phi_raw))` scale rather than clamped `phi_normalized`), computes Spearman correlations against `phase_lock_score`, `temperature`, `near_ah`, and Linux I/O/memory/CPU metrics, and compares 4D vs 12-house linear models (in-sample and 5-fold contiguous block CV).
- `run_institute_audit_reanalysis.py` -> `institute_audit_reanalysis_latest.json`: addresses `[F-04..F-08]` — audits `phi` scale vs `phi_normalized` clamping, recomputes `matching_validation` using quantile bins on `log10(phi_raw)` + `epsilon`, and runs 2,500 cluster-preserving circular-shift permutations around the 8 merged `A_h` episodes (`14` events ±50 cycles) with uncontaminated controls and standard pooled-SD Cohen's `d`.
- `reproduce_yochanan_etapa_ii_rigorous.py`: original script that produced the Q3 denominator reconciliation (`0.713x` matched denominators vs `2.215x` per-pair) and the descriptive `d ~ +0.34` `phase_lock_score` comparison (`ac + 200` control window).

## Quickstart

```bash
python3 run_12_houses_full_scan.py
python3 run_institute_audit_reanalysis.py
```

Both scripts automatically download the required Parquet files from the public Hugging Face dataset into `~/.cache/omnimind_public_repro` (override with `--cache-dir`).
