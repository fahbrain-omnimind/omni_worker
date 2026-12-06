# `shared_workspace` — Barramento Pub/Sub & Persistência SQLite / Shared Workspace Event Bus

**pt-BR:** Barramento de eventos compartilhado entre todos os subsistemas (`kernel_daemon`, `integration_loop`, `agency`, `orchestration`, `soma`) persistido em SQLite WAL (`data/shared_workspace.sqlite`).

**English:** Shared pub/sub event bus connecting all worker subsystems, persisted in SQLite WAL (`data/shared_workspace.sqlite`).

## Módulos & Contratos / Modules & Contracts
- `bus.py` — `publish(topic, payload)`, `latest(topic)`, `snapshot()` (último payload de cada tópico ativo).
- `store.py` — `append()`, `history(topic, n)`, `count(topic)` sobre `events(ts, topic, payload_json)`. Usado por `kernel_daemon/scheduler.py:_rehydrate_state_from_store()` e `kernel_hooks/host_state.py`.
- `schema.py`, `api.py` (endpoints HTTP sob `/workspace/*`).
