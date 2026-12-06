# KILO Auditoria — Erika 3a-O Ativo — batch_18

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_18_full500_active_gate/batch_18/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 437 / 500 = **87.40%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 161 | 200 | 80.50% |
| foil | 130 | 150 | 86.67% |
| grounded | 146 | 150 | 97.33% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 213 | 250 | 85.20% |
| cognitive_gate | 224 | 250 | 89.60% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **75** (15.00%)
- Resgate entre escalados: 71 / 75 = **94.67%**

| escalation_path | n |
|---|---:|
| executor | 425 |
| executor,analyst_26b | 75 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 96
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 62 | 13 | 557.0 | 0.031678 | True |
| cognitive_gate | 68 | 7 | 410.5 | 0.001732 | True |

- pr_traj global: n_pass=130 n_fail=20 U=2023.5 p=6.4e-05 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
