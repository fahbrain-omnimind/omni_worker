# KILO Auditoria — Erika 3a-O Ativo — batch_05

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_05_full500_active_gate/batch_05/results.json`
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
| blind | 166 | 200 | 83.00% |
| foil | 127 | 150 | 84.67% |
| grounded | 148 | 150 | 98.67% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 214 | 250 | 85.60% |
| cognitive_gate | 227 | 250 | 90.80% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **70** (14.00%)
- Resgate entre escalados: 68 / 70 = **97.14%**

| escalation_path | n |
|---|---:|
| executor | 430 |
| executor,analyst_26b | 70 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 88
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 61 | 14 | 610.0 | 0.013082 | False |
| cognitive_gate | 66 | 9 | 435.0 | 0.024975 | False |

- pr_traj global: n_pass=127 n_fail=23 U=2127.5 p=0.000508 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
