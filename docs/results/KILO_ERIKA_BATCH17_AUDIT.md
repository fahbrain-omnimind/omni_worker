# KILO Auditoria — Erika 3a-O Ativo — batch_17

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_17_full500_active_gate/batch_17/results.json`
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
| blind | 173 | 200 | 86.50% |
| foil | 126 | 150 | 84.00% |
| grounded | 149 | 150 | 99.33% |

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

- Registros com `mps_anomaly`: 110
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 61 | 14 | 559.0 | 0.073759 | False |
| cognitive_gate | 65 | 10 | 497.0 | 0.007519 | True |

- pr_traj global: n_pass=126 n_fail=24 U=2143.0 p=0.001228 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
