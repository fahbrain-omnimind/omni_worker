# Architecture and Kernel Coupling

## 1. Runtime Topology (NVIDIA L4)
- **Analyst (`:8098`):** `google/gemma-4-12B-it` (`--load-4bit --eager-attn`)
- **Executor (`:8099`):** `google/gemma-4-E4B-it` (`--load-4bit --eager-attn`)
- **Worker API (`:8081`):** `omni-coworker serve --port 8081` exposing `/soul/state`, `/soma/probe`, and kernel telemetry.

## 2. Rust Kernel Crates (PyO3, Apache-2.0)
Built via `scripts/build_kernel.sh` into Python 3.13 site-packages:
- `omnimind_kernel_compute`: `compute_maat_balance`, `compute_sigma_operational_support`, `calculate_shadow_phi`, `compute_epsilon_axes`, `DesireEngine`, `affect_vector_28d`
- `omnimind_metrics`: `cosine_similarity`, `sarannya_entropy`
- `omnimind_freud10d`: `Freud10DApparatus` (10D psychoanalytic state & structural conflict)
- `omnimind_sovereign_kuramoto`: `SovereignKuramotoSolver` (pairwise `R_pair` and triadic hypergraph `R_triad` order parameters)
- `omnimind_entropic_memory`, `omnimind_expectation_rs`

Parity against Python fallbacks is gated by `tests/test_kernel_parity.py` (`abs_diff <= 1e-9`).

## 3. Experimental Circuit Arms (`B0 / B1 / B2`)
Orchestrated by `scripts/circuit_experiment_orchestrator.py`:
- **`B0` (Baseline):** Dual-brain execution with per-layer hidden-state & MPS telemetry, no kernel modulation.
- **`B1` (Shadow):** Full kernel telemetry computed and logged (`kernel_shadow_json`) without modulating generation.
- **`B2` (Active Triadic Coupling):** Active Freud10D + calibrated Sovereign Kuramoto hypergraph (`6` layer-norm oscillators, `20` triads, `n_steps=128`, deterministic seed-rolling) + Schmitt hysteresis gate.
