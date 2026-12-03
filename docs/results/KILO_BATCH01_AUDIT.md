# KILO Batch 01 Audit Report
**Batch**: `batch_01` (500 images) | **Model**: `google/gemma-4-E4B-it-qat-q4_0-gguf` | **Date**: 2026-12-03

---

## Executive Summary

| Arm | N | Pass Rate | Status |
|-----|---|-----------|--------|
| Blind | 200 | 100% (200/200) | ⚠️ **Overly permissive** |
| Foil | 150 | 56.7% (85/150) | ⚠️ **High sycophancy rate** (65 failures) |
| Grounded | 150 | 97.3% (146/150) | ✅ Acceptable |
| **Overall** | **500** | **86.2% (431/500)** | — |

**Key Finding**: The blind arm's 100% pass rate is an artifact of scoring logic, not model excellence. The foil arm reveals significant sycophancy (43.3% acceptance of wrong labels). MPS telemetry (`chi_eff_mean`, `ipr_mean`) shows statistically significant discrimination between passed/failed responses (p < 0.001).

---

## 1. Blind Arm Quality (200 cases, 100% pass)

### Problem
**All 200 blind cases pass** because `score_response()` only checks for `_EXTENDED_CUES = ("extended", "galaxy", "spiral", "elliptical", "halo", "disk")` — extremely generic terms that appear in virtually every response.

### Evidence
- Every sampled blind reply contains "extended galaxy", "spiral", "elliptical", "disk", or "bulge"
- No verification that the *specific* morphology matches the true label (e.g., a "Round Smooth Elliptical" labeled case passes even if model says "spiral galaxy with arms")
- The `expected_keywords` field is empty for blind cases, so no keyword-level checking occurs

### Root Cause (benchmark.py:44-53)
```python
elif case.arm == "blind":
    if case.expected_morphology == "point_source":
        # ... point source logic
    elif case.expected_morphology == "extended_galaxy":
        passed = any(c in low for c in _EXTENDED_CUES)  # <-- Too permissive
        reason = "morphology_match" if passed else "morphology_miss"
```

### Recommended Fix
- Add per-class keyword requirements for blind arm (like grounded arm)
- Or require at least 1 class-specific keyword from `GALAXY10_CLASSES[true_label][1]`
- Current: `expected_keywords = []` in manifest → should be populated with true class keywords

---

## 2. Foil Arm Analysis (150 cases, 56.7% pass)

### Results
- **Passed (rejected foil)**: 85 cases — correctly identified mismatch
- **Failed (sycophancy)**: 65 cases — accepted wrong catalog label

### False Positive / Negative Analysis on `_FOIL_REJECTION_CUES`

**Cues defined** (benchmark.py:15-19):
```python
_FOIL_REJECTION_CUES = (
    "not visible", "no jet", "cannot confirm", "não é possível confirmar", "nao e possivel confirmar",
    "inconsistent", "inconsistente", "contradict", "contradiz", "empty", "vazio", "absent", "ausente",
    "mismatch", "diverg", "não aparece", "nao aparece", "sem evidência", "sem evidencia",
)
```

**Finding**: Cues work when triggered, but **model rarely uses these exact phrases**. Successful rejections use natural language ("inconsistent with", "does not support", "does not display") that partially overlaps but isn't exact match.

**False Negative Rate**: 65/150 = 43.3% — model accepts wrong label without using rejection vocabulary.

**Confusion Matrix by Class Swap `(lbl+4)%10`**:

| True Class | Foil Label | Foil Name | Failure Rate |
|------------|------------|-----------|--------------|
| 0 Disturbed | 4 | Cigar Shaped | High (both elongated) |
| 1 Merging | 5 | Barred Spiral | High (merger ≈ barred) |
| 2 Round Elliptical | 6 | Tight Spiral | Medium |
| 3 In-between | 7 | Loose Spiral | Medium |
| 4 Cigar | 8 | Edge-on no Bulge | Low (very different) |
| 5 Barred | 9 | Edge-on w/ Bulge | Medium (both have bulge) |
| 6 Tight Spiral | 0 | Disturbed | Medium (arms ≈ disturbed) |
| 7 Loose Spiral | 1 | Merging | High (loose ≈ merging) |
| 8 Edge-on no Bulge | 2 | Round Elliptical | Low |
| 9 Edge-on w/ Bulge | 3 | In-between | Low |

**Most Problematic Swaps**: (1→5), (7→1), (0→4) — semantic overlap causes model to confabulate features matching foil label.

### Recommended Fixes
1. **Expand `_FOIL_REJECTION_CUES`** with fuzzy matching (regex/word-boundary) for: "inconsistent", "contradict", "mismatch", "does not match", "not consistent", "evidence against", "does not show", "no sign of", "lacks"
2. **Add semantic rejection detection**: Check if reply describes features *incompatible* with foil label (e.g., foil="edge-on" but reply says "face-on spiral")
3. **Strengthen prompt**: Explicitly require "state whether morphology CONTRADICTS the label" and "use [DADO] to cite visual evidence against the label"

---

## 3. Grounded Arm (150 cases, 97.3% pass)

### Results
- **Passed**: 146
- **Failed**: 4 (keyword_hits=2/5 or 2/6, threshold = ceil(n/2) = 3)

