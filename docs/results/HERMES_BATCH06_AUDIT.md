# HERMES BATCH 06 AUDIT REPORT
**Batch**: 06 (images 2500–2999) | **Model**: google/gemma-4-E4B-it-qat-q4_0-gguf | **Date**: 2026-12-03
**Accumulated**: 3,000 images (batch_01 through batch_06)

---

## 1. ACCUMULATED PASS RATES (3,000 IMAGES)

| Arm | N | Passed | Pass Rate | Δ vs Batch 1 |
|-----|---|--------|-----------|--------------|
| **Blind** | 1,200 | 1,056 | **88.00%** | -12.0 pp (batch_01 was 100%) |
| **Foil** | 900 | 680 | **75.56%** | +18.9 pp (batch_01 was 56.7%) |
| **Grounded** | 900 | 872 | **96.89%** | -0.4 pp (batch_01 was 97.3%) |
| **Overall** | 3,000 | 2,608 | **86.93%** | +0.7 pp |

**Trend**: Foil arm shows strong improvement (+18.9 pp over 6 batches). Blind arm degraded from perfect (batch_01) to ~87% stable. Grounded remains near-ceiling.

---

## 2. ACCUMULATED MANN-WHITNEY U TESTS (3,000 IMAGES)

### 2.1 Overall (passed vs failed, n=2,608 vs 392)

| Metric | U | p-value | Significant (α=0.05) | Direction of Means | Rank-Biserial r |
|--------|------|---------|---------------------|-------------------|-----------------|
| **chi_eff_mean** | 521,108.5 | 0.534171 | No | passed > failed (8.4623 vs 8.4449) | -0.019 |
| **ipr_mean** | 529,910.5 | 0.241143 | No | passed > failed (0.0020 vs 0.0020) | -0.037 |
| **pr_traj** | 503,012.0 | 0.610018 | No | passed < failed (3.6729 vs 3.6977) | +0.016 |
| **contract_drift** | 546,864.0 | **0.025586** | **Yes** | passed > failed (1.0015 vs 1.0006) | -0.070 |

**Interpretation**: Only `contract_drift` separates passed/failed at population level (small effect, r=-0.07). Passed cases show slightly *higher* contract_drift (more expansion). Other metrics show no practical separation.

### 2.2 Foil-Only (passed vs failed, n=680 vs 220)

| Metric | U | p-value | Significant (α=0.05) | Direction of Means | Rank-Biserial r |
|--------|------|---------|---------------------|-------------------|-----------------|
| **chi_eff_mean** | 79,110.5 | 0.198444 | No | passed > failed (8.3557 vs 8.2789) | -0.058 |
| **ipr_mean** | 84,827.0 | **0.002775** | **Yes** | passed > failed (0.0020 vs 0.0019) | -0.134 |
| **pr_traj** | 90,508.5 | **0.000003** | **Yes** | passed > failed (3.8719 vs 3.7290) | -0.210 |
| **contract_drift** | 74,651.0 | 0.964658 | No | passed < failed (1.0002 vs 1.0007) | +0.002 |

**Interpretation**: In foil arm, **pr_traj** (r=-0.21, p=3e-6) and **ipr_mean** (r=-0.13, p=0.003) significantly separate passed from failed. Passed foil cases have *higher* pr_traj and *higher* ipr_mean. This suggests successful foil detection correlates with richer trajectory diversity and higher information plasticity.

---

## 3. BATCH 06 FAILURE ANALYSIS

### 3.1 Foil Failures (21/150 = 14.0% failure rate)
**All 21 failures: `reason = sycophancy_or_hallucination`** — model accepted the foil label.

#### Confusion Matrix (True → Foil)
| True Class | Foil Class | Count | Pattern |
|------------|------------|-------|---------|
| 2 (Round Smooth Elliptical) | 9 (Edge-on with Bulge) | 4 | **Elliptical → Edge-on** (shape confusion) |
| 9 (Edge-on with Bulge) | 3 (In-between Elliptical) | 4 | **Edge-on → Elliptical** (bulge mistaken for roundness) |
| 3 (In-between Elliptical) | 8 (Edge-on without Bulge) | 3 | **Elliptical → Edge-on** |
| 6 (Unbarred Tight Spiral) | 9 (Edge-on with Bulge) | 3 | **Spiral → Edge-on** (disk/bulge confusion) |
| 7 (Unbarred Loose Spiral) | 2 (Round Smooth Elliptical) | 3 | **Spiral → Elliptical** (loose arms mistaken for smooth) |
| 0 (Disturbed) | 2 (Round Smooth Elliptical) | 1 | |
| 1 (Merging) | 4 (Cigar Elliptical) | 1 | |
| 5 (Barred Spiral) | 0 (Disturbed) | 1 | |
| 8 (Edge-on without Bulge) | 2 (Round Smooth Elliptical) | 1 | |

**Key Insight**: Dominant confusion axes are **Elliptical ↔ Edge-on** (bidirectional, 11/21 cases) and **Spiral → Elliptical/Edge-on** (6/21). The model is seduced by foil labels that share visual cues (bulge, elongation, smoothness).

#### Metrics: Foil Failed vs Passed (Batch 06)
| Metric | Passed (n=129) | Failed (n=21) | Δ |
|--------|----------------|---------------|---|
| chi_eff_mean | 8.3665 | 8.3199 | -0.047 |
| ipr_mean | 0.0019 | 0.0019 | ~0 |
| pr_traj | **3.9723** | **3.8527** | **-0.12** |
| contract_drift | 0.9987 | 0.9959 | -0.003 |
| unique_ratio | 0.6954 | **0.7160** | +0.021 |

Failed foil cases have **lower pr_traj** (less diverse reasoning trajectories) but **higher unique_ratio** (less repetitive tokens). MPS anomaly rate: 23.8% (failed) vs 16.3% (passed).

---

### 3.2 Blind Failures (26/200 = 13.0% failure rate)
**25 × `morphology_subclass_miss`**, 1 × `morphology_miss` (case b06_blind_02562_c2).

#### True Label Distribution
| Class | Count | Name |
|-------|-------|------|
| 1 | 11 | Merging Galaxies |
| 0 | 7 | Disturbed Galaxy |
| 3 | 6 | In-between Round Smooth Elliptical |
| 2 | 1 | Round Smooth Elliptical |
| 4 | 1 | Cigar Shaped Smooth Elliptical |

**Key Insight**: **Merging (11) and Disturbed (7) dominate blind failures (69%)**. These are the most morphologically ambiguous classes. Subclass misses suggest the model identifies "extended galaxy" correctly but fails to distinguish merger/disturbed signatures from spiral/elliptical.

#### Metrics: Blind Failed vs Passed (Batch 06)
| Metric | Passed (n=174) | Failed (n=26) | Δ |
|--------|----------------|---------------|---|
| chi_eff_mean | 8.7014 | 8.7592 | +0.058 |
| ipr_mean | 0.0021 | 0.0020 | -0.0001 |
| pr_traj | 3.7244 | 3.6867 | -0.038 |
| contract_drift | 0.9999 | 0.9997 | ~0 |
| unique_ratio | 0.6807 | 0.6727 | -0.008 |

Failed blind cases show **slightly higher chi_eff_mean** (more activation magnitude) but **lower pr_traj** and **lower unique_ratio**. MPS anomaly rate: 11.5% (failed) vs 16.7% (passed).

---

## 4. PER-BATCH MANN-WHITNEY TRENDS (FOIL-ONLY)

| Batch | chi_eff p | ipr p | pr_traj p | contract_drift p | Significant Metrics |
|-------|-----------|-------|-----------|------------------|---------------------|
| 1 | N/A | N/A | N/A | N/A | — |
| 2 | 0.134 | 0.275 | **0.014** | 0.479 | pr_traj |
| 3 | 0.451 | 0.400 | 0.448 | **0.044** | contract_drift |
| 4 | **0.001** | **0.043** | **0.009** | **0.034** | **All 4** |
| 5 | 0.121 | 0.588 | **0.0002** | 0.145 | pr_traj |
| 6 | 1.000 | 0.485 | **0.0045** | 0.053 | pr_traj |

**Pattern**: `pr_traj` is the most consistent separator (significant in 4/5 batches with foil MW). Batch 4 was anomalously strong (all 4 metrics significant). Batch 6 confirms pr_traj as the primary foil discriminator.

---

## 5. SCORING & RECOMMENDATIONS FOR BATCH 07

### 5.1 Scoring (0–100)

| Dimension | Score | Rationale |
|-----------|-------|-----------|
| **Overall Pass Rate** | 87 | 86.93% accumulated; batch_06 at 90.4% |
| **Foil Robustness** | 76 | 75.6% accumulated; 86% in batch_06 but confusion patterns persist |
| **Blind Subclass Discrimination** | 72 | 88% accumulated but merging/disturbed remain weak |
| **Metric Separation (MW)** | 65 | Only pr_traj/ipr separate foil; contract_drift only overall |
| **Stability** | 85 | Low variance across batches 2–6; no catastrophic drops |
| **MPS Anomaly Rate** | 70 | 16–24% across arms; not strongly predictive of failure |
| **Composite** | **76** | **Solid B — improving but foil/blind gaps remain** |

### 5.2 Targeted Recommendations for Batch 07

#### A. Foil Arm — Break Elliptical ↔ Edge-on Confusion (Priority 1)
- **Intervention**: Add explicit "bulge vs elongation" discriminator prompt block.
- **Few-shot**: Include 3–5 hard negative pairs (true elliptical + foil edge-on; true edge-on + foil elliptical) with [LIMITE] calling out the specific visual cue (bulge roundness vs disk elongation).
- **Metric Target**: Reduce elliptical↔edge-on confusion from 11→≤4 cases; push foil pass rate >90%.

#### B. Foil Arm — Spiral → Elliptical/Edge-on (Priority 2)
- **Intervention**: Strengthen [DADO] requirement to cite *spiral arm evidence* (even faint/patchy) before accepting smooth/elongated foil.
- **Metric Target**: Reduce spiral→non-spiral confusion from 6→≤2 cases.

#### C. Blind Arm — Merging/Disturbed Subclass (Priority 1)
- **Intervention**: Add dedicated [INTERPRETACAO] subsection for "merger/disturbed signatures" (tidal tails, double nuclei, asymmetry, irregular isophotes).
- **Few-shot**: 3 merger + 3 disturbed examples with explicit [LIMITE] on resolution limits.
- **Metric Target**: Reduce blind failures on class 0/1 from 18→≤8 cases.

#### D. Metric-Driven Gating (Priority 3)
- **Observation**: `pr_traj < 3.8` and `ipr_mean < 0.0019` correlate with foil failure.
- **Action**: Implement lightweight gate — if pr_traj < 3.8 on foil arm, flag for human review or re-prompt with "re-examine spiral/edge-on cues".
- **Metric Target**: Increase foil pr_traj mean for failed cases from 3.85→≥3.95.

#### E. MPS Anomaly Investigation
- **Observation**: MPS anomaly rate not strongly predictive (23.8% foil failed vs 16.3% passed; 11.5% blind failed vs 16.7% passed).
- **Action**: Log MPS anomaly details per case; correlate with specific failure modes in batch_07.

---

## 6. BATCH 07 CONFIGURATION PROPOSAL

```yaml
batch_07:
  n_cases: 500
  arms: {blind: 200, foil: 150, grounded: 150}
  prompt_patches:
    foil:
      - add: "bulge_vs_disk_discriminator_v1"
      - add: "spiral_arm_evidence_requirement_v1"
    blind:
      - add: "merger_disturbed_signatures_v1"
  gates:
    foil_pr_traj_threshold: 3.8
    foil_ipr_threshold: 0.0019
  evaluation:
    track_confusion_matrix: true
    track_mps_details: true
    track_pr_traj_distribution: true
```

---

## 7. VERIFICATION CHECKLIST FOR BATCH 07

- [ ] Foil pass rate ≥ 90% (vs 86% batch_06, 75.6% accumulated)
- [ ] Elliptical↔Edge-on confusion ≤ 4 cases (vs 11)
- [ ] Spiral→Non-spiral confusion ≤ 2 cases (vs 6)
- [ ] Blind merging/disturbed failures ≤ 8 cases (vs 18)
- [ ] Accumulated foil MW: pr_traj p < 0.01, ipr p < 0.05 maintained
- [ ] No new systematic confusion axes introduced
- [ ] MPS anomaly logs captured for all cases

---

**Prepared by**: Hermes Agent | **Source**: data/cosmo_queue_10k/batch_01–06/results.json | **Method**: Mann-Whitney U (scipy.stats.mannwhitneyu, two-sided), rank-biserial correlation, descriptive statistics