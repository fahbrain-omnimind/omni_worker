# KILO Auditoria — Erika 3a-O Ativo — batch_07

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_07_full500_active_gate/batch_07/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 448 / 500 = **89.60%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 171 | 200 | 85.50% |
| foil | 129 | 150 | 86.00% |
| grounded | 148 | 150 | 98.67% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 220 | 250 | 88.00% |
| cognitive_gate | 228 | 250 | 91.20% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **73** (14.60%)
- Resgate entre escalados: 72 / 73 = **98.63%**

| escalation_path | n |
|---|---:|
| executor | 427 |
| executor,analyst_26b | 73 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 106
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 63 | 12 | 521.0 | 0.039457 | False |
| cognitive_gate | 66 | 9 | 501.0 | 0.000907 | True |

- pr_traj global: n_pass=129 n_fail=21 U=2059.0 p=0.000137 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
