#!/usr/bin/env bash
# vm_daily_check.sh — protocolo diário de boot da VM (~24h efêmera).
# Checa: serviços, portas, bancos, cadência de eventos, invariantes de
# payload, fallbacks conhecidos. Saída: PASS/WARN/FAIL por item.
# Uso: bash scripts/vm_daily_check.sh [--verbose]
set -u
cd "$(dirname "$0")/.." || exit 1
V=${1:-}
ok=0; warn=0; fail=0
P() { ok=$((ok+1));  echo "  [PASS] $1"; }
W() { warn=$((warn+1)); echo "  [WARN] $1"; }
F() { fail=$((fail+1)); echo "  [FAIL] $1"; }
Vv() { [[ "$V" = "--verbose" ]] && echo "        $1"; }

# secrets locais (só se já não estiverem na env) — necessário p/ §6d Sonar
if [[ -z "${SONAR_TOKEN:-}" ]] && [[ -f /root/.config/omni_colab_secrets.env ]]; then
  set -a; source /root/.config/omni_colab_secrets.env; set +a
fi

echo "=== vm_daily_check $(date -u +%FT%TZ) ==="

echo "-- 1. Serviços (runtime_config/pids) --"
for s in worker_api brain_analyst brain_executor state_guard swap_scheduler \
         archive_loop pulse_sync omni_supervisor process_ledger; do
  p="runtime_config/pids/$s.pid"
  if [[ -f "$p" ]] && kill -0 "$(cat "$p")" 2>/dev/null; then
    P "$s vivo (PID $(cat "$p"))"
  else
    W "$s ausente/morto — supervisor deve respawnar em <60s se essencial"
  fi
done

echo "-- 2. Portas --"
for port in 8081 8098 8099 18098 18099; do
  if curl -s -o /dev/null --max-time 4 "http://127.0.0.1:$port/health" \
     || curl -s -o /dev/null --max-time 4 "http://127.0.0.1:$port/v1/models"; then
    P ":$port responde"
  else
    [[ "$port" -ge 18000 ]] && W ":$port (llama interno) sem resposta HTTP — verifique log" \
                          || F ":$port DOWN"
  fi
done

echo "-- 3. Bancos SQLite (data/) — integridade --"
for db in shared_workspace.sqlite node.db memtrias.sqlite somatic_probes.sqlite \
          integration_loop.sqlite; do
  f="data/$db"
  if [[ -f "$f" ]]; then
    r=$(.venv/bin/python -c "import sqlite3;print(sqlite3.connect('file:$f?mode=ro',uri=True).execute('PRAGMA quick_check').fetchone()[0])" 2>/dev/null)
    [[ "$r" = "ok" ]] && P "$db íntegro" || F "$db quick_check=$r"
  else
    W "$db ausente"
  fi
done

echo "-- 4. Cadência de eventos (shared_workspace.events) --"
.venv/bin/python - <<'PY'
import json, sqlite3, time
con = sqlite3.connect("file:data/shared_workspace.sqlite?mode=ro", uri=True)
now = time.time()
EXPECTED = {  # tópico -> idade máx aceitável (s). Ciclo ~60s; folga 3x.
    "kernel.metastability": 300, "kernel.soma": 300,
    "kernel.neutrosophic_channels": 300, "soul.dodeca": 600,
    "kernel.cycle": 300, "feedback.loop": 300,
}
for topic, maxage in EXPECTED.items():
    row = con.execute(
        "select ts, payload_json from events where topic=? order by rowid desc limit 1",
        (topic,)).fetchone()
    if not row:
        print(f"  [WARN] {topic}: nenhum evento")
        continue
    age = now - row[0]
    tag = "PASS" if age < maxage else "FAIL"
    print(f"  [{tag}] {topic}: último evento há {age:.0f}s")
    if topic == "kernel.metastability" and age < maxage:
        p = json.loads(row[1]); cap = p.get("capacity", {})
        # invariantes de payload — de-degenerescência round-4+5
        inv = {
            "cpu_headroom numérico": isinstance(cap.get("cpu_headroom"), (int, float)),
            "cpu_expandable_cores int": isinstance(cap.get("cpu_expandable_cores"), int),
            "channels.cpu_load": "cpu_load" in (p.get("channels") or {}),
            "coherence_info presente": p.get("coherence_info") is not None,
            "m_t.compute_headroom": "compute_headroom" in (p.get("m_t") or {}),
        }
        for k, v in inv.items():
            print(f"  [{'PASS' if v else 'FAIL'}] invariante: {k}")
    if topic == "kernel.neutrosophic_channels" and age < maxage:
        p = json.loads(row[1])
        chans = p.get("channels") or {}
        f_live = sum(1 for c in chans.values()
                     if isinstance(c, dict) and (c.get("F") or 0) > 0)
        print(f"  [{'PASS' if f_live >= 2 else 'WARN'}] F vivo em {f_live}/{len(chans)} canais (antes F≡0)")
PY

