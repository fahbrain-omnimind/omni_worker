# FIX KILO — Camada de dados: loaders dos datasets humanos + TPM empírica

## Contexto

Fase de implementação do "blanket empírico ancorado em dados humanos"
(auditoria em `staging/audit_markov_blanket_20261202/` — leia AGY_REPORT.md
§6 para a arquitetura-alvo). O modelo clínico `markov_blanket.py` NÃO será
alterado — ele fica como [EXP] offline. Você implementa a camada de DADOS.

## Arquivo a criar (único em src/)

`src/omni_coworker/psychoanalysis/human_neural_data.py`

### Contrato (OUTROS agentes consomem exatamente isto)

```python
def fmri_node_series(path: str | None = None) -> dict[str, list[np.ndarray]]:
    """fMRI perc-imag → séries por nó.

    Retorna {node_name: [seg_0, seg_1, ...]} onde cada seg é np.ndarray
    float32 1-D (um segmento por subject×run×direction×condition).
    Nós obrigatórios: rsn_VIS, rsn_SMN, rsn_DAN, rsn_VAN, rsn_LIM,
    rsn_FPN, rsn_DMN, pole_phi, pole_psi, pole_omega, pole_theta,
    pole_upsilon, pole_xi, pole_zeta, pole_eta, pole_kappa, pole_lambda.
    Ordene segmentos de forma determinística (sort por subject,run,
    direction,condition) — o consumidor precisa de reprodutibilidade.
    """

def fmri_segment_meta(path: str | None = None) -> list[dict]:
    """Metadados alinhados à ordem dos segmentos de fmri_node_series:
    [{subject, direction, condition, run_id, n_tr}, ...]."""

def eeg_state_series(path: str | None = None) -> dict[str, list[np.ndarray]]:
    """REM-EEG 1Hz → séries por feature, um segmento por subject.
    Chaves: p_delta, p_theta, p_alpha, p_beta, p_gamma, lfp_mean,
    emg, rems_count, state_code (int)."""

def available_sources() -> dict[str, str]:
    """Resolve paths locais dos parquets (cache HF → fallback glob);
    levanta FileNotFoundError com mensagem clara se nenhum existir."""
```

### Fontes de dados (verificar paths reais antes de codar)

- fMRI: `/root/.cache/huggingface/hub/datasets--fabricioslv--omnimind-fmri-percimag-parquets/snapshots/*/fmri_perc_imag_10poles.parquet` (19200 rows; cols: subject, direction, condition, run_id, tr, gm_mean, gm_std, pole_*×10, rsn_*×7)
- EEG: `/root/.cache/huggingface/hub/datasets--fabricioslv--omnimind-rem-eeg-parquets/snapshots/*/rem_eeg_1hz_states.parquet` (275917 rows; cols: subject, t_sec, state_code, state_label, lfp_mean, lfp_std, emg, rems_count, p_slow, p_delta..p_gamma)
- Use `pyarrow.parquet` ou `pandas` (ambos no venv). NÃO hardcode o hash do snapshot — resolva via glob.
- Se pyarrow não estiver no venv, verifique `pip list | grep -i arrow` e use o que existir; se nenhum, reporte no RESULT em vez de instalar nada.

### Regras

- `from __future__ import annotations`, type hints, docstrings EN+PT-BR
  no estilo do pacote (ver `markov_blanket.py` header).
- Sem dependência de torch/GPU. numpy + pyarrow/pandas apenas.
- Logger `logging.getLogger(__name__)`; NUNCA `except: pass` — logue.
- NÃO edite nenhum outro arquivo de `src/` ou `tests/` além do seu módulo
  e do seu teste.

## Teste de regressão (obrigatório)

Crie `tests/test_human_neural_data.py`:
- Fixture: parquet sintético pequeno em tmp_path (pyarrow Table → write_table)
  cobrindo 2 subjects × 1 run, e chame as funções com `path=` explícito.
- Asserts: chaves de nós presentes, segmentos alinhados com meta, dtype
  float32/numérico, determinismo da ordenação.
- Um teste `available_sources()` com monkeypatch de glob/path →
  FileNotFoundError quando nada existe.
- Rode: `PYTHONPATH=src .venv/bin/python -m pytest tests/test_human_neural_data.py -x -q`
- Smoke real (se parquet existir): chame `fmri_node_series()` sem args e
  imprima shapes — inclua o resultado no RESULT.md como evidência [DADO].

## Entregável

`staging/audit_markov_blanket_20261202/KILO_FIX_RESULT.md`: arquivos
criados, contrato implementado, saída do smoke real (shapes), testes,
ruff.
