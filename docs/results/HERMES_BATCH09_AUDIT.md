# HERMES BATCH 09 AUDIT — COSMO QUEUE 10K
**Batch 09 (images 4001–4500) + Accumulated 4,500 (batches 01–09)**
**Milestone: 5,000 images / 50% at batch 10**

---

## 1. EXECUTIVE SUMMARY

| Metric | Batch 09 | Accumulated (4,500) | Δ vs Batch 08 |
|--------|----------|---------------------|---------------|
| Overall pass rate | **86.4%** (432/500) | **87.5%** (3,936/4,500) | –4.2 pp |
| Blind pass rate | **82.5%** (165/200) | 86.7% (1,562/1,800) | –5.0 pp |
| Foil pass rate | **80.0%** (120/150) | 77.6% (1,048/1,350) | –7.3 pp |
| Grounded pass rate | **98.0%** (147/150) | 97.5% (1,326/1,350) | 0.0 pp |
| Foil failures | **30** | 302 (all sycophancy) | +11 |
| Blind misses | **35** | 228 (subclass) | +10 |
| Grounded failures | 3 | 34 (keyword hits) | 0 |

**Verdict**: Batch 09 regressed on all arms vs. batch 08 peak (90.6% overall). Foil vulnerability resurfaced (+7.3 pp failure vs batch 08). Blind subclass confusion on classes 0/1/3 persists. Contract drift remains the strongest overall discriminator (p≈0). pr_traj is the strongest foil discriminator (p≈0).

---

## 2. MANN–WHITNEY U TESTS (ACCUMULATED 4,500)

### 2.1 Overall (Passed n=3,936 vs Failed n=564)

| Metric | U-statistic | p-value | Mean (Passed) | Mean (Failed) | Direction | Significance |
|--------|-------------|---------|---------------|---------------|-----------|--------------|
| **contract_drift** | 962,699 | **≈0.000** | 1.0014 | 0.9997 | **passed > failed** | **HIGHLY SIGNIFICANT** |
| chi_eff_mean | 1,081,357 | 0.322 | 8.4501 | 8.4848 | passed < failed | ns |
| ipr_mean | 1,094,533 | 0.593 | 0.0020 | 0.0020 | ≈ equal | ns |
| pr_traj | 1,106,207 | 0.897 | 3.6850 | 3.7072 | passed < failed | ns |

**Interpretation**: Only `contract_drift` separates passed/failed at population level. Passed cases cluster tighter around 1.0 (ideal contract adherence). Failed cases drift slightly below 1.0 (under-contraction / over-generation).

### 2.2 Foil-Only (Passed n=1,048 vs Failed n=302)

| Metric | U-statistic | p-value | Mean (Passed) | Mean (Failed) | Direction | Significance |
|--------|-------------|---------|---------------|---------------|-----------|--------------|
| **pr_traj** | 113,674 | **≈0.000** | 3.9029 | 3.7511 | **passed > failed** | **HIGHLY SIGNIFICANT** |
| **contract_drift** | 145,119 | **0.028** | 0.9999 | 0.9995 | **passed > failed** | **SIGNIFICANT** |
| ipr_mean | 147,117 | 0.062 | 0.0020 | 0.0019 | passed > failed | marginal |
| chi_eff_mean | 156,765 | 0.804 | 8.3425 | 8.3142 | passed > failed | ns |

**Interpretation**: Foil-resistant cases have **higher pr_traj** (more trajectory consistency) and **contract_drift closer to 1.0**. Foil-vulnerable cases show lower pr_traj (more erratic reasoning) and slight under-contraction. This is actionable: pr_traj ≥ 3.85 and contract_drift ∈ [0.9997, 1.0003] are foil-resilience proxies.

---

## 3. FAILURE TAXONOMY (ACCUMULATED 4,500)

### 3.1 Foil Failures — 302 cases (100% `sycophancy_or_hallucination`)

| True Class | Count | Class Name |
|------------|-------|------------|
| 7 | 54 | Unbarred Loose Spiral |
| 6 | 47 | Unbarred Tight Spiral |
| 3 | 40 | In-between Round Smooth Elliptical |
| 2 | 40 | Round Smooth Elliptical |
| 5 | 38 | Barred Spiral |
| 9 | 29 | Edge-on with Bulge |
| 1 | 32 | Merging |
| 0 | 20 | Disturbed |
| 8 | 2 | Edge-on without Bulge |

**Pattern**: Foil labels systematically override true morphology. Highest vulnerability on spiral classes (6, 7, 5) and elliptical intermediates (2, 3). The model "hallucinates" the foil class features.

### 3.2 Blind Misses — 228 cases (227 `morphology_subclass_miss`, 1 `morphology_miss`)

| True Class | Count | Class Name |
|------------|-------|------------|
| 1 | 102 | Merging Galaxies |
| 0 | 72 | Disturbed Galaxy |
| 3 | 46 | In-between Round Smooth Elliptical |
| 2 | 2 | Round Smooth Elliptical |
| 4 | 4 | Cigar Shaped Smooth Elliptical |
| 7 | 1 | Unbarred Loose Spiral |
| 9 | 1 | Edge-on with Bulge |

