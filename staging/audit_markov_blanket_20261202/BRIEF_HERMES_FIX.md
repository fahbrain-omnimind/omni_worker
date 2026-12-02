# FIX HERMES — Testes de contrato + verificação do pipeline blanket humano

## Contexto

Dois outros agentes implementam em paralelo:
- KILO → `src/omni_coworker/psychoanalysis/human_neural_data.py`
  (loaders dos parquets fMRI/EEG — contrato no BRIEF_KILO_FIX.md)
- AGY → `src/omni_coworker/psychoanalysis/worker_blanket_empirical.py`
  (binarização/TPM/Φ empírico — contrato no BRIEF_AGY_FIX.md)

Você escreve SOMENTE testes de contrato/integração. Não implemente os
módulos — teste contra o contrato; se o módulo ainda não existir quando
você rodar, use `pytest.importorskip` no import do módulo (padrão do repo)
e documente no RESULT.

## Arquivo a criar (único)

`tests/test_blanket_human_contract.py`

### Testes de contrato (sempre rodam)

1. `test_empirical_api_surface`: se `worker_blanket_empirical` importar,
   assert que RSN_NODES/POLE_NODES/NODE_SETS e as funções do contrato
   (quantile_thresholds, binarize, segments_to_bitseqs,
   estimate_joint_tpm, state_by_node, connectivity_empirical,
   phi_null, compute_phi_empirical) existem com assinaturas compatíveis
   (use inspect.signature).
2. `test_human_data_api_surface`: idem para human_neural_data
   (fmri_node_series, fmri_segment_meta, eeg_state_series,
   available_sources).
3. `test_tpm_properties_synthetic`: SEM os módulos — gere você mesmo uma
   sequência binária acoplada sintética e verifique propriedades que o
   contrato promete (joint rows somam ~1, coverage em meta) implementando
   um mini-estimador de referência NO TESTE (30 linhas) e comparando
   conceitualmente — serve como especificação executável do contrato.
4. `test_no_simulation_constants`: assert que worker_blanket_empirical
   (se existir) NÃO contém literais das constantes clínicas
   (TARGET=[0.6,0.4], ETA=0.25, DECAY=0.88, RHO=0.15, TAU0, Z_FLIP_P,
   NOISE_STD, *_THRESH de markov_blanket) — grep no source do módulo.

### Testes de integração (importorskip — rodam quando os módulos existirem)

5. `test_pipeline_synthetic`: segments sintéticos → bitseqs → joint →
   phi_empirical(use_pyphi=False) → assert chaves do dict de saída
   (phi, phi_null, phi_above_null, tpm_source, label=="[EXP]").
6. `test_real_data_smoke` (importorskip + só se parquet existir):
   fmri_node_series() shapes > 0; estimate em subset de 3 segmentos;
   assert meta["coverage"] > 0 e phi_above_null é float.

## Regras

- pytest + numpy apenas; fixtures sintéticas com seed fixa.
- Nada de edição em src/. Rode:
  `PYTHONPATH=src .venv/bin/python -m pytest tests/test_blanket_human_contract.py -x -q`
- ruff check no seu arquivo.

## Entregável

`staging/audit_markov_blanket_20261202/HERMES_FIX_RESULT.md`: testes
escritos, quais passaram standalone vs importorskip, gaps de contrato
encontrados nos módulos dos outros agentes (se já existirem).
