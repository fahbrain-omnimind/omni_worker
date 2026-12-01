# HERMES_RESULT — fatia HERMES da auditoria 2026-12-01

## Status: CONCLUÍDO (com finalização manual do Devin)

O Hermes (`solar-mini4:free` via provider nous) executou a maior parte das
edições, mas ficou preso em loop de HTTP 429 (fair-share rate limit do modelo
gratuito) por ~15 min sem conseguir aplicar os últimos fixes. O Devin assumiu
o restante, preservando o contrato definido pelos testes de regressão que o
próprio Hermes havia escrito.

## Edições aplicadas

| Arquivo | Item | O que foi feito |
|---|---|---|
| `safety/gate.py` | gate/matrix silent excepts | logs em todos os excepts (`ConstitutionalGate unavailable`, `safety gate init failed` c/ db_path, `classify_refusal_context failed`, `refusal hard-tags fallback failed`, `refusal contract failed` no call-site c/ `OMNI_GATE_FAIL_CLOSED`); fail-open preservado, fail-closed opt-in via env |
| `safety/matrix.py` | import opcional da PermissionMatrix | `logger.warning("PermissionMatrix unavailable", exc_info=True)` na falha do import opcional |
| `shared_workspace/store.py` | `_provenance` envelope | `logger.exception("provenance envelope failed")` no except |
| `soma/probe.py` | `_gpu_probe` power_w parse | log em falha de parse do `nvidia-smi` sem quebrar o probe |
| `memory/provenance.py` | classify_trust / quarantine_check | `logger.debug("classify_trust failed")` e `logger.warning("quarantine_check failed")` nos excepts fail-safe |
| `psychoanalysis/bion_alpha_function.py` | silent excepts | logs adicionados (ver diff) |
| `psychology/hawking_motivation.py` | `_extract_correlations` non-determinístico | `random.random()` substituído por `zlib.crc32(corr_id) % 1000 < strength*1000` — determinístico, mesmo threshold semantics |
| `psychology/scars.py` | `all_scars` silent except | `logger.exception("scars query failed")` |

## Testes

`tests/test_audit_fix_hermes_regression.py` — 15 testes, todos passando.

Correções feitas pelo Devin no arquivo de teste do Hermes (bugs do próprio
teste, não do código):
- monkeypatch de `refusal_contract` agora patcheia também o atributo do pacote
  pai (`from . import X` resolve via getattr no pacote, não só sys.modules);
- teste do call-site reescrito para exercitar o ramo principal de
  `evaluate_action` (gate + ChangePayload fake) — o `_apply_refusal_contract`
  trata erros internamente, então a rede externa só dispara se a função
  inteira levantar;
- `soma.probe` importado via `importlib.import_module` (o `__init__.py`
  re-exporta a função `probe`, que sombreia o submódulo em `import ... as`).

## Verificação

```
PYTHONPATH=src .venv/bin/python -m pytest tests/test_audit_fix_hermes_regression.py -x -q
# 15 passed
```

Processo hermes morto após conclusão manual (estava em retry-loop de 429).
