#!/usr/bin/env bash
# ============================================================================
# run_cosmo_postfix_10k.sh — Continuous post-fix 10K Orbit/Cosmo campaign
#
# Runs `scripts/cosmo_queue_10k.py` in resumable 500-case batches (batch_01..20)
# under `--erika-mode alternating_gate` (alternating passive/baseline vs active
# 3a-O cognitive_gate on live :8099 E4B@8K + :8098 26B@80K + :8081 API).
#
# After each completed 500-case batch:
#   1. Appends a compact JSONL checkpoint to `data/cosmo_postfix_10k_20261206/progress.jsonl`
#   2. Triggers `bash scripts/archive_worker_state.sh` so Drive/local backup
#      immediately captures the batch (manifest + double SHA-256).
#   3. Checks GPU temperature and cools down 60s if >= 82 C.
# ============================================================================
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$REPO/.venv/bin/python"
OUT_DIR="${OUT_DIR:-$REPO/data/cosmo_postfix_10k_20261206}"
MODE="${ERIKA_MODE:-alternating_gate}"
START_BATCH="${START_BATCH:-1}"
END_BATCH="${END_BATCH:-20}"
PIDFILE="$REPO/runtime_config/pids/cosmo_postfix_10k.pid"

mkdir -p "$OUT_DIR" "$(dirname "$PIDFILE")" "$REPO/logs"
echo $$ > "$PIDFILE"
trap 'rm -f "$PIDFILE"' EXIT

echo "[cosmo_10k] Starting post-fix campaign: mode=$MODE batches=$START_BATCH..$END_BATCH out=$OUT_DIR"

for b in $(seq "$START_BATCH" "$END_BATCH"); do
  bpad="$(printf '%02d' "$b")"
  res="$OUT_DIR/batch_${bpad}/results.json"

  # Skip if already completed with >= 500 cases
  if [[ -f "$res" ]]; then
    n_done="$("$PY" -c "import json; d=json.load(open('$res')); print(len(d.get('cases', d) if isinstance(d, dict) else d))" 2>/dev/null || echo 0)"
    if [[ "${n_done:-0}" -ge 500 ]]; then
      echo "[cosmo_10k] batch_${bpad} already complete ($n_done cases) — skipping"
      continue
    fi
  fi

  # Thermal guard before starting batch
  temp="$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader,nounits 2>/dev/null | head -n1 | tr -d ' ')"
  if [[ -n "$temp" ]] && [[ "$temp" -ge 82 ]] 2>/dev/null; then
    echo "[cosmo_10k] GPU temp=${temp}C >= 82C — cooling 60s before batch_${bpad}"
    sleep 60
  fi

  echo "[cosmo_10k] === Running batch_${bpad} (500 cases, mode=$MODE) at $(date -u +%FT%TZ) ==="
  "$PY" "$REPO/scripts/cosmo_queue_10k.py" \
    --run-batch "$b" \
    --erika-mode "$MODE" \
    --toggle-interval 1 \
    --steer-superindex \
    --steer-alpha "${STEER_ALPHA:-0.003}" \
    --endpoint "http://127.0.0.1:8099" \
    --model "google/gemma-4-E4B-it-qat-q4_0-gguf" \
    --analyst-endpoint "http://127.0.0.1:8098" \
    --analyst-model "google/gemma-4-26B-A4B-it-qat-q4_0-gguf" \
    --api-url "http://127.0.0.1:8081" \
    --out-dir "$OUT_DIR"

  rc=$?
  echo "[cosmo_10k] batch_${bpad} exited rc=$rc at $(date -u +%FT%TZ)"

  "$PY" - "$bpad" "$res" "$OUT_DIR/progress.jsonl" "$rc" "$MODE" <<'PY'
import json, sys
from datetime import datetime, timezone
bpad, res_path, prog_path, rc, mode = sys.argv[1:6]
row = {"ts_utc": datetime.now(timezone.utc).isoformat(), "batch": f"batch_{bpad}", "mode": mode, "rc": int(rc)}
try:
    d = json.load(open(res_path))
    row["n_cases"] = len(d.get("cases", [])) if isinstance(d, dict) else len(d)
    if isinstance(d, dict) and "summary" in d:
        row["summary"] = d["summary"]
except Exception as e:
    row["error"] = str(e)
with open(prog_path, "a", encoding="utf-8") as f:
    f.write(json.dumps(row, ensure_ascii=False) + "\n")
print("[cosmo_10k] progress:", json.dumps(row, ensure_ascii=False))
PY

  # Trigger immediate backup checkpoint so completed 500-case batch is persisted
  if [[ "$rc" -eq 0 ]]; then
    echo "[cosmo_10k] Triggering archive_worker_state.sh checkpoint after batch_${bpad}..."
    bash "$REPO/scripts/archive_worker_state.sh" || echo "[cosmo_10k] archive warning (non-fatal)"
  fi
done

echo "[cosmo_10k] Campaign finished at $(date -u +%FT%TZ)"
