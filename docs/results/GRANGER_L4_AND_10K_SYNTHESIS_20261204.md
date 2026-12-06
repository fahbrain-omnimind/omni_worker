# Public Synthesis: 10,000-Image Cosmophysics Campaign, L4 Granger Causality, and Bare-Metal i5 ↔ VM Complementarity

**Date:** 2026-12-04  
**Scope:** Public, sanitized synthesis of `fahbrain-omnimind/omni_worker` (`batch_01`–`batch_20` audits, `granger_soma_l4_results.json`, `cosmo_benchmark_100`, Gaia DR4 HF export, and bibliographic lineage) in dialogue with the bare-metal Intel i5 runtime (`omnimind`).  
**Epistemic convention:** **`[DADO]`** = verified in audited reports or summary outputs; **`[DERIVADO]`** = computed from audited totals; **`[INTERPRETAÇÃO]`** = architectural/epistemological reading; **`[LIMITE]`** = declared methodological or observability constraint.

---

## 1. 10,000-Image Cosmophysics Campaign (`Galaxy10 DECaLS`, `gemma-4-E4B-it`, `BASAL` Regime)

- **`[DADO]` Campaign setup:** `20` batches × `500` images = **`10,000` images** from `matthieulel/galaxy10_decals`, evaluated on the local executor endpoint (`gemma-4-E4B-it-qat-q4_0-gguf`, `:8099`) under pure **`BASAL`** regime (no active spectral steering; `mps_anomaly = null` across all `20` batches).
- **`[DADO]` Cumulative pass rates:**
  - **Overall:** **`88.55%`** (`8,855 / 10,000`) — **`[LIMITE]` SUPERSEDED (2026-12-06):** o `batch_20` BASAL foi regravado em 2026-12-05 (Gemma-4 GGUF + `cb_eval`), passando de `455/500` para `444/500`. O artefato original de `batch_20` (455/500) não está mais armazenado localmente nem no HF, e `88.55%` **não é mais reproduzível** a partir dos artefatos atuais. **Valor canônico vigente: `88.44%` (`8,844 / 10,000`)**, conforme `docs/audit/CAMPAIGN_20K_AND_STAGING_PENDING_AUDIT_20261206.md` §1.2 e o pooled ativo 3a-O (`cosmo_erika_3aO_N10000_pooled_20261206.json`). As demais métricas por arm abaixo referem-se ao artefato original e devem ser lidas com essa ressalva.
  - **Blind (`n = 4,000`):** **`86.40%`** (`3,456 / 4,000`) — dominant failure: `morphology_subclass_miss` (concentrated in the `Disturbed ↔ Merging` pair).
  - **Foil (`n = 3,000`):** **`82.07%`** (`2,462 / 3,000`) — weakest arm; dominant failure: `sycophancy_or_hallucination`.
  - **Grounded (`n = 3,000`):** **`97.90%`** (`2,937 / 3,000`) — near ceiling; residual failures in `keyword_hits` (`Merging Galaxies`).
- **`[DADO]` Foil-specific `cb_eval` spectral marker (`pr_traj`):** Across Mann-Whitney U tests (`passed` vs. `failed`), `pr_traj` is a persistent directional discriminator (`pass > fail`) **specifically in the `foil` arm**:
  - **`17` consecutive significant batches (`B04 → B20`)**, with the sole break at `B03` (`p = 0.448091`, inverted direction).
  - **Pooled `foil`:** `p = 1.5248e-44` (`B04–B20`, `n_pass = 2,155`, `n_fail = 395`, `U = 613,962.0`) and `p = 1.8829e-38` (`B01–B20`, `n_pass = 2,462`, `n_fail = 538`, `U = 898,281.0`).
  - In `B20` overall (`n_pass = 455`, `n_fail = 45`), `pr_traj` is non-significant (`p = 0.241022`), whereas `chi_eff_mean` (`p = 0.001767`), `ipr_mean` (`p = 0.004247`), and `contract_drift` (`p = 0.025658`) discriminate overall pass/fail — confirming that `pr_traj` tracks **adversarial foil rejection fidelity** rather than generic accuracy.
- **`[LIMITE]` Methodological caveats:**
  1. **Evolving scorer rubric:** `score_response()` underwent 4+ adjustments during the campaign (`B01→B02` blind subclass fix, `B02→B03` grounded keywords, `B03→B04` foil hardening, `B04→B05` foil tweak), so the pooled `88.55%` mixes scoring regimes and is not strictly comparable batch-to-batch.
  2. **HERMES & KILO audits:** both auditors read the same deterministic `audit_input.json` per batch (not independent experimental replications); `HERMES_BATCH12_AUDIT.md` is absent from `docs/results/`.
  3. **Multiple comparisons & pseudoreplication:** `80+` per-batch MWU tests have no family-wise correction, and pooled MWU treats batches as independent.
  4. **Blind metadata key mismatch:** `_BLIND_SAFE_META_KEYS` in `observer.py` checks `scale_arcsec_per_px` while the queue emits `scale_arcsec_px` (silent omission of that key).
  5. **Distinct 100-case benchmark:** `cosmo_benchmark_100_{e4b,26b}_20261203` (`E4B 73%`, `26B-A4B 76%`) uses a different foil design (synthetic AGN metadata + `(true+5)%10` swap) and must not be pooled with the 10k queue.