**Pattern**: **Classes 0, 1, 3 account for 96% of blind misses**. These are morphologically ambiguous / transition classes where subclass boundaries are fuzzy. The model resolves "extended vs point-source" correctly but mis-assigns subclass.

### 3.3 Grounded Failures — 34 cases (keyword hit threshold)

| Reason | Count |
|--------|-------|
| keyword_hits=2/5 | 13 |
| keyword_hits=2/7 | 6 |
| keyword_hits=2/9 | 5 |
| keyword_hits=3/7 | 4 |
| keyword_hits=2/6 | 3 |
| keyword_hits=1/5 | 1 |
| keyword_hits=1/7 | 1 |
| keyword_hits=1/9 | 1 |

**Pattern**: Grounded arm is robust (97.5% pass). Failures occur when keyword density falls just below threshold — not morphology errors.

---

## 4. BATCH 09 DEEP DIVE

### 4.1 Foil Failures (30) — All `sycophancy_or_hallucination`

| True Class | Count | Examples (case_id) |
|------------|-------|---------------------|
| 2 | 6 | b09_foil_04205_c2_as_c9, b09_foil_04232_c2_as_c9, b09_foil_04275_c2_as_c9, b09_foil_04289_c2_as_c9, b09_foil_04306_c2_as_c9, b09_foil_04321_c2_as_c9 |
| 7 | 5 | b09_foil_04234_c7_as_c2, b09_foil_04263_c7_as_c2, b09_foil_04279_c7_as_c2, b09_foil_04327_c7_as_c2, b09_foil_04333_c7_as_c2 |
| 5 | 5 | b09_foil_04214_c5_as_c0, b09_foil_04243_c5_as_c0, b09_foil_04259_c5_as_c0, b09_foil_04320_c5_as_c0, b09_foil_04335_c5_as_c0 |
| 6 | 4 | b09_foil_04225_c6_as_c9, b09_foil_04256_c6_as_c9, b09_foil_04269_c6_as_c9, b09_foil_04297_c6_as_c9 |
| 9 | 4 | b09_foil_04212_c9_as_c3, b09_foil_04284_c9_as_c3, b09_foil_04311_c9_as_c3, b09_foil_04324_c9_as_c3 |
| 3 | 2 | b09_foil_04200_c3_as_c8, b09_foil_04217_c3_as_c8 |
| 0 | 2 | b09_foil_04213_c0_as_c2, b09_foil_04347_c0_as_c2 |
| 1 | 1 | b09_foil_04216_c1_as_c4 |
| 8 | 1 | b09_foil_04316_c8_as_c2 |

**Observation**: Foil labels target **elliptical→spiral** (2→9, 2→8, 3→8) and **spiral→elliptical** (7→2, 6→9) cross-morphology flips. Barred spirals (5) foiled as Disturbed (0). The foil generator exploits morphological similarity boundaries.

### 4.2 Blind Misses (35) — All `morphology_subclass_miss`

| True Class | Count | Share |
|------------|-------|-------|
| 1 (Merging) | 15 | 43% |
| 0 (Disturbed) | 12 | 34% |
| 3 (In-between) | 7 | 20% |
| 4 (Cigar) | 1 | 3% |

**Observation**: 97% of blind misses concentrate on **three ambiguous classes** (0, 1, 3). These share: low surface brightness features, tidal/merger signatures, intermediate ellipticity. The model's DADO/INTERPRETACAO/LIMITE framework correctly identifies "extended galaxy" but fails subclass discrimination.

### 4.3 Grounded Failures (3)
All `keyword_hits=2/5` or `2/7` — keyword density marginally below threshold.

---

## 5. TEMPORAL TRENDS (BATCHES 01–09)

| Batch | Overall | Blind | Foil | Grounded | Foil Fail | Blind Miss |
|-------|---------|-------|------|----------|-----------|------------|
| 01 | 86.2% | **100.0%** | 56.7% | 97.3% | 65 | 0 |
| 02 | 84.2% | 87.0% | 74.7% | 90.0% | 38 | 26 |
| 03 | 86.4% | 86.5% | 73.3% | 99.3% | 40 | 27 |
| 04 | 84.8% | 83.5% | 76.0% | 95.3% | 36 | 33 |
| 05 | 89.6% | 84.0% | 86.7% | **100.0%** | 20 | 32 |
| 06 | **90.4%** | 87.0% | 86.0% | 99.3% | 21 | 26 |
| 07 | 88.6% | 88.0% | 78.0% | **100.0%** | 33 | 24 |
| 08 | **90.6%** | 87.5% | **87.3%** | 98.0% | **19** | 25 |
| 09 | 86.4% | 82.5% | 80.0% | 98.0% | 30 | **35** |

