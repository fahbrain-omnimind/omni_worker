# KILO Auditoria — Erika 3a-O Ativo — batch_03

- **Data (UTC)**: 2026-12-06
- **Modo**: read-only sobre o `results.json` real do batch (nenhum dado fabricado).
- **Fonte**: `data/cosmo_queue_erika/batch_03_full500_active_gate/batch_03/results.json`
- **Estatuto**: [DADO] = extraido do artefato; [DERIVADO] = calculado; [LIMITE] = restricao.

## 1. Identidade do batch [DADO]

| Campo | Valor |
|---|---|
| model | `google/gemma-4-E4B-it` |
| total_cases (declarado) | 500 |
| registros lidos | 500 |
| rubric_sha256 (16) | `caf3027a31c44170` |

## 2. Acuracia global [DADO]/[DERIVADO]

- **Pass**: 433 / 500 = **86.60%**

### Por arm

| arm | pass | n | taxa |
|---|---:|---:|---:|
| blind | 168 | 200 | 84.00% |
| foil | 119 | 150 | 79.33% |
| grounded | 146 | 150 | 97.33% |

### Por condition (baseline vs cognitive_gate) [DADO]

| condition | pass | n | taxa |
|---|---:|---:|---:|
| baseline | 205 | 250 | 82.00% |
| cognitive_gate | 228 | 250 | 91.20% |

## 3. Seletividade do gate [DADO]

- `gate_vetoed_initial` (escalados): **99** (19.80%)
- Resgate entre escalados: 95 / 99 = **95.96%**

| escalation_path | n |
|---|---:|
| executor | 401 |
| executor,analyst_26b | 99 |

## 4. Integridade de dados [DADO]

- Registros com `mps_anomaly`: 73
- Registros com `degenerate_flag`: 0
- Ocorrencias de NaN/Inf em campos numericos-chave: **0**

## 5. Trajetoria (foil, pr_traj) [DADO]

| condition | n_pass | n_fail | U | p | sig_fdr |
|---|---:|---:|---:|---:|---|
| baseline | 54 | 21 | 654.0 | 0.307402 | False |
| cognitive_gate | 65 | 10 | 517.0 | 0.002839 | True |

- pr_traj global: n_pass=119 n_fail=31 U=2636.0 p=0.000241 sig_fdr=True

## 6. Veredito: **PASS**

[LIMITE] Auditoria por contagem/agregacao; nao reexecuta inferencia. n=500.
