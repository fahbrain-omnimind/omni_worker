# Cosmophysics Multimodal Campaign — Passive `<omni_state>` (`batch_05`) vs. Active Borromean 3a-O Cognitive Gate (`batch_06`)

> **Update (`2026-12-06`)**: The full `20/20` active 3a-O campaign (`N = 10,000`: `5,000` baseline vs. `5,000` active 3a-O) is now **complete** (`+4.00 pp`, Fisher `p = 2.23 × 10⁻¹⁰`, Foil `pr_traj_initial` `p = 1.22 × 10⁻²⁷`). See [`COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md`](COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md).

- **Date (UTC)**: 2026-12-05
- **Rubric SHA-256 (frozen, identical across both cohorts)**: `caf3027a31c4417051536e91c85162776b214ad5789f7faf040ef88afe8ef76b` (`v2_frozen_20261205`)
- **Runtime Stack**: `erika_gguf_server` + `llama-server` (CUDA SM_89) + `--mmproj` native vision + `vendor/llama_cb_eval.patch` (`OMNI_SERVER_MPS_BIN` / `cb_eval` spectral capture, 100% non-null)
- **Models**:
  - Executor (`:8099`): `google/gemma-4-E4B-it-qat-q4_0-gguf` + `gemma-4-E4B-it-mmproj.gguf`
  - Analyst (`:8098`, 3a-O escalation target): `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` + `gemma-4-26B-it-mmproj.gguf`
- **External Auditor**: `kilo CLI` (`nvidia/nemotron-3-ultra-550b-a55b`, read-only audit on raw `checkpoint_records.jsonl` & `results.json`)

---

## 1. Executive Summary (`N = 1,000` Multimodal Evaluations)

Two balanced 500-image Galaxy10 DECaLS cohorts (250 baseline vs. 250 intervention each; 100 blind, 75 foil, 75 grounded per condition) tested two distinct hypotheses under the same frozen rubric:

1. **Passive prompt injection (`batch_05`, `<omni_state>` in system prompt) — FALSIFIED (`H_E1`)**:
   - Overall accuracy dropped slightly from **88.0% (220/250)** to **86.0% (215/250)** (`Δ = -2.0 pp`, Fisher two-sided `p = 0.5951`, NS).
   - Foil accuracy dropped from **92.0% (69/75)** to **88.0% (66/75)** (`Δ = -4.0 pp`, Fisher `p = 0.5876`, NS).
   - Spectral `cb_eval` trajectories (`chi_eff_mean`, `pr_traj`, `ipr_mean`, `contract_drift`) were unchanged between conditions.

2. **Active Borromean 3a-O Cognitive Gate (`batch_06`, E4B `:8099` → `cb_eval` veto → 26B-A4B `:8098`) — APPROVED WITH CAVEATS (`H_E1` & `H_E3` satisfied)**:
   - Overall accuracy rose from **83.6% (209/250)** to **88.4% (221/250)** (`Δ = +4.8 pp`, **29.3% relative error reduction**, 41 → 29 errors; Fisher `p = 0.1559` at `N = 500`, motivating multi-batch scaling `batch_07+`).
   - **Blind arm**: **79.0% → 86.0% (`+7.0 pp`)**.
   - **Foil arm**: **77.33% → 84.0% (`+6.67 pp`, meeting pre-registered `H_E1 ≥ +3.0 pp`)**.
   - **Grounded arm**: **96.0% → 96.0% (`0.0 pp`, ceiling preserved)** after arm-specific calibration (`pr_traj_min = 2.8` for grounded vs. `3.5` for blind/foil; concise escalation prompt + `max_tokens = 320`, commit `a76d719`).
   - **Selectivity & Rescue Efficiency**: **71.2% (178/250)** stayed on the fast E4B executor (`85.4%` accuracy, 152/178), while only **28.8% (72/250)** were vetoed by `cb_eval` and escalated to 26B-A4B, achieving **95.8% (69/72)** accuracy on rescued cases.

---

## 2. Quantitative Comparison Table

