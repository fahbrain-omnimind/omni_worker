# HERMES Batch 19 Audit Report (Images 9001–9500, BASAL Regime)

**Batch range:** images 9001–9500 (500 images)  
**Regime:** BASAL (no prompt or benchmark changes)

---

## Per-Arm Pass Rates

| Arm      | n     | passed | pass_rate |
|----------|-------|--------|-----------|
| blind    | 200   | 173    | 0.865     |
| foil     | 150   | 133    | 0.8867    |
| grounded | 150   | 145    | 0.9667    |

## Failure Samples

| Arm      | failures |
|----------|----------|
| blind    | 27       |
| foil     | 17       |
| grounded | 5        |
| **Total**| **49**   |

*Failure reasons: blind — morphology_subclass_miss (5 samples shown); foil — sycophancy_or_hallucination; grounded — keyword_hits=1/9 or 2/9.*

---

## MPS Telemetry Integrity

- **mps_anomaly:** `None` (batch_19_mps_anomaly = null) ✓

---

## Pooled Foil pr_traj B04–B19

- **u_stat:** 547484.0
- **p-value:** 1.02 × 10⁻⁴¹
- **16th consecutive replication** with significant pr_traj result (batch_04 through batch_19)

---

## BASAL Regime Confirmation

- Batch executed strictly under BASAL regime.
- No prompt changes or benchmark modifications applied between batches.

---

*Report generated from staging/batch_19_audit_input.json.*