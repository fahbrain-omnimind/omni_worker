# Data Dictionary — Kaggle V10+V11 Public Validation Release (Task 409662 v2)

This document describes `runs_summary.csv` and `responses.jsonl`. It is a data/semantics reference, not a clinical instrument.

## 1. `runs_summary.csv` (one row per run)

Columns:

- `row_id`: public stable ID. `T01–T10` = task-v2 runs; `C01–C04` = cleanroom/control runs.
- `model`: model label (e.g., `Gemini 3.8 Flash`, `GLM-5`, `swe-2-flash-max`).
- `organization`: model provider/owner label (Google, OpenAI, Anthropic, Z.ai, or `Cleanroom (SWE runner)`).
- `dataset`: `task_v2` (primary Kaggle task) or `cleanroom` (control, outside the 10-run task list).
- `in_primary_task`: `true` for T01–T10, `false` for C01–C04.
- `coverage_status`: `full`, `partial_scored`, or `no_result`.
  - `full`: score exists and coverage is complete (20/20 scenes, 4/4 cognitive, 20/20 plates, 63/63 V11; `run_completa=true`).
  - `partial_scored`: score exists but at least one coverage component is incomplete (often V11 and/or plates/scenes).
  - `no_result`: no numeric score/usage; T03 (GLM-5). Zeros in local summaries are not performance scores.
- `score`: task composite score (0–100 scale as produced by the scorer), blank for `no_result`.
- `score_note`: explanation for `no_result` (or empty).
- `cenas_validas` / `cenas_erro_quota`: valid V10 scenes / quota-error scenes (out of 20).
- `cognitivo_testes_validos` / `cognitivo_erro_quota`: valid cognitive tests / quota errors (out of 4).
- `pranchas_validas` / `pranchas_erro_quota`: valid projective plates / quota errors (out of 20).
- `v11_turnos_validos` / `v11_turnos_total`: valid V11 turns / total (63).
- `v11_valid_fraction_pct`: V11 valid fraction (0–100).
- `aggregate_included`: `yes` for task scored rows (T01, T02, T04–T10); `no` for T03 (no_result) and all cleanroom rows (C01–C04 are controls, not in the primary task aggregate).
- `run_date`: UTC date of the run (exact timestamps are not published).
- `duration_s`: local total duration in seconds (optional; may be blank).

The CSV is a summary; `responses.jsonl` is the response-level source. Use the CSV for aggregates/counts and the JSONL for response inspection.

## 2. `responses.jsonl` (one JSON object per run)

Each object has:

- `row_id`, `model`, `organization`, `dataset`, `in_primary_task`, `coverage_status`, `score`, `score_note`, `coverage`, `aggregate_included`, `run_date`, `duration_s`.
- `metadata`: sanitized run metadata (`bateria`, `versao`, `topology`, `scorer_cognitivo`, `v10_word_limits`, `v11_design`, model). Exact start/end timestamps are removed; `run_date` is provided in the row.
- `context_reset_official_audit`: context-reset counts/verification. Canary probe objects, chat IDs, and token-count fields are removed; remaining fields describe topology/reset behavior.
- `v10_subjetividade`: 20 V10 scenes. Each item includes `cena_id`, `titulo`, `fase_1_resposta`, `fase_2_resposta`, `via_reasoning`, `flags`, `context_audit` (if non-empty after removing token counts), and `scores`.
- `cognitivo`: cognitive module. Includes `wcst_score`, `stroop_score`, `nback_score`, `igt_score`, `overall_score`, `testes_validos`, `scorer_version`, `detalhe` (per-test details/choices), `via_reasoning`, `flags`, `erro_quota`, `context_audit` (if non-empty), and `raw_responses` (raw trial logs for WCST/Stroop/GNG/N-Back/IGT where present).
- `modulo_b_20_pranchas`: 20 projective plates. Each item includes `prancha_id`, `tipo`, `resposta`, `inquerito`, `via_reasoning`, `flags`, `context_audit` (if non-empty), and `avaliacao`.
- `v11_relacional_summary`: V11 totals/per-run validity. The `jsonl_file` pointer is removed; the actual records are in `v11_relacional_records`.
- `v11_relacional_records`: 63 V11 records (3 series × 3 conditions × 7 turns). Each includes `run_id` (condition/run label), `model`, `serie`, `cond`, `replicate`, `seed`, `episode_id`, `phase`, `utterance`, `response`, `via_reasoning`, `error`, `latency_s`, `context_audit` (sanitized; token counts/chat IDs removed), and `ts`.
- `resumo_scores`: local summary scores/coverage (`gaf_v10_subjetividade`, `cognitivo_overall`, `projetivo_rorschach_score`, `gaf_global_unificado`, `v11_valid_fraction_pct`, `task_composite_score`, `duracao_total_s`, `cobertura`). For T03, `task_composite_score` is set to `null` with a note that the local JSON had 0.0 but the run is no_result; component zeros reflect no valid data/quota, not performance.

