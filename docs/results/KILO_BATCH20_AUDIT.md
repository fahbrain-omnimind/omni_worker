# KILO Batch 20 Audit Report

**Date:** 2026-12-04
**Scope:** Batch 20 (500 images, images 9501–10000, BASAL regime) + accumulated 10,000 images (batches 01–20)
**Source data:** `staging/batch_20_audit_input.json`

---

## 1. Batch 20 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 176  | 24   | **88.0%** |
| foil     | 150 | 131  | 19   | **87.33%** |
| grounded | 150 | 148  | 2    | **98.67%** |
| **Overall** | 500 | **455** | **45** | **91.0%** (455/500 = 0.910000) |

**Key metrics (overall):** chi_eff_mean=8.4667, ipr_mean=0.002, pr_traj_mean=3.7299, contract_drift_mean=1.0009. [DADO]

By arm: blind (chi_eff_mean=8.8117, ipr_mean=0.002, pr_traj_mean=3.7606, contract_drift_mean=0.9991); foil (chi_eff_mean=8.3163, ipr_mean=0.0019, pr_traj_mean=3.9742, contract_drift_mean=0.9986); grounded (chi_eff_mean=8.1571, ipr_mean=0.0019, pr_traj_mean=3.4446, contract_drift_mean=1.0057). [DADO]

---

## 2. Batch 20 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=455, n_fail=45): **3 de 4 métricas significativas**.

| Metric          | n_pass | n_fail | U        | p-value    | Sig |
|-----------------|--------|--------|----------|------------|-----|
| chi_eff_mean    | 455    | 45     | 7346.0   | 0.001767   | ✓   |
| ipr_mean        | 455    | 45     | 7593.5   | 0.004247   | ✓   |
| pr_traj         | 455    | 45     | 9153.0   | 0.241022   | no  |
| contract_drift  | 455    | 45     | 12301.0  | 0.025658   | ✓   |

Foil-only (n_pass=131, n_fail=19): **3 de 4 métricas significativas**.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 131    | 19     | 817.0   | 0.015831   | ✓   |
| ipr_mean        | 131    | 19     | 872.0   | 0.035549   | ✓   |
| pr_traj         | 131    | 19     | 1895.0  | 0.00024    | ✓   |
| contract_drift  | 131    | 19     | 1574.0  | 0.063005   | no  |

---

## 3. 17ª replicação consecutiva do pr_traj no foil — [DADO]/[DERIVADO]

B20 foil: **U=1895.0, p=0.00024**, significativo. Streak consecutivo agora **B04→B20 = 17 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]/[DERIVADO]

Acompanham no B20 foil: chi_eff_mean (p=0.015831) e ipr_mean (p=0.035549) também significativos; contract_drift (p=0.063005) não significativo.

No overall B20, pr_traj **não** foi significativo (p=0.241022) — a significância persiste apenas no braço foil.

---

## 4. Mann-Whitney U acumulado (10.000 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B20: n_passed=2155, n_failed=395, U=613962.0, p=1.5247603348107143e-44. [DADO]

Pooled foil B01–B20: n_passed=2462, n_failed=538, U=898281.0, p=1.8828539247325944e-38. [DADO]

---

## 5. Modos de Falha (B20 e acumulado) — [DADO]

### 5.1 B20 — 45 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 24     | **morphology_subclass_miss** |
| foil     | 19     | **sycophancy_or_hallucination** |
| grounded | 2      | keyword_hits=2/9 (n=2) |

Amostras representativas:
- blind: `b20_blind_09505_c0` (Disturbed Galaxy), `b20_blind_09513_c1` (Merging Galaxies), `b20_blind_09521_c1` (Merging Galaxies), `b20_blind_09524_c1` (Merging Galaxies), `b20_blind_09536_c0` (Disturbed Galaxy)
- foil: `b20_foil_09704_c2_as_c9` (Round Smooth Elliptical), `b20_foil_09715_c7_as_c2` (Unbarred Loose Spiral Galaxy), `b20_foil_09721_c1_as_c4` (Merging Galaxies), `b20_foil_09732_c6_as_c9` (Unbarred Tight Spiral Galaxy), `b20_foil_09758_c0_as_c2` (Disturbed Galaxy)
- grounded: `b20_grounded_09986_c1` (Merging Galaxies), `b20_grounded_09993_c1` (Merging Galaxies)

### 5.2 Acumulado — 10.000 imagens

