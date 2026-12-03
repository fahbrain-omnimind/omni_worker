# KILO Batch 10 Audit Report

**Date:** 2026-12-03
**Scope:** Batch 10 (500 images) + 5,000-image milestone (batches 01–10, 50% of 10k queue)
**Model:** google/gemma-4-E4B-it-qat-q4_0-gguf

---

## 1. Batch 10 Results (500 images)

| Arm      | N   | Pass Rate | Failures |
|----------|-----|-----------|----------|
| blind    | 200 | **84.0%** | 32       |
| foil     | 150 | **81.3%** | 28       |
| grounded | 150 | **98.0%** | 3        |
| **Overall** | 500 | **87.4%** | 63       |

**Key metrics (overall):** chi_eff_mean=8.4751, ipr_mean=0.0020, pr_traj_mean=3.7256, contract_drift_mean=1.0002.

---

## 2. Full Series B01–B10

| Batch | Overall | Blind  | Foil   | Grounded |
|-------|---------|--------|--------|----------|
| 01    | 86.2%   | 100.0% | 56.7%  | 97.3%    |
| 02    | 84.2%   | 87.0%  | 74.7%  | 90.0%    |
| 03    | 86.4%   | 86.5%  | 73.3%  | 99.3%    |
| 04    | 84.8%   | 83.5%  | 76.0%  | 95.3%    |
| 05    | 89.6%   | 84.0%  | 86.7%  | 100.0%   |
| 06    | 90.4%   | 87.0%  | 86.0%  | 99.3%    |
| 07    | 88.6%   | 88.0%  | 78.0%  | 100.0%   |
| 08    | 90.6%   | 87.5%  | 87.3%  | 98.0%    |
| 09    | 86.4%   | 82.5%  | 80.0%  | 98.0%    |
| 10    | 87.4%   | 84.0%  | 81.3%  | 98.0%    |

---

## 3. Statistical Replications (Batch 10)

### 3.1 pr_traj in foil — 6th Consecutive Significant Replication

Batch 10 MWU (foil, passed vs failed): pr_traj U=2435.0, **p=0.000458** (significant).

| Batch | MWU foil pr_traj p-value | Significant (α=0.05) |
|-------|---------------------------|----------------------|
| 05    | 0.00018                   | ✓                    |
| 06    | 0.00446                   | ✓                    |
| 07    | 1.5e-05                   | ✓                    |
| 08    | 0.00020                   | ✓                    |
| 09    | 2.6e-05                   | ✓                    |
| **10**| **0.000458**              | **✓**                |

Direction of means (Batch 10 foil): passed pr_traj=3.9487 vs failed=3.8212 (**passed > failed**).

### 3.2 All 4 cb_eval Metrics Significant in Foil (Batch 10)

| Metric          | n_passed | n_failed | U        | p-value    | Significant |
|-----------------|----------|----------|----------|------------|-------------|
| chi_eff_mean    | 122      | 28       | 1209.0   | 0.016199   | ✓           |
| ipr_mean        | 122      | 28       | 1127.0   | 0.005111   | ✓           |
| pr_traj         | 122      | 28       | 2435.0   | 0.000458   | ✓           |
| contract_drift  | 122      | 28       | 2512.0   | 0.000106   | ✓           |

### 3.3 Mann-Whitney U Accumulated (5,000 images)

**Overall (passed n=4373, failed n=627):**

| Metric          | passed_mean | failed_mean | U          | p-value      | Significant |
|-----------------|-------------|-------------|------------|--------------|-------------|
| chi_eff_mean    | 8.4501      | 8.5016      | 1315015.5  | 0.098076     | no          |
| ipr_mean        | 0.0020      | 0.0020      | 1329166.0  | 0.216591     | no          |
| pr_traj         | 3.6881      | 3.7163      | 1359359.0  | 0.732012     | no          |
| contract_drift  | 1.0013      | 0.9994      | 1580504.0  | 5.658e-10    | ✓ (passed > failed) |

**Foil-only (passed n=1170, failed n=330):**

| Metric          | passed_mean | failed_mean | U         | p-value      | Significant |
|-----------------|-------------|-------------|-----------|--------------|-------------|
| chi_eff_mean    | 8.3327      | 8.3286      | 186654.5  | 0.357459     | no          |
| ipr_mean        | 0.0020      | 0.0019      | 200156.5  | 0.306529     | no          |
| pr_traj         | 3.9077      | 3.7570      | 249859.5  | 2.968e-16    | ✓ (passed > failed) |
| contract_drift  | 0.9998      | 0.9990      | 215760.5  | 0.001083     | ✓ (passed > failed) |

---

## 4. 5,000-Image Milestone (50% of queue)

| Arm      | N    | Pass Rate | Failures |
|----------|------|-----------|----------|
| blind    | 2000 | **87.0%** | 260      |
| foil     | 1500 | **78.0%** | 330      |
| grounded | 1500 | **97.5%** | 37       |
| **Overall** | 5000 | **87.5%** | 627      |

Risk score: 🔴 HIGH — foil remains weakest arm (78.0%); blind declining; grounded stable.

---

## 5. Recommendations for Batches 11–20 (next 5,000)

1. **Foil arm intervention:** 6th consecutive pr_traj replication (p=0.000458); add foil-specific few-shot exemplars for high-pr_traj morphologies (spiral subtypes, edge-on disks).
2. **Contract drift monitoring:** Overall accumulated p=5.66e-10 (failed < passed); log per-case drift, alert if batch mean <0.9995.
3. **Blind arm degradation:** Blind cumulative 87.0% (down from 100% in B01); investigate mps_anomaly correlation.
4. **Milestone gate criteria for 10,000:** Foil pass rate ≥82%, overall contract_drift MWU p>0.01, no new ≥3 consecutive replication streaks.
5. **Ablation for B11:** foil cases with/without explicit "spiral arm visibility" prompt hint; compare pr_traj distributions.

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 11
EOF
echo done