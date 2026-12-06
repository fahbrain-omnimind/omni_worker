# KILO Auditoria — Erika 3a-O Ativo — batch_20

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_20_full500_active_gate/batch_20/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 440 / 500 = **88.00%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 169 | 200 | 84.50% |
| foil | 129 | 150 | 86.00% |
| grounded | 142 | 150 | 94.67% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 219 | 250 | 87.60% |
| cognitive_gate | 221 | 250 | 88.40% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **76** (15.20%)
- Resgate entre escalados: 73 / 76 = **96.05%**

| escalation_path | n |
|---|---:|
| executor | 424 |
| executor,analyst_26b | 76 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 109
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 64 | 11 | 464.5 | 0.093478 | False |
| cognitive_gate | 65 | 10 | 516.0 | 0.002987 | True |

- pr_traj global: n_pass=129 n_fail=21 U=1958.0 p=0.001091 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
