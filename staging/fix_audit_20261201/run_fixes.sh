#!/usr/bin/env bash
# Dispara KILO, HERMES e AGY em paralelo — fatias disjuntas da auditoria 2026-12-01.
# Cada um edita SOMENTE seus arquivos + seu teste de regressão (ver BRIEF_*.md).
set -uo pipefail
cd /content/omni_worker
L=logs/fix_audit_20261201
mkdir -p "$L"

kilo run --auto -m kilo/kilo-auto/free --dir /content/omni_worker \
  "Leia /content/omni_worker/staging/fix_audit_20261201/BRIEF_KILO.md e execute-o à risca. Ao final grave staging/fix_audit_20261201/KILO_RESULT.md." \
  > "$L/kilo.log" 2>&1 &
KILO_PID=$!

hermes -z "Leia /content/omni_worker/staging/fix_audit_20261201/BRIEF_HERMES.md e execute-o à risca. Ao final grave staging/fix_audit_20261201/HERMES_RESULT.md." \
  --yolo --in /content/omni_worker \
  > "$L/hermes.log" 2>&1 &
HERMES_PID=$!

agy -p "Leia /content/omni_worker/staging/fix_audit_20261201/BRIEF_AGY.md e execute-o à risca. Ao final grave staging/fix_audit_20261201/AGY_RESULT.md." \
  --dangerously-skip-permissions --model gemini-4-hydrogen-high \
  > "$L/agy.log" 2>&1 &
AGY_PID=$!

echo "kilo=$KILO_PID hermes=$HERMES_PID agy=$AGY_PID"
wait "$KILO_PID"; echo "kilo exit=$?"
wait "$HERMES_PID"; echo "hermes exit=$?"
wait "$AGY_PID"; echo "agy exit=$?"
