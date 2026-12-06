# Replicação Pós-Correções (`2026-12-06`) / Post-Fix Replication Study

## 1. Cosmo `batch_20` completo (`500/500`, `cognitive_gate`, `26B@80K + E4B@8K`)
| Braço / Arm | `batch_20` BASAL (`n=500`, pré-fix) | `N=10.000` `cognitive_gate` (pré-fix) | **`batch_20` pós-fix (`n=500`)** | Δ vs BASAL |
|---|---:|---:|---:|---:|
| **Overall** | 88.80% | 90.88% (`p=2.23e-10`) | **90.00%** (`450/500`) | `+1.20 pp` |
| **blind** (`n=200`) | 85.00% | 88.35% | **87.00%** | `+2.00 pp` |
| **foil** (`n=150`) | 84.67% | 87.60% | **86.67%** | `+2.00 pp` |
| **grounded** (`n=150`) | 98.00% | 97.53% | **97.33%** | `-0.67 pp` |

- **Seletividade / Selectivity:** `140/500` (`28,0%`) escalados → **resgate `138/140` (`98,57%`)**; tempo total `6.996,8 s` (`13,99 s/caso`), VRAM `21.179 MiB` flat (zero leak).

## 2. `basal_vs_modulated` (`272/272` turnos)
Direção `BASAL → MODULATED` preservada após as correções (`26B-A4B`: `chi_eff 16.15 → 15.91`, degenerados `5 → 2`; `E4B`: `chi_eff 10.17 → 9.95`, degenerados `2 → 2`). `[LIMITE]` `/root/competition/ood45/tasks.jsonl` ausente (`8` turnos `swe_ood45` fora em ambas execuções).

## 3. Dataset Forense `sovereign_gemelo_runtime_retired_20261206`
- `7,73 GB` SQLite (`36.444` snapshots, `2026-10-31` → `2026-12-06`) convertido sem perda em `3` Parquets ZSTD (`306,11 MB` bruto + `4,19 MB` escalares/casas + `0,89 MB` manifesto = `25,2×` menor) publicados no Hugging Face (`fabricioslv/omnimind-retired-bodies/sovereign_gemelo_runtime/parquet_20261206/`).
- Achados forenses: `dominant_affect_token` saturado em `yba-afex-sovereignty` (100%), `h_phase_lock = 1.0` constante, `pyphi_canonical_ibits` limpo `[0..0.0192]`, e `epsilon × epsilon_effective` sobrevive em primeiras diferenças (`Δρ = +0,1175`, `p = 2,84e-112`).

*Links:* [POSTFIX_REPLICATION_AND_COUPLING_20261206.md](../blob/master/docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md) · [GEMELO_RETIRED_20261206_SYNTHESIS.md](../blob/master/docs/results/GEMELO_RETIRED_20261206_SYNTHESIS.md) · [DEVIN.md (Replication Audit)](../blob/master/docs/audits/judges_replication_20261206/DEVIN.md)
