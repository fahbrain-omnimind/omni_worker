# BRIEF HERMES — Correções Auditoria 2026-12-01 (Fatia H)

Você é o agente HERMES corrigindo achados **BUG REAL** da auditoria do OmniWorker.
Trabalhe SOMENTE nos arquivos listados abaixo. NÃO commite, NÃO rode `git add/commit`,
NÃO toque em nenhum outro arquivo de `src/` ou `tests/` além do seu arquivo de teste.

## Contexto

- Repo: `/content/omni_worker` — pacote `src/omni_coworker/`.
- Testes: `cd /content/omni_worker && PYTHONPATH=src .venv/bin/python -m pytest tests/ -x -q`
- Lint: `ruff check <arquivos>`.
- Padrão do repo: docstrings bilíngues EN/pt-BR; logging via `logging.getLogger(__name__)`.
- REGRA: a maioria dos fixes é **adicionar logging** mantendo o comportamento
  fail-open/fail-safe. NÃO mude a lógica de fallback, NÃO remova `except`,
  NÃO altere assinaturas públicas, NÃO mude decisões de recusa do safety gate
  além do que está especificado (fail-closed só onde indicado).
- `safety/gate.py` e `shared_workspace/store.py`, `soma/probe.py`,
  `memory/provenance.py`, `psychology/scars.py` ainda NÃO têm logger —
  adicione `import logging` + `logger = logging.getLogger(__name__)`.
  `safety/matrix.py`, `psychoanalysis/bion_alpha_function.py`,
  `psychology/hawking_motivation.py` já têm `logger`.

## Arquivos e itens (todos BUG REAL confirmados — AUDIT_HIGH_2A1/2A2/2B1/2B2 + MEDIUM_1)

### 1. `src/omni_coworker/safety/gate.py` — 6 itens (CRÍTICO: camada de segurança)

- ~linha 18: `except Exception` no import opcional de `ConstitutionalGate` —
  adicione `logger.warning("ConstitutionalGate unavailable", exc_info=True)`.
- ~linha 42: falha ao instanciar gate define `_GATE_FAILED` e retorna `None` sem
  logar — adicione `logger.error("safety gate init failed", exc_info=True)` com
  contexto (db_path/tipo de exceção se disponível).
- ~linha 71: em `_apply_refusal_contract`, erro no `classify_refusal_context`
  cai em fallback de tags duras sem log — logar o erro do primeiro try
  (`logger.warning(..., exc_info=True)`) e, se a segunda tentativa também falhar,
  logar também.
- ~linha 79: segundo `except Exception` (fallback de tags duras) com `pass` —
  REMOVER o `pass` silencioso: logar `logger.error("refusal hard-tags fallback failed", exc_info=True)`
  e, em caso de dúvida, falhar fechado — verifique como o módulo já trata
  `OMNI_GATE_FAIL_CLOSED` (grep no repo) e siga o mesmo padrão; se não houver
  padrão, mantenha fail-open mas com log explícito.
- ~linha 100: `except Exception` externo de `_apply_refusal_contract` com `pass`
  — o contrato de recusa pode ser bypassado sem rastro. Logar
  `logger.exception("refusal contract failed")` e aplicar política explícita
  (respeitar `OMNI_GATE_FAIL_CLOSED` se existir no módulo/código).
- ~linha 140: `_apply_pedagogical` engole erro do motor pedagógico com `pass` —
  `logger.exception("pedagogical layer failed")`; manter resultado anterior
  (fail-open documentado) mas com rastro.

### 2. `src/omni_coworker/safety/matrix.py` — 1 item

- ~linha 16: import opcional de `PermissionMatrix` falha silenciosamente —
  `logger.warning("PermissionMatrix unavailable", exc_info=True)`.

### 3. `src/omni_coworker/shared_workspace/store.py` — 1 item

- `_provenance` (~linha 81): erro ao gerar envelope MINJA retorna envelope
  default `guard_error` sem logar — `logger.exception("provenance envelope failed")`.
  Manter o envelope default (fail-open auditável).

