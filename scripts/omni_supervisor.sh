#!/usr/bin/env bash
# ============================================================================
# omni_supervisor — watchdog basal: aviso + correção + subida de daemons
#
# English: Basal watchdog for the worker topology. Every INTERVAL_S it
# probes the live endpoints (:8081 /soul/state, brains :8098/:8099
# /health, judge :8100 on tier xl) and the helper daemons' pidfiles
# (state_guard, swap_scheduler, archive_loop, pulse_sync). On any dead
# component it publishes an `ops.supervisor` event on the shared bus
# (the "aviso") and re-runs scripts/start_omni_worker.sh `up` — which is
# idempotent (skips live services) — in the background, rate-limited so a
# crash-loop cannot hammer the box. Writes a JSON snapshot to
# runtime_config/supervisor_status.json and appends to logs/supervisor.log.
# VRAM used/total is sampled each beat for OOM forensics.
#
# pt-BR: Watchdog basal da topologia do worker. A cada INTERVAL_S sonda os
# endpoints vivos (:8081 /soul/state, brains :8098/:8099 /health, judge
# :8100 no tier xl) e os pidfiles dos daemons auxiliares (state_guard,
# swap_scheduler, archive_loop, pulse_sync). Ao detectar qualquer
# componente morto, publica evento `ops.supervisor` no barramento (o
# "aviso") e re-executa scripts/start_omni_worker.sh `up` — idempotente,
# pula serviços vivos — em background, com rate-limit para evitar
# crash-loop. Grava snapshot JSON em runtime_config/supervisor_status.json
# e loga em logs/supervisor.log. VRAM usada/total é amostrada a cada
# batida para forense de OOM.
#
# Usage / Uso:
#   bash scripts/omni_supervisor.sh --once          # uma verificação
#   bash scripts/omni_supervisor.sh --loop [secs]   # loop (default 60)
#   bash scripts/omni_supervisor.sh status          # último snapshot
#
# Env: SUPERVISOR_INTERVAL_S (default 60)  SUPERVISOR_MIN_UP_INTERVAL_S
#      (default 300 — intervalo mínimo entre tentativas de `up`)
#      SUPERVISOR_MAX_UP_FAILURES (default 5 — após N falhas seguidas
#      só avisa, não tenta mais até recuperar)
# ============================================================================
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$REPO/logs"
PID_DIR="$REPO/runtime_config/pids"
STATUS_JSON="$REPO/runtime_config/supervisor_status.json"
mkdir -p "$LOG_DIR" "$PID_DIR" "$REPO/runtime_config"

if [[ -z "${VENV_PYTHON:-}" ]]; then
  for c in "$REPO/.venv/bin/python" /content/omni_worker/.venv/bin/python; do
    [[ -x "$c" ]] && VENV_PYTHON="$c" && break
  done
fi
VENV_PYTHON="${VENV_PYTHON:-python3}"

INTERVAL_S="${SUPERVISOR_INTERVAL_S:-60}"
MIN_UP_INTERVAL_S="${SUPERVISOR_MIN_UP_INTERVAL_S:-300}"
MAX_UP_FAILURES="${SUPERVISOR_MAX_UP_FAILURES:-5}"
API_PORT="${API_PORT:-8081}"
ANALYST_PORT="${ANALYST_PORT:-8098}"
EXECUTOR_PORT="${EXECUTOR_PORT:-8099}"
JUDGE_PORT="${JUDGE_PORT:-8100}"

# timestamp por linha (bug OW-AUD-022/agy: LOG fixo congelava no boot)
log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) [supervisor] $*"; }

port_open() { curl -s -o /dev/null -m 2 "http://127.0.0.1:$1${2:-/health}"; }
pid_alive()  { [[ -f "$PID_DIR/$1.pid" ]] && kill -0 "$(cat "$PID_DIR/$1.pid")" 2>/dev/null; }

UP_PID_FILE="$PID_DIR/.supervisor_up.pid"
LAST_UP_FILE="$PID_DIR/.supervisor_last_up"
FAIL_COUNT_FILE="$PID_DIR/.supervisor_fail_count"
CIRCUIT_FILE="$PID_DIR/.supervisor_circuit_open"
DEDUP_FILE="$PID_DIR/.supervisor_incident_dedup"
DEDUP_S="${SUPERVISOR_INCIDENT_DEDUP_S:-900}"