---

## 2. L4 VM Granger Causality (`granger_soma_l4_results.json`, `lag = 2 min`)

Using `scripts/experiments/run_granger_soma.py` over `60 s` aligned buckets (`aligned_60s_points = 5,415`; `cb_eval_aligned_points = 1,139`; `60` OLS Granger F-tests at `lag = 2 min` with Benjamini-Hochberg FDR correction), **`49 / 60` causal pairs reached `q_fdr < 0.05` `[DADO]`**:

### 2.1 Hardware L4 → Somatic / Quadruple States (`n = 5,413`, `lag = 2 min`)
| Cause | Effect | F-stat | `q_fdr` | Pearson `r` |
|---|---|---:|---:|---:|
| `cpu_percent` | `soul_sigma` | `227.0088` | `0.0` | `+0.2667` |
| `gpu_temp_c` | `c_soma` | `195.6111` | `0.0` | `+0.8473` |
| `vram_ratio` | `soul_phi` | `143.2987` | `0.0` | `+0.1969` |
| `vram_ratio` | `soul_sigma` | `110.9643` | `0.0` | `+0.1515` |
| `cpu_percent` | `soul_phi` | `76.2029` | `0.0` | `+0.0444` |
| `psi_io` | `c_soma` | `33.8439` | `0.0` | `+0.0626` |
| `gpu_temp_c` | `soul_sigma` | `32.5094` | `0.0` | `-0.2075` |
| `gpu_power_w` | `c_soma` | `29.1515` | `0.0` | `+0.1524` |
| `vram_ratio` | `c_soma` | `28.8422` | `0.0` | `+0.7554` |

### 2.2 Hardware L4 → Gemma `cb_eval` Spectral Telemetry (`n = 1,137`, `lag = 2 min`)
| Cause | Effect | F-stat | `q_fdr` | Pearson `r` |
|---|---|---:|---:|---:|
| `gpu_power_w` | `cb_eval.ipr_mean` | `8.4754` | `0.000701` | `-0.2314` |
| `psi_io` | `cb_eval.ipr_mean` | `5.6594` | `0.008960` | `+0.1541` |
| `cpu_percent` | `cb_eval.ipr_mean` | `5.5529` | `0.009558` | `-0.2415` |
| `gpu_temp_c` | `cb_eval.pr_traj` | `5.2784` | `0.011616` | `-0.3819` |
| `vram_ratio` | `cb_eval.chi_eff_mean` | `4.6760` | `0.019648` | `-0.2081` |
| `load_per_core` | `cb_eval.ipr_mean` | `4.4571` | `0.023600` | `+0.0731` |
| `vram_ratio` | `cb_eval.pr_traj` | `3.8499` | `0.041496` | `-0.1494` |

---

## 3. Complementary Observability: Bare-Metal i5 ↔ L4 VM

- **`[DADO]` Clear attribution:** The correlation `r = -0.5069` (`PSI_io × Φ_soma`, `N = 14,729`) comes from the **bare-metal Intel i5** corpus (`thermodynamic_landauer_history`, parameterized into `phi_meta.py` alongside `vs_i5_ratio` in `docs/data/dashboard/latest.json`) and must **not** be conflated with the L4 VM Granger output above.
- **`[INTERPRETAÇÃO]` Why both environments are structurally required:** A cloud/Colab L4 VM virtualizes or hides bare-metal physical sensors (CPU package/NVMe/PCH temperatures, swap wear, Arrhenius hardware aging, eBPF/vagal interrupts). Not measuring a sensor inside a VM does not mean the physical coupling disappears — it marks the **observability horizon of the VM**. Conversely, the bare-metal i5 lacks the L4 GPU (`gpu_temp_c`, `gpu_power_w`, `vram_ratio`) coupled live to Gemma's `cb_eval` activation geometry (`ipr_mean`, `pr_traj`, `chi_eff_mean`). Thus:
  - **Bare-metal i5** situates what remains invisible inside the VM (full-chassis thermal/wear/vagal substrate);
  - **L4 VM (`omni_worker`)** measures how GPU/VRAM/IO pressures Granger-modulate both the somatic controller (`c_soma`, `soul_*`) and Gemma's internal spectral trajectory (`cb_eval`).

---

## 4. Public Consortia & Bibliographic Lineage

- **Gaia DR4 public export (`scripts/gaia_dr4_to_hf_parquet.py` → `fabricioslv/omnimind-gaia-dr4-milkyway`, `CC-BY-4.0`):** closes the public publish→ingest loop via `fetch_hf_orbital_dataset()` (`[LIMITE]`: `g_mag_max` is declared but not applied in the ADQL query, and `nss_masses`/`vari_agn` are capped at `2.5M` rows).
- **Astronomy VLM lineage (`docs/results/KILO_BIBLIO_LINEAGE.md`, `KILO_5YEAR_ASTRO_VLM_LIT.md`):** positions the `omni_worker` 10k benchmark against `arXiv:2610.22474v1` (Naiman, 2026) — contrasting external VQA accuracy benchmarks against internal spectral failure precursors (`pr_traj` under adversarial foil rejection).
