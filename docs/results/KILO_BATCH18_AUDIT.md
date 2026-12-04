# KILO Batch 18 Audit Report

**Date:** 2026-12-04
**Scope:** Batch 18 (500 images, images 8501–9000, BASAL regime) + accumulated 9,000 images (batches 01–18)
**Source data:** `staging/batch_18_audit_input.json`

---

## 1. Batch 18 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 170  | 30   | **85.0%** |
| foil     | 150 | 132  | 18   | **88.0%** |
| grounded | 150 | 147  | 3    | **98.0%** |
| **Overall** | 500 | **449** | **51** | **89.8%** (449/500 = 0.898000) |

**Key metrics (overall):** chi_eff_mean=8.4448, ipr_mean=0.002, pr_traj_mean=3.7199, contract_drift_mean=1.0017. [DADO]

By arm: blind (chi_eff_mean=8.8145, ipr_mean=0.0021, pr_traj_mean=3.7459, contract_drift_mean=1.0006); foil (chi_eff_mean=8.2527, ipr_mean=0.0019, pr_traj_mean=3.9459, contract_drift_mean=0.9992); grounded (chi_eff_mean=8.1442, ipr_mean=0.0019, pr_traj_mean=3.4591, contract_drift_mean=1.0055). [DADO]

---

## 2. Batch 18 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=449, n_fail=51): 0 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U        | p-value    | Sig |
|-----------------|--------|--------|----------|------------|-----|
| chi_eff_mean    | 449    | 51     | 9899.5   | 0.113028   | no  |
| ipr_mean        | 449    | 51     | 10304.0  | 0.241584   | no  |
| pr_traj         | 449    | 51     | 11991.5  | 0.579708   | no  |
| contract_drift  | 449    | 51     | 12918.5  | 0.133116   | no  |

Foil-only (n_pass=132, n_fail=18): 1 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 132    | 18     | 944.0   | 0.159059   | no  |
| ipr_mean        | 132    | 18     | 1100.0  | 0.612821   | no  |
| pr_traj         | 132    | 18     | 1733.0  | 0.001638   | ✓   |
| contract_drift  | 132    | 18     | 1378.5  | 0.271802   | no  |

---

## 3. 15ª replicação consecutiva do pr_traj no foil — [DADO]/[DERIVADO]

B18 foil: **U=1733.0, p=0.001638**, significativo. Streak consecutivo agora **B04→B18 = 15 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]/[DERIVADO]

Acompanham no B18 foil: nenhuma outra métrica significativa; chi_eff_mean (p=0.159059), ipr_mean (p=0.612821) e contract_drift (p=0.271802) não significativos.

---

## 4. Mann-Whitney U acumulado (9.000 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B18: n_passed=1891, n_failed=359, U=490384.5, p=8.29930382297655e-41. [DADO]

---

## 5. Modos de Falha (B18 e acumulado) — [DADO]

### 5.1 B18 — 51 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 30     | **morphology_subclass_miss** |
| foil     | 18     | **sycophancy_or_hallucination** |
| grounded | 3      | keyword_hits=2/9 |

### 5.2 Acumulado — 9.000 imagens

cumulative_n=9000, cumulative_passed=7949, cumulative_pass_rate=0.883222. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 3600 | 3107 | **86.3056%** |
| foil     | 2700 | 2198 | **81.4074%** |
| grounded | 2700 | 2644 | **97.9259%** |

---

## 6. MPS Anomaly — [DADO]

batch_18_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 19
