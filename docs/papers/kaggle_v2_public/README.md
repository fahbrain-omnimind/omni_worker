# Kaggle V10+V11 Unified Battery — Public Validation Release (Task 409662, v2)

**Status:** public release (prepared 2026-12-12). This package gives model names, scores, coverage, and response-level data so readers can validate the monograph’s descriptive claims. It is a **summary/response extract**, not a raw-data reproduction package.

**What this is.** One Kaggle Benchmark task/version: `fabriciodasilva/embodied-v10-v11-unified-battery` (task ID 409662, version 2). It contains 14 runs: 10 task-v2 runs (one per model) and 4 cleanroom/control runs. For each run: model/organization, coverage status (full / partial_scored / no_result), score when available, coverage counts, and the response records (V10 scenes, cognitive module, 20 projective plates, V11 records, context audit, scores).

**What this is not.** Not human clinical proof, not a diagnosis, not a validated clinical measure, and not a statistical inference/ranking. It is a classification/stimulus-response study of models/agents on a fixed battery. No human participants were enrolled.

---

## 1. Files

| File | Purpose |
|---|---|
| `runs_summary.csv` | One row per run (T01–T10 task-v2; C01–C04 cleanroom): model, organization, dataset, coverage status, score (blank for no_result), coverage counts, aggregate inclusion, date, duration. |
| `responses.jsonl` | One JSON object per run with the response-level data: `v10_subjetividade` (20 scenes), `cognitivo` (scores/details/raw trial responses), `modulo_b_20_pranchas` (20 plates), `v11_relacional_records` (63 records), `v11_relacional_summary`, `context_reset_official_audit`, `metadata` (sanitized), and `resumo_scores` (scores/coverage). |
| `data_dictionary.md` | Field/module definitions, coverage semantics, scoring caveats, and how to recompute aggregates. |
| `REDACTION.md` | What was removed, why, the scan method/results, and residual risks. |
| `manifest_sha256.txt` | SHA-256 of the public files (excluding the manifest itself). |

The public row IDs are **T01–T10** (task-v2) and **C01–C04** (cleanroom). The private mapping from these IDs to Kaggle run IDs/local files is retained separately under access control for audit; it is not part of this public package.

---

## 2. Aggregates (descriptive only)

### Task-v2 (primary battery; 10 runs)

| Scope | n | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| Scored runs (5 full + 4 partial) | 9 | 77.891111 | 82.10 | 63.83 | 84.98 |
| Full runs only | 5 | 82.998 | 82.58 | 82.10 | 84.98 |
| Partial-scored runs only | 4 | 71.5075 | 71.90 | 63.83 | 78.40 |
| No-result run treated as 0 (illustrative only; not recommended) | 10 | 70.102 | 80.25 | 0.00 | 84.98 |

GLM-5 (T03) is **no_result**: Kaggle state is COMPLETED but `numericResult` is empty/usage 0; local coverage is 0/20 scenes, 0/4 cognitive, 0/20 plates, 0/63 V11, with quota/errors. It is excluded from scored aggregates. The zero-illustrative row is only to show the distortion caused by incorrectly treating no-result as zero.

### Cleanroom/control (4 runs; not part of the primary task aggregate)

| Scope | n | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| Cleanroom scored runs | 4 | 80.97 | 81.385 | 77.60 | 83.51 |

C01 (`swe-2-max`) is partial_scored (V11 49/63; `run_completa=false`) with score 77.60; C02–C04 are full.

### Combined scored (task 9 + cleanroom 4; descriptive, not a primary claim)

| Scope | n | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| All scored runs (task + cleanroom) | 13 | 78.838462 | 81.91 | 63.83 | 84.98 |

Do not present a single “average” without the scope/N/coverage flags. The primary monograph claims should use the task-v2 rows and state the full/partial split.

---

## 3. How to validate / recompute

