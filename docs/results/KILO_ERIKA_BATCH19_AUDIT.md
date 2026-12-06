# KILO Auditoria — Erika 3a-O Ativo — batch_19

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_19_full500_active_gate/batch_19/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 454 / 500 = **90.80%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 173 | 200 | 86.50% |
| foil | 134 | 150 | 89.33% |
| grounded | 147 | 150 | 98.00% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 224 | 250 | 89.60% |
| cognitive_gate | 230 | 250 | 92.00% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **80** (16.00%)
- Resgate entre escalados: 78 / 80 = **97.50%**

| escalation_path | n |
|---|---:|
| executor | 420 |
| executor,analyst_26b | 80 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 86
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 66 | 9 | 380.5 | 0.175982 | False |
| cognitive_gate | 68 | 7 | 394.0 | 0.003009 | True |

- pr_traj global: n_pass=134 n_fail=16 U=1585.5 p=0.001789 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
