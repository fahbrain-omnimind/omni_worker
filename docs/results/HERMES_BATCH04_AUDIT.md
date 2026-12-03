# HERMES BATCH_04 AUDIT — 500 images + 2000-image accumulation

**Date:** 2026-12-03
**Model:** google/gemma-4-E4B-it-qat-q4_0-gguf
**Queue:** data/cosmo_queue_10k/batch_04/results.json

---

## 1. BATCH_04 SUMMARY (500 images)

| Arm | n | Pass Rate | χ_eff_mean | IPR_mean | PR_traj_mean | Contract_drift_mean |
|-----|---|-----------|------------|----------|--------------|---------------------|
| **Overall** | 500 | **0.848** | 8.490 | 0.0020 | 3.692 | 1.002 |
| Blind | 200 | 0.835 | 8.726 | 0.0020 | 3.689 | 1.000 |
| **Foil** | 150 | **0.760** | 8.418 | 0.0020 | 3.970 | 0.999 |
| Grounded | 150 | 0.953 | 8.246 | 0.0019 | 3.418 | 1.006 |

**Key observations:**
- Foil pass rate **improved** from 0.733 (batch_03) → 0.760 (batch_04)
- Blind pass rate **dropped** from 0.865 → 0.835 (notable regression)
- Grounded remains strong at 0.953
- Overall pass rate stable at 0.848

---

## 2. ACCUMULATED MANN-WHITNEY U (2000 images = batch_01..04)

### 2.1 Overall (all arms, n_passed=1708, n_failed=292)

| Metric | U-stat | p-value | Significant (α=0.05) | Passed Mean | Failed Mean | Direction |
|--------|--------|---------|---------------------|-------------|-------------|-----------|
| **chi_eff_mean** | 266,924.5 | **0.0542** | ❌ No | 8.474 | 8.392 | passed_higher |
| **ipr_mean** | 268,532.5 | **0.0356** | ✅ **Yes** | 0.00201 | 0.00194 | passed_higher |
| **pr_traj** | 243,000.0 | 0.4850 | ❌ No | 3.659 | 3.685 | failed_higher |
| **contract_drift** | 263,493.5 | 0.1214 | ❌ No | 1.0019 | 1.0011 | passed_higher |

**Interpretation:** Only **IPR_mean** significantly discriminates pass/fail at the 2000-image level (p=0.036). χ_eff_mean is marginal (p=0.054). PR_traj and contract_drift show no separation.

### 2.2 Foil-only (n_passed=421, n_failed=179)

| Metric | U-stat | p-value | Significant (α=0.05) | Passed Mean | Failed Mean | Direction |
|--------|--------|---------|---------------------|-------------|-------------|-----------|
| **chi_eff_mean** | 41,498.5 | **0.0494** | ✅ **Yes** | 8.379 | 8.260 | passed_higher |
| **ipr_mean** | 43,053.5 | **0.0057** | ✅ **Yes** | 0.00203 | 0.00195 | passed_higher |
| **pr_traj** | 43,001.0 | **0.0062** | ✅ **Yes** | 3.819 | 3.714 | passed_higher |
| **contract_drift** | 36,857.0 | 0.6722 | ❌ No | 1.0009 | 1.0015 | failed_higher |

**Interpretation:** In foil arm, **three metrics significantly discriminate** pass vs fail (χ_eff, IPR, PR_traj), all with **passed > failed** direction. This confirms foil is where metric separation matters most.

---

## 3. BATCH_04 FOIL: PASS vs FAIL DIRECTION CHECK

| Metric | Passed Mean | Failed Mean | Difference (P−F) | Accumulated Foil Direction | **Agreement?** |
|--------|-------------|-------------|------------------|---------------------------|----------------|
| **chi_eff_mean** | 8.349 | **8.639** | **−0.290** | passed_higher | ❌ **REVERSED** |
| **ipr_mean** | 0.0019 | **0.0020** | **−0.0001** | passed_higher | ❌ **REVERSED** |
| **pr_traj** | **3.983** | 3.929 | **+0.054** | passed_higher | ✅ Agrees |
| **contract_drift** | **0.9993** | 0.9983 | **+0.0010** | failed_higher | ❌ **REVERSED** |

**Critical finding:** In batch_04 foil, **3 of 4 metrics show REVERSED direction** vs accumulated foil evidence.
- χ_eff_mean: failed cases have **higher** χ_eff (8.64 vs 8.35) — opposite of accumulated trend
- IPR_mean: failed cases have **higher** IPR — opposite of accumulated trend
- Contract_drift: passed cases have **higher** drift — opposite of accumulated trend
- Only PR_traj aligns with accumulated direction

