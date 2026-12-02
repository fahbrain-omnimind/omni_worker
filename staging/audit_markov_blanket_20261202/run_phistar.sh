#!/usr/bin/env bash
# FASE Φ* — três fatias disjuntas com contrato fixo:
#   KILO  = núcleo Rust puro (phi_star.rs em kernel_compute)
#   HERMES= módulo Python numpy de referência + testes
#   AGY   = binding PyO3 + maturin + script análise + paridade
# Depois: AGY revisa KILO+HERMES (wave 2), Devin revisa tudo.
set -uo pipefail
cd /content/omni_worker
L=logs/audit_markov_blanket_20261202/phistar
mkdir -p "$L"

kilo run --auto -m kilo/kilo-auto/free --dir /content/Doxihewu-OmniMind-Kernel \
  "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_KILO_PHISTAR_RS.md e execute-o à risca." \
  > "$L/kilo.log" 2>&1 &
KILO_PID=$!

hermes -z "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_HERMES_PHISTAR_PY.md e execute-o à risca." \
  --yolo --in /content/omni_worker \
  > "$L/hermes.log" 2>&1 &
HERMES_PID=$!

agy -p "Leia /content/omni_worker/staging/audit_markov_blanket_20261202/BRIEF_AGY_PHISTAR.md e execute-o à risca." \
  --dangerously-skip-permissions --model gemini-4-hydrogen-high \
  > "$L/agy.log" 2>&1 &
AGY_PID=$!

echo "kilo=$KILO_PID hermes=$HERMES_PID agy=$AGY_PID"
wait "$KILO_PID"; echo "kilo exit=$?"
wait "$HERMES_PID"; echo "hermes exit=$?"
wait "$AGY_PID"; echo "agy exit=$?"
