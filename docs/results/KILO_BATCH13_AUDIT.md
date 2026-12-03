# KILO Batch 13 Audit Report

**Date:** 2026-12-03
**Scope:** Batch 13 (500 images, images 6001–6500, BASAL regime) + accumulated 6,500 images (batches 01–13)
**Source data:** `staging/batch_13_audit_input.json`

---

## 1. Batch 13 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 172  | 28   | **86.0%** |
| foil     | 150 | 127  | 23   | **84.67%** |
| grounded | 150 | 147  | 3    | **98.0%** |
| **Overall** | 500 | **446** | **54** | **89.2%** (446/500 = 0.892000) |

**Key metrics (overall):** chi_eff_mean=8.4567, ipr_mean=0.0020, pr_traj_mean=3.6917, contract_drift_mean=1.0008. [DADO]

By arm: blind (chi_eff_mean=8.735, ipr_mean=0.0020, pr_traj_mean=3.6905, contract_drift_mean=0.9996); foil (chi_eff_mean=8.2993, ipr_mean=0.0019, pr_traj_mean=3.9641, contract_drift_mean=0.9988); grounded (chi_eff_mean=8.2429, ipr_mean=0.0020, pr_traj_mean=3.4210, contract_drift_mean=1.0045). [DADO]

---

## 2. Batch 13 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=446, n_fail=54): 3 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 446    | 54     | 9780.0  | **0.024115** | ✓   |
| ipr_mean        | 446    | 54     | 9514.0  | **0.011716** | ✓   |
| pr_traj         | 446    | 54     | 12202.5 | 0.873227   | no  |
| contract_drift  | 446    | 54     | 14608.5 | **0.010497** | ✓   |

Foil-only (n_pass=127, n_fail=23): 3 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 127    | 23     | 1064.0  | **0.038873** | ✓   |
| ipr_mean        | 127    | 23     | 1096.0  | 0.057612   | no  |
| pr_traj         | 127    | 23     | 2270.5  | **2.4e-05**  | ✓   |
| contract_drift  | 127    | 23     | 2140.0  | **0.000397** | ✓   |

---

## 3. 10ª replicação consecutiva do pr_traj no foil — [DADO]

B13 foil: **U=2270.5, p=2.4e-05**, significativo. Streak consecutivo agora **B04→B13 = 10 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]

Acompanham no B13 foil: **contract_drift (p=0.000397)** e **chi_eff (p=0.038873)**, ambos significativos; ipr_mean não significativo (p=0.057612). Padrão de 3 métricas foil significativas. [DADO]

---

## 4. Mann-Whitney U acumulado (6.500 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B13: n_passed=1245, n_failed=255, U=228913.0, p=8.382843068659275e-29. [DADO]

---

## 5. Modos de Falha (B13 e acumulado) — [DADO]

### 5.1 B13 — 54 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 28     | **morphology_subclass_miss** (28/28) |
| foil     | 23     | **sycophancy_or_hallucination** (23/23) |
| grounded | 3      | keyword_hits |

### 5.2 Acumulado — 6.500 imagens

cumulative_n=6500, cumulative_passed=5716, cumulative_pass_rate=0.879385. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 2600 | 2260 | **86.9231%** |
| foil     | 1950 | 1552 | **79.5897%** |
| grounded | 1950 | 1904 | **97.6410%** |

---

## 6. MPS Anomaly — [DADO]

batch_13_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 14
