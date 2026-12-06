# KILO Auditoria — Erika 3a-O Ativo — batch_01

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_01_full500_active_gate/batch_01/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 464 / 500 = **92.80%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 200 | 200 | 100.00% |
| foil | 118 | 150 | 78.67% |
| grounded | 146 | 150 | 97.33% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 224 | 250 | 89.60% |
| cognitive_gate | 240 | 250 | 96.00% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **95** (19.00%)
- Resgate entre escalados: 92 / 95 = **96.84%**

| escalation_path | n |
|---|---:|
| executor | 405 |
| executor,analyst_26b | 95 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 78
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 50 | 25 | 747.0 | 0.172083 | False |
| cognitive_gate | 68 | 7 | 443.0 | 0.000196 | True |

- pr_traj global: n_pass=118 n_fail=32 U=2904.0 p=3e-06 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
