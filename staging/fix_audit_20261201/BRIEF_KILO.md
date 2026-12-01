# BRIEF KILO — Correções Auditoria 2026-12-01 (Fatia K)

Você é o agente KILO corrigindo achados **BUG REAL** da auditoria do OmniWorker.
Trabalhe SOMENTE nos arquivos listados abaixo. NÃO commite, NÃO rode `git add/commit`,
NÃO toque em nenhum outro arquivo de `src/` ou `tests/` além do seu arquivo de teste.

## Contexto

- Repo: `/content/omni_worker` — pacote `src/omni_coworker/`.
- Testes: `cd /content/omni_worker && PYTHONPATH=src .venv/bin/python -m pytest tests/ -x -q`
- Lint: `ruff check <arquivos>` (binário em `.venv/bin/ruff` ou `python -m ruff`).
- Padrão do repo: docstrings bilíngues EN/pt-BR; logging via `logging.getLogger(__name__)`.
- REGRA: a maioria dos fixes é **adicionar logging** (`logger.warning`/`error`/`exception`
  com `exc_info=True` onde útil) mantendo o comportamento fail-open. NÃO mude a lógica
  de fallback, NÃO remova `except`, NÃO altere assinaturas públicas.
- Onde o arquivo ainda não tem logger, adicione `import logging` +
  `logger = logging.getLogger(__name__)` no topo (respeitando imports existentes).
- Exceção: os itens de `external_cli_agent.py` marcados como persistência exigem
  adicionalmente manter o estado em memória mesmo quando `_save` falha (ver abaixo).

## Arquivos e itens (todos BUG REAL confirmados)

### 1. `src/omni_coworker/agents/external_cli_agent.py` — 11 itens

Adicione `import logging` + `logger = logging.getLogger(__name__)` se ausente.

Circuit breaker CLI — falhas de persistência hoje são `except Exception: pass`
silenciosos. Corrija mantendo fail-open mas com log e estado em memória consistente:

- `_kill_process_group()` (~linha 227): no `except` do `proc.kill()` fallback,
  adicione `logger.warning("kill failed pid=%s", getattr(proc, "pid", "?"), exc_info=True)`.
- `ExternalCLIAgent.execute()` (~linha 764): no `except` ao redor de
  `circuit_breaker.is_available()`, adicione `logger.warning("circuit breaker check failed; treating as open", exc_info=True)`
  e trate como breaker aberto (retorne payload de erro / não execute) — ou, se
  `OMNI_GATE_FAIL_CLOSED` não estiver setado, log + prossegue mas com
  `logger.warning`. Escolha a opção fail-safe documentada no relatório:
  "Logar erro e tratar como breaker aberto ou raise se OMNI_GATE_FAIL_CLOSED=1".
- `ExternalCLIAgent.execute()` (~linha 808): no `except` de
  `record_success/record_failure`, `logger.warning(..., exc_info=True)`.
- `_cb_state_path()` (~linha 842): no `except` do `mkdir`,
  `logger.error("cb state dir unavailable", exc_info=True)`; se o dir não puder ser
  criado, use fallback explícito `/tmp` ou levante `RuntimeError` — prefira o mais
  simples que não quebre o fluxo (ver relatório: "lançar RuntimeError ou usar fallback /tmp explícito").
- `_cb_save()` (~linha 866): no `except`, `logger.error("cb state save failed", exc_info=True)`;
  se `os.getenv("OMNI_GATE_FAIL_CLOSED")` tratar como estrito.
- `CLICircuitBreaker._load()` (~linha 927): fail-open é VÁLIDO — apenas adicione
  `logger.debug("cb state load failed", exc_info=True)` (opcional, baixo custo).
- `CLICircuitBreaker._save()` (~linha 942): `logger.error("cb state persist failed", exc_info=True)`.
- `CLICircuitBreaker._publish()` (~linha 956): fail-open VÁLIDO —
  `logger.debug` opcional.