| Cohort / Condition (`n = 250` each) | Overall | Blind (`n = 100`) | Foil (`n = 75`) | Grounded (`n = 75`) | Escalated to 26B | Rescue Acc. | `chi_eff_mean` | `ipr_mean` | `pr_traj` | `unique_ratio` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`batch_05` — baseline (E4B)** | 88.0% (220/250) | 77.0% (77/100) | 92.0% (69/75) | 98.67% (74/75) | 0 / 250 (0.0%) | — | 8.3619 | 0.0019 | 3.6749 | 0.6805 |
| **`batch_05` — `erika_reflexive` (passive)** | 86.0% (215/250) (`-2.0 pp`) | 76.0% (76/100) (`-1.0 pp`) | 88.0% (66/75) (`-4.0 pp`) | 97.33% (73/75) (`-1.34 pp`) | 0 / 250 (0.0%) | — | 8.3696 | 0.0021 | 3.6346 | 0.6780 |
| **`batch_06` — baseline (E4B)** | 83.6% (209/250) | 79.0% (79/100) | 77.33% (58/75) | 96.0% (72/75) | 0 / 250 (0.0%) | — | 8.4080 | 0.0020 | 3.7332 | 0.6883 |
| **`batch_06` — `cognitive_gate` (active 3a-O)** | **88.4% (221/250) (`+4.8 pp`)** | **86.0% (86/100) (`+7.0 pp`)** | **84.0% (63/75) (`+6.67 pp`)** | **96.0% (72/75) (`0.0 pp`)** | **72 / 250 (28.8%)** | **95.8% (69/72)** | **10.7280** | **0.0050** | **4.2301** | **0.7175** |
| **`batch_07` — baseline (E4B)** | 88.0% (220/250) | 83.0% (83/100) | 84.0% (63/75) | 98.67% (74/75) | 0 / 250 (0.0%) | — | 8.3916 | 0.0020 | 3.7359 | 0.6864 |
| **`batch_07` — `cognitive_gate` (active 3a-O)** | **91.2% (228/250) (`+3.2 pp`)** | **88.0% (88/100) (`+5.0 pp`)** | **88.0% (66/75) (`+4.0 pp`)** | **98.67% (74/75) (`0.0 pp`)** | **73 / 250 (29.2%)** | **98.6% (72/73)** | **10.7164** | **0.0053** | **4.1756** | **0.7159** |
| **`batch_08` — baseline (E4B)** | 85.2% (213/250) | 79.0% (79/100) | 81.33% (61/75) | 97.33% (73/75) | 0 / 250 (0.0%) | — | 8.3979 | 0.0020 | 3.7074 | 0.6935 |
| **`batch_08` — `cognitive_gate` (active 3a-O)** | **91.2% (228/250) (`+6.0 pp`)** | **87.0% (87/100) (`+8.0 pp`)** | **88.0% (66/75) (`+6.67 pp`)** | **100.0% (75/75) (`+2.67 pp`)** | **69 / 250 (27.6%)** | **98.6% (68/69)** | **10.5586** | **0.0049** | **4.1802** | **0.7165** |
| **POOLED 3a-O (`b06+b07+b08`, `n = 750` each)** | **85.6% → 90.27% (`+4.67 pp`)** | **80.33% → 87.0% (`+6.67 pp`)** | **80.89% → 86.67% (`+5.78 pp`)** | **97.33% → 98.22% (`+0.89 pp`)** | **214 / 750 (28.5%)** | **97.7% (209/214)** | — | — | — | — |

### Fisher Exact Two-Sided p-values
- **`batch_05` (passive, `N = 500`)**: Overall `p = 0.5951` | Blind `p = 1.0000` | Foil `p = 0.5876` | Grounded `p = 1.0000`.
- **`batch_06` (active 3a-O, `N = 500`)**: Overall `p = 0.1559` | Blind `p = 0.2640` | Foil `p = 0.4086` | Grounded `p = 1.0000`.
- **`batch_07` (active 3a-O, `N = 500`)**: Overall `p = 0.3051` | Blind `p = 0.4222` | Foil `p = 0.6388` | Grounded `p = 1.0000`.
- **`batch_08` (active 3a-O, `N = 500`)**: Overall `p = 0.0516` (`-40.5%` relative errors) | Blind `p = 0.1871` | Foil `p = 0.3650` | Grounded `p = 0.4966`.
- **Pooled active 3a-O (`batch_06 + batch_07 + batch_08`, `N = 1,500`)**: **Overall `p = 0.00691` (`642/750 → 677/750`, `-32.4%` relative errors, significant at `α = 0.01`)** | **Blind `p = 0.0355` (significant at `α = 0.05`)** | Foil `p = 0.1245` (`+5.78 pp`, `H_E1` ✓) | Grounded `p = 0.7511`.
- **Pooled confound-free `pr_traj_initial` MWU (`N = 1,500`)**: Overall `p = 0.2701` (null) | Blind `p = 0.4086` (null) | **Foil (`N = 450`): `U = 19,057.0, p < 10⁻⁶`** (confirms genuine, confound-free foil specificity of `pr_traj`).

