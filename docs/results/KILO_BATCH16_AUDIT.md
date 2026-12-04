# KILO Batch 16 Audit Report

**Date:** 2026-12-04
**Scope:** Batch 16 (500 images, images 7501–8000, BASAL regime) + accumulated 8,000 images (batches 01–16)
**Source data:** `staging/batch_16_audit_input.json`

---

## 1. Batch 16 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 161  | 39   | **80.5%** |
| foil     | 150 | 127  | 23   | **84.67%** |
| grounded | 150 | 149  | 1    | **99.33%** |
| **Overall** | 500 | **437** | **63** | **87.4%** (437/500 = 0.874000) |

**Key metrics (overall):** chi_eff_mean=8.4171, ipr_mean=0.0020, pr_traj_mean=3.6858, contract_drift_mean=1.0013. [DADO]

By arm: blind (chi_eff_mean=8.6824, ipr_mean=0.0020, pr_traj_mean=3.6972, contract_drift_mean=0.9992); foil (chi_eff_mean=8.3191, ipr_mean=0.0019, pr_traj_mean=3.9208, contract_drift_mean=0.9989); grounded (chi_eff_mean=8.1613, ipr_mean=0.0019, pr_traj_mean=3.4357, contract_drift_mean=1.0064). [DADO]

---

## 2. Batch 16 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=437, n_fail=63): 3 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U        | p-value    | Sig |
|-----------------|--------|--------|----------|------------|-----|
| chi_eff_mean    | 437    | 63     | 11476.0  | **0.032757** | ✓   |
| ipr_mean        | 437    | 63     | 11159.5  | **0.015088** | ✓   |
| pr_traj         | 437    | 63     | 13783.0  | 0.987349   | no  |
| contract_drift  | 437    | 63     | 17700.5  | **0.000243** | ✓   |

Foil-only (n_pass=127, n_fail=23): 2 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 127    | 23     | 1353.0  | 0.576769   | no  |
| ipr_mean        | 127    | 23     | 1286.5  | 0.365470   | no  |
| pr_traj         | 127    | 23     | 2147.0  | **0.000346** | ✓   |
| contract_drift  | 127    | 23     | 2203.5  | **0.000107** | ✓   |

---

## 3. 13ª replicação consecutiva do pr_traj no foil — [DADO]

B16 foil: **U=2147.0, p=0.000346**, significativo. Streak consecutivo agora **B04→B16 = 13 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]

Acompanham no B16 foil: **contract_drift (p=0.000107)** significativo; chi_eff (p=0.576769) e ipr_mean (p=0.365470) não significativos. Padrão de 2 métricas foil significativas (vs 4 no B15). [DADO]

---

## 4. Mann-Whitney U acumulado (8.000 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B16: n_passed=1630, n_failed=320, U=375638.5, p=1.0833986620958759e-35. [DADO]

---

## 5. Modos de Falha (B16 e acumulado) — [DADO]

### 5.1 B16 — 63 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 39     | **morphology_subclass_miss** (39/39) |
| foil     | 23     | **sycophancy_or_hallucination** (23/23) |
| grounded | 1      | keyword_hits=2/9 |

### 5.2 Acumulado — 8.000 imagens

cumulative_n=8000, cumulative_passed=7049, cumulative_pass_rate=0.881125. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 3200 | 2764 | **86.375%** |
| foil     | 2400 | 1937 | **80.7083%** |
| grounded | 2400 | 2348 | **97.8333%** |

---

## 6. MPS Anomaly — [DADO]

batch_16_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 17
