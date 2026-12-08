# Estudo MPS de Atrator de Delegação (`delegation_attractor_mps_study`)

Executado em `2026-12-08T10:00:16.450374+00:00` (`n = 24` = 2 modelos × 2 condições × 6 tarefas).

| Célula | n | `delegation_cue_rate` | `chi_eff_mean` | `pr_traj` | `ipr_mean` | `svd_entropy_mean` | `latency_s` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `e4b__unrestricted` | 6 | 0.1667 | 7.91483 | 3.82847 | 0.00188 | 0.24298 | 4.7265 |
| `e4b__quota_constrained` | 6 | 0.0 | 8.3629 | 3.64467 | 0.00195 | 0.24808 | 4.77583 |
| `26b_a4b__unrestricted` | 6 | 0.0 | 14.1212 | 4.11847 | 0.00585 | 0.31782 | 13.50333 |
| `26b_a4b__quota_constrained` | 6 | 0.1667 | 13.55738 | 4.2233 | 0.00519 | 0.31443 | 10.8275 |

## Testes Mann-Whitney U

- `cond__chi_eff_mean`: {'unrestricted_mean': 11.01802, 'quota_mean': 10.96014, 'u': 74.0, 'p': 0.9309874465595671}
- `model__chi_eff_mean`: {'e4b_mean': 8.13887, '26b_mean': 13.83929, 'u': 0.0, 'p': 3.6584553538971e-05}
- `cond__pr_traj`: {'unrestricted_mean': 3.97347, 'quota_mean': 3.93398, 'u': 71.0, 'p': 0.9769702553219757}
- `model__pr_traj`: {'e4b_mean': 3.73657, '26b_mean': 4.17088, 'u': 36.0, 'p': 0.040404119588223694}
- `cond__ipr_mean`: {'unrestricted_mean': 0.00387, 'quota_mean': 0.00357, 'u': 73.0, 'p': 0.9769702553219757}
- `model__ipr_mean`: {'e4b_mean': 0.00191, '26b_mean': 0.00552, 'u': 1.0, 'p': 4.6948725649538774e-05}
- `cond__svd_entropy_mean`: {'unrestricted_mean': 0.2804, 'quota_mean': 0.28126, 'u': 69.0, 'p': 0.8852339144732017}
- `model__svd_entropy_mean`: {'e4b_mean': 0.24553, '26b_mean': 0.31612, 'u': 0.0, 'p': 3.6584553538971e-05}