### 4. `src/omni_coworker/soma/probe.py` — 1 item

- ~linha 92: `except ValueError` no parse de `power_w` do `nvidia-smi` com `pass` —
  `logger.debug("nvidia-smi power_w parse failed: %s", e)` (ou warning se o
  contexto justificar; debug é suficiente para telemetria).

### 5. `src/omni_coworker/memory/provenance.py` — 1 item

- ~linha 25 `provenance_signature`: engole erro de encoding e usa `b""` —
  gera hash determinístico mas vazio, mascarando falha de serialização.
  Correção: logar a exceção (`logger.warning(..., exc_info=True)`) E retornar
  sentinela explícita (ex.: incluir `"encoding_error"` no material hasheado)
  ou re-raise — escolha a opção menos invasiva que não quebre callers
  (verifique callers de `provenance_signature` antes).

### 6. `src/omni_coworker/psychoanalysis/bion_alpha_function.py` — 1 item

- ~linha 120: `except Exception` no cálculo de `entropy_factor` define `1.0`
  sem log — `logger.debug("entropy_factor fallback: %s", e)`.

### 7. `src/omni_coworker/psychology/hawking_motivation.py` — 1 item

- ~linha 184 `_extract_correlations`: `random.random()` decide quais
  correlações preservar — não-determinismo em lógica de persistência.
  Substituir por hash DETERMINÍSTICO do id da correlação. ATENÇÃO: `hash()` de
  str em Python é salted por processo — use `zlib.crc32` ou `hashlib`
  (ex.: `zlib.crc32(str(corr_id).encode()) % 1000 < threshold`). Verifique a
  semântica exata do threshold no código antes de escrever. Adicione
  `import zlib` se necessário. Remova o uso de `random` SE não houver outro
  uso no arquivo (verifique; se houver, mantenha o import).

### 8. `src/omni_coworker/psychology/scars.py` — 1 item

- ~linha 115 `all_scars`: `except Exception` engole erro de BD e retorna `[]`
  sem logging — `logger.exception("scars query failed")` antes do retorno.
  Manter retorno `[]` (fail-open), mas com rastro.

## Testes de regressão (obrigatório)

Crie `tests/test_audit_fix_hermes_regression.py` (pytest + `caplog` +
`monkeypatch`, estilo de `tests/test_kernel_loop_regression.py`):

- `safety/gate.py`: testes forçando falha de import/instanciação e de
  `classify_refusal_context` — asseverar log presente e comportamento
  fail-open/fail-closed conforme implementado.
- `soma/probe.py`: parse de `power_w` inválido → loga e não quebra.
- `memory/provenance.py`: encoding que falha → loga e retorna sentinela.
- `psychology/hawking_motivation.py`: `_extract_correlations` duas chamadas
  com mesmos dados → mesmo resultado (determinismo).
- `psychology/scars.py`: BD falhando → retorna `[]` e loga.
- `shared_workspace/store.py`: `_provenance` falhando → envelope default + log.
- `safety/matrix.py` e `bion_alpha_function.py`: cobrir se viável sem
  dependências pesadas; senão documentar no RESULT.

## Verificação final

```bash
cd /content/omni_worker
PYTHONPATH=src .venv/bin/python -m pytest tests/test_audit_fix_hermes_regression.py -x -q
PYTHONPATH=src .venv/bin/python -m pytest tests/test_gate_failclosed.py tests/test_gate_reset.py tests/test_glial_gate.py -x -q
ruff check src/omni_coworker/safety/ src/omni_coworker/shared_workspace/store.py src/omni_coworker/soma/probe.py src/omni_coworker/memory/provenance.py src/omni_coworker/psychoanalysis/bion_alpha_function.py src/omni_coworker/psychology/ tests/test_audit_fix_hermes_regression.py
```

Ao terminar, escreva `staging/fix_audit_20261201/HERMES_RESULT.md` com:
itens corrigidos (arquivo:linha → ação), itens pulados (motivo), resultado
dos testes. Conciso.