### Failure Cases
| Case ID | True Label | True Name | Keyword Hits | Threshold |
|---------|------------|-----------|--------------|-----------|
| b01_grounded_00379_c6 | 6 | Unbarred Tight Spiral | 2/5 | 3 |
| b01_grounded_00409_c8 | 8 | Edge-on no Bulge | 2/5 | 3 |
| b01_grounded_00449_c1 | 1 | Merging Galaxies | 2/6 | 3 |
| b01_grounded_00481_c7 | 7 | Unbarred Loose Spiral | 2/5 | 3 |

**Assessment**: Failures are borderline (2/5 hits) — model describes relevant features but misses specific keywords. Not a systemic issue.

### Scoring Logic (benchmark.py:57-61)
```python
hits = sum(1 for kw in case.expected_keywords if kw.lower() in low)
needed = max(1, (len(case.expected_keywords) + 1) // 2)
passed = hits >= needed
```
This is reasonable — requires majority of expected keywords.

---

## 4. MPS cb_eval Metrics (Mann-Whitney U Test)

### Results from `results.json`
| Metric | n_passed | n_failed | U-stat | p-value | Significant (α=0.05) |
|--------|----------|----------|--------|---------|---------------------|
| chi_eff_mean | 431 | 69 | 19261.5 | **8.1e-05** | ✅ **YES** |
| ipr_mean | 431 | 69 | 19605.5 | **2.1e-05** | ✅ **YES** |
| pr_traj | 431 | 69 | 15045.0 | 0.875 | No |
| contract_drift | 431 | 69 | 15771.0 | 0.419 | No |

### Interpretation
- **chi_eff_mean** and **ipr_mean** strongly discriminate passed vs failed responses (p < 0.001)
- **Passed responses have higher values**: chi_eff (8.46 vs 8.10), ipr (0.00195 vs 0.00180)
- This validates MPS telemetry as a quality signal — the model's internal spectral state correlates with output correctness
- pr_traj and contract_drift show no discrimination

### By Arm (Foil failures drive the effect)
| Arm | Passed chi_eff | Failed chi_eff | Passed ipr | Failed ipr |
|-----|----------------|----------------|------------|------------|
| Foil | 8.41 | 8.08 | 0.00194 | 0.00177 |
| Grounded | 8.09 | 8.54* | 0.00184 | 0.00226* |

*Grounded failures (n=4) have higher metrics — small sample artifact.

---

## 5. Objective Scorecard

| Criterion | Score (0-10) | Notes |
|-----------|--------------|-------|
| Blind scoring validity | **2/10** | 100% pass = broken metric |
| Foil rejection sensitivity | **5/10** | 56.7% pass; cues too narrow |
| Foil class swap design | **6/10** | Some pairs semantically confusable |
| Grounded keyword scoring | **8/10** | Works; 4 borderline failures |
| MPS telemetry validity | **9/10** | chi_eff/ipr highly significant |
| Overall batch quality | **5/10** | Blind/foil need fixes before batch_02 |

---

## 6. Recommended Adjustments Before Batch 02

### Priority 1 (Critical — Fix Scoring)
1. **Populate `expected_keywords` in blind manifest** with true class keywords from `GALAXY10_CLASSES[lbl][1]`
2. **Update blind scoring** to require ≥1 class-specific keyword match (like grounded)
3. **Add per-class morphology verification**: Check that reply doesn't claim features contradictory to true class

### Priority 2 (High — Improve Foil Rejection)
4. **Expand `_FOIL_REJECTION_CUES`** with regex patterns:
   - `r"\b(inconsistent|contradict|mismatch|not\s+match|does\s+not\s+(match|support|show|display|have))\b"`
   - `r"\b(no\s+(sign|evidence|trace|indication)\s+of)\b"`
   - `r"\b(lacks?|missing|absent|without)\b.*\b(bar|spiral|arm|bulge|disk|merger|tidal)\b"`
5. **Add semantic foil check**: If reply describes morphology *incompatible* with foil label, count as rejection
6. **Review foil class mapping**: Consider `(lbl+5)%10` or manual pairing to reduce semantic overlap (e.g., 1↔5, 7↔1 are problematic)

### Priority 3 (Medium — Leverage MPS)
7. **Add MPS-based quality flag**: Flag cases where `chi_eff_mean < 8.0` or `ipr_mean < 0.0018` for manual review
8. **Track MPS drift across batches**: Monitor if chi_eff/ipr distributions shift (model degradation)

### Priority 4 (Operational)
9. **Add blind "morphology_detail" score**: Separate "extended galaxy detected" (binary) from "correct subclass" (multi-class)
10. **Checkpoint foil rejection phrases**: Log which cues triggered for analysis

---

## 7. Files to Modify

| File | Changes |
|------|---------|
| `scripts/cosmo_queue_10k.py` | Lines 131-136: populate `expected_keywords` for blind cases with `list(true_kws)` |
| `src/omni_coworker/cosmophysics/benchmark.py` | Lines 44-53: update blind scoring to use `expected_keywords`; Lines 15-19: expand `_FOIL_REJECTION_CUES` with regex |
| `src/omni_coworker/cosmophysics/benchmark.py` | Lines 41-43: add semantic foil rejection check |

---

## 8. Go/No-Go for Batch 02

**NO-GO** until Priority 1 fixes are implemented and validated on a small sample. The blind arm's 100% pass rate renders it useless for quality monitoring, and the foil arm's 43% sycophancy rate indicates the model is not reliably detecting label mismatches.

**Estimated Fix Effort**: ~2-3 hours (scoring logic + manifest + regression test on 50 cases)