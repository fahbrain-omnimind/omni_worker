# MPS-lite — First Spectral Experiment over Real Sidecars (2026-11-03)

**Status**: `[DADO]` — offline analysis of `activation_vectors/*.npz` captured during refactor battery runs. First calculation of M2 (effective rank / participation ratio) from OW-STU-018 on real data.

## Setup

- Source: `data/monitor/activation_vectors/*.npz` — `_emit_vectors` sidecar from `erika_torch_server.py` (**(n_layers, hidden)** fp16 per generation call, final last-token state). 128 files: 64 12B + 64 E4B (`_VEC_KEEP=64` cap full).
- Metric: **eff_rank** (spectral effective rank / Roy & Vetterli participation ratio `(Σσᵢ²)² / Σσᵢ⁴` over layer hidden vector singular values), normalized by `D` (hidden size) to compare models of different dimensionality.
- Computed per layer, averaged across all calls per model (3,136 12B vectors = 64×49 layers; 2,752 E4B vectors = 64×43 layers).

## Results

| Model | Hidden D | Mean `eff_rank` | `eff_rank`/D (%) |
|---|---|---|---|
| `gemma-4-12B` | 3840 | **114.6** | **2.56%** |
| `gemma-4-E4B` | 2560 | **40.3** | **1.52%** |

- **12B activates ~1.7× more of its representational space** than E4B (2.56% vs 1.52% of dimensions).
- In absolute terms: ~98 effective dims (12B) vs ~39 effective dims (E4B) per layer.
- Consistent with behavioral differences in the battery (12B preserves `todo_api.py`; E4B drops both) — a signature of higher representational capacity, not an absolute claim of "better model".

## What It Discriminates vs. What It Does Not

- **Discriminates across models**: clear, stable signal over ~60 calls each.
- **Does NOT discriminate structural contract failure**: both models fail the contract (`broken_patch`) with healthy `eff_rank` — file omission happens during planning, not from representation rank collapse. Reinforces OW-STU-018 §6: file coverage is the dominant feature for structural failure; `eff_rank`/MPS serve for degeneration and model characterization.
- **Not yet tested here**: step-by-step temporal rank (M3 contract drift) — requires per-step capture (`OMNI_ACT_STEP_EVERY`).

## Honest Caveats

- Vectors represent the **final state** (last-token) of each call — not the step trajectory.
- Calls are not labeled by turn/task (diagnose + code + review mixed).
- `eff_rank` is a subspace dimensionality proxy `[PRX]` — not MPS bond dimension nor a causal capacity measure.
