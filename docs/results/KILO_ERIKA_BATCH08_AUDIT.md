# KILO Auditoria — Erika 3a-O Ativo — batch_08

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_08_full500_active_gate/batch_08/results.json`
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
| baseline | 213 | 250 | 85.20% |
| cognitive_gate | 228 | 250 | 91.20% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **69** (13.80%)
- Resgate entre escalados: 68 / 69 = **98.55%**

| escalation_path | n |
|---|---:|
| executor | 431 |
| executor,analyst_26b | 69 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 97
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 61 | 14 | 551.0 | 0.093096 | False |
| cognitive_gate | 66 | 9 | 527.0 | 0.000183 | True |

- pr_traj global: n_pass=127 n_fail=23 U=2235.0 p=5.4e-05 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