echo "-- 5. Fallbacks e fronteiras conhecidas --"
if .venv/bin/python -c "import omnimind_kernel_compute" 2>/dev/null; then
  P "kernel Rust omnimind_* importável"
else
  W "kernel Rust ausente — fallbacks Python ativos (aceitável, documentado)"
fi
n=$(grep -rc "noqa: BLE001" src/ scripts/ vendor/ 2>/dev/null | grep -v ':0' | wc -l)
P "$n arquivos com except broad justificado (noqa BLE001)"
Vv "boundary-legit esperados: daemon cycles, bateria fail-open, retry providers"

echo "-- 6. Estado coletado vs HEAD (reverter fantasma 00:46) --"
dirty=$(git status --short | grep -v '^??' | wc -l)
if [[ "$dirty" -gt 30 ]]; then
  W "$dirty arquivos modificados — muito alto; verificar se houve restore"
else
  P "$dirty arquivos modificados"
fi
unpushed=$(git log origin/master..HEAD --oneline 2>/dev/null | wc -l)
[[ "$unpushed" -gt 0 ]] && W "$unpushed commits não pusheados" || P "git sync origin"

echo "-- 6b. Process ledger (forense soberano) --"
led="data/process_ledger.jsonl"
if [[ -f "$led" ]]; then
  age=$(( $(date +%s) - $(date -r "$led" +%s) ))
  [[ "$age" -lt 10 ]] && P "ledger fresco (último evento há ${age}s)" \
                    || W "ledger velho (${age}s) — daemon parado?"
else
  W "process_ledger.jsonl ausente"
fi

echo "-- 6c. Backup Drive (arquivo horário) --"
drv="/content/drive/MyDrive/omni_worker_backups"
if ! mountpoint -q /content/drive 2>/dev/null; then
  W "Drive NÃO montado — backup cai em data/backups local"
elif [[ ! -d "$drv" ]]; then
  W "$drv ausente"
else
  orphans=$(find "$drv" -maxdepth 1 -name '.*.tmp' 2>/dev/null | wc -l)
  if [[ "$orphans" -gt 0 ]]; then
    osz=$(find "$drv" -maxdepth 1 -name '.*.tmp' -exec stat -c %s {} + 2>/dev/null | awk '{s+=$1} END {printf "%.1fGB", s/1e9}')
    W "$orphans .tmp órfãos no Drive ($osz de quota — uploads incompletos)"
  else
    P "0 .tmp órfãos no Drive"
  fi
  newest=$(ls -t "$drv"/omni_worker_*.tar.gz 2>/dev/null | head -1)
  if [[ -n "$newest" ]]; then
    age_s=$(( $(date +%s) - $(date -r "$newest" +%s) ))
    age_h=$(( age_s / 3600 ))
    if [[ "$age_h" -le 2 ]]; then
      if [[ -f "${newest%.tar.gz}.manifest.json" ]] && [[ -f "${newest%.tar.gz}.sha256" ]]; then
        P "arquivo fresco há ${age_h}h (manifest+sha256 presentes)"
      elif [[ "$age_s" -lt 1800 ]]; then
        P "arquivo há ${age_s}s — proveniência em voo (sha256 8GB via FUSE)"
      else
        W "arquivo fresco mas sem sidecars de verificação"
      fi
    else
      W "último arquivo há ${age_h}h — rotação horária parada?"
    fi
  else
    W "nenhum omni_worker_*.tar.gz no Drive"
  fi
fi

echo "-- 6d. SonarCloud (issues abertas vs baseline 55) --"
if [[ -z "${SONAR_TOKEN:-}" ]]; then
  Vv "SONAR_TOKEN ausente — seção Sonar pulada"
else
  sonar_n=$(curl -sS -m 10 -u "$SONAR_TOKEN:" \
    "https://sonarcloud.io/api/issues/search?organization=fahbrain-omnimind&componentKeys=fahbrain-omnimind_omni_worker&resolved=false&severities=BLOCKER,CRITICAL&ps=1" \
    | .venv/bin/python -c "import json,sys; print(json.load(sys.stdin).get('total',-1))" 2>/dev/null || echo -1)
  if [[ "$sonar_n" = "-1" ]] || [[ -z "$sonar_n" ]]; then
    W "SonarCloud inacessível ou resposta inválida"
  elif [[ "$sonar_n" -gt 55 ]]; then
    W "SonarCloud: $sonar_n issues BLOCKER+CRITICAL (baseline 55 em 2026-12-09 — regressão)"
  else
    P "SonarCloud: $sonar_n issues BLOCKER+CRITICAL (baseline 55)"
  fi
fi

echo "-- 7. Loops de fundo --"
pgrep -f "gemma_chat_worker" >/dev/null && P "gemma_chat_worker vivo" \
  || Vv "gemma_chat_worker parado (staging/chat_study)"
pgrep -f "opencode serve" >/dev/null && W "opencode serve vivo (suspeito do revert 00:46 — snapshots)" || true

echo ""
echo "=== RESULTADO: $ok PASS | $warn WARN | $fail FAIL ==="
[[ "$fail" -gt 0 ]] && exit 1 || exit 0
