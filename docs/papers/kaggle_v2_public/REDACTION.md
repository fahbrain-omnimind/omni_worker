# Redaction / Privacy Note — Kaggle V10+V11 Public Validation Release

**Scope:** this package (`docs/papers/kaggle_v2_public/`) was built from private local JSONs for 10 task-v2 runs and 4 cleanroom runs. The goal was to publish model names, scores, coverage, and response-level data for monograph validation while removing secrets/internal details.

## 1. What was removed

- **API tokens/secrets:** any token-like values (`hf_...`, `ghp_...`, `github_pat_...`, `AKIA...`, `Bearer ...`, `api_key`/`token`/`secret`/`password` assignments) — none were found in the selected source JSONs by the scan, but the sanitizer/redaction patterns are applied as a precaution.
- **Internal paths:** absolute host paths (OS-specific temporary, home, and application directories), home-relative paths, repository-private paths, and similar absolute/private paths.
- **Identifiers:** Kaggle numeric run IDs (replaced by public T/C row IDs), session/chat IDs, chat names, canary probe objects/tokens, and internal output-session IDs.
- **Usage/cost detail:** per-run `input_tokens`/`output_tokens` and other token-count fields, `max_accumulated_input_tokens`, and per-run cost/usage aggregates. The public summary includes scores/coverage, not token/cost accounting.
- **Exact timestamps:** start/end timestamps are removed; only UTC dates (and, where useful, duration) are retained.
- **Pointers to missing private files:** `jsonl_file`/local path pointers are removed; V11 records are included inline.
- **Local raw file paths/counts:** `local_json_paths`, file-count indices, and private mapping data are not in the public package.

## 2. What remains (intentionally)

- Model names, organizations, dataset/row IDs, coverage status, scores, coverage counts, dates, durations.
- Response-level content: V10 scene responses/reasoning/flags/scores, cognitive module details/raw trial logs, 20 projective plates, 63 V11 records (utterances/responses/reasoning/latency/sanitized context audit), and summary scores.
- Sanitized metadata and context-reset audit (without canary objects/token counts/chat IDs).

This is intentional because the monograph validation requires inspecting responses and recomputing counts/aggregates, not just seeing final scores.

## 3. Scan method / results

- Source scan of the 19 selected private JSONs (10 task IDs including duplicate copies + 4 cleanroom) for absolute paths, token prefixes, Bearer keys, `api_key/token/secret/password` assignments, and emails: **0 matches** for these patterns.
- Public scan of `responses.jsonl` and `runs_summary.csv` for forbidden keys (`input_tokens`, `output_tokens`, `canary_probe`, `chat_id`, `chat_name`, `jsonl_file`, exact timestamps, local paths, session IDs) and secret/path patterns: **0 matches** (after sanitization).
- The public package was rebuilt with exact filenames for the task/cleanroom JSONs and verified: 14 rows, 10 task + 4 cleanroom; T03 no_result with blank score; C01 77.60 partial; C02–C04 full.

## 4. Residual risks / notes

- Response text may contain third-party/proprietary or clinically themed narrative. It is model-generated, not human clinical data, but institutional/legal review is still recommended before broad redistribution.
- Removing token counts/costs reduces auditability of resource usage; scores/coverage remain for validation. If cost/token audit is required, use the private mapping/access-controlled copies, not this public package.
- The private mapping (row ID ↔ Kaggle run ID/local file/hash) is retained separately under access control; it is not published. If a reader needs to link a public row to a private run, use the controlled audit path.
- The public package is a summary/response extract, not a raw-data reproduction package. Exact reproduction may require the harness/prompt/scorer versions and DB joins not included.
- No human participants/PHI are included in these model-generated responses; still avoid individual-level clinical use.

## 5. Integrity

Recompute SHA-256 for all public files and update `manifest_sha256.txt` after any edit. If any secret/path/session identifier is found later, remove/replace it, re-scan, and reissue with a new version/date.