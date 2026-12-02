#!/usr/bin/env bash
# Dispara AGY, KILO e HERMES em paralelo — FASE AUDITORIA do markov blanket
# (somente leitura + relatórios em staging/audit_markov_blanket_20261202/).
set -uo pipefail
cd /content/omni_worker
L=logs/audit_markov_blanket_20261202
mkdir -p "$L"

agy -p "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_AGY.md e execute-o à risca. Somente leitura de código + o relatório final." \
  --dangerously-skip-permissions --model gemini-4-hydrogen-high \
  > "$L/agy.log" 2>&1 &
AGY_PID=$!

kilo run --auto -m kilo/kilo-auto/free --dir /content/omni_worker \
  "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_KILO.md e execute-o à risca. Somente leitura de dados + o relatório final." \
  > "$L/kilo.log" 2>&1 &
KILO_PID=$!

hermes -z "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_HERMES.md e execute-o à risca. Somente leitura de dados + o relatório final." \
  --yolo --in /content/omni_worker \
  > "$L/hermes.log" 2>&1 &
HERMES_PID=$!

echo "agy=$AGY_PID kilo=$KILO_PID hermes=$HERMES_PID"
wait "$AGY_PID"; echo "agy exit=$?"
wait "$KILO_PID"; echo "kilo exit=$?"
wait "$HERMES_PID"; echo "hermes exit=$?"