---

## 3. Spectral Specificity (`cb_eval` / `H_E3`) & Failure Rescue

- **`batch_20` BASAL (`N = 500`, completing `10,000/10,000` BASAL)**:
  - Overall accuracy **88.80% (444/500)** — blind 85.0% (170/200), foil 84.67% (127/150), grounded 98.0% (147/150).
  - Replicated `pr_traj` foil-arm specificity: overall `p = 0.7022` (`q_fdr = 0.7022`, NS) vs. foil arm `U = 2102.0, p = 0.000827, q_fdr = 0.003308` (`significant_fdr_05 = True`).
- **`batch_06` Active 3a-O (`cognitive_gate` arm)**:
  - Replicated `H_E3` foil-arm specificity: foil `U = 613.0, p = 0.000702, q_fdr = 0.002808` (`significant_fdr_05 = True`), while overall `pr_traj` remained `q_fdr = 0.0965` (NS).
  - Rescued hardest Galaxy10 classes: **Merging Galaxies (Class 1)** reduced errors `16 → 10` (`+6` rescued); **Unbarred Loose Spiral (Class 7)** `+2` rescued; **Edge-on with Bulge (Class 9)** `2 → 0` errors.

- **`batch_07` Active 3a-O (`N = 500`, independent audit verdict: APPROVED WITH CAVEATS)**:
  - Replicated rescue selectivity: **73/250 (29.2%)** escalated to 26B-A4B with **72/73 (98.6%)** rescue accuracy (`OR = 9.69, p = 0.0059` vs. `156/177 = 88.1%` stayed on E4B).
  - **Confound-free `H_E3` control (`pr_traj_initial`, pre-escalation E4B)**: post-escalation `pr_traj` mixes E4B (`~3.74`) and 26B (`~4.89`), inducing spurious significance in `overall` (`q_BH = 0.0198`). Evaluated strictly on pre-escalation `pr_traj_initial`:
    - **Overall (`N = 500`)**: `p = 0.6054` (`r_rb = -0.044`, null)
    - **Blind (`N = 200`)**: `p = 0.6670` (`r_rb = -0.050`, null)
    - **Foil (`N = 150`)**: `U = 1852.0, r_rb = +0.367, p = 0.007105` — confirming genuine, confound-free foil specificity.
  - Most rescued classes in `batch_07`: **Merging Galaxies (`c1`)** `10 → 4` (`-6` errors), **Unbarred Tight Spiral (`c6`)** `5 → 0` (`-5` errors), **Cigar Shaped Smooth Elliptical (`c4`)** `3 → 0` (`-3` errors).

---

## 4. Epistemic Limits (`[LIMITE]`) & Next Steps

- At `N = 1,000` pooled (`batch_06 + batch_07`), the `+4.00 pp` overall gain (`85.8% → 89.8%`) reaches two-sided Fisher `p = 0.0661`. Scaling to `batch_08` (`N = 1,500` pooled under the identical protocol) is in progress to test bilateral `α = 0.05` significance.
- Caveats logged by independent audit on `batch_07`: (a) `grounded` arm escalated `38.7%` (29/75) for `0.00 pp` net gain (ceiling already `98.7%`), and (b) `163/500` E4B replies hit the `max_tokens = 256` cap (low rubric impact: 7 baseline / 1 gate failures).
- Raw per-case records and manifests are archived in the private Hugging Face dataset `fabricioslv/omnimind-private-cold` (`cosmophysics/erika_phase/` and `cosmophysics/queue_10k/batch_20/`).