- `CLICircuitBreaker.record_success()` (~linha 992): no `except`,
  `logger.error(..., exc_info=True)`; garanta que `self._state="closed"` e
  `self._failures=0` permaneçam em memória mesmo se `_save` falhar
  (o estado em memória deve ser atualizado ANTES do `_save`, ou num `finally`).
- `CLICircuitBreaker.record_failure()` (~linha 1008): idem —
  `self._failures += 1` e atualização de `self._state` devem ocorrer em memória
  mesmo quando `_save()` falha; logar `logger.error`.
- `CLICircuitBreaker.reset()` (~linha 1018): garantir `self._state="closed"` e
  `self._failures=0` em memória antes de `_save`; `logger.error` no except.
- `ShellCLIAdapter.run()` (~linha 401): exceção de spawn — logar
  `logger.warning("cli spawn failed: %s", exc, exc_info=True)` (ou o nível coerente
  com o tratamento existente — ver contexto).
- `ShellCLIAdapter.run()` (~linha 414): timeout — logar
  `logger.warning("cli run timeout", exc_info=True)`.

### 2. `src/omni_coworker/activation_beta/spiking_glial.py` — 1 item

- `_raw_signal()` (~linha 100): antes de `return 0.0` no except, adicione log
  (`logger.debug` ou `warning` conforme criticidade — a função alimenta sinal
  glial; prefira `logger.debug(..., exc_info=True)`). Adicione logger se ausente.

### 3. `src/omni_coworker/kernel_hooks/host_state.py` — 2 itens

- `_f()` (~linha 26): `except (TypeError, ValueError)` retorna `default` em
  silêncio — usado em TODO `build_host_state`; zeros silenciosos corrompem o
  vetor afetivo 28d. Adicione `logger.debug("host_state._f failed key=%s: %s", key, e)`
  antes do return (inclua `import logging` + logger).
- `collect_kernel_bundle()` (~linha 40): `except Exception: return {}` sem log —
  adicione `logger.debug("kernel.cycle bundle unavailable", exc_info=True)` antes
  do `return {}`. (Nota: `integration_loop/adapters.py` já foi corrigido em commit
  anterior com o mesmo padrão — NÃO edite adapters.py.)

## Testes de regressão (obrigatório)

Crie `tests/test_audit_fix_kilo_regression.py` no estilo de
`tests/test_kernel_loop_regression.py` (pytest + `caplog` + `monkeypatch`):

- Para cada grupo, um teste que força a exceção (monkeypatch) e assere que
  (a) o log esperado aparece em `caplog.text` e (b) o comportamento fail-open
  se mantém (mesmo retorno/estado).
- Para o circuit breaker: teste que `record_failure` com `_save` falhando
  ainda incrementa `self._failures` em memória; `record_success` fecha em
  memória; `reset` zera em memória.
- Para `host_state._f`: teste que valor inválido retorna default E loga.
- Para `collect_kernel_bundle`: teste que exceção retorna `{}` E loga.
- Para `spiking_glial._raw_signal`: teste do caminho de exceção logando.

Cubra no mínimo os itens de `external_cli_agent.py` (breaker persistência),
`host_state.py` (2 itens) e `spiking_glial.py`. Não precisa testar cada um dos
11 itens separadamente — agrupe logicamente.

## Verificação final (rode antes de terminar)

```bash
cd /content/omni_worker
PYTHONPATH=src .venv/bin/python -m pytest tests/test_audit_fix_kilo_regression.py -x -q
PYTHONPATH=src .venv/bin/python -m pytest tests/test_cli_circuit_breaker.py tests/test_external_cli.py -x -q
ruff check src/omni_coworker/agents/external_cli_agent.py src/omni_coworker/kernel_hooks/host_state.py src/omni_coworker/activation_beta/spiking_glial.py tests/test_audit_fix_kilo_regression.py
```

Ao terminar, escreva um resumo em `staging/fix_audit_20261201/KILO_RESULT.md`
com: itens corrigidos (arquivo:linha → ação), itens pulados (com motivo),
resultado dos testes. Seja conciso.
