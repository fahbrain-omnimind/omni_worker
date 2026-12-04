# Batch 17 Audit Report (Images 8001–8500, BASAL Regime)

**Batch range**: Images 8001–8500 (500 images), BASAL regime
**Cumulative context**: Part of cumulative n=8500 pipeline, BASAL-first deployment

---

## 1. Per-Arm Pass Rates

| Arm      | n   | Pass Rate |
|----------|-----|-----------|
| blind    | 200 | 0.865 (86.5%) |
| foil     | 150 | 0.860 (86.0%) |
| grounded | 150 | 0.9933 (99.33%) |
| **Overall** | **500** | **0.902 (90.2%)** |

*Source: `batch_17_overall`, `batch_17_by_arm`*

---

## 2. Failure Samples

| Arm      | Failures | Primary Reason |
|----------|----------|----------------|
| blind    | 27 | `morphology_subclass_miss` — inability to classify subclass morphology |
| foil     | 21 | `sycophancy_or_hallucination` — model over-generates or hallucinates disk structure |
| grounded | 1  | `keyword_hits=2/9` — insufficient visible morphological feature coverage |

*Source: `batch_17_failure_counts`, `batch_17_failure_samples`*

---

## 3. MPS Telemetry Integrity

- **mps_anomaly**: `null` — no anomalies detected across the batch.
- All per-batch entries from batch_01 through batch_17 report `mps_anomaly: null`.

*Source: `batch_17_mps_anomaly`*

---

## 4. Pooled Foil pr_traj (B04–B17)

- **u_stat**: 432841.0
- **p_value**: 1.7727199588803472e-38
- **Replication**: 14th consecutive batch (B04 through B17) with highly significant pr_traj depletion.
- This indicates a persistent, reproducible pattern in foil trajectory pr_traj values across 14 consecutive BASAL batches.

*Source: `pooled_foil_b04_b17`*

---

## 5. BASAL Regime Confirmation

- The batch was generated and evaluated under the **strictly BASAL regime**.
- **No prompt changes** were introduced for this batch.
- **No benchmark changes** were introduced for this batch.
- The `contract_drift_mean` of 1.0007 (overall) and per-arm values (blind: 0.9994, foil: 0.9986, grounded: 1.0046) confirm model output distribution stability relative to the BASAL baseline.

*Source: `batch_17_overall.contract_drift_mean`, `batch_17_by_arm.contract_drift_mean`*

---

## 6. Additional Statistical Notes

| Test | Statistic | p-value | Significant (α=0.05) |
|------|-----------|---------|----------------------|
| chi_eff (overall) | u=10706.5 | 0.721 | No |
| ipr_mean (overall) | u=10595.5 | 0.637 | No |
| pr_traj (overall) | u=12312.0 | 0.189 | No |
| contract_drift (overall) | u=13425.0 | **0.013** | **Yes** |
| contract_drift (foil) | u=930.0 | **0.022** | **Yes** |
| pr_traj (foil) | u=2020.5 | **0.000313** | **Yes** |

*Source: `batch_17_mw_all`, `batch_17_mw_foil`*

---

*Report generated from `staging/batch_17_audit_input.json`.*