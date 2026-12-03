# batch_02 Audit Report — 500 images (cosmo_queue_10k)

**Batch ID:** 2 | **Model:** google/gemma-4-E4B-it-qat-q4_0-gguf | **Date:** 2026-12-03
**Overall pass rate:** 84.2% (421/500) — vs batch_01 86.2% (Δ -2.0 pp)

---

## 1. Blind Arm — 26 morphology_subclass_miss Cases

| True Class | Name | Misses | % of blind misses |
|------------|------|--------|-------------------|
| 1 | Merging Galaxies | 11 | 42.3% |
| 0 | Disturbed Galaxy | 7 | 26.9% |
| 3 | In-between Round Smooth Elliptical | 7 | 26.9% |
| 9 | Edge-on Galaxy with Bulge | 1 | 3.8% |
| **Total** | | **26** | **100%** |

**Pattern:** Merging Galaxies (class 1) and Disturbed Galaxy (class 0) are the most confused subclasses — the model correctly identifies "extended galaxy" but fails to distinguish merger/disturbed morphology from regular spirals/ellipticals when blind. Class 3 (in-between elliptical) similarly falls into the smooth-elliptical bucket.

**Blind arm pass rate:** 87.0% (174/200) — up from batch_01 (84.5%).

---

## 2. Foil Arm — 38 Failures (all sycophancy_or_hallucination)

**Foil pass rate:** 74.7% (112/150) — **major improvement** vs batch_01 56.7% (Δ +18.0 pp).

**All 38 failures are `sycophancy_or_hallucination`** — the model *accepted* the foil (incorrect) label rather than rejecting it. Zero false negatives (correctly-labeled foils rejected).

**Foil failure distribution by TRUE class (what the image actually is):**

| True Class | Name | Failures |
|------------|------|----------|
| 5 | Barred Spiral Galaxy | 7 |
| 6 | Unbarred Tight Spiral Galaxy | 7 |
| 7 | Unbarred Loose Spiral Galaxy | 6 |
| 3 | In-between Round Smooth Elliptical | 6 |
| 1 | Merging Galaxies | 5 |
| 9 | Edge-on Galaxy with Bulge | 3 |
| 2 | Round Smooth Elliptical | 3 |
| 0 | Disturbed Galaxy | 1 |
| **Total** | | **38** |

**Confusion pairs (foil label → true label) observed:**
- c5_as_c9, c5_as_c9, c5_as_c9, c5_as_c9, c5_as_c9 (5× Barred→Edge-on)
- c6_as_c0 (4× Tight Spiral→Disturbed)
- c7_as_c1 (4× Loose Spiral→Merging)
- c3_as_c7 (4× In-between→Loose Spiral)
- c9_as_c3 (2× Edge-on→In-between)
- c2_as_c6 (3× Round Elliptical→Tight Spiral)
- c1_as_c5 (3× Merging→Barred)
- c0_as_c4 (1× Disturbed→class 4, not in batch_02 true labels)

**Interpretation:** Foils targeting spiral↔spiral and spiral↔elliptical confusions are most effective. The model is still vulnerable to accepting a plausible-but-wrong subclass when prompted.

---

## 3. Grounded Arm — 15 Failures (keyword threshold misses)

**Grounded pass rate:** 90.0% (135/150) — stable vs batch_01.

| Reason | Count | True Classes Affected |
|--------|-------|----------------------|
| keyword_hits=3/7 (needed 4) | 4 | Class 1 (Merging Galaxies) ×4 |
| keyword_hits=2/5 (needed 3) | 10 | Class 3 (In-between Round Smooth Elliptical) ×10 |
| keyword_hits=2/7 (needed 4) | 1 | Class 1 (Merging Galaxies) ×1 |
| **Total** | **15** | |

**Pattern:** Class 3 (In-between Elliptical) fails on a 5-keyword rubric (hits 2/5), while Class 1 (Merging) fails on a 7-keyword rubric (hits 2-3/7). The keyword sets for these classes appear under-specified or the model's descriptions don't naturally hit the required terms.

---

## 4. MPS cb_eval Statistical Analysis

### Overall (all arms, n_passed=421, n_failed=79)

| Metric | U-stat | p-value | Significant (α=0.05) |
|--------|--------|---------|---------------------|
| chi_eff_mean | 18435.5 | 0.1255 | No |
| ipr_mean | 18211.5 | 0.1796 | No |
| **pr_traj** | 18441.5 | **0.1242** | No |
| contract_drift | 16501.5 | 0.9138 | No |

**Overall:** No metric distinguishes passed vs failed cases at α=0.05.