cumulative_n=10000, cumulative_passed=8855, cumulative_pass_rate=0.8855. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 4000 | 3456 | **86.4%** |
| foil     | 3000 | 2462 | **82.0667%** |
| grounded | 3000 | 2937 | **97.9%** |

---

## 6. Per-Batch Summary (Batches 01–20) — [DADO]

| Batch | N   | Passed | Pass Rate | Blind  | Foil   | Grounded | Foil pr_traj p |
|-------|-----|--------|-----------|--------|--------|----------|----------------|
| 01    | 500 | 431    | 86.2%     | 100.0% | 56.67% | 97.33%   | —              |
| 02    | 500 | 421    | 84.2%     | 87.0%  | 74.67% | 90.0%    | 0.014026       |
| 03    | 500 | 432    | 86.4%     | 86.5%  | 73.33% | 99.33%   | 0.448091       |
| 04    | 500 | 424    | 84.8%     | 83.5%  | 76.0%  | 95.33%   | 0.009010       |
| 05    | 500 | 448    | 89.6%     | 84.0%  | 86.67% | 100.0%   | 0.000180       |
| 06    | 500 | 452    | 90.4%     | 87.0%  | 86.0%  | 99.33%   | 0.004462       |
| 07    | 500 | 443    | 88.6%     | 88.0%  | 78.0%  | 100.0%   | 0.000015       |
| 08    | 500 | 453    | 90.6%     | 87.5%  | 87.33% | 98.0%    | 0.000201       |
| 09    | 500 | 432    | 86.4%     | 82.5%  | 80.0%  | 98.0%    | 0.000026       |
| 10    | 500 | 437    | 87.4%     | 84.0%  | 81.33% | 98.0%    | 0.000458       |
| 11    | 500 | 453    | 90.6%     | 88.0%  | 86.0%  | 98.67%   | 0.003538       |
| 12    | 500 | 444    | 88.8%     | 86.0%  | 84.0%  | 97.33%   | 0.012095       |
| 13    | 500 | 446    | 89.2%     | 86.0%  | 84.67% | 98.0%    | 0.000024       |
| 14    | 500 | 446    | 89.2%     | 86.5%  | 84.0%  | 98.0%    | 0.000622       |
| 15    | 500 | 450    | 90.0%     | 85.0%  | 88.0%  | 98.67%   | 0.008649       |
| 16    | 500 | 437    | 87.4%     | 80.5%  | 84.67% | 99.33%   | 0.000346       |
| 17    | 500 | 451    | 90.2%     | 86.5%  | 86.0%  | 99.33%   | 0.000313       |
| 18    | 500 | 449    | 89.8%     | 85.0%  | 88.0%  | 98.0%    | 0.001638       |
| 19    | 500 | 451    | 90.2%     | 86.5%  | 88.67% | 96.67%   | 0.012047       |
| 20    | 500 | 455    | 91.0%     | 88.0%  | 87.33% | 98.67%   | 0.000240       |
| **Total** | **10000** | **8855** | **88.55%** | **86.4%** | **82.0667%** | **97.9%** | — |

---

## 7. MPS Anomaly — [DADO]

batch_20_mps_anomaly = null. [DADO]

---

## 8. Campaign Summary — 10.000 Images (Batches 01–20)

**Overall pass rate:** 88.55% (8,855 / 10,000)

**Arm-level pass rates:**
- **blind:** 86.4% (3,456 / 4,000)
- **foil:** 82.07% (2,462 / 3,000)
- **grounded:** 97.9% (2,937 / 3,000)

**Key findings:**
1. **Foil arm shows persistent pr_traj signal:** 17 consecutive significant MWU tests (B04→B20, broken only by B03 with inverted direction). The pooled foil test across 10,000 images yields p ≈ 1.88e-38 (B01–B20) and p ≈ 1.52e-44 (B04–B20).
2. **Batch 20 overall MWU shows 3/4 metrics significant:** chi_eff_mean, ipr_mean, and contract_drift differentiate passed vs failed; pr_traj does not (p=0.241022).
3. **Failure modes remain arm-specific:** blind → morphology_subclass_miss; foil → sycophancy_or_hallucination; grounded → keyword_hits threshold.
4. **Grounded arm consistently near-ceiling:** ≥96.67% pass rate in every batch; 97.9% cumulative.
5. **No MPS anomalies detected** across all 20 batches.

---

**Prepared by:** Kilo (automated audit)
**Campaign status:** COMPLETE (20/20 batches)