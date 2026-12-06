# KILO Auditoria — Erika 3a-O Ativo — batch_02

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_02_full500_active_gate/batch_02/results.json`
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
| blind | 167 | 200 | 83.50% |
| foil | 122 | 150 | 81.33% |
| grounded | 148 | 150 | 98.67% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 213 | 250 | 85.20% |
| cognitive_gate | 224 | 250 | 89.60% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **92** (18.40%)
- Resgate entre escalados: 88 / 92 = **95.65%**

| escalation_path | n |
|---|---:|
| executor | 408 |
| executor,analyst_26b | 92 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 94
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 56 | 19 | 563.5 | 0.705698 | False |
| cognitive_gate | 66 | 9 | 404.0 | 0.0825 | False |

- pr_traj global: n_pass=122 n_fail=28 U=2236.5 p=0.010875 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
