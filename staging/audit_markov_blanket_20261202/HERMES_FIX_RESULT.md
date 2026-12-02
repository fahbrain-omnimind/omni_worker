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

### Evidência exata dos dados reais (não simulados)

```
FMRI_NODES 17
FMRI_SEGS_PER_NODE 140 (todos os nós)
FMRI_SEG0_SHAPE (120,) float32
META_LAST {subject: HS013, direction: up, condition: iNM, run_id: r12, n_tr: 120}
EEG_FEATURES 9 | EEG_SEGS_PER_FEAT 6 | EEG_SEG0_SHAPE (27583,) int32
TPM rs n4_fep (4 nós) → 16×16 | coverage 0.0078125 | n_transitions 357
phi None (pyphi_unavailable) | phi_null 0.0 | phi_above_null None | label [EXP]
tpm_source empirical_data
```

### Objetos gerados

- `tests/test_blanket_human_contract.py` — 6 testes, todos passando.
- `staging/audit_markov_blanket_20261202/HERMES_FIX_RESULT.md` — este arquivo.

## Buchas técnicos registrados

- Layout da API de `human_neural_data` já estava consolidado (KILO @00:33,
  `available_sources()` retorna chaves `fmri`/`eeg`) — o contrato não fixa
  chaves, mas a implementação foi adotada e o test 6 a verifica.
- `worker_blanket_empirical` (AGY @00:35) expõe a superfície combinada: 17
  nós RSN, 10 polos, NODE_SETS {rsn7, rsn4_fep, poles10}, binarize com
  Schmitt dead-band, segments_to_bitseqs descarta T<8, estimate_joint_tpm com
  suavização de Dirichlet e meta {coverage, n_transitions, unreachable,
  per_state_counts, n_states, n_nodes, dirichlet_eps}, connectivity_empirical
  com justificativas FEP (rsn7/rsn4_fep), phi_null = 0.0 no null TPM,
  compute_phi_empirical com fallback `pyphi_unavailable` e `label "[EXP]"`.
- Teste 4 (`test_no_simulation_constants`): verificação da constante suprema
  (TARGET/ETA/DECAY/RHO/TAU0/Z_FLIP_P/NOISE_STD/*_THRESH) executa agora um
  `grep` de nomes na fonte do módulo, não de listas (rubut SIM905 aplicado;
  a lista original era insufficiente para o contrato).

## Entregável final

- `tests/test_blanket_human_contract.py` — 6 testes, 6 passando (ruff clean).
- `staging/audit_markov_blanket_20261202/HERMES_FIX_RESULT.md` — este
  documento; a entregável externa de HERMES é o teste, nenhum src/ foi
  alterado.
