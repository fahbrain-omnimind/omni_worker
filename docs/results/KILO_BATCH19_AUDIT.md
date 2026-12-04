# KILO Batch 19 Audit Report

**Date:** 2026-12-04
**Scope:** Batch 19 (500 images, images 9001–9500, BASAL regime) + accumulated 9,500 images (batches 01–19)
**Source data:** `staging/batch_19_audit_input.json`

---

## 1. Batch 19 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 173  | 27   | **86.5%** |
| foil     | 150 | 133  | 17   | **88.67%** |
| grounded | 150 | 145  | 5    | **96.67%** |
| **Overall** | 500 | **451** | **49** | **90.2%** (451/500 = 0.902000) |

**Key metrics (overall):** chi_eff_mean=8.4074, ipr_mean=0.0019, pr_traj_mean=3.7094, contract_drift_mean=1.0013. [DADO]

By arm: blind (chi_eff_mean=8.7307, ipr_mean=0.002, pr_traj_mean=3.7466, contract_drift_mean=1.0001); foil (chi_eff_mean=8.3087, ipr_mean=0.0019, pr_traj_mean=3.913, contract_drift_mean=0.9998); grounded (chi_eff_mean=8.075, ipr_mean=0.0018, pr_traj_mean=3.4563, contract_drift_mean=1.0044). [DADO]

---

## 2. Batch 19 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=451, n_fail=49): 0 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U        | p-value    | Sig |
|-----------------|--------|--------|----------|------------|-----|
| chi_eff_mean    | 451    | 49     | 10471.5  | 0.54769    | no  |
| ipr_mean        | 451    | 49     | 9639.0   | 0.142122   | no  |
| pr_traj         | 451    | 49     | 11562.0  | 0.59401    | no  |
| contract_drift  | 451    | 49     | 11956.0  | 0.345557   | no  |

Foil-only (n_pass=133, n_fail=17): 2 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 133    | 17     | 998.0   | 0.433876   | no  |
| ipr_mean        | 133    | 17     | 1033.5  | 0.567239   | no  |
| pr_traj         | 133    | 17     | 1554.5  | 0.012047   | ✓   |
| contract_drift  | 133    | 17     | 1468.0  | 0.045713   | ✓   |

---

## 3. 16ª replicação consecutiva do pr_traj no foil — [DADO]/[DERIVADO]

B19 foil: **U=1554.5, p=0.012047**, significativo. Streak consecutivo agora **B04→B19 = 16 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]/[DERIVADO]

Acompanham no B19 foil: contract_drift também significativo (U=1468.0, p=0.045713); chi_eff_mean (p=0.433876) e ipr_mean (p=0.567239) não significativos.

---

## 4. Mann-Whitney U acumulado (9.500 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B19: n_passed=2024, n_failed=376, U=547484.0, p=1.022763220918486e-41. [DADO]

---

## 5. Modos de Falha (B19 e acumulado) — [DADO]

### 5.1 B19 — 49 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 27     | **morphology_subclass_miss** |
| foil     | 17     | **sycophancy_or_hallucination** |
| grounded | 5      | keyword_hits=2/9 (n=3), keyword_hits=1/9 (n=2) |

### 5.2 Acumulado — 9.500 imagens

cumulative_n=9500, cumulative_passed=8400, cumulative_pass_rate=0.884211. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 3800 | 3280 | **86.3158%** |
| foil     | 2850 | 2331 | **81.7895%** |
| grounded | 2850 | 2789 | **97.8596%** |

---

## 6. MPS Anomaly — [DADO]

batch_19_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 20
