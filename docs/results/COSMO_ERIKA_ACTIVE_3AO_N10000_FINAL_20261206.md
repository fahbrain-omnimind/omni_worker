# Cosmophysics Multimodal Campaign — Final Consolidation (`N = 10,000`, 20/20 Active 3a-O Batches)

- **Date (UTC)**: 2026-12-06
- **Status**: **COMPLETE (`20/20` active batches, `N = 10,000`: `5,000` baseline vs. `5,000` active 3a-O)**
- **Rubric SHA-256 (frozen, identical across all 20 batches)**: `caf3027a31c4417051536e91c85162776b214ad5789f7faf040ef88afe8ef76b` (`v2_frozen_20261205`)
- **Runtime Stack**: `erika_gguf_server` + `llama-server` (CUDA SM_89, NVIDIA L4) + `--mmproj` native vision + `vendor/llama_cb_eval.patch` (`cb_eval` spectral capture, 100% non-null)
- **Models**:
  - Executor (`:8099`): `google/gemma-4-E4B-it-qat-q4_0-gguf` + `gemma-4-E4B-it-mmproj.gguf`
  - Analyst (`:8098`, 3a-O escalation target): `google/gemma-4-26B-A4B-it-qat-q4_0-gguf` + `gemma-4-26B-it-mmproj.gguf`
- **Canonical Sources (`[DADO]`)**:
  - Pooled JSON: [`docs/results/cosmo_erika_3aO_N10000_pooled_20261206.json`](cosmo_erika_3aO_N10000_pooled_20261206.json)
  - Public Semiotics Dashboard: [`docs/data/dashboard/semiotics_latest.json`](../data/dashboard/semiotics_latest.json)
  - Raw per-case records & audits (private archive): Hugging Face `fabricioslv/omnimind-private-cold` (`cosmophysics/erika_phase/batch_01..20/`)
  - Earlier passive vs. active comparison (`batch_05` passive vs. `batch_06..08` active): [`COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md`](COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md)

---

## 1. Final Pooled Results (`N = 10,000` Active 3a-O Cognitive Gate) `[DADO]`

| Arm / Metric | Baseline (E4B) | Active 3a-O (`cognitive_gate`) | Delta (`Δ`) | Fisher Exact (2-sided `p`) | Verdict |
|---|---:|---:|---:|---:|---|
| **Overall (`n = 5,000` each)** | **86.88%** (`4,344 / 5,000`) | **90.88%** (`4,544 / 5,000`) | **`+4.00 pp`** (`-30.49%` rel. errors) | **`2.23 × 10⁻¹⁰`** | **CONFIRMED (`α = 0.001`)** |
| **Blind (`n = 2,000` each)** | 82.30% | **88.35%** | **`+6.05 pp`** | **`7.55 × 10⁻⁸`** | **CONFIRMED** |
| **Foil (`n = 1,500` each)** | 81.93% | **87.60%** | **`+5.67 pp`** | **`1.89 × 10⁻⁵`** | **CONFIRMED (`H_E1 ≥ +3.0 pp`)** |
| **Grounded (`n = 1,500` each)** | 97.93% | 97.53% | `-0.40 pp` | `0.540` (NS) | **Ceiling preserved** |

### Selectivity & Rescue Efficiency (`n = 5,000` Active 3a-O) `[DADO]`
- **Stayed on fast E4B executor (`:8099`)**: `3,460 / 5,000` (**69.20%**), accuracy **88.27%**.
- **Vetoed by `cb_eval` and escalated to 26B-A4B (`:8098`)**: `1,540 / 5,000` (**30.80%**), rescue accuracy **96.75%** (`1,490 / 1,540`).

### Confound-Free Spectral Control (`H_E3`, Pre-Escalation `pr_traj_initial`) `[DADO]`
- **Foil arm (`N = 3,000`: `2,543` passed vs. `457` failed)**: Mann-Whitney `U = 766,813.0`, **`p = 1.22 × 10⁻²⁷`** — confirms strong, confound-free spectral separation on adversarial foil trials before escalation.

---

## 2. Semiotic × MPS Coupling (`N = 10,000` Replies) `[DADO]`

From [`semiotics_latest.json`](../data/dashboard/semiotics_latest.json) (`Zipf α = 0.7769`):
- `word_count × svd_entropy_mean`: Spearman `ρ = -0.3417`, BH-FDR **`q = 7.67 × 10⁻²⁷¹`**
- `word_count × chi_eff_mean`: Spearman `ρ = -0.2942`, BH-FDR **`q = 4.86 × 10⁻¹⁹⁸`**
- `morphological_density × pr_traj_initial`: Spearman `ρ = -0.2049`, BH-FDR **`q = 1.31 × 10⁻⁹⁴`**
- `morphological_density × chi_eff_mean`: Spearman `ρ = +0.1665`, BH-FDR **`q = 1.27 × 10⁻⁶²`**
- `morphological_density × svd_entropy_mean`: Spearman `ρ = +0.1491`, BH-FDR **`q = 1.97 × 10⁻⁵⁰`**
- **Log-odds foil rejected vs. sycophancy**: enriched in rejection `['label', 'round', 'conclusion', 'claimed', 'evidence', 'visibly']` vs. sycophancy `['relies', 'confirm', 'solely', 'supported', 'definitively', 'confirmed']`.

---

## 3. Epistemic Limits (`[LIMITE]`)
- Independent `kilo` audits (e.g., `KILO_AUDIT_BATCH04.md`, verdict `APPROVED WITH CAVEATS`) note unnecessary escalations on the already near-ceiling `grounded` arm (`~97.9%` baseline) and lower relative gains on morphologically ambiguous classes (`c0` Disturbed, `c1` Merging).
- The frozen competition writeups (`docs/PAPER_WRITEUP_SUBMIT_EN.md`, `docs/PAPER_WRITEUP.md`) are intentionally preserved unmodified as historical competition artifacts; this document serves as the living post-campaign consolidation.