up_running() { [[ -f "$UP_PID_FILE" ]] && kill -0 "$(cat "$UP_PID_FILE")" 2>/dev/null; }

publish_event() { # event name + payload json
  OMNI_STATE_DIR="$REPO/data" PYTHONPATH="$REPO/src" \
    "$VENV_PYTHON" - "$1" "$2" <<'PY' 2>/dev/null || true
import json, sys, time
try:
    from omni_coworker.shared_workspace import bus
    bus.publish("ops.supervisor", {"ts": time.time(), "event": sys.argv[1],
                                   "detail": sys.argv[2]})
except Exception:
    pass
PY
}

trigger_up() { # reason
  local reason="$1" now last fails
  now=$(date +%s)
  last=0; [[ -f "$LAST_UP_FILE" ]] && last=$(cat "$LAST_UP_FILE" 2>/dev/null || echo 0)
  fails=0; [[ -f "$FAIL_COUNT_FILE" ]] && fails=$(cat "$FAIL_COUNT_FILE" 2>/dev/null || echo 0)
  if up_running; then
    log "[SKIP] up já em andamento (PID $(cat "$UP_PID_FILE"))" >> "$LOG_DIR/supervisor.log"
    return 0
  fi
  if [[ $((now - last)) -lt "$MIN_UP_INTERVAL_S" ]]; then
    log "[RATE] última tentativa há $((now - last))s < ${MIN_UP_INTERVAL_S}s — aguardando" >> "$LOG_DIR/supervisor.log"
    return 0
  fi
  if [[ "$fails" -ge "$MAX_UP_FAILURES" ]]; then
    log "[ALERTA] $fails falhas consecutivas de up — não tentando mais até recuperar" >> "$LOG_DIR/supervisor.log"
    if [[ ! -f "$CIRCUIT_FILE" ]]; then
      touch "$CIRCUIT_FILE"
      publish_event "up_circuit_open" "{\"reason\": \"$reason\", \"failures\": $fails}"
    fi
    return 1
  fi
  rm -f "$CIRCUIT_FILE"
  log "[CORRIGE] $reason → start_omni_worker.sh up (background)" >> "$LOG_DIR/supervisor.log"
  publish_event "up_triggered" "{\"reason\": \"$reason\"}"
  echo "$now" > "$LAST_UP_FILE"
  echo $((fails + 1)) > "$FAIL_COUNT_FILE"
  nohup setsid bash "$REPO/scripts/start_omni_worker.sh" up \
    >> "$LOG_DIR/supervisor_up.log" 2>&1 &
  echo $! > "$UP_PID_FILE"
  disown 2>/dev/null || true
}

