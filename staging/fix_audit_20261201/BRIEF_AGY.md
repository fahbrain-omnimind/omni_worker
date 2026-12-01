# BRIEF AGY — Correções Auditoria 2026-12-01 (Fatia A)

Você é o agente AGY corrigindo achados **BUG REAL** da auditoria do OmniWorker.
Trabalhe SOMENTE nos arquivos listados abaixo. NÃO commite, NÃO rode `git add/commit`,
NÃO toque em nenhum outro arquivo de `src/` ou `tests/` além do seu arquivo de teste.

## Contexto

- Repo: `/content/omni_worker` — pacote `src/omni_coworker/`.
- Testes: `cd /content/omni_worker && PYTHONPATH=src .venv/bin/python -m pytest tests/ -x -q`
- Lint: `ruff check <arquivos>`.
- Padrão do repo: docstrings bilíngues EN/pt-BR; logging via `logging.getLogger(__name__)`.
- REGRA: fixes são **adicionar logging** / preservar estado em memória,
  mantendo comportamento fail-open. NÃO mude lógica de fallback,
  NÃO remova `except`, NÃO altere assinaturas públicas.
- `orchestration/governance.py` e `orchestration/swap_scheduler.py` ainda NÃO
  têm logger — adicione `import logging` + `logger = logging.getLogger(__name__)`.
  `server/erika_torch_server.py` já tem `logger = logging.getLogger("erika_torch")`;
  `narrative/life_story.py` e `psychology/desire_engine.py` já têm
  `logger = logging.getLogger(__name__)`.
- ATENÇÃO: `swap_scheduler.py` e `erika_torch_server.py` estão rodando em
  produção local — edite o código mas NÃO reinicie processos, NÃO mate
  processos, NÃO rode scripts de serviço.

## Arquivos e itens (todos BUG REAL confirmados)

### 1. `src/omni_coworker/orchestration/governance.py` — 4 itens

- ~linha 148 `TrustSystem._load`: `except Exception` zera `self._scores = {}`
  silenciosamente — perde scores persistidos. Corrija: `logger.error("trust scores load failed", exc_info=True)`
  e preserve scores em memória quando existirem (só zere se realmente vazio);
  o fallback `self._node_db().get_trust_scores()` já existe — mantenha.
- ~linha 157 `_save_scores`: escrita atômica falha com `pass` após cleanup de
  tmp — `logger.error("trust scores save failed", exc_info=True)` (o cleanup
  interno pode ficar `pass` ou `logger.debug`).
- ~linha 286 `_save` (quarantine records): mesmo padrão —
  `logger.error("quarantine persist failed", exc_info=True)` (quarentena é crítico).
- ~linha 476 `CircuitBreaker._read_store`: `except Exception` retorna `{}` —
  estado do breaker perdido. `logger.error("circuit breaker store read failed", exc_info=True)`;
  manter `{}` (fail-open) mas com rastro — se o módulo tiver convenção
  fail-closed (`OMNI_GATE_FAIL_CLOSED`), siga-a.

### 2. `src/omni_coworker/orchestration/swap_scheduler.py` — 4 itens

- ~linha 96: `except Exception` no bloco de modulação seta
  `self.state["modulation"] = None` sem log —
  `logger.debug("modulation failed: %s", e)` antes do fallback.
- ~linha 106: `except Exception` em `_executor_activations()` → `acts = None`
  sem log — `logger.debug("executor health check failed", exc_info=True)`.
- ~linha 118: `except Exception` no POST `/erika/unload` → `ok=False` sem log —
  `logger.warning("erika unload POST failed", exc_info=True)`.
- ~linha 132: `except Exception` no POST `/erika/reload` → `ok=False` sem log —
  `logger.warning("erika reload POST failed", exc_info=True)`.

### 3. `src/omni_coworker/server/erika_torch_server.py` — 3 itens

