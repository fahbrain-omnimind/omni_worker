# KILO Auditoria — Erika 3a-O Ativo — batch_16

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_16_full500_active_gate/batch_16/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 441 / 500 = **88.20%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 167 | 200 | 83.50% |
| foil | 128 | 150 | 85.33% |
| grounded | 146 | 150 | 97.33% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 223 | 250 | 89.20% |
| cognitive_gate | 218 | 250 | 87.20% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **71** (14.20%)
- Resgate entre escalados: 66 / 71 = **92.96%**

| escalation_path | n |
|---|---:|
| executor | 429 |
| executor,analyst_26b | 71 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 111
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 68 | 7 | 283.0 | 0.417663 | False |
| cognitive_gate | 60 | 15 | 715.0 | 0.000459 | True |

- pr_traj global: n_pass=128 n_fail=22 U=1983.0 p=0.002274 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