1. **Aggregates:** recompute from `runs_summary.csv`; filter `dataset=task_v2` and `score` non-empty; separate `coverage_status=full` vs `partial_scored`; exclude `no_result` (T03). Verify N=9, mean 77.891111, median 82.10, min 63.83, max 84.98. For full-only/partial-only, use the coverage status. Cleanroom is separate.
2. **Coverage:** check the counts in `runs_summary.csv` and the nested `coverage` object in `responses.jsonl`. `full` requires 20/20 scenes, 4/4 cognitive, 20/20 plates, 63/63 V11 and `run_completa=true`. Partial runs may have incomplete V11 and/or plates/scenes; T03 has zero valid components and quota/errors.
3. **Responses:** inspect `responses.jsonl` per row. Each object includes the V10 scenes, cognitive module (including raw trial responses), 20 plates, 63 V11 records, context audit, and scores. Use `data_dictionary.md` for fields. For T03, the responses document the no-result/quota/errors; the zeros in the local summary are not performance scores.
4. **Scoring:** the local metadata records `scorer_cognitivo=v1.2_corretude_hard`; the cognitive module includes `scorer_version` and per-test details. V11 design is factorial S1–S3 × A/B/C, replicate 1, continuous session. The public package includes the observed responses/scores, not the full harness/prompt library or generation code. Re-scoring may differ if the scorer/prompt/harness version differs.
5. **Limits:** this is one task/version snapshot (10 task runs, one run per model, v2 continuous), not a longitudinal V10/V11 benchmark. The API reported `totalResults=10` for this task/version; it may not include every historical execution. Cleanroom runs are separate controls.

---

## 4. Scoring validity and interpretation

- Scoring is heuristic/lexical and/or model-judge-based; items are fixed without randomization/parallel forms; V11 is a continuous session with context accumulation; quota/coverage errors can distort scores; there is no test-retest, inter-rater, or clinical validation in this package.
- Scores are not stable clinical measures and must not be used for clinical, diagnostic, legal, insurance, or individual decisions.
- Partial-scored runs are not equivalent to full runs. T03 is a no-result/infrastructure issue, not a 0.0 performance score.
- The cleanroom runs are controls, not part of the primary task aggregate.

---

## 5. Provenance, license, and attribution

- Task: Kaggle Benchmarks `fabriciodasilva/embodied-v10-v11-unified-battery` (ID 409662, version 2). Task/version public; `areRunArtifactsPublic=false` for run artifacts.
- Program: Psychodiagnostics-V Embodied Agents Program (V1–V12), Doxihewu OmniMind Federation; monographs Zenodo 10.5281/zenodo.24231383 (CC BY 4.0); dataset Kaggle `fabriciodasilva/psicodiagnostico-v-embodied-battery`; code `fahbrain-omnimind/omni_worker` (Apache-2.0, evidence-20261104).
- This public package contains data/docs only; no code. Data/docs are released under **CC BY 4.0** (consistent with the dataset/monograph provenance; confirm before external redistribution). Attribution: Fabricio da Silva / OmniMind Sovereign, with the sources above.
- The private mapping/audit trail (row IDs ↔ Kaggle run IDs/local files/hashes) is retained separately under access control; it is not published.

---

## 6. Redaction and privacy

Removed before publishing: API tokens/secrets, internal paths, session/chat IDs, Kaggle numeric run IDs (replaced by T/C row IDs), per-run token counts and costs, canary probe objects, exact run timestamps (dates retained), and any high-confidence secret-like strings. The source JSONs were scanned for paths/tokens/emails; the public files were scanned again. See `REDACTION.md` for details and residual risks.

---

## 7. Clinical/ethical notice

This is a **classification/stimulus-response model/agent study**, not human clinical research. There are no human participants, no clinical population, no diagnostic reference standard, and no blinded human clinical raters. Scores are heuristic/model-derived and may reflect coverage, quota/infrastructure artifacts, prompt sensitivity, context accumulation, and scoring heuristics. They must not be used for clinical, diagnostic, legal, insurance, or individual decisions, and they are not evidence of clinical validity, safety, or efficacy. Any clinical/patient-facing use requires separate ethical/legal review and human validation.

---

## 8. Integrity

Use `manifest_sha256.txt` to verify the public files. Recompute after any edit and update the manifest. The package is a point-in-time extract (retrieved 2026-12-12 UTC); re-query the Kaggle API if the task/version changes.