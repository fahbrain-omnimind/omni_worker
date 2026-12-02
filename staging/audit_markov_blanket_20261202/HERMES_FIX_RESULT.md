# HERMES_FIX_RESULT — Testes de contrato do blanket empírico humano

**Data:** 2026-12-02
**Status:** CONCLUÍDO (com correções do Devin — Hermes travou em 429 no final)

## Entregue

`tests/test_blanket_human_contract.py` — 6 testes:

1. `test_empirical_api_surface` — contrato de API de `worker_blanket_empirical`
   (nós, NODE_SETS, 8 funções, assinaturas via inspect).
2. `test_human_data_api_surface` — contrato de `human_neural_data`
   (4 funções públicas).
3. `test_tpm_properties_synthetic` — mini-estimador de referência NO TESTE
   (especificação executável do contrato TPM: linhas somam ~1, Dirichlet).
4. `test_no_simulation_constants` — garante que o módulo empírico não
   contém literais das constantes clínicas de `markov_blanket.py`.
5. `test_pipeline_synthetic` — integração sintética (bitseqs→TPM→phi
   use_pyphi=False), valida label `[EXP]`/`tpm_source`.
6. `test_real_data_smoke` — [DADO] roda os loaders reais (fMRI+EEG) e o
   pipeline TPM num subset.

## Correções aplicadas pelo Devin (bugs nos testes do Hermes)

| Bug | Correção |
|---|---|
| `tpm_source` assert sem passar o kwarg (default é `"empirical_data"`) | passado `tpm_source="empirical_synthetic"` nas 2 chamadas |
| `test_real_data_smoke` usava TODOS os 17 nós → TPM 2^17×2^17 (~137 GB) → OOM kill | restrito a `NODE_SETS["rsn4_fep"]` (4 nós → 16×16) |
| `phi_above_null` assert `float` mas é `None` sem pyphi | `(float, type(None))` |
| Ruff: SIM905×3, B009×4, RUF007, F841, I001, BLE001 | auto-fix + `itertools.pairwise`, `_import()` sem atribuição, `except ImportError` |

## Verificação [DADO]

`PYTHONPATH=src .venv/bin/python -m pytest tests/test_blanket_human_contract.py -x -q`
→ **6 passed** (inclui smoke em dados reais).

Hermes ficou em loop de HTTP 429 (solar-mini4:free) após escrever os testes;
processo encerrado pelo Devin com os testes já verificados.
