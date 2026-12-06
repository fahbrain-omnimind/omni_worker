# KILO Auditoria — Erika 3a-O Ativo — batch_06

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_06_full500_active_gate/batch_06/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it-qat-q4_0-gguf` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 430 / 500 = **86.00%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 165 | 200 | 82.50% |
| foil | 121 | 150 | 80.67% |
| grounded | 144 | 150 | 96.00% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 209 | 250 | 83.60% |
| cognitive_gate | 221 | 250 | 88.40% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **72** (14.40%)
- Resgate entre escalados: 69 / 72 = **95.83%**

| escalation_path | n |
|---|---:|
| executor | 428 |
| executor,analyst_26b | 72 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 89
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 58 | 17 | 629.0 | 0.086403 | False |
| cognitive_gate | 63 | 12 | 613.0 | 0.000702 | True |

- pr_traj global: n_pass=121 n_fail=29 U=2568.0 p=0.000109 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
