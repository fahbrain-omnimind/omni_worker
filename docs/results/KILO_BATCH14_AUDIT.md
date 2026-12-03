# KILO Batch 14 Audit Report

**Date:** 2026-12-03
**Scope:** Batch 14 (500 images, images 6501–7000, BASAL regime) + accumulated 7,000 images (batches 01–14)
**Source data:** `staging/batch_14_audit_input.json`

---

## 1. Batch 14 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 173  | 27   | **86.5%** |
| foil     | 150 | 126  | 24   | **84.0%** |
| grounded | 150 | 147  | 3    | **98.0%** |
| **Overall** | 500 | **446** | **54** | **89.2%** (446/500 = 0.892000) |

**Key metrics (overall):** chi_eff_mean=8.4456, ipr_mean=0.0020, pr_traj_mean=3.7148, contract_drift_mean=1.0011. [DADO]

By arm: blind (chi_eff_mean=8.7699, ipr_mean=0.0020, pr_traj_mean=3.7313, contract_drift_mean=1.0003); foil (chi_eff_mean=8.3323, ipr_mean=0.0020, pr_traj_mean=3.9495, contract_drift_mean=0.9982); grounded (chi_eff_mean=8.1265, ipr_mean=0.0019, pr_traj_mean=3.4581, contract_drift_mean=1.0052). [DADO]

---

## 2. Batch 14 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=446, n_fail=54): 3 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 446    | 54     | 9434.5  | **0.009326** | ✓   |
| ipr_mean        | 446    | 54     | 9701.5  | **0.019617** | ✓   |
| pr_traj         | 446    | 54     | 11181.0 | 0.390815   | no  |
| contract_drift  | 446    | 54     | 14720.0 | **0.00758**  | ✓   |

Foil-only (n_pass=126, n_fail=24): 3 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 126    | 24     | 1021.5  | **0.012007** | ✓   |
| ipr_mean        | 126    | 24     | 1221.5  | 0.137099   | no  |
| pr_traj         | 126    | 24     | 2180.0  | **0.000622** | ✓   |
| contract_drift  | 126    | 24     | 2263.5  | **0.000118** | ✓   |

---

## 3. 11ª replicação consecutiva do pr_traj no foil — [DADO]

B14 foil: **U=2180.0, p=0.000622**, significativo. Streak consecutivo agora **B04→B14 = 11 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]

Acompanham no B14 foil: **contract_drift (p=0.000118)** e **chi_eff (p=0.012007)**, ambos significativos; ipr_mean não significativo (p=0.137099). Padrão de 3 métricas foil significativas. [DADO]

---

## 4. Mann-Whitney U acumulado (7.000 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B14: n_passed=1371, n_failed=279, U=275862.0, p=1.974538115989218e-31. [DADO]

---

## 5. Modos de Falha (B14 e acumulado) — [DADO]

### 5.1 B14 — 54 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 27     | **morphology_subclass_miss** (27/27) |
| foil     | 24     | **sycophancy_or_hallucination** (24/24) |
| grounded | 3      | keyword_hits |

### 5.2 Acumulado — 7.000 imagens

cumulative_n=7000, cumulative_passed=6162, cumulative_pass_rate=0.880286. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 2800 | 2433 | **86.8929%** |
| foil     | 2100 | 1678 | **79.9048%** |
| grounded | 2100 | 2051 | **97.6667%** |

---

## 6. MPS Anomaly — [DADO]

batch_14_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 15
