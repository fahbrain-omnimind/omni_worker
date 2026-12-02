#!/usr/bin/env bash
# FASE IMPLEMENTAÇÃO — blanket empírico ancorado em dados humanos.
# Fatias disjuntas: KILO=loaders, AGY=módulo empírico+script, HERMES=testes contrato.
set -uo pipefail
cd /content/omni_worker
L=logs/audit_markov_blanket_20261202/fix
mkdir -p "$L"

agy -p "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_AGY_FIX.md e execute-o à risca." \
  --dangerously-skip-permissions --model gemini-4-hydrogen-high \
  > "$L/agy.log" 2>&1 &
AGY_PID=$!

kilo run --auto -m kilo/kilo-auto/free --dir /content/omni_worker \
  "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_KILO_FIX.md e execute-o à risca." \
  > "$L/kilo.log" 2>&1 &
KILO_PID=$!

hermes -z "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_HERMES_FIX.md e execute-o à risca." \
  --yolo --in /content/omni_worker \
  > "$L/hermes.log" 2>&1 &
HERMES_PID=$!

echo "agy=$AGY_PID kilo=$KILO_PID hermes=$HERMES_PID"
wait "$AGY_PID"; echo "agy exit=$?"
wait "$KILO_PID"; echo "kilo exit=$?"
wait "$HERMES_PID"; echo "hermes exit=$?"
