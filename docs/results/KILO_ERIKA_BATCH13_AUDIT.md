# KILO Auditoria — Erika 3a-O Ativo — batch_13

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_13_full500_active_gate/batch_13/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 455 / 500 = **91.00%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 176 | 200 | 88.00% |
| foil | 135 | 150 | 90.00% |
| grounded | 144 | 150 | 96.00% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 226 | 250 | 90.40% |
| cognitive_gate | 229 | 250 | 91.60% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **93** (18.60%)
- Resgate entre escalados: 89 / 93 = **95.70%**

| escalation_path | n |
|---|---:|
| executor | 407 |
| executor,analyst_26b | 93 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 96
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 68 | 7 | 320.0 | 0.137712 | False |
| cognitive_gate | 67 | 8 | 443.0 | 0.001673 | True |

- pr_traj global: n_pass=135 n_fail=15 U=1536.0 p=0.001052 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
