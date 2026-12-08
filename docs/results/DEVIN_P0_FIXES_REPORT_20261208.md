# DEVIN — P0 Factual Fixes Report (2026-12-08)

## Scope and constraints

[DADO] Work was confined to `/content/omni_worker`, CPU-only (`CUDA_VISIBLE_DEVICES=''`, thread caps set to 4). No live server on `:8098`, `:8099`, or `:8081` was restarted or otherwise touched; no paid API was called. No git commit or push was made.

## Implemented fixes

1. **Feedback import façade — fixed.** [DADO] Created `src/omni_coworker/integration_loop/feedback.py:1-28`, an explicit façade re-exporting `latest_modulation`, `write_modulation`, `modulation_path`, `DEFAULT_MAX_AGE_S`, and `MODULATION_FILE` from `consumer.py`. Regression coverage verifies both the façade and the scheduler coupling-snapshot path (`tests/test_p0_factual_fixes.py:11-33`).

2. **`phi_meta` pairwise mutual information — fixed.** [DADO] Added the two-argument `_pairwise_mi(series_a, series_b)` helper in `src/omni_coworker/kernel_daemon/phi_meta.py:151-164` and changed `integration` to use the entropy of each pair `(a,b)` instead of the entropy of the whole system vector (`phi_meta.py:224-231`). Unit coverage checks exact independent/correlated binary-series MI and a constructed case where the old system-entropy shortcut zeroed the correlated pair (`tests/test_p0_factual_fixes.py:36-71`).

3. **Homeostasis GPU-throttle dead path — fixed contractually.** [DADO] `HomeostaticController.regulate()` now funnels fallback and Rust-supplied state through one common finalization path (`src/omni_coworker/kernel_daemon/homeostasis.py:195-250`). Every result carries `compute_backend`, `gpu_throttle.{recommended,recommendation,actual,actuator,producer}`, `throttle_recommendation`, and `throttle_actual` (`homeostasis.py:115-138`, `homeostasis.py:234-247`). Tests cover the production Python fallback and the Rust-adapter branch (`tests/test_p0_factual_fixes.py:91-116`).

   [LIMITE] The installed `omnimind_kernel_compute` extension does **not** currently export `compute_homeostasis`; therefore the Rust-branch test uses a test double at the adapter boundary, not a real Rust integration. Also, the pre-fix checkout did not literally contain the audit-cited `rust_state`/early-return code in `homeostasis.py`; the implemented fix makes the branch structure explicit and prevents any future early return from bypassing the throttle contract.

4. **Deterministic qualia projection — fixed.** [DADO] `qualia` no longer draws `W_q` from the per-cycle RNG. The projection is frozen by explicit `QUALIA_PROJECTION_SEED=20261208` and `QUALIA_PROJECTION_VERSION="qualia_projection.v1"` (`src/omni_coworker/integration_loop/stages.py:40-58`) and qualia metadata exposes seed/version/hash (`stages.py:113-133`). The same input now produces identical embeddings across different cycle RNG seeds (`tests/test_p0_factual_fixes.py:119-136`).

5. **Body-vector/dodecatiad provenance metadata — added.** [DADO] `current_body_vector()` payloads now include `contract_version`, `axis_family`, `sector_map_version`, explicit ordered `sector_map`, `units`, `scale`, and `producer` at body-vector level, plus equivalent metadata inside `dodecatiad` (`src/omni_coworker/agency/body_vector.py:28-105`, `body_vector.py:174-220`). Rust-produced house ordering is checked against the frozen contract (`tests/test_p0_factual_fixes.py:139-166`).

## Verification

[DADO] Lint:

```bash
CUDA_VISIBLE_DEVICES='' /content/omni_worker/.venv/bin/python -m ruff check \
  src/omni_coworker/integration_loop/feedback.py \
  src/omni_coworker/integration_loop/stages.py \
  src/omni_coworker/kernel_daemon/phi_meta.py \
  src/omni_coworker/kernel_daemon/homeostasis.py \
  src/omni_coworker/agency/body_vector.py \
  tests/test_p0_factual_fixes.py
# All checks passed!
```

[DADO] Related pytest batch 1: **126 passed, 0 failed** in 183.91s.

```bash
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 NUMEXPR_NUM_THREADS=4 \
/content/omni_worker/.venv/bin/python -m pytest \
  tests/test_p0_factual_fixes.py tests/test_modulation_consumers.py \
  tests/test_homeostasis.py tests/test_integration_loop.py \
  tests/test_kernel_daemon.py tests/test_kernel_loop_regression.py \
  tests/test_coupling_instrumentation.py tests/test_mesh_464d_and_e3.py \
  tests/test_body_vector_mps.py tests/test_adapters.py tests/test_gpu_wear.py \
  tests/test_metastability.py tests/test_ignition.py tests/test_bion_bridge.py \
  tests/test_state_envelope_and_lack_bridge.py tests/test_ports_owstu012.py \
  tests/test_astro_d15_host_state_extras.py tests/test_audit_fix_agy_regression.py -q
```

[DADO] Related pytest batch 2: **33 passed, 0 failed** in 34.78s.

```bash
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 NUMEXPR_NUM_THREADS=4 \
/content/omni_worker/.venv/bin/python -m pytest \
  tests/test_activation_beta.py tests/test_api_auth.py tests/test_argon_p4_p6_p7.py \
  tests/test_hypergraph_query.py tests/test_loop_governance.py \
  tests/test_p0_batch2_regression.py tests/test_phylogenetic_signature.py \
  tests/test_quilting_defense.py -q
```

[DADO] Total related verification: **159 passed, 0 failed**.

## Limits

[LIMITE] This patch does not implement the full fixed sensory schema/bitmap, pre/post-steer telemetry separation, TPM empirical coupling, or scheduler-topic `kernel.transcendent_dodecatiad` metadata beyond the `agency/body_vector.py` payloads requested here. The qualia projection is deterministic for the frozen seed/version; changing either requires an explicit versioned migration. No empirical runtime measurements were taken from the live GPU services.
