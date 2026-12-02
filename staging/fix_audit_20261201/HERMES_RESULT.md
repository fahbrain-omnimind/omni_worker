HERMES_RESULT — Correções Auditoria 2026-12-01 (fase H)
Repo: /content/omni_worker (branch master). Arquivos editados: APENAS os
listados no BRIEF_HERMES.md. Nenhum commit, nenhum git add.

## Itens corrigidos (arquivo:linha -> ação)

### 1. src/omni_coworker/safety/gate.py
- import opcional ConstitutionalGate: add logger.warning("ConstitutionalGate
  unavailable", exc_info=True) (linha ~18).
- get_gate: falha de instanciação -> logger.error("safety gate init failed:
  %s (db_path=%s)", e, db_path, exc_info=True) (linha ~42).
- _apply_refusal_contract: catch de classify_refusal_context ->
  logger.warning("refusal contract: classify_refusal_context failed",
  exc_info=True) (linha ~71).
- fallback de tags duras: pass silencioso SUBSTITUÍDO por
  logger.error("refusal hard-tags fallback failed", exc_info=True) e política
  explícita do módulo: respeita OMNI_GATE_FAIL_CLOSED=1 -> allowed=False,
  reason="refusal_contract_fallback_error"; senão mantém fail-open (linhas ~79).
- evaluate_action (caminho fail-open/unavailable gate): _apply_refusal_contract
  envolvido em try/except -> logger.exception("refusal contract failed") e
  política explícita OMNI_GATE_FAIL_CLOSED=1 -> allowed=False,
  reason="refusal_contract_failed"; senão fail-open documentado (linha ~100).
- _apply_pedagogical: except pass -> logger.exception("pedagogical layer
  failed") (linha ~140). Resultado anterior mantido (fail-open documentado).

### 2. src/omni_coworker/safety/matrix.py
- import opcional PermissionMatrix -> logger.warning("PermissionMatrix
  unavailable", exc_info=True) (~linha 16). Logger já existia no módulo.

### 3. src/omni_coworker/shared_workspace/store.py
- _provenance: excpcao ao gerar o envelope MINJA ->
  logger.exception("provenance envelope failed"); envelope default
  guard_error mantido (fail-open auditavel) (~linha 81).

### 4. src/omni_coworker/soma/probe.py
- except ValueError do parse de power_w -> logger.debug("nvidia-smi power_w
  parse failed: %s", e) (~linha 92). Sem quebrar o fluxo.

### 5. src/omni_coworker/memory/provenance.py
- provenance_signature: excpcao de encoding -> logger.warning(..., exc_info=True)
  E raw=sentinela b"encoding_error" (hash determinístico, 64 hex) em vez de b""
  (~linha 25). Callers são inofensados (signatura continua sha256 hex).

### 6. src/omni_coworker/psychoanalysis/bion_alpha_function.py
- except do entropy_factor -> logger.debug("entropy_factor fallback: %s", e)
  (~linha 120). Valor 1.0 mantido.

### 7. src/omni_coworker/psychology/hawking_motivation.py
- _extract_correlations: random.random() SUBSTITUÍDO por hash determinístico
  zlib.crc32(str(corr_id).encode()) % 1000 < correlation_strength*1000
  (~linha 184). Import de random mantido (ainda usado na evaporação).

### 8. src/omni_coworker/psychology/scars.py
- all_scars: except Exception -> logger.exception("scars query failed") antes do
  return [] (fail-open mantido) (~linha 115).

## Itens pulados (motivo)
- safety/matrix.py (~linha 16): o aviso de import e' verificado como acao
  module-state (get_matrix() None quando PermissionMatrix=None) e na fonte do
  log; o fallback de import nao pode ser re-triggerado apos importacao
  exitosa. Coberto como assert de estado, nao como cenário de log.
- ambiente de teste: src.autopoietic nao esta instalado, entao executei a
  verificacao do no-gate path de evaluate_action (caminho com o qual o modulo
  eh carregado neste ambiente), com o get_gate forcado a None.

## Resultado dos testes (executados exatamente como no BRIEF)

  PYTHONPATH=src .venv/bin/python -m pytest tests/test_audit_fix_hermes_regression.py -x -q
  >>> 15 passed
  PYTHONPATH=src .venv/bin/python -m pytest tests/test_gate_failclosed.py tests/test_gate_reset.py tests/test_glial_gate.py -x -q
  >>> 9 passed
  PYTHONPATH=src .venv/bin/python -m pytest tests/ -q   (suíte completa pós-fixo)
  >>> 563 passed, 1 skipped

  ruff check (todos os arquivos alvos + test_audit_fix_hermes_regression.py)
  >>> All checks passed

## Estado
- Untracked no git (nenhum commit feito, conforme regra do brief):
  tests/test_audit_fix_hermes_regression.py (novo), staging/fix_audit_20261201/
  (este arquivo). Regra: source somente nos 8 arquivos da lista.
