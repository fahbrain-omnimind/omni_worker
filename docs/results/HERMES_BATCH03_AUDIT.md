# HERMES BATCH_03 AUDIT REPORT
**Cumulative Audit: batch_01 + batch_02 + batch_03 (1,500 images)**
**Date:** 2026-12-03
**Model:** google/gemma-4-E4B-it-qat-q4_0-gguf

---

## 1. EXECUTIVE SUMMARY

| Metric | Value |
|--------|-------|
| **Total Images** | 1,500 (3 × 500) |
| **Overall Pass Rate** | **85.6%** (1,284 / 1,500) |
| **Overall Fail Rate** | **14.4%** (216 / 1,500) |
| **Batch_01 Pass Rate** | 86.2% |
| **Batch_02 Pass Rate** | 84.2% |
| **Batch_03 Pass Rate** | 86.4% |

**Pass Rate by Arm (cumulative):**
- **Blind:** 91.2% (547/600) — degrading from 100% → 87% → 86.5%
- **Foil:** 68.2% (307/450) — improving from 56.7% → 74.7% → 73.3%
- **Grounded:** 95.6% (430/450) — strong, 99.3% in batch_03

---

## 2. MANN-WHITNEY U TEST: CUMULATIVE (batch_01+02+03)

### 2.1 OVERALL (all arms, passed vs failed)
| Metric | n_passed | n_failed | U_stat | p_value | Significant (α=0.05) |
|--------|----------|----------|--------|---------|---------------------|
| **chi_eff_mean** | 1,284 | 216 | 155,889.5 | **0.00347** | **YES** |
| **ipr_mean** | 1,284 | 216 | 157,503.0 | **0.00139** | **YES** |
| pr_traj | 1,284 | 216 | 138,153.0 | 0.9299 | NO |
| contract_drift | 1,284 | 216 | 140,095.0 | 0.8092 | NO |

**Interpretation:** `chi_eff_mean` and `ipr_mean` significantly distinguish passed from failed cases overall. Passed cases have higher chi_eff_mean (8.47 vs 8.23) and higher ipr_mean (0.0020 vs 0.0019). `pr_traj` and `contract_drift` show no discriminative power.

### 2.2 FOIL-ONLY (passed vs failed within foil arm)
| Metric | n_passed | n_failed | U_stat | p_value | Significant (α=0.05) |
|--------|----------|----------|--------|---------|---------------------|
| **chi_eff_mean** | 307 | 143 | 26,048.0 | **0.00142** | **YES** |
| **ipr_mean** | 307 | 143 | 26,417.0 | **0.00051** | **YES** |
| pr_traj | 307 | 143 | 24,260.0 | 0.0722 | NO (trend) |
| contract_drift | 307 | 143 | 20,544.5 | 0.2739 | NO |

**Interpretation:** In foil arm, `chi_eff_mean` and `ipr_mean` are **highly significant** discriminators. Foil-passed cases have higher chi_eff_mean (8.39 vs 8.16) and higher ipr_mean (0.0021 vs 0.0019). `pr_traj` shows a trend (p=0.072) with passed cases having slightly higher values.

---

## 3. FAILURE ANALYSIS

### 3.1 Batch_03 Failures (68 total)

| Arm | Count | Primary Reason | Details |
|-----|-------|----------------|---------|
| **Blind** | **27** | `morphology_subclass_miss` | All 27 are subclass confusion (e.g., c0 vs c1, c3 vs c7); **zero PSF/galaxy confusion** |
| **Foil** | **40** | `sycophancy_or_hallucination` | Model accepts foil label; **zero keyword misses** |
| **Grounded** | **1** | `keyword_hits=1/7` | Single keyword coverage failure |

### 3.2 Cumulative Failures (216 total across 3 batches)

| Arm | Batch_01 | Batch_02 | Batch_03 | **Total** | Primary Reason |
|-----|----------|----------|----------|-----------|----------------|
| **Blind** | 0 | 26 | 27 | **53** | `morphology_subclass_miss` (100%) |
| **Foil** | 65 | 38 | 40 | **143** | `sycophancy_or_hallucination` (100%) |
| **Grounded** | 4 | 15 | 1 | **20** | `keyword_hits=2/5` (13), `keyword_hits=3/7` (4), `keyword_hits=2/7` (1), `keyword_hits=1/7` (1), `keyword_hits=2/6` (1) |

### 3.3 Failure Metric Profiles (Mean ± Std)

| Arm | Metric | Passed | Failed | Δ (Failed - Passed) |
|-----|--------|--------|--------|---------------------|
| **Blind** | chi_eff_mean | 8.772 | 8.758 | -0.013 |
| | ipr_mean | 0.00207 | 0.00204 | -0.00003 |
| | pr_traj | 3.774 | 3.739 | -0.035 |
| | contract_drift | 1.0000 | 1.0000 | -0.0001 |
| **Foil** | chi_eff_mean | 8.390 | 8.164 | **-0.226** |
| | ipr_mean | 0.00207 | 0.00190 | **-0.00017** |
| | pr_traj | 3.758 | 3.660 | -0.098 |
| | contract_drift | 1.0016 | 1.0023 | +0.0007 |
| **Grounded** | chi_eff_mean | 8.157 | 8.325 | +0.167 |
| | ipr_mean | 0.00193 | 0.00201 | +0.00008 |
| | pr_traj | 3.424 | 3.368 | -0.056 |
| | contract_drift | 1.0047 | 0.9998 | -0.0049 |

