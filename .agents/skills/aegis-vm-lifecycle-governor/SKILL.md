---
name: aegis-vm-lifecycle-governor
description: Governança de durabilidade, SQLite WAL, snapshots atômicos, logs e sincronização GitHub/GitLab para a VM efêmera (~24h) do omni_worker. Use ao operar state_guard, restart de daemons, auditoria de bancos SQLite ou rotação de logs.
---

# Aegis VM Lifecycle Governor (`omni_worker`)

## Regras Operacionais na VM Efêmera
1. **Proteção de Bancos SQLite em Produção (`WAL`):**
   - Nunca copiar `.sqlite` com `shutil.copytree` puro incluindo `-wal`/`-shm` voláteis.
   - `store/state_guard.py` usa `_copy_state_tree_safe()`: exclui `*-wal`, `*-shm`, `*-journal` no `copytree` e gera cópia consistente via `sqlite3.Connection.backup()`.
2. **Durabilidade Contínua (GitHub + GitLab + Drive):**
   - `scripts/archive_worker_state.sh` (1h) empacota estado no Drive.
   - `scripts/pulse_dashboard_sync.sh` (30min) atualiza `docs/data/dashboard/latest.json` e faz push para `origin` (GitHub) e `gitlab` (GitLab).
   - Sempre commitar e dar push em lotes atômicos após validar testes.
3. **Restart Seguro de Serviços em Runtime:**
   - Antes de reiniciar `worker_api` (`:8081`) ou `swap_scheduler`, confirmar que os servidores Gemma (`:8098`, `:8099`) permanecem intactos (não reiniciar `llama-server` sem necessidade para não perder warmup/KV).
   - Após restart, auditar `http://127.0.0.1:8081/kernel/daemon`, `logs/worker_api_8081.log` e os últimos eventos de `feedback.loop` em `data/shared_workspace.sqlite`.
4. **Higiene de Logs:**
   - Evitar flood de `WARNING` em loops de 60s (usar rate-limit em `bion_alpha_function` e `logging.basicConfig` em daemons CLI como `swap_scheduler`).
