# KILO Auditoria — Erika 3a-O Ativo — batch_12

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_12_full500_active_gate/batch_12/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 453 / 500 = **90.60%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 178 | 200 | 89.00% |
| foil | 127 | 150 | 84.67% |
| grounded | 148 | 150 | 98.67% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 225 | 250 | 90.00% |
| cognitive_gate | 228 | 250 | 91.20% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **76** (15.20%)
- Resgate entre escalados: 75 / 76 = **98.68%**

| escalation_path | n |
|---|---:|
| executor | 424 |
| executor,analyst_26b | 76 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 86
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 61 | 14 | 562.5 | 0.066406 | False |
| cognitive_gate | 66 | 9 | 498.0 | 0.00108 | True |

- pr_traj global: n_pass=127 n_fail=23 U=2187.5 p=0.000151 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