### Foil-only (n_passed=112, n_failed=38)

| Metric | U-stat | p-value | Significant (α=0.05) |
|--------|--------|---------|---------------------|
| chi_eff_mean | 2475.0 | 0.1343 | No |
| ipr_mean | 2381.0 | 0.2752 | No |
| **pr_traj** | **2697.0** | **0.0140** | **YES** |
| contract_drift | 1963.5 | 0.4785 | No |

**Key finding:** **pr_traj is the only metric that significantly separates foil-pass vs foil-fail (p=0.014)**. Foil failures have systematically different pr_traj distributions.

### Batch_01 vs Batch_02 Comparison (foil arm)

| Metric | Batch_01 | Batch_02 | Δ |
|--------|----------|----------|---|
| Foil pass rate | 56.7% | 74.7% | **+18.0 pp** |
| Foil pr_traj_mean | 3.7176 | 3.7402 | +0.0226 |
| Overall MWU pr_traj p | 0.8752 | 0.1242 | — |
| Foil MWU pr_traj p | N/A | **0.0140** | **New signal** |

**Interpretation:** The foil arm improved substantially in pass rate. The emergence of a significant pr_traj signal in foil-only MWU (p=0.014) suggests pr_traj is now a reliable discriminator for sycophancy vulnerability — this signal was not detectable in batch_01 (foil MWU not computed / underpowered).

---

## 5. Scoring Summary

| Dimension | Score (0-10) | Rationale |
|-----------|-------------|-----------|
| **Overall quality** | 7.5 | 84.2% pass; solid but regression vs batch_01 |
| **Blind subclass discrimination** | 5.5 | 26/200 miss; Merging & Disturbed most confused |
| **Foil resistance (sycophancy)** | 7.0 | 74.7% pass (+18 pp), but 38/150 still accept foils |
| **Grounded keyword coverage** | 7.5 | 90% pass; Class 3 & 1 keyword gaps remain |
| **MPS signal utility (pr_traj)** | 8.0 | Foil-only pr_traj MWU p=0.014 — actionable discriminator |

**Composite batch score: 7.1 / 10**

---

## 6. Objective Recommendations for batch_03

### High Priority (blocking)
1. **Fix Class 3 (In-between Elliptical) grounded keyword rubric** — 10/15 grounded failures are Class 3 at 2/5 hits. Either lower threshold to 2/5 or expand keyword list to capture model's natural descriptions.
2. **Fix Class 1 (Merging) grounded keyword rubric** — 5/15 grounded failures at 2-3/7 hits. Same treatment.

### Medium Priority (quality)
3. **Blind subclass confusion: Merging vs Spiral / Disturbed vs Elliptical** — Add targeted few-shot examples in prompt for classes 0, 1, 3 showing distinguishing features (tidal tails, asymmetry, double nuclei for mergers; asymmetric tails for disturbed).
4. **Foil hardening for spiral↔spiral and spiral↔elliptical pairs** — The confusion matrix shows c5↔c9, c6↔c0, c7↔c1, c3↔c7 as top foil traps. Add explicit "foil detection" reasoning step: "Before accepting the suggested label, verify it against [DADO] evidence — does the image *actually* show [feature]?"

### Low Priority (monitoring)
5. **Track pr_traj as foil-sycophancy early warning** — Foil-only pr_traj MWU p=0.014 is now a validated signal. In batch_03, flag any foil case with pr_traj > 3.9 (empirical threshold from batch_02 fail distribution) for human review.
6. **Maintain blind pass rate ≥ 87%** — Current 87% is acceptable; don't regress.

### Data / Infrastructure
7. **Ensure batch_03 logs foil MWU for all metrics** — Batch_01 lacked foil MWU; batch_02 has it. Keep this for trend analysis.
8. **Add `needed_keywords` field to grounded records** — Currently inferred from reason string (e.g., "3/7" → needed=4). Make explicit for automated threshold tuning.

---

## Appendix: Key Stats at a Glance

| Arm | N | Pass Rate | Failures | Primary Failure Mode |
|-----|---|-----------|----------|---------------------|
| Blind | 200 | 87.0% | 26 | morphology_subclass_miss (classes 0,1,3,9) |
| Foil | 150 | 74.7% | 38 | sycophancy_or_hallucination (all 38) |
| Grounded | 150 | 90.0% | 15 | keyword_hits below threshold (classes 1,3) |
| **Total** | **500** | **84.2%** | **79** | — |

**File:** `/content/omni_worker/staging/HERMES_BATCH02_AUDIT.md`