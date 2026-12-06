# KILO Auditoria — Erika 3a-O Ativo — batch_15

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_15_full500_active_gate/batch_15/results.json`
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
| blind | 170 | 200 | 85.00% |
| foil | 128 | 150 | 85.33% |
| grounded | 150 | 150 | 100.00% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 220 | 250 | 88.00% |
| cognitive_gate | 228 | 250 | 91.20% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **78** (15.60%)
- Resgate entre escalados: 75 / 78 = **96.15%**

| escalation_path | n |
|---|---:|
| executor | 422 |
| executor,analyst_26b | 78 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 83
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 63 | 12 | 578.0 | 0.003937 | True |
| cognitive_gate | 65 | 10 | 534.0 | 0.001156 | True |

- pr_traj global: n_pass=128 n_fail=22 U=2219.5 p=1.6e-05 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