- ~linha 294 `_summarize_attention`: engole qualquer erro e retorna `{}` —
  `logger.exception("attention summary failed")` (ou debug; o servidor é
  latência-sensível, `logger.debug(..., exc_info=True)` também aceitável —
  prefira `exception` se for caminho raro).
- ~linha 481 `_compute_motor_and_mps_telemetry`: `except Exception: pass`
  retorna dicts zerados silenciosamente (telemetria motor/mps zerada) —
  P0: `logger.exception("motor/mps telemetry failed")` mantendo os dicts
  zerados como fallback.
- ~linha 628: captura de `prompt_hidden` (feature opcional) engole erro com
  `pass` — `logger.debug("prompt_hidden capture failed", exc_info=True)`.

### 4. `src/omni_coworker/narrative/life_story.py` — 2 itens

- ~linha 106 `_persist`: `except Exception` loga `logger.error` mas NÃO
  re-lança — chamador acha que persistiu e evento narrativo se perde.
  Correção: `logger.exception` + re-raise (`raise`) OU retornar `bool` de
  sucesso — ANTES de escolher, verifique os callers de `_persist`/
  `inscribe_narrative_event` no arquivo e no repo; prefira a mudança mínima
  que torne a falha observável sem quebrar o fluxo (se callers não tratam
  exceção, retorne `False`/`{"persisted": False}` em vez de raise — decida
  pelo contrato existente e documente no RESULT.md).
- ~linha 127 `_load_from_disk`: falha silenciosa inicializa `LifeStory`
  vazia — `logger.exception("life story load failed")`; primeira execução
  (arquivo inexistente) pode continuar fail-open, mas erro de parse/IO real
  deve ser distinguível no log.

### 5. `src/omni_coworker/psychology/desire_engine.py` — 1 item

- ~linha 218 `compute`: `except Exception` define `intensity=0.0` sem log —
  `logger.warning("desire compute failed: %s", e)` antes do fallback.

## Testes de regressão (obrigatório)

Crie `tests/test_audit_fix_agy_regression.py` (pytest + `caplog` +
`monkeypatch`, estilo de `tests/test_kernel_loop_regression.py`):

- `governance.py`: `_load`/`_save_scores`/quarantine/`_read_store` falhando
  → loga e mantém comportamento (scores preservados em memória, etc.).
- `swap_scheduler.py`: modular `latest_modulation` falhando → `modulation`
  None + log; POST unload/reload falhando → `ok=False` + log.
- `erika_torch_server.py`: `_summarize_attention` e
  `_compute_motor_and_mps_telemetry` forçados a falhar → retorno default +
  log (monkeypatch para não precisar de GPU/modelo).
- `life_story.py`: `_persist` falhando → comportamento novo (raise ou flag)
  + log; `_load_from_disk` com JSON corrompido → loga.
- `desire_engine.py`: compute com dados que quebram comparação →
  `intensity=0.0` + log.

## Verificação final

```bash
cd /content/omni_worker
PYTHONPATH=src .venv/bin/python -m pytest tests/test_audit_fix_agy_regression.py -x -q
PYTHONPATH=src .venv/bin/python -m pytest tests/test_governance_persistence.py tests/test_swap_scheduler.py -x -q 2>/dev/null || true
ruff check src/omni_coworker/orchestration/governance.py src/omni_coworker/orchestration/swap_scheduler.py src/omni_coworker/server/erika_torch_server.py src/omni_coworker/narrative/life_story.py src/omni_coworker/psychology/desire_engine.py tests/test_audit_fix_agy_regression.py
```

Se `tests/test_swap_scheduler.py` não existir, rode os testes de governance
existentes (`ls tests/ | grep -i gov`).

Ao terminar, escreva `staging/fix_audit_20261201/AGY_RESULT.md` com:
itens corrigidos (arquivo:linha → ação), itens pulados (motivo), resultado
dos testes. Conciso.
