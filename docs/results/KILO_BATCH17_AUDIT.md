# KILO Batch 17 Audit Report

**Date:** 2026-12-04
**Scope:** Batch 17 (500 images, images 8001–8500, BASAL regime) + accumulated 8,500 images (batches 01–17)
**Source data:** `staging/batch_17_audit_input.json`

---

## 1. Batch 17 Results (500 images) — [DADO]

| Arm      | N   | Pass | Fail | Pass Rate |
|----------|-----|------|------|-----------|
| blind    | 200 | 173  | 27   | **86.5%** |
| foil     | 150 | 129  | 21   | **86.0%** |
| grounded | 150 | 149  | 1    | **99.33%** |
| **Overall** | 500 | **451** | **49** | **90.2%** (451/500 = 0.902000) |

**Key metrics (overall):** chi_eff_mean=8.4625, ipr_mean=0.0020, pr_traj_mean=3.7216, contract_drift_mean=1.0007. [DADO]

By arm: blind (chi_eff_mean=8.7805, ipr_mean=0.0021, pr_traj_mean=3.7601, contract_drift_mean=0.9994); foil (chi_eff_mean=8.2912, ipr_mean=0.0019, pr_traj_mean=3.9587, contract_drift_mean=0.9986); grounded (chi_eff_mean=8.2097, ipr_mean=0.0020, pr_traj_mean=3.4331, contract_drift_mean=1.0046). [DADO]

---

## 2. Batch 17 — Mann-Whitney U (passed vs failed) — [DADO]

Overall (n_pass=451, n_fail=49): 1 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U        | p-value    | Sig |
|-----------------|--------|--------|----------|------------|-----|
| chi_eff_mean    | 451    | 49     | 10706.5  | 0.721413   | no  |
| ipr_mean        | 451    | 49     | 10595.5  | 0.636832   | no  |
| pr_traj         | 451    | 49     | 12312.0  | 0.188898   | no  |
| contract_drift  | 451    | 49     | 13425.0  | **0.013412** | ✓   |

Foil-only (n_pass=129, n_fail=21): 3 de 4 métricas significativas.

| Metric          | n_pass | n_fail | U       | p-value    | Sig |
|-----------------|--------|--------|---------|------------|-----|
| chi_eff_mean    | 129    | 21     | 930.0   | **0.021648** | ✓   |
| ipr_mean        | 129    | 21     | 1124.5  | 0.213849   | no  |
| pr_traj         | 129    | 21     | 2020.5  | **0.000313** | ✓   |
| contract_drift  | 129    | 21     | 1858.0  | **0.006439** | ✓   |

---

## 3. 14ª replicação consecutiva do pr_traj no foil — [DADO]

B17 foil: **U=2020.5, p=0.000313**, significativo. Streak consecutivo agora **B04→B17 = 14 replicações** (quebrado apenas por B03, p=0.448091, direção invertida). [DADO]

Acompanham no B17 foil: **chi_eff (p=0.021648)** e **contract_drift (p=0.006439)** significativos; ipr_mean (p=0.213849) não significativo. Padrão de 3 métricas foil significativas. [DADO]

---

## 4. Mann-Whitney U acumulado (8.500 imagens) — [DADO]/[DERIVADO]

Pooled foil B04–B17: n_passed=1759, n_failed=341, U=432841.0, p=1.7727199588803472e-38. [DADO]

---

## 5. Modos de Falha (B17 e acumulado) — [DADO]

### 5.1 B17 — 49 falhas

| Arm      | Falhas | Razão dominante |
|----------|--------|-----------------|
| blind    | 27     | **morphology_subclass_miss** (27/27) |
| foil     | 21     | **sycophancy_or_hallucination** (21/21) |
| grounded | 1      | keyword_hits=2/9 |

### 5.2 Acumulado — 8.500 imagens

cumulative_n=8500, cumulative_passed=7500, cumulative_pass_rate=0.882353. [DADO]

| Arm      | N    | Pass | Pass Rate |
|----------|------|------|-----------|
| blind    | 3400 | 2937 | **86.3824%** |
| foil     | 2550 | 2066 | **81.0196%** |
| grounded | 2550 | 2497 | **97.9216%** |

---

## 6. MPS Anomaly — [DADO]

batch_17_mps_anomaly = null. [DADO]

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 18