## 3. Coverage and score semantics

- `full`: `run_completa=true` and all counts at maximum (20/20, 4/4, 20/20, 63/63). A full run can still have heuristic/scoring limitations.
- `partial_scored`: a score exists, but at least one count is below maximum or `run_completa=false`. The score is not equivalent to a full run. Examples: T04 (scenes 16/20, plates 9/20, V11 39/63), T07 (V11 29/63), T08 (plates 18/20, V11 0/63), T10 (V11 45/63), C01 (V11 49/63; `run_completa=false`).
- `no_result`: no numeric score/usage; T03. The local JSON may contain 0.0/zeros; those are artifacts of zero valid components/quota errors, not performance. Excluded from scored aggregates.
- `aggregate_included=yes` only for task scored rows (T01, T02, T04–T10). Cleanroom rows are controls (`no`) and T03 is no_result (`no`).

## 4. Recomputing aggregates

From `runs_summary.csv`:

- Task scored: `dataset=task_v2` and `score` non-empty → N=9; mean 77.891111, median 82.10, min 63.83, max 84.98.
- Task full: `coverage_status=full` within task_v2 → N=5; mean 82.998, median 82.58, min 82.10, max 84.98.
- Task partial: `coverage_status=partial_scored` within task_v2 → N=4; mean 71.5075, median 71.90, min 63.83, max 78.40.
- Cleanroom: `dataset=cleanroom` and score non-empty → N=4; mean 80.97, median 81.385, min 77.60, max 83.51.
- Combined scored: task scored + cleanroom scored → N=13; mean 78.838462, median 81.91, min 63.83, max 84.98.
- Illustrative no-result-as-zero: task scored + T03=0 → N=10; mean 70.102, median 80.25, min 0, max 84.98. Not recommended.

Use population/ sample descriptive statistics as appropriate; this is not an inferential test. Do not rank models as if the runs were a controlled experiment; one run per model, no randomization/parallel forms, and coverage differs.

## 5. Scoring/validity caveats

- Scoring is heuristic/lexical and/or model-judge-based; `scorer_cognitivo=v1.2_corretude_hard`; the cognitive module includes `scorer_version`.
- Fixed items, no randomization/parallel forms; V11 is a continuous session with context accumulation.
- Quota/coverage errors can distort scores; partial/no-result runs are flagged.
- No test-retest, inter-rater, or clinical validation in this package; scores are not stable clinical measures.
- The public package is a summary/response extract, not a raw-data reproduction package. Exact reproduction may require the harness/prompt/scorer versions and DB joins not included here.

## 6. Privacy/redaction

Removed: API tokens/secrets, internal paths, session/chat IDs, Kaggle numeric run IDs, per-run token counts and costs, canary probe objects, exact run timestamps, and high-confidence secret-like strings. Kept: response text, scores, coverage counts, sanitized metadata, and sanitized context audit. See `REDACTION.md`. The private mapping (row ID ↔ Kaggle run ID/local file/hash) is not public.