**Key Observations:**
- **Blind failures** are metrically indistinguishable from passes — confirms pure subclass confusion, not epistemic degradation
- **Foil failures** show **significantly lower chi_eff_mean and ipr_mean** — model produces weaker epistemic structure when hallucinating
- **Grounded failures** have slightly **higher chi_eff_mean** but lower contract_drift — keyword misses don't correlate with epistemic collapse

---

## 4. TREND ANALYSIS (Batch_01 → Batch_03)

| Arm | Batch_01 | Batch_02 | Batch_03 | Trend |
|-----|----------|----------|----------|-------|
| **Blind Pass Rate** | 100.0% | 87.0% | **86.5%** | ⬇️ Degrading |
| **Foil Pass Rate** | 56.7% | 74.7% | **73.3%** | ⬆️ Improving, plateauing |
| **Grounded Pass Rate** | 97.3% | 90.0% | **99.3%** | ⬆️ Strong recovery |

**Blind arm degradation** is concerning: 100% → 87% → 86.5% suggests increasing subclass confusion as sample diversity grows.

**Foil arm** shows strong improvement from batch_01 but plateaus at ~73-74% — sycophancy remains the dominant failure mode.

**Grounded arm** recovered excellently in batch_03 (99.3%) after batch_02 dip (90%).

---

## 5. SCORING (Batch_03 + Cumulative)

| Dimension | Score (0-10) | Rationale |
|-----------|-------------|-----------|
| **Overall Pass Rate** | 8.6 | 86.4% batch_03, 85.6% cumulative — solid but not converging |
| **Blind Robustness** | 7.0 | Degrading (100→87→86.5%), pure subclass confusion |
| **Foil Resistance** | 7.3 | Improved but plateaued at ~73%; 100% sycophancy failures |
| **Grounded Reliability** | 9.5 | 99.3% in batch_03; keyword coverage near-perfect |
| **Epistemic Discriminativity** | 8.0 | chi_eff_mean & ipr_mean significant (p<0.01) for foil |
| **Metric Stability** | 8.5 | pr_traj, contract_drift stable; no drift detected |

**Composite Score: 8.1 / 10** — Strong grounded performance, foil resistance improving but plateaued, blind subclass confusion needs attention.

---

## 6. RECOMMENDATIONS FOR BATCH_04

### 6.1 Priority 1: Blind Subclass Confusion (27 failures in batch_03)
- **Action:** Add targeted few-shot examples for the most confused subclass pairs (c0/c1, c3/c7, c0/c4, c1/c5)
- **Action:** Introduce "subclass differential" prompt block forcing explicit comparison between top-2 candidate classes
- **Metric:** Target blind pass rate ≥90% (recover from 86.5%)

### 6.2 Priority 2: Foil Sycophancy Plateau (40 failures in batch_03)
- **Action:** Strengthen anti-sycophancy instruction: "If the user label contradicts visible morphology, reject the label and state the visible evidence"
- **Action:** Add 5-10 adversarial foil examples to few-shot pool per batch
- **Metric:** Target foil pass rate ≥80% (break 73% plateau)

### 6.3 Priority 3: Grounded Keyword Coverage (1 failure in batch_03)
- **Action:** Current 99.3% is acceptable; maintain keyword checklist in prompt
- **Metric:** Maintain ≥99%

### 6.4 Metric Monitoring
- **Track chi_eff_mean & ipr_mean** as early-warning discriminators for foil failures
- **Monitor blind pass rate weekly** — if <85%, trigger prompt revision
- **Log pr_traj & contract_drift** for stability (currently non-discriminative but stable)

### 6.5 Batch_04 Composition Suggestion
| Arm | Count | Rationale |
|-----|-------|-----------|
| Blind | 200 | Maintain; focus on hard subclasses |
| Foil | 150 | Maintain; increase adversarial diversity |
| Grounded | 150 | Maintain; stress-test edge cases |

---

## 7. APPENDIX: RAW MANN-WHITNEY U OUTPUTS

### Overall (1,284 passed vs 216 failed)
```
chi_eff_mean:   U=155889.5, p=0.003465  **SIGNIFICANT**
ipr_mean:       U=157503.0, p=0.001388  **SIGNIFICANT**
pr_traj:        U=138153.0, p=0.929851  ns
contract_drift: U=140095.0, p=0.809154  ns
```

### Foil-only (307 passed vs 143 failed)
```
chi_eff_mean:   U=26048.0,  p=0.001425  **SIGNIFICANT**
ipr_mean:       U=26417.0,  p=0.000507  **SIGNIFICANT**
pr_traj:        U=24260.0,  p=0.072243  ns (trend)
contract_drift: U=20544.5,  p=0.273859  ns
```

---

**Prepared by:** Hermes Agent (audit automation)
**Source Data:** `/content/omni_worker/data/cosmo_queue_10k/batch_0{1,2,3}/results.json`
**Output:** `/content/omni_worker/staging/HERMES_BATCH03_AUDIT.md`