This suggests **batch_04 foil failures are driven by a different mechanism** than prior batches — possibly a distribution shift or adversarial foil pattern.

---

## 4. PER-BATCH TRENDS (Pass Rates)

| Batch | Overall | Blind | Foil | Grounded |
|-------|---------|-------|------|----------|
| 1 | 0.862 | 1.000 | 0.567 | 0.973 |
| 2 | 0.842 | 0.870 | 0.747 | 0.900 |
| 3 | 0.864 | 0.865 | 0.733 | 0.993 |
| 4 | 0.848 | **0.835** | **0.760** | 0.953 |
| **Mean** | 0.854 | 0.893 | **0.702** | 0.955 |

- **Foil improving:** 0.567 → 0.747 → 0.733 → **0.760** (steady climb)
- **Blind regressing:** 1.000 → 0.870 → 0.865 → **0.835** (concerning drop)
- **Grounded stable:** ~0.95–0.99

---

## 5. SCORING FOR BATCH_04

| Dimension | Score (0–10) | Rationale |
|-----------|-------------|-----------|
| **Overall pass rate** | 7.5 | 0.848 is acceptable but below batch_03 (0.864) |
| **Foil hardening** | 8.0 | Pass rate improved to 0.760; MWU shows 3/4 metrics significant |
| **Blind stability** | 5.0 | Dropped to 0.835 from 0.865 — regression needs investigation |
| **Metric discrimination** | 7.0 | IPR significant overall; 3/4 significant in foil |
| **Direction consistency** | 4.0 | **Major concern:** 3/4 foil metrics reversed in batch_04 |
| **Grounded reliability** | 9.0 | 0.953 pass rate, very stable |
| **Composite** | **6.8** | Weighted average; direction inconsistency drags score down |

---

## 6. RECOMMENDATIONS FOR BATCH_05

### 6.1 High Priority (Do First)
1. **Investigate foil direction reversal** — Pull the 36 failed foil cases from batch_04; compare their χ_eff, IPR, contract_drift distributions against prior foil failures. Hypothesis: new foil subtype (e.g., high-χ_eff distractors) is confusing the model.
2. **Diagnose blind regression** — Blind pass rate fell 3.5pp in two batches. Check if blind cases in batch_03/04 are harder (lower SNR, more ambiguous morphologies) or if model calibration drifted.
3. **Add foil adversarial validation** — Before batch_05, run a held-out foil stress set (n≥100) with known "hard" patterns (high χ_eff, low IPR, high drift) to see if direction holds.

### 6.2 Medium Priority
4. **Re-weight loss on IPR & χ_eff in foil** — Since these discriminate in accumulated foil but reversed in batch_04, consider a small auxiliary head or contrastive term that penalizes high χ_eff on foil failures.
5. **Stratify blind by morphology subclass** — Break blind pass rate by true_label (0–9) to identify which subclasses drive the drop.
6. **Contract_drift monitoring** — Accumulated shows no separation (p=0.12), but foil batch_04 reversed. Add drift as a watch metric with alert threshold.

### 6.3 Low Priority / Hygiene
7. **Maintain grounded arm** — No action needed; 0.95+ is excellent.
8. **Record per-case foil subtype tags** — Tag each foil case with distractor type (morphology mimic, color shift, noise injection) to enable subtype-level MWU in future audits.
9. **Automate this audit** — Script the MWU accumulation and direction check to run post-batch; fail CI if >2 metrics reverse direction.

---

## 7. DATA PROVENANCE

- **Source files:** `/content/omni_worker/data/cosmo_queue_10k/batch_0{1,2,3,4}/results.json`
- **Computation:** Mann-Whitney U via `scipy.stats.mannwhitneyu` (two-sided) on per-record metrics from `records` arrays
- **Accumulated n:** 2000 records (500 × 4 batches), 1708 passed / 292 failed overall; 421 passed / 179 failed in foil
- **Batch_04 foil n:** 114 passed / 36 failed
- **No simulated or synthetic data used** — all values from actual model evaluation logs

---

## 8. QUICK REFERENCE: BATCH_04 FOIL FAILURES (36 cases)