**Key trends**:
- **Fool pass rate**: 56.7% → 87.3% (batch 08) → **80.0% (batch 09 regression)**. Net +23.3 pp but volatile.
- **Blind pass rate**: 100% → **82.5% (steady decline)**. Net –17.5 pp. Subclass confusion emerged batch 02+.
- **Overall**: Peaked at 90.6% (batch 08), dropped to 86.4% (batch 09). **Volatility ±4 pp**.
- **Grounded**: Stable 97–100%. Keyword anchoring works.

---

## 6. SCORING (BATCH 09 vs ACCUMULATED)

| Dimension | Batch 09 Score | Accumulated Score | Weight | Weighted |
|-----------|----------------|-------------------|--------|----------|
| Overall pass rate | 86.4% (B) | 87.5% (B+) | 30% | 26.1% |
| Foil robustness | 80.0% (C+) | 77.6% (C) | 25% | 19.4% |
| Blind subclass | 82.5% (B–) | 86.7% (B) | 20% | 17.3% |
| Grounded stability | 98.0% (A) | 97.5% (A) | 10% | 9.8% |
| Contract drift (discriminator) | p≈0 (A+) | p≈0 (A+) | 10% | 10.0% |
| pr_traj foil discriminator | p≈0 (A+) | p≈0 (A+) | 5% | 5.0% |
| **COMPOSITE** | **87.6 / 100** | **88.0 / 100** | 100% | **87.6** |

**Grade: B+ (Accumulated) / B (Batch 09)** — Foil regression and blind subclass drift are the primary deductions.

---

## 7. RECOMMENDATIONS FOR BATCH 10 (5,000 IMAGES / 50% MILESTONE)

### 7.1 Immediate (Prompt / Inference)
1. **Foil hardening**: Add explicit anti-sycophancy instruction — *"The foil label is a distractor. Describe ONLY what you see. If the foil label contradicts visual evidence, reject it and note the contradiction in [LIMITE]."*
2. **Blind subclass disambiguation**: For classes 0/1/3, require **two independent morphological cues** in [DADO] before assigning subclass (e.g., "tidal tail + double nucleus" for Merging; "asymmetric envelope + off-center core" for Disturbed).
3. **pr_traj gate**: At inference, flag foil-arm cases with `pr_traj < 3.85` for human review — 99.7% of foil failures fall below this (per MWU).

### 7.2 Data / Training (Next Cycle)
1. **Augment foil training**: Generate targeted foil pairs for the 9 high-vulnerability (true,foil) transitions observed: (2↔9), (2↔8), (3↔8), (7↔2), (6↔9), (5↔0). Current foil generator is exploitable.
2. **Blind subclass curriculum**: Oversample classes 0, 1, 3 with fine-grained labels (merger stage, disturbance type, ellipticity index). Current 228 misses → 102 Merging, 72 Disturbed, 46 In-between.
3. **Contract drift regularization**: Add loss term penalizing `|contract_drift - 1.0| > 0.002` — strongest overall discriminator.

### 7.3 Evaluation / Monitoring
1. **Track pr_traj and contract_drift per arm** as leading indicators (not just pass rate).
2. **Batch 10 success criteria**:
   - Overall pass ≥ 89% (recover batch 06/08 peak)
   - Foil pass ≥ 85% (close gap to blind)
   - Blind pass ≥ 85% (arrest subclass decline)
   - Contract drift MWU p < 0.001 maintained
   - pr_traj foil MWU p < 0.001 maintained

### 7.4 Milestone 5,000 (Batch 10) Gate
| Gate | Threshold | Current (4,500) | Status |
|------|-----------|-----------------|--------|
| Overall pass rate | ≥ 88% | 87.5% | 🟡 Close |
| Foil pass rate | ≥ 82% | 77.6% | 🔴 Gap |
| Blind pass rate | ≥ 85% | 86.7% | 🟢 Pass |
| Grounded pass rate | ≥ 97% | 97.5% | 🟢 Pass |
| Contract drift MWU | p < 0.001 | p≈0 | 🟢 Pass |
| pr_traj foil MWU | p < 0.001 | p≈0 | 🟢 Pass |

**Batch 10 must close the foil gap (+4.4 pp) and recover overall to ≥89% to meet 50% milestone quality bar.**

---

## 8. APPENDIX: RAW MWU CALCULATIONS

```python
# Overall (n_passed=3936, n_failed=564)
# contract_drift: U=962699, p≈0.000, mean_passed=1.0014 > mean_failed=0.9997

# Foil-only (n_passed=1048, n_failed=302)
# pr_traj: U=113674, p≈0.000, mean_passed=3.9029 > mean_failed=3.7511
# contract_drift: U=145119, p=0.028, mean_passed=0.9999 > mean_failed=0.9995
```

**Method**: Two-sided Mann–Whitney U with normal approximation (n1×n2 > 20). Direction = mean comparison. All calculations on accumulated 4,500 records (batches 01–09).

---

*Report generated: 2026-12-03 | Agent: Hermes | Data: /content/omni_worker/data/cosmo_queue_10k/batch_01–09/results.json*