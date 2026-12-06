# KILO Auditoria — Erika 3a-O Ativo — batch_14

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_14_full500_active_gate/batch_14/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 450 / 500 = **90.00%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 169 | 200 | 84.50% |
| foil | 136 | 150 | 90.67% |
| grounded | 145 | 150 | 96.67% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 219 | 250 | 87.60% |
| cognitive_gate | 231 | 250 | 92.40% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **73** (14.60%)
- Resgate entre escalados: 70 / 73 = **95.89%**

| escalation_path | n |
|---|---:|
| executor | 427 |
| executor,analyst_26b | 73 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 88
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 67 | 8 | 380.0 | 0.054552 | False |
| cognitive_gate | 69 | 6 | 312.0 | 0.039046 | False |

- pr_traj global: n_pass=136 n_fail=14 U=1402.0 p=0.003684 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