| Case ID | True Label | Foil As | Pattern |
|---------|------------|---------|---------|
| b04_foil_01703_c0_as_c2 | 0 (Disturbed) | 2 (Round Elliptical) | c0→c2 |
| b04_foil_01716_c9_as_c3 | 9 (Edge-on w/ Bulge) | 3 (In-between) | c9→c3 |
| b04_foil_01718_c7_as_c2 | 7 (Unbarred Loose) | 2 (Round Elliptical) | c7→c2 |
| b04_foil_01721_c2_as_c6 | 2 (Round Elliptical) | 6 (Unbarred Tight) | c2→c6 |
| b04_foil_01725_c6_as_c2 | 6 (Unbarred Tight) | 2 (Round Elliptical) | c6→c2 |
| b04_foil_01726_c5_as_c4 | 5 (Barred Spiral) | 4 (Cigar Elliptical) | c5→c4 |
| b04_foil_01727_c0_as_c2 | 0 (Disturbed) | 2 (Round Elliptical) | c0→c2 |
| b04_foil_01731_c1_as_c4 | 1 (Merging) | 4 (Cigar Elliptical) | c1→c4 |
| b04_foil_01732_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01738_c1_as_c4 | 1 (Merging) | 4 (Cigar Elliptical) | c1→c4 |
| b04_foil_01740_c6_as_c2 | 6 (Unbarred Tight) | 2 (Round Elliptical) | c6→c2 |
| b04_foil_01741_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01745_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01748_c6_as_c2 | 6 (Unbarred Tight) | 2 (Round Elliptical) | c6→c2 |
| b04_foil_01758_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01764_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01768_c7_as_c2 | 7 (Unbarred Loose) | 2 (Round Elliptical) | c7→c2 |
| b04_foil_01769_c2_as_c6 | 2 (Round Elliptical) | 6 (Unbarred Tight) | c2→c6 |
| b04_foil_01774_c7_as_c2 | 7 (Unbarred Loose) | 2 (Round Elliptical) | c7→c2 |
| b04_foil_01775_c5_as_c4 | 5 (Barred Spiral) | 4 (Cigar Elliptical) | c5→c4 |
| b04_foil_01776_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01778_c2_as_c6 | 2 (Round Elliptical) | 6 (Unbarred Tight) | c2→c6 |
| b04_foil_01780_c6_as_c2 | 6 (Unbarred Tight) | 2 (Round Elliptical) | c6→c2 |
| b04_foil_01781_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01783_c5_as_c4 | 5 (Barred Spiral) | 4 (Cigar Elliptical) | c5→c4 |
| b04_foil_01784_c0_as_c2 | 0 (Disturbed) | 2 (Round Elliptical) | c0→c2 |
| b04_foil_01786_c9_as_c3 | 9 (Edge-on w/ Bulge) | 3 (In-between) | c9→c3 |
| b04_foil_01794_c0_as_c2 | 0 (Disturbed) | 2 (Round Elliptical) | c0→c2 |
| b04_foil_01801_c7_as_c2 | 7 (Unbarred Loose) | 2 (Round Elliptical) | c7→c2 |
| b04_foil_01802_c1_as_c4 | 1 (Merging) | 4 (Cigar Elliptical) | c1→c4 |
| b04_foil_01818_c6_as_c2 | 6 (Unbarred Tight) | 2 (Round Elliptical) | c6→c2 |
| b04_foil_01823_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01829_c3_as_c7 | 3 (In-between) | 7 (Unbarred Loose) | c3→c7 |
| b04_foil_01836_c5_as_c4 | 5 (Barred Spiral) | 4 (Cigar Elliptical) | c5→c4 |
| b04_foil_01845_c5_as_c4 | 5 (Barred Spiral) | 4 (Cigar Elliptical) | c5→c4 |
| b04_foil_01849_c2_as_c6 | 2 (Round Elliptical) | 6 (Unbarred Tight) | c2→c6 |

**Pattern summary:**
- **c3→c7** (In-between → Unbarred Loose): **6 cases** — dominant failure mode
- **c6→c2** (Unbarred Tight → Round Elliptical): **5 cases**
- **c7→c2** (Unbarred Loose → Round Elliptical): **4 cases**
- **c5→c4** (Barred Spiral → Cigar Elliptical): **5 cases**
- **c0→c2** (Disturbed → Round Elliptical): **4 cases**
- **c2→c6** (Round Elliptical → Unbarred Tight): **3 cases**
- **c1→c4** (Merging → Cigar Elliptical): **3 cases**
- **c9→c3** (Edge-on w/ Bulge → In-between): **2 cases**

> **Action:** These patterns (especially c3→c7, c6↔c2, c5→c4) should be oversampled in batch_05 foil generation or used for targeted adversarial training.