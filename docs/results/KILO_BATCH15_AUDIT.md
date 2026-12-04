# KILO Batch 15 Audit Report

**Date:** 2026-12-04
**Scope:** Batch 15 (500 images, images 7001–7500, BASAL regime) + accumulated 7,500 images (batches 01–15)
**Source data:** `staging/batch_15_audit_input.json`

---

## 1. Batch 15 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 170  | 30   | **85.0%** |
| foil     | 150 | 132  | 18   | **88.0%** |
| grounded | 150 | 148  | 2    | **98.7%** |
| **Overall** | 500 | **450** | **50** | **90.0%** (450/500 = 0.900000) |

**Key metrics (overall):** chi_eff_mean=8.4519, ipr_mean=0.0020, pr_traj_mean=3.7375, contract_drift_mean=1.0011. [DADO]

By arm: blind (chi_eff_mean=8.7933, ipr_mean=0.0021, pr_traj_mean=3.7612, contract_drift_mean=1.0009); foil (chi_eff_mean=8.3387, ipr_mean=0.0019, pr_traj_mean=3.9619, contract_drift_mean=0.9979); grounded (chi_eff_mean=8.1101, ipr_mean=0.0018, pr_traj_mean=3.4816, contract_drift_mean=1.0044). [DADO]

---

## 2. Batch 15 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=450, n_fail=50): 2 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 450    | 50     | 8748.5  | **0.009867** | ✓   |
| ipr_mean        | 450    | 50     | 9461.5  | 0.065066   | no  |
| pr_traj         | 450    | 50     | 12784.0 | 0.113601   | no  |
| contract_drift  | 450    | 50     | 13812.0 | **0.008219** | ✓   |

Foil-only (n_pass=132, n_fail=18): 4 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 132    | 18     | 732.5   | **0.008503** | ✓   |
| ipr_mean        | 132    | 18     | 775.0   | **0.017047** | ✓   |
| pr_traj         | 132    | 18     | 1642.5  | **0.008649** | ✓   |
| contract_drift  | 132    | 18     | 2019.0  | **2.00e-06** | ✓   |

---

## 3. 12ª replicação consecutiva do pr_traj no foil — [DADO]

B15 foil: **U=1642.5, p=0.008649**, significativo. Streak consecutivo agora **B04→B15 = 12 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]

Acompanham no B15 foil: **chi_eff (p=0.008503)**, **ipr_mean (p=0.017047)** e **contract_drift (p=2.00e-06)**, todos significativos. Padrão de 4 métricas foil significativas (vs 3 no B14). [DADO]

---

## 4. Mann-Whitney U acumulado (7.500 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B15: n_passed=1503, n_failed=297, U=320900.0, p=7.608116036636745e-33. [DADO]

---

## 5. Modos de Falha (B15 e acumulado) — [DADO]

### 5.1 B15 — 50 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 30     | **morphology_subclass_miss** (30/30) |
| foil     | 18     | **sycophancy_or_hallucination** (18/18) |
| grounded | 2      | keyword_hits |

### 5.2 Acumulado — 7.500 imagens

cumulative_n=7500, cumulative_passed=6612, cumulative_pass_rate=0.8816. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 3000 | 2603 | **86.7667%** |
| foil     | 2250 | 1810 | **80.4444%** |
| grounded | 2250 | 2199 | **97.7333%** |

---

## 6. MPS Anomaly — [DADO]

batch_15_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 16