check_once() {
  local down=() discovered=() vram=""
  if port_open "$API_PORT" /soul/state; then
    OMNI_STATE_DIR="$REPO/data" PYTHONPATH="$REPO/src" \
      "$VENV_PYTHON" -m omni_coworker.agency.doctor --check >/dev/null 2>&1 \
      || log "[DOCTOR] kernel_daemon estagnado — diagnóstico Gemma acionado" >> "$LOG_DIR/supervisor.log"
  else
    down+=("worker_api:8081")
  fi
  port_open "$ANALYST_PORT" || down+=("brain_analyst:8098")
  port_open "$EXECUTOR_PORT" || down+=("brain_executor:8099")
  if [[ "${OMNI_HW_TIER:-auto}" = "xl" ]] || [[ "${OMNI_JUDGE_BRAIN:-0}" = "1" ]]; then
    port_open "$JUDGE_PORT" || down+=("brain_judge:8100")
  fi
  for svc in state_guard swap_scheduler archive_loop pulse_sync; do
    pid_alive "$svc" || down+=("$svc")
  done
  # Descoberta dinâmica de daemons/timers extras registrados em runtime_config/pids/*.pid
  local pf svc
  for pf in "$PID_DIR"/*.pid; do
    [[ -e "$pf" ]] || continue
    svc=$(basename "$pf" .pid)
    case "$svc" in
      .*|worker_api|brain_analyst|brain_executor|brain_judge|omni_supervisor|state_guard|swap_scheduler|archive_loop|pulse_sync)
        continue ;;
    esac
    discovered+=("$svc")
    pid_alive "$svc" || down+=("$svc")
  done
  vram=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d ' ' || echo "n/a")

  local disc_csv; disc_csv=$(IFS=,; echo "${discovered[*]:-}")
  if [[ "${#down[@]}" -eq 0 ]]; then
    if [[ -s "$FAIL_COUNT_FILE" ]] && [[ "$(cat "$FAIL_COUNT_FILE")" != "0" ]] || [[ -f "$CIRCUIT_FILE" ]] || [[ -f "$DEDUP_FILE" ]]; then
      echo 0 > "$FAIL_COUNT_FILE"
      rm -f "$CIRCUIT_FILE" "$DEDUP_FILE"
      log "[OK] topologia recuperada — falhas resetadas" >> "$LOG_DIR/supervisor.log"
      publish_event "recovered" "{}"
    fi
    status_json "ok" "" "$vram" "$disc_csv"
    return 0
  fi

  local reason; reason=$(IFS=,; echo "${down[*]}")
  log "[DOWN] ${down[*]} (vram ${vram}MiB)" >> "$LOG_DIR/supervisor.log"
  status_json "degraded" "$reason" "$vram" "$disc_csv"
  # Dedup por assinatura de incidente (padrão soberano vagus): o mesmo
  # conjunto down não república por DEDUP_S — estado em DISCO porque o
  # refratário em memória se perde quando o próprio supervisor reinicia
  # (bug medido no soberano: 1 breach → 5 restarts/5 eventos).
  local sig last_sig now
  sig=$(printf '%s' "$reason" | tr ',' '\n' | sort | tr '\n' ',' )
  now=$(date +%s)
  last_sig=0
  [[ -f "$DEDUP_FILE" ]] && last_sig=$(awk -v s="$sig" -F'\t' '$1==s{print $2}' "$DEDUP_FILE" | tail -1 || echo 0)
  last_sig="${last_sig:-0}"
  if [[ $((now - last_sig)) -ge "$DEDUP_S" ]]; then
    publish_event "component_down" "{\"down\": [\"$(IFS=\",\"; echo "${down[*]}")\"]}"
    awk -v s="$sig" -F'\t' '$1!=s' "$DEDUP_FILE" 2>/dev/null > "$DEDUP_FILE.tmp" || true
    mv "$DEDUP_FILE.tmp" "$DEDUP_FILE" 2>/dev/null || true
    printf '%s\t%s\n' "$sig" "$now" >> "$DEDUP_FILE"
  fi
  trigger_up "$reason"
  return 1
}

status_json() { # state, reason, vram, discovered
  "$VENV_PYTHON" - "$1" "$2" "$3" "$STATUS_JSON" "${4:-}" <<'PY' 2>/dev/null || true
import json, sys, time
state, reason, vram, path, disc = sys.argv[1:6]
doc = {"ts": time.time(), "state": state, "down": reason.split(",") if reason else [],
       "discovered": [x for x in disc.split(",") if x],
       "vram_mib": vram, "pid_dir": "runtime_config/pids"}
try:
    with open(path, "w") as f:
        json.dump(doc, f, ensure_ascii=False)
except Exception:
    pass
PY
}

case "${1:-loop}" in
  status)
    [[ -f "$STATUS_JSON" ]] && cat "$STATUS_JSON" || echo "sem snapshot ainda"
    exit 0 ;;
  --once) check_once; exit $? ;;
  --loop)
    iv="${2:-$INTERVAL_S}"
    echo "[supervisor] loop ${iv}s — api :$API_PORT, brains :$ANALYST_PORT/:$EXECUTOR_PORT"
    while true; do
      check_once || true
      sleep "$iv"
    done ;;
  *) echo "uso: $0 [--loop [secs]|--once|status]"; exit 2 ;;
esac
