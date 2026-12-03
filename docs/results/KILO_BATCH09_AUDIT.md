# KILO Batch 09 Audit Report

**Date:** 2026-12-03
**Scope:** Batch 09 (500 images) + Cumulative 4,500 images (batches 01–09)
**Model:** google/gemma-4-E4B-it-qat-q4_0-gguf

---

## 1. Batch 09 Results (500 images)

| Arm      | N   | Pass Rate | Failures |
|----------|-----|-----------|----------|
| blind    | 200 | **82.5%** | 35       |
| foil     | 150 | **80.0%** | 30       |
| grounded | 150 | **98.0%** | 3        |
| **Overall** | 500 | **86.4%** | 68       |

**Key metrics:**
- `chi_eff_mean`: 8.4633 (passed) vs 8.6224 (failed) — MWU p=0.0178*
- `ipr_mean`: 0.0020 (both) — MWU p=0.0560 (ns)
- `pr_traj_mean`: 3.6947 overall; foil=3.9718 (highest arm)
- `contract_drift_mean`: 1.0008 overall; foil=0.9991 (lowest arm)

---

## 2. Statistical Replications (Critical Findings)

### 2.1 pr_traj in foil — 5th Consecutive Significant Replication

| Batch | MWU foil pr_traj p-value | Significant (α=0.05) |
|-------|---------------------------|----------------------|
| 05    | 0.00018                   | ✓                    |
| 06    | 0.00446                   | ✓                    |
| 07    | 1.5e-05                   | ✓                    |
| 08    | 0.00020                   | ✓                    |
| **09**| **2.6e-05**               | **✓**                |

**Interpretation:** Five consecutive batches (05–09) show `pr_traj` significantly higher in failed vs passed foil cases (p < 0.05). Direction of means: **failed > passed** (foil pr_traj_mean ~3.92–3.97 vs passed ~3.68–3.72). This is a robust, replicated effect.

### 2.2 contract_drift in foil — Significant in Batch 09

- Batch 09 MWU foil contract_drift: **p = 0.00016** (significant)
- Direction: failed foil cases have **lower** contract_drift (0.9969) vs passed (1.0014)

### 2.3 contract_drift overall — Highly Significant in Batch 09

| Batch | MWU overall contract_drift p-value |
|-------|-------------------------------------|
| 01    | 0.4187                              |
| 02    | 0.9138                              |
| 03    | 0.7616                              |
| 04    | 0.0102*                             |
| 05    | 0.1203                              |
| 06    | 0.1033                              |
| 07    | 3.1e-05*                            |
| 08    | 0.0680                              |
| **09**| **3.0e-06**                         |

**Interpretation:** Batch 09 shows the strongest overall contract_drift signal to date (p=3e-06). Direction: **failed cases have lower contract_drift (0.9969) vs passed (1.0014)**. This aligns with the foil-specific signal and suggests a systemic calibration drift in failed predictions.

---

## 3. Cumulative Status (4,500 images / 45% of 10k target)

| Arm      | N    | Pass Rate | Failures |
|----------|------|-----------|----------|
| blind    | 1800 | **87.33%** | 228      |
| foil     | 1350 | **77.63%** | 301      |
| grounded | 1350 | **97.48%** | 34       |
| **Overall** | 4500 | **87.47%** | 563      |

**Trend:** Foil remains the weakest arm (77.6% cumulative). Blind has declined from 100% (batch 01) to ~82–88% range. Grounded is stable at 97–100%.

---

## 4. Scoring & Recommendations for Batch 10 (5,000-image / 50% Milestone)

### Risk Score: 🔴 HIGH

| Dimension        | Score | Rationale |
|------------------|-------|-----------|
| Foil pass rate   | 2/10  | 80% this batch, 77.6% cumulative; 5th consecutive pr_traj replication |
| Blind pass rate  | 5/10  | Declining trend (82.5% this batch, lowest to date) |
| Grounded         | 9/10  | Stable 98% |
| Statistical flags| 1/10  | Two highly significant MWU signals (pr_traj foil, contract_drift overall) |
| **Composite**    | **4.2/10** | **Critical — do not advance to production without intervention** |

### Recommendations for Batch 10

1. **Foil arm intervention required**
   - The 5th consecutive pr_traj replication (p=2.6e-05) indicates a systematic failure mode in foil cases where trajectory perplexity is elevated.
   - Action: Add foil-specific few-shot exemplars showing [DADO]/[INTERPRETACAO]/[LIMITE] structure for high-pr_traj morphologies (spiral subtypes, edge-on disks).
   - Consider reducing foil proportion or inserting synthetic foil calibrators.

2. **Contract drift monitoring**
   - Overall contract_drift p=3e-06 with direction **failed < passed** suggests the model's internal consistency check is inverted for failures.
   - Action: Log contract_drift per case in real time; trigger alert if batch mean drifts below 0.9995.

3. **Blind arm degradation**
   - Blind at 82.5% (35 failures) is the lowest batch-level blind rate. Investigate mps_anomaly flag correlation (2/35 blind failures had mps_anomaly=true in sample).

4. **Milestone gate (5,000 images)**
   - Define go/no-go criteria for 50% milestone:
     - Foil pass rate ≥ 82% (current 77.6%)
     - Overall contract_drift MWU p > 0.01
     - No new consecutive replication streaks ≥ 3

5. **Immediate diagnostic for batch 10**
   - Run ablation: foil cases with/without explicit "spiral arm visibility" prompt hint.
   - Compare pr_traj distribution shift between passed/failed foil in batch 10 vs 05–09.

---

## 5. Appendix: Raw Data References

- Batch 09: `data/cosmo_queue_10k/batch_09/results.json`
- Cumulative batches 01–09: `data/cosmo_queue_10k/batch_0[1-9]/results.json`
- Queue state: `data/cosmo_queue_10k/queue_state.json`

---

**Prepared by:** Kilo (automated audit)
**Next review:** Post-batch 10 (5,000-image milestone)