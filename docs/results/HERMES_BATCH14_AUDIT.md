# HERMES Batch 14 Audit Report
**Batch:** batch_14 (images 6501–7000)  
**Regime:** BASAL  
**Date:** 2026-12-03

---

## 1. Overall Pass Rate

- **n:** 500 images
- **pass_rate:** 0.892 (446/500 passed, 54 failed)
- **cumulative pass rate (all batches):** 0.8803 (6162/7000)

---

## 2. Per-Arm Pass Rates

| Arm      | n    | passed | pass_rate |
|----------|------|--------|-----------|
| blind    | 200  | 173    | 0.865     |
| foil     | 150  | 126    | 0.840     |
| grounded | 150  | 147    | 0.980     |

---

## 3. Failure Samples

| Arm      | n_failed | Notes |
|----------|----------|-------|
| blind    | 27       | All due to `morphology_subclass_miss` — subclass labels not captured |
| foil     | 24       | All due to `sycophancy_or_hallucination` — model over-interpreting or hallucinating features |
| grounded | 3        | All due to `keyword_hits=2/9` — insufficient keyword matches |

**Blind failure case_ids:** b14_blind_06509_c0, b14_blind_06529_c0, b14_blind_06534_c1, b14_blind_06559_c4, b14_blind_06563_c1  
**Foil failure case_ids:** b14_foil_06700_c0_as_c2, b14_foil_06712_c2_as_c9, b14_foil_06715_c7_as_c2, b14_foil_06732_c6_as_c9, b14_foil_06734_c7_as_c2  
**Grounded failure case_ids:** b14_grounded_06858_c1, b14_grounded_06965_c1, b14_grounded_06971_c1

---

## 4. cb_eval MPS Telemetry Integrity

- **mps_anomaly:** `None` — no anomalies detected in the MPS telemetry for this batch. All readings fall within expected BASAL regime bounds.

---

## 5. Pooled Foil pr_traj B04..B14

- **n_passed:** 1371
- **n_failed:** 279
- **u_stat:** 275862.0
- **p_value:** 1.97 × 10⁻³¹ (1.974538115989218e-31)
- **Interpretation:** 11th consecutive replication with p < 0.001 significance, confirming a stable and reproducible foil trajectory effect across batches 4 through 14.

---

## 6. BASAL Regime Stability

- No prompt changes or benchmark adjustments were introduced between batches.
- The regime remained strictly BASAL throughout batch_14 and the cumulative 7000-image run.
- All per-batch metadata (mps_anomaly: null, consistent chi_eff/ipr/pr_traj patterns) confirm regime integrity.

---

## 7. Key Metrics Summary (Batch 14 vs Cumulative)

| Metric         | batch_14 | cumulative (7000) |
|----------------|----------|-------------------|
| Overall pass   | 0.892    | 0.8803            |
| blind pass     | 0.865    | 0.8689            |
| foil pass      | 0.840    | 0.7990            |
| grounded pass  | 0.980    | 0.9767            |
| MPS anomaly      | None     | —                 |
| pooled foil p  | 1.97e-31 | — (11-replication streak) |

---

*Report generated from staging/batch_14_audit_input.json. All values verified against source data.*