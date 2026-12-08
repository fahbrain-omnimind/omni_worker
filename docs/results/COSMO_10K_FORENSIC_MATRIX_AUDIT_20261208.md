# Cosmo Post-Fix 10K — Forensic Matrix, Runtime Connectivity & Cross-Table Audit (`N = 10,000` Unique / `10,173` Raw)

**Audit Date:** `2026-12-08`  
**Execution Mode:** CPU-only (`CUDA_VISIBLE_DEVICES=""`), read-only over canonical artifacts in `/content/omni_worker/` (zero GPU/API calls).  
**Official Pooled JSON:** [`cosmo_postfix_10k_pooled_20261208.json`](file:///content/omni_worker/data/cosmo_postfix_10k_20261206/cosmo_postfix_10k_pooled_20261208.json) (`66,225` bytes)  
**Frozen Rubric:** `v2_frozen_20261205` (`SHA-256: caf3027a31c4417051536e91c85162776b214ad5789f7faf040ef88afe8ef76b`)

---

## 1. Executive Summary `[DADO]`

1. **Pooled Global Performance (`Dedup-Last`, `N = 10,000`)**:
   - **`v2_frozen`**: `baseline = 87.40%` (`4,370 / 5,000`) vs. `cognitive_gate = 92.16%` (`4,608 / 5,000`), **`Δ = +4.76 pp`** (`37.78%` relative error reduction, `OR = 1.695`, two-sided Fisher `p = 3.98 × 10⁻¹⁵`, `z = 7.857`). Pooled `= 89.78%` (`8,978 / 10,000`).
   - **`v3_calib`** (per [`COSMO_10K_COMPARATIVE_AUDIT_20261208.md`](file:///content/omni_worker/docs/results/COSMO_10K_COMPARATIVE_AUDIT_20261208.md) & [`post_batch_watcher_state.json`](file:///content/omni_worker/data/cosmo_postfix_10k_20261206/post_batch_watcher_state.json)): `baseline = 89.78%` (`4,489 / 5,000`) vs. `cognitive_gate = 93.46%` (`4,673 / 5,000`), **`Δ = +3.68 pp`** (`Fisher p = 3.40 × 10⁻¹¹`). Raw (`N = 10,173`): `v2_frozen = 89.63%` (`9,118 / 10,173`), `v3_calib = 91.47%` (`9,305 / 10,173`, `+187` recovered).
2. **Data Integrity & Discrepancy Audit**:
   - **`batch_02` Duplicates (`+173` raw rows)**: `673` records (`500` unique `case_id`s: `413 × 1`, `86 × 3`, `1 × 2`). All `87` duplicated `case_id`s belong to the `blind` arm (`15` had divergent `v2_passed` across attempts).
   - **`batch_01` Checkpoint (`1,500` lines)**: [`batch_01/checkpoint_records.jsonl`](file:///content/omni_worker/data/cosmo_postfix_10k_20261206/batch_01/checkpoint_records.jsonl) contains `500 × 3 = 1,500` lines with `500` distinct reply sets and `79` `case_id`s with divergent `v2_passed` (`40` `cognitive_gate`, `39` `baseline`).
   - **`progress.jsonl` Logging Bug**: Reports `n_cases: 0` for all `rc=0` batches because [`run_cosmo_postfix_10k.sh`](file:///content/omni_worker/scripts/run_cosmo_postfix_10k.sh) queries `d.get("cases", [])` instead of `d["records"]`.
3. **Runtime Connectivity Audit (`2026-12-07T03:36Z` → `2026-12-08T07:17Z`)**:
   - **Outage #1 (`05:44Z–10:38Z`, ~4.9h)**: Complete kernel/VM gap during `batch_02` (`0` `kernel.cycle` events in `06:00–09:59Z`); resumed at `10:38:15Z` with `integration_loop` `status=partial` on cycle `cyc-1796639895-79223`.
   - **Outage #2 (`15:03Z–15:25Z`, ~22m)**: `:8098` analyst (`26B-A4B`) `TimeoutError` during `batch_05` (`480/500`) and cascading `rc=1` across `batch_06..batch_13` (`15:03:28Z–15:25:01Z`). Recovered at `batch_14` (`15:25:01Z`), after which `batch_14..20` and re-queued `batch_05..13` completed cleanly.
   - **Partial/Delayed Streams**: `soma.vm_proprioception` only started emitting at `2026-12-07T16:57:35Z` (`batch_15`, `869` events); `agency.desire.lack` / `lack_graph` / `epsilon` fired only `4` times in 28.5h; `archive_npz` captured `61` `26B-A4B` activation matrices only at the tail (`2026-12-08T06..08Z`).
4. **Rescue Mechanism & Spectral/Matrix Signature**:
   - `cognitive_gate` escalated `2,198 / 5,000` (**43.96%**) from E4B (`:8099`) to 26B-A4B (`:8098`), achieving **`97.04%` rescue accuracy** (`2,133 / 2,198`).
   - **Exact Matrix Shift on Rescue**: `pr_traj` jumped from `pr_traj_initial = 3.1372 ± 0.3935` (E4B) to `pr_traj = 4.8012 ± 0.2903` (26B-A4B), **`Δpr_traj = +1.6640`** (`99.9%` positive), alongside `chi_eff_mean` `8.37–8.87 → 15.75 ± 0.65`, `ipr_mean` `0.0020–0.0024 → 0.0122 ± 0.0024`, and `svd_entropy_mean` `1.98–2.04 → 2.6410 ± 0.0727`.
   - **Same-Case Counterfactual Rescues**: `35` `cognitive_gate` cases in `batch_01/checkpoint_records.jsonl` and `4` in `batch_02/results.json` flipped from `Fail` (when E4B was not vetoed) to `Pass` (when vetoed and escalated to 26B-A4B) on the exact same `case_id`.
   - **Where `baseline` Won (`grounded` arm)**: `baseline 98.33%` vs. `cognitive_gate 95.87%` (`-2.47 pp`, `p = 7.16 × 10⁻⁵`). Over-escalation (`42.20%` of `grounded`, `633` cases) caused `29` escalated `26B-A4B` failures (`keyword_hits=1/5` or `2/7`) due to stricter `grounded` keyword matching.

---

## 2. Dataset Integrity & Cross-Table Discrepancies `[DADO]`

| Artifact / Scope | Raw Count | Unique `case_id`s | Discrepancy / Forensic Root Cause |
|---|---:|---:|---|
| `batch_01..20/results.json` | **10,173** (`5,086` base / `5,087` gate) | **10,000** (`5,000` / `5,000`) | `batch_02` has `+173` extra `blind` records (`86 × 3`, `1 × 2`) from the `05:29Z` → `10:38Z` crash/restart. |
| `batch_01/checkpoint_records.jsonl` | **1,500** | **500** | `500 × 3` full passes; all `500` have distinct replies across runs (`79` divergent `v2_passed`). `results.json` retained only the final `500`. |
| `batch_02/checkpoint_records.jsonl` | **673** | **500** | Mirrors `batch_02/results.json` (`15` `case_id`s with divergent `v2_passed` across attempts). |
| `batch_03..20/checkpoint_records.jsonl` | **9,000** (`500` × 18) | **9,000** | Exact 1:1 match with `results.json` (`11,173` total checkpoint lines across 20 batches). |
| `progress.jsonl` | **31** entries | **20** batches | `n_cases: 0` on all `22` `rc=0` lines (key mismatch `cases` vs `records`); `9` `rc=1` `TimeoutError` lines (`batch_05..13`, `15:03–15:25Z`). |
| `post_batch_watcher_state.json` | **10,173** | — | Evaluates raw `results.json` (`batch_02` `n=673`), yielding `v2=9,118`, `v3=9,305` (`+187` recovered). |

### Global Performance Cross-Table (`v2_frozen` vs. `v3_calib`) `[DADO]`

| Cut / Rubric | `baseline` | `cognitive_gate` | `Δ` (pp) | Fisher `p` (2-sided) | `OR` / `z` |
|---|---:|---:|---:|---:|---:|
| **Dedup-Last (`N=10,000`) — `v2_frozen`** | **87.40%** (`4,370/5,000`) | **92.16%** (`4,608/5,000`) | **`+4.76 pp`** | `3.98 × 10⁻¹⁵` | `1.695` / `z=7.857` |
| **Dedup-Last (`N=10,000`) — `v3_calib`** | **89.78%** (`4,489/5,000`) | **93.46%** (`4,673/5,000`) | **`+3.68 pp`** | `3.40 × 10⁻¹¹` | `1.627` / `z=6.640` |
| **Dedup-First (`N=10,000`) — `v2_frozen`** | 87.36% (`4,368/5,000`) | 92.06% (`4,603/5,000`) | `+4.70 pp` | `1.06 × 10⁻¹⁴` | `1.678` / `z=7.735` |
| **Raw (`N=10,173`) — `v2_frozen`** | 87.24% (`4,437/5,086`) | 92.02% (`4,681/5,087`) | `+4.78 pp` | `2.19 × 10⁻¹⁵` | `1.686` / `z=7.906` |
| **Raw (`N=10,173`) — `v3_calib`** | 89.60% (`4,557/5,086`) | 93.34% (`4,748/5,087`) | `+3.74 pp` | `1.34 × 10⁻¹¹` | `1.626` / `z=6.746` |

### Arm & Selectivity Breakdown (`Dedup-Last`, `N = 10,000`, `v2_frozen`) `[DADO]`

| Arm (`n` per cond.) | `baseline` | `cognitive_gate` | `Δ` (pp) | Fisher `p` | Gate Escalated (`26B`) | Rescue Acc (`26B`) | Stayed `E4B` Acc |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Blind** (`2,000`) | 82.30% (`1,646`) | **92.40%** (`1,848`) | **`+10.10`** | `3.80 × 10⁻²²` | 55.40% (`1,108`) | **97.20%** (`1,077/1,108`) | 86.43% (`771/892`) |
| **Foil** (`1,500`) | 83.27% (`1,249`) | **88.13%** (`1,322`) | **`+4.87`** | `1.69 × 10⁻⁴` | 30.47% (`457`) | **98.91%** (`452/457`) | 83.41% (`870/1,043`) |
| **Grounded** (`1,500`) | **98.33%** (`1,475`) | 95.87% (`1,438`) | **`-2.47`** | `7.16 × 10⁻⁵` | 42.20% (`633`) | **95.42%** (`604/633`) | 96.19% (`834/867`) |
| **All** (`5,000`) | 87.40% (`4,370`) | **92.16%** (`4,608`) | **`+4.76`** | `3.98 × 10⁻¹⁵` | 43.96% (`2,198`) | **97.04%** (`2,133/2,198`) | 88.33% (`2,475/2,802`) |

---

## 3. Per-Batch Forensic Table (`batch_01..batch_20`) `[DADO]`

| Batch | `n_raw` | `n_uniq` | `v2` Base | `v2` Gate | `v2 Δ` (pp) | Escalated (`n`) | Rescue % | `v3` Raw Base | `v3` Raw Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `batch_01` | 500 | 500 | 89.60% | 94.40% | `+4.80` | 152 | 98.03% | 92.80% | 96.00% |
| `batch_02` | **673** | 500 | 85.60% | 89.60% | `+4.00` | 133 | 95.49% | 85.42% | 90.21% |
| `batch_03` | 500 | 500 | 84.40% | 87.60% | `+3.20` | 119 | 94.12% | 86.40% | 92.00% |
| `batch_04` | 500 | 500 | 84.40% | 90.80% | `+6.40` | 109 | 97.25% | 87.20% | 92.00% |
| `batch_05` | 500 | 500 | 89.20% | 92.40% | `+3.20` | 109 | 96.33% | 91.20% | 93.60% |
| `batch_06` | 500 | 500 | 85.60% | **95.60%** | **`+10.00`** | 112 | 99.11% | 87.60% | 96.00% |
| `batch_07` | 500 | 500 | 86.80% | 90.40% | `+3.60` | 99 | 94.95% | 88.40% | 92.80% |
| `batch_08` | 500 | 500 | 86.40% | 93.20% | `+6.80` | 109 | 96.33% | 89.60% | 94.40% |
| `batch_09` | 500 | 500 | 85.60% | 92.40% | `+6.80` | 92 | 95.65% | 87.60% | 93.20% |
| `batch_10` | 500 | 500 | 88.80% | 92.80% | `+4.00` | 110 | 97.27% | 92.00% | 92.80% |
| `batch_11` | 500 | 500 | 86.40% | 92.40% | `+6.00` | 91 | 97.80% | 90.00% | 92.40% |
| `batch_12` | 500 | 500 | 89.60% | 94.40% | `+4.80` | 93 | 97.85% | 92.00% | 95.60% |
| `batch_13` | 500 | 500 | 89.20% | 90.00% | `+0.80` | 115 | 99.13% | 91.60% | 91.60% |
| `batch_14` | 500 | 500 | 89.20% | 94.00% | `+4.80` | 114 | 96.49% | 91.20% | 96.00% |
| `batch_15` | 500 | 500 | 84.80% | 91.60% | `+6.80` | 101 | 97.03% | 87.60% | 94.40% |
| `batch_16` | 500 | 500 | 89.20% | 92.80% | `+3.60` | 107 | 99.07% | 91.20% | 93.60% |
| `batch_17` | 500 | 500 | 88.40% | 92.40% | `+4.00` | 102 | 97.06% | 91.20% | 93.20% |
| `batch_18` | 500 | 500 | 86.80% | 92.40% | `+5.60` | 108 | 96.30% | 88.40% | 93.20% |
| `batch_19` | 500 | 500 | 86.00% | 92.00% | `+6.00` | 103 | 96.12% | 88.80% | 92.00% |
| `batch_20` | 500 | 500 | 92.00% | 92.00% | `+0.00` | 120 | **99.17%** | **93.20%** | 92.80% |

---

## 4. Runtime Connectivity Audit (`2026-12-07T03:00Z` → `2026-12-08T07:30Z`) `[DADO]`

Audited across [`shared_workspace.sqlite`](file:///content/omni_worker/data/shared_workspace.sqlite), [`integration_loop.sqlite`](file:///content/omni_worker/data/integration_loop.sqlite), [`somatic_probes.sqlite`](file:///content/omni_worker/data/somatic_probes.sqlite), [`node.db`](file:///content/omni_worker/data/node.db), [`cosmo_postfix_10k.log`](file:///content/omni_worker/logs/cosmo_postfix_10k.log), and [`worker_api_8081.log`](file:///content/omni_worker/logs/worker_api_8081.log):

- **Kernel & Workspace Bus (`shared_workspace.sqlite`)**:
  - `kernel.cycle` (`1,424`), `kernel.affect` (`1,424`), `kernel.soma` (`1,424`), `kernel.gpu_wear` (`1,424`), `agency.desire` (`1,435`), `kernel.workspace.ignition` (`1,372`) ran at ~`58–61` events/hour continuously **except** during the **4.9-hour outage (`2026-12-07T05:44Z → 10:38Z`)** (`0` events in `06:00–09:59Z`).
  - `soma.vm_proprioception` (`869` events) was **disconnected until `2026-12-07T16:57:35Z`** (`batch_15`), after which it emitted `59–60/hr`.
  - `agency.desire.lack`, `agency.desire.lack_graph`, `agency.desire.epsilon`, and `soma.probe` emitted only **`4` events each** across the entire 28.5h window.
- **Integration Loop (`integration_loop.sqlite`) & Trust (`node.db`)**:
  - `1,385` `ok` cycles + `2` `partial` cycles (`cyc-1796639895-79223` at `10:38:15Z` on restart; `cyc-1796641739-40939` at `11:08:59Z` during `batch_02`).
  - `node.db`: `1,384` `loop.cycle.completed` + `1,384 × 8` `loop.stage.ok` trust events; `15` `witness` artifacts.
- **Somatic Probes (`somatic_probes.sqlite`)**:
  - `1,447` probes (`03:00:16Z → 07:29:40Z`): CPU mean `41.61%` (max `100.0%`), RAM mean `25.77 GB` (max `46.40 GB`), `load1` mean `4.54` (max `27.85`).
- **Inference Endpoints (`:8099` E4B, `:8098` 26B-A4B, `:8081` API)**:
  - `:8099` (E4B) & `:8098` (26B-A4B) served `batch_01..04` (`03:36Z–13:56Z`, interrupted at `05:44Z–10:38Z`).
  - **`:8098` Analyst Timeout Window (`15:03:28Z–15:25:01Z`)**: `analyst_observer.ask(..., mode_override="cognitive_gate_analyst_escalation")` raised `TimeoutError: timed out` at `batch_05` (`480/500`), causing `rc=1` across `batch_05..batch_13`. Recovered at `15:25:01Z` (`batch_14..20` succeeded, then `batch_05` resumed from checkpoint in `111s` and `batch_06..13` completed).

---

## 5. Exact Rescue Points & Matrix / MPS / Soma Patterns `[DADO]`

### A. MPS & Soma Matrix Across Routing Outcomes (`Dedup-Last`, `N = 10,000`)

| Metric | `base_pass` (`n=4,370`) | `base_fail` (`n=630`) | `gate_stayed_pass` (`n=2,475`) | `gate_stayed_fail` (`n=327`) | `gate_esc_rescued` (`n=2,133`) | `gate_esc_failed` (`n=65`) |
|---|---:|---:|---:|---:|---:|---:|
| `chi_eff_mean` | `8.367 ± 0.765` | `8.534 ± 0.754` | `8.779 ± 0.759` | `8.868 ± 0.818` | **`15.752 ± 0.648`** | `15.777 ± 0.553` |
| `pr_traj_initial` (E4B) | `3.687 ± 0.534` | `3.755 ± 0.450` | `3.968 ± 0.465` | `3.961 ± 0.333` | **`3.137 ± 0.394`** | `3.037 ± 0.325` |
| `pr_traj` (final) | `3.687 ± 0.534` | `3.755 ± 0.450` | `3.968 ± 0.465` | `3.961 ± 0.333` | **`4.801 ± 0.290`** | `4.796 ± 0.274` |
| `ipr_mean` | `0.0020 ± 0.0016` | `0.0021 ± 0.0021` | `0.0024 ± 0.0028` | `0.0023 ± 0.0027` | **`0.0122 ± 0.0024`** | `0.0116 ± 0.0023` |
| `svd_entropy_mean` | `1.980 ± 0.085` | `2.001 ± 0.084` | `2.021 ± 0.078` | `2.036 ± 0.080` | **`2.641 ± 0.073`** | `2.650 ± 0.066` |
| `unique_ratio` | `0.684 ± 0.046` | `0.693 ± 0.053` | `0.707 ± 0.049` | `0.695 ± 0.050` | **`0.768 ± 0.045`** | `0.769 ± 0.046` |
| `contract_drift` | `1.001 ± 0.009` | `0.999 ± 0.008` | `1.002 ± 0.009` | `1.001 ± 0.008` | `0.996 ± 0.014` | `0.993 ± 0.012` |
| `soma.phi` / `psi` / `sigma` | `0.411/0.588/0.068` | `0.412/0.588/0.071` | `0.411/0.588/0.066` | `0.410/0.588/0.069` | `0.411/0.588/0.069` | `0.412/0.588/0.067` |

- **Gate Triggers (`gate_reasons`)**: `mps_anomaly` triggered `1,363` escalations (`97.0%` rescued); `pr_traj_drop(<3.50 or <2.80)` triggered the remaining escalations (`75–100%` rescued).
- **Archive Activation Vectors (`archive_npz`, `2026-12-08T06..08Z`)**: `50` `cosmo_multimodal_inspect` matrices captured on `26B-A4B` (`shape=(30, 2816)`): `L2_norm = 526.66 ± 10.54`, centered `PR = 5.686 ± 0.229`.
- **Soma Dominant Token**: `rekh-afex-memory` accounted for `2,123 / 2,133` (`99.53%`) of `gate_esc_rescued` and `627 / 630` (`99.52%`) of `base_fail` (non-discriminative between groups).

### B. Exact Rescue-Point Examples & Same-Case Counterfactuals

1. **Top Blind/Foil Escalation Rescues (by `Δpr_traj = pr_traj - pr_traj_initial`)**:
   - `b01_blind_00193_c8` (`Edge-on Galaxy without Bulge`): `pr_init=2.6122 → pr=5.5880` (`+2.9758`), `chi_eff=16.1235`, `ipr=0.009158`, `gate_reasons=['pr_traj_drop(2.612<3.50)', 'mps_anomaly']` → `Pass (morphology_match)`.
   - `b16_blind_07651_c1` (`Merging Galaxies`): `pr_init=2.4664 → pr=5.1863` (`+2.7199`), `chi_eff=15.3966`, `ipr=0.011827` → `Pass (morphology_class_match)`.
   - `b09_blind_04019_c2` (`Round Smooth Elliptical`): `pr_init=2.6085 → pr=5.2262` (`+2.6177`), `chi_eff=15.5243`, `ipr=0.013217` → `Pass (morphology_class_match)`.
2. **Same-Case Counterfactuals (`batch_02` duplicates & `batch_01` checkpoints)**:
   - `b02_blind_00519_c1` (`cognitive_gate`): Attempt 1 (`veto=False`, E4B) `Fail` (`pr=3.786, chi_eff=8.859`) → Attempts 2 & 3 (`veto=True`, 26B-A4B) `Pass` (`pr=4.853/4.130, chi_eff=15.784/14.325`).
   - `b02_blind_00523_c0` (`cognitive_gate`): Attempts 1 & 2 (`veto=False`, E4B) `Fail` (`pr=4.905/4.256`) → Attempt 3 (`veto=True`, 26B-A4B) `Pass` (`pr_init=3.085 → pr=4.377, chi_eff=14.340`).
   - `b01_foil_00209_c7_as_c1` (`batch_01/checkpoint_records.jsonl`): Runs 1 & 3 (`veto=False`, E4B) `Fail` (`pr=4.093/3.939, chi_eff=7.989/9.227`) → Run 2 (`veto=True`, 26B-A4B) `Pass` (`pr_init=2.904 → pr=4.485, chi_eff=16.071`).
3. **Where `baseline` Won (`Grounded` Arm & Galaxy10 Classes `c7, c8, c9`)**:
   - Largest `cognitive_gate` gains occurred on hard/ambiguous classes: `c0 Disturbed` (`60.22% → 83.28%`, **`+23.07 pp`**), `c4 Cigar Elliptical` (`76.40% → 92.86%`, **`+16.45 pp`**), `c1 Merging` (`61.89% → 75.55%`, **`+13.66 pp`**), `c3 In-between Elliptical` (`81.06% → 92.80%`, **`+11.73 pp`**).
   - `baseline` outperformed `cognitive_gate` on `grounded` (`-2.47 pp`) and slightly on `c7` (`-1.48 pp`), `c8` (`-0.21 pp`), `c9` (`-1.51 pp`), driven by `29` over-escalated `grounded` cases where `26B-A4B` missed strict keyword counts (e.g. `b01_grounded_00355_c1`, `b01_grounded_00455_c7`, `b02_grounded_00851_c2`).
