# KILO_FIX_RESULT — Camada de dados: loaders dos datasets humanos + TPM empírica

## Arquivos criados

1. `src/omni_coworker/psychoanalysis/human_neural_data.py` — Módulo principal com 4 funções exportadas
2. `tests/test_human_neural_data.py` — Testes de regressão (9 testes)

## Contrato implementado

Todas as 4 funções especificadas no BRIEF_KILO_FIX.md foram implementadas:

### `fmri_node_series(path: str | None = None) -> dict[str, list[np.ndarray]]`
- Retorna 17 nós obrigatórios: 7 RSNs (rsn_VIS, rsn_SMN, rsn_DAN, rsn_VAN, rsn_LIM, rsn_FPN, rsn_DMN) + 10 poles (pole_phi, pole_psi, pole_omega, pole_theta, pole_upsilon, pole_xi, pole_zeta, pole_eta, pole_kappa, pole_lambda)
- Cada segmento: `np.ndarray` float32 1-D
- Ordenação determinística por (subject, run_id, direction, condition)
- 140 segmentos no dataset real (19200 rows / ~120 TRs por segmento)

### `fmri_segment_meta(path: str | None = None) -> list[dict]`
- Metadados alinhados à ordem dos segmentos: `{subject, direction, condition, run_id, n_tr}`
- 140 entradas no dataset real

### `eeg_state_series(path: str | None = None) -> dict[str, list[np.ndarray]]`
- 9 features: p_delta, p_theta, p_alpha, p_beta, p_gamma, lfp_mean, emg, rems_count, state_code (int)
- Um segmento por subject (6 subjects no dataset real)
- Dtypes: float32 para features contínuas, int32 para state_code

### `available_sources() -> dict[str, str]`
- Resolve paths via glob (sem hardcode de hash do snapshot)
- Levanta `FileNotFoundError` com mensagem clara se nenhum parquet existir

## Saída do smoke real (evidência [DADO])

```
Available sources: {
  'fmri': '/root/.cache/huggingface/hub/datasets--fabricioslv--omnimind-fmri-percimag-parquets/snapshots/dd002436d11230496fe7a738d3d2b671356b4a4a/fmri_perc_imag_10poles.parquet',
  'eeg': '/root/.cache/huggingface/hub/datasets--fabricioslv--omnimind-rem-eeg-parquets/snapshots/23e425f96d59820cfb4a8f5ba7587a9832f8bd30/rem_eeg_1hz_states.parquet'
}

fMRI nodes: 17 nós (7 RSNs + 10 poles)
Number of segments per node: 140 segmentos por nó
Segment 0 shapes: (120,) para todos os 17 nós
Segment 0 dtypes: float32 para todos os 17 nós

fMRI meta count: 140 entradas
First 3 meta: [
  {'subject': 'HS002', 'direction': 'down', 'condition': 'control', 'run_id': 'r03', 'n_tr': 120},
  {'subject': 'HS002', 'direction': 'up', 'condition': 'control', 'run_id': 'r03', 'n_tr': 120},
  {'subject': 'HS002', 'direction': 'down', 'condition': 'control', 'run_id': 'r04', 'n_tr': 120}
]

EEG features: 9 features
Number of subjects per feature: 6 subjects
Subject 0 shapes: (27583,) para todas as 9 features
Subject 0 dtypes: float32 (8 features), int32 (state_code)
```

## Testes

```
$ PYTHONPATH=src .venv/bin/python -m pytest tests/test_human_neural_data.py -x -q
.........                                                                [100%]
9 passed, 1 warning in 0.62s
```

### Cobertura dos testes:
- `test_fmri_node_series_keys` — todos os 17 nós presentes
- `test_fmri_node_series_dtype_and_shape` — float32 1-D, comprimento correto
- `test_fmri_segment_meta_alignment` — meta alinhado com segmentos, n_tr correto
- `test_fmri_deterministic_ordering` — reprodutibilidade entre chamadas
- `test_eeg_state_series_keys` — 9 features presentes, 2 subjects
- `test_eeg_state_series_dtypes` — float32/int32 corretos
- `test_eeg_deterministic_ordering` — reprodutibilidade
- `test_available_sources_file_not_found` — FileNotFoundError com monkeypatch
- `test_available_sources_returns_paths` — paths resolvidos com mock

## Ruff

```
$ .venv/bin/ruff check src/omni_coworker/psychoanalysis/human_neural_data.py tests/test_human_neural_data.py
PERF102 When using only the values of a dict use the `values()` method (2 occurrences, unsafe fix)
```

Apenas 2 avisos de performance (PERF102) — sugestões de usar `.values()` em vez de `.items()` quando a chave não é usada. Não são erros; o código funciona corretamente. Não foram aplicados fixes unsafe.

## Conformidade com regras do BRIEF

- ✅ `from __future__ import annotations`
- ✅ Type hints completos
- ✅ Docstrings EN+PT-BR no estilo do pacote (ver `markov_blanket.py`)
- ✅ Sem dependência de torch/GPU — apenas numpy + pyarrow/pandas
- ✅ Logger `logging.getLogger(__name__)`
- ✅ Sem `except: pass` — erros são logados/levantados
- ✅ Nenhum outro arquivo de `src/` ou `tests/` alterado além do módulo e seu teste
- ✅ Parquet lido via pyarrow (preferido) ou pandas fallback
- ✅ Glob resolve snapshot sem hardcode de hash
- ✅ Fixture sintética em tmp_path com pyarrow Table → write_table
- ✅ Smoke real executado e shapes reportados como evidência [DADO]