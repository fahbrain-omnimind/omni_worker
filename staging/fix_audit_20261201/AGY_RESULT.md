# AGY RESULT — Correções Auditoria 2026-12-01 (Fatia A)

## Itens corrigidos

### 1. `src/omni_coworker/orchestration/governance.py`
- `governance.py:27` → Adicionado `import logging` e `logger = logging.getLogger(__name__)`.
- `governance.py:151-154` (`TrustSystem._load`) → Adicionado `logger.exception("trust scores load failed")` (equivale a `error` + traceback, atendendo `ruff` `G201`); preserva `self._scores` em memória se já populado (`if not self._scores: self._scores = {}`).
- `governance.py:162-163` (`TrustSystem._save_scores`) → Adicionado `logger.exception("trust scores save failed")` antes do cleanup de `.tmp`.
- `governance.py:292-293` (`QuarantineSystem._save`) → Adicionado `logger.exception("quarantine persist failed")` antes do cleanup de `.tmp`.
- `governance.py:480-488` (`CircuitBreaker._read_store`) → Checa `if not path.exists(): return {}` dentro do `try` e loga `logger.exception("circuit breaker store read failed")` em falhas de leitura/parse, mantendo `{}` (fail-open; o módulo não usa `OMNI_GATE_FAIL_CLOSED`).

### 2. `src/omni_coworker/orchestration/swap_scheduler.py`
- `swap_scheduler.py:26-30` → Adicionado `import logging` e `logger = logging.getLogger(__name__)`.
- `swap_scheduler.py:51-53` (`_executor_activations`) e `swap_scheduler.py:111-113` (`SwapScheduler.tick`) → Adicionado `logger.debug("executor health check failed", exc_info=True)` mantendo fallback `None`.
- `swap_scheduler.py:100-102` (`SwapScheduler.tick` modulação) → Adicionado `logger.debug("modulation failed: %s", e)` antes de `self.state["modulation"] = None`.
- `swap_scheduler.py:124-126` (`POST /erika/unload`) → Adicionado `logger.warning("erika unload POST failed", exc_info=True)` antes de `ok = False`.
- `swap_scheduler.py:139-141` (`POST /erika/reload`) → Adicionado `logger.warning("erika reload POST failed", exc_info=True)` antes de `ok = False`.

### 3. `src/omni_coworker/server/erika_torch_server.py`
- `erika_torch_server.py:263-264` (`_compute_motor_and_mps_telemetry`, referenciado como ~481 no brief) → Substituído `pass` por `logger.exception("motor/mps telemetry failed")` mantendo retorno dos dicts zerados.
- `erika_torch_server.py:294-296` (`_summarize_attention`) → Adicionado `logger.exception("attention summary failed")` mantendo `{}`.
- `erika_torch_server.py:629-630` (`_generate` / captura `prompt_hidden`) → Substituído `pass` por `logger.debug("prompt_hidden capture failed", exc_info=True)`.

### 4. `src/omni_coworker/narrative/life_story.py`
- `life_story.py:84-115` (`LifeStory._persist`) → Alterado para retornar `bool` (`True` no sucesso, `False` na falha com `logger.exception("Failed to persist narrative event")`) e fechamento garantido de `con` via `finally`. **Decisão de contrato**: os callers existentes (`inscribe_narrative_event`, `add_event`, `resignify_past`) não tratam exceção e devem preservar comportamento fail-open e assinaturas públicas; retornar `bool` em `_persist` torna a falha observável sem quebrar o fluxo nem alterar assinaturas públicas.
- `life_story.py:117-140` (`LifeStory._load_from_disk`) → Fechamento de `con` em `finally`; erro de parse separado com `except json.JSONDecodeError: logger.exception("life story load failed: corrupt JSON")` e demais erros em `except Exception: logger.exception("life story load failed")`.

### 5. `src/omni_coworker/psychology/desire_engine.py`
- `desire_engine.py:218-220` (`DesireEngine.compute`) → Adicionado `logger.warning("desire compute failed: %s", e)` antes de `intensity = 0.0`.

### 6. Testes de regressão
- Criado `tests/test_audit_fix_agy_regression.py` com 9 testes cobrindo todos os itens acima (`caplog` + `monkeypatch`, sem GPU/modelo e sem tocar processos vivos).

## Itens pulados
- Nenhum.

## Resultado dos testes e lint
- `.venv/bin/ruff check src/omni_coworker/orchestration/governance.py src/omni_coworker/orchestration/swap_scheduler.py src/omni_coworker/server/erika_torch_server.py src/omni_coworker/narrative/life_story.py src/omni_coworker/psychology/desire_engine.py tests/test_audit_fix_agy_regression.py` → **All checks passed!** (exit 0).
- `PYTHONPATH=src .venv/bin/python -m pytest tests/test_audit_fix_agy_regression.py -x -q` → **9 passed in 2.42s**.
- `PYTHONPATH=src .venv/bin/python -m pytest tests/test_governance_persistence.py tests/test_swap_scheduler.py tests/test_narrative.py tests/test_loop_governance.py tests/test_desire_epsilon.py tests/test_desire_hawking.py -x -q` → **30 passed, 1 warning in 14.51s** (warning pré-existente de `pandas`/`bottleneck`).
