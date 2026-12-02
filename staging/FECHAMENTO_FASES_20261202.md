# Relatório de Fechamento — Fases 2026-12-01/02 (Devin + KILO + HERMES + AGY)

**Data de fechamento:** 2026-12-02 · **Repositório:** `/content/omni_worker` (branch `master`)
**Incremento no artigo:** `/content/Computacao_Psicanalitica_v3.1.md` — nova subseção `§5.19` (5.19.1–5.19.4) + atualizações pontuais em `§6`, `§7`, `§8`, `Apêndice C.2/C.4/D` e `Referências` (943 → 1.020 linhas).

---

## 1. O que foi entregue e commitado

### 1.1 Auditoria epistemológica do Markov blanket clínico
- **Prova de não-calibração** (`blanket_worker_calibration.json`, commit `1bff106`): TPM empírica do worker a partir de 1.157 eventos `kernel.phi_iit`; nenhum `alpha` clínico calibra (`best_tv = 0,2374`, `tv_stationary = 0,9446`); Φ empírico = `0,012821` vs. `0,859703` do simulacro clínico.
- Auditoria em `staging/audit_markov_blanket_20261202/` (KILO/AGY/HERMES/DEVIN reports).

### 1.2 Estratificação causal real em três camadas
| Camada | Módulo | Φ (IIT 3.0) | Transições |
|---|---|---|---|
| Hardware/OS (`system_blanket`) | `psychoanalysis/system_blanket.py` | **2,591209** (6 nós) | 4.358 |
| Serviços/brains (`service_blanket`) | `psychoanalysis/service_blanket.py` | **0,391355** (5 nós) | 3.275 |
| Humano fMRI `rsn4_fep` / EEG | `psychoanalysis/worker_blanket_empirical.py` + `human_neural_data.py` | **0,060476** / **0,063437** | 19.060 / 275.911 |

Falhas honestas declaradas: `rsn7` (0/140, teto PyPhi), `eeg.sleep_state_transitions` (`None`).

### 1.3 Φ* gaussiano (Oizumi, Tsuchiya & Amari, 2016)
- Implementação Rust (`vendor/kernel/kernel_compute/src/phi_star.rs` + `phi_star_py.rs`) + referência NumPy (`psychoanalysis/phi_star_empirical.py`); **paridade ≤ 1e-9** verificada (`tests/test_phi_star_parity.py`), suite `628 passed, 1 skipped` no commit `a77e87f`.
- Telemetria real: `system` Φ* = `0,101480` vs. nulo `0,064397` (82,35% acima); `service` Φ* = `0,012782` vs. nulo `0,007901` (58,33%).
- Correções da revisão cruzada: bug de precedência Python na enumeração MIP, `mask=0` omitido em Rust, `valid_mask` ignorado — todos corrigidos pré-merge.
- Consolidação Parquet particionada por dia/hora (`data/blanket_snapshots/dt=/hour=`, `blanket_snapshot.py`, commit `b117b8e`).

### 1.4 Circuito reflexivo sanitizado
- `soul/remember.py` — digest `<omni_state>` (soul + dodeca + motor/MPS + affect L0–L4), endpoint `/soul/remember`, CLI `omni-coworker remember` (commit `a59d690`).
- `soul/mps_vectors.py` — quarentena + exposição sanitizada dos `.npz` (`allow_pickle=False`, tensores brutos nunca expostos; endpoints `/soul/mps/vectors` e `/soul/mps/steps`) (commit `c4139c4`).
- `agency/affect_tracer.py` — `all_levels()` agregando tracers por sessão (fix `/soul/affect/conversation`).
- Dashboard: painel MPS time-series (chi_eff, contract_drift, ipr) em `soul/static/index.html`.

### 1.5 Estudo do fork opencode → `Omni_Neuro_System_Gemma`
- Provider config verificado end-to-end: opencode → brain `:8098` (gemma-4-12B), resposta real + telemetria MPS capturada (`chi_eff_mean = 17,65`, `contract_drift = 0,709`).
- Relatórios: `staging/opencode_fork_20261202/` — `KILO_OPENCODE_PROMPT.md` (assembly de prompt), `HERMES_OPENCODE_SURFACE.md` + `AGY_OPENCODE_SURFACE.md` (providers/plugins/TUI/eventos — cross-check), `AGY_REVIEW_ARCHITECTURE.md` (revisão técnica 22 claims + mapa de repaginação + arquitetura alvo).
- Veredito central: injeção `<omni_state>` deve usar `ctx.session.hook("context")` (não `Instructions.make` — evita poluição de `session_message` e `InitializationBlocked`).

### 1.6 Avaliação PyPhi 2.0 / IIT 4.0
- `pyphi 2.0.0rc4` instalado e benchmarkado na TPM real de 6 nós: `compute="sia"` IIT_4_0_2026 → `φₛ = 0,007834` em **20,1 s** (vs. ~85 min do `major_complex` IIT 3.0), MIP coincidente (`hw_cpu` isolado).
- Análise completa inviável (>26,5 min; 21,1 M cortes de mecanismos). GPU inexistente nas duas versões.
- Recomendação adotada: `PyPhi 1.2.0` IIT 3.0 como baseline + IIT 4.0 `sia` como camada dual-report futura, com `estimate_analysis` como gate.
- Relatórios: `staging/pyphi2_iit4_evaluation_20261202.md`, `staging/pyphi2_recommendations_20261202.md`.

### 1.7 Perfil de custo PyPhi (IIT 3.0)
- Medido: N=4 → 33 s (50 cuts), N=5 → 7 min (180 cuts); extrapolado N=6 ≈ 85 min (~602 cuts) — confirma o wall-clock observado.
- Hotspot: `evaluate_cut` → `concept`/`find_mice` (175 k chamadas), overhead Python × volume, não o EMD em si.
- Ganhos mantendo paridade: `sia`-only (~10×), `PARALLEL_*` (12 cores), batch/numba (`evaluate_partition`), Rust = constante apenas.
- Relatório: `staging/pyphi_cost_profile_20261202.md`.

## 2. Artefatos fora do repo (backup privado)

Materiais de trabalho (`/tmp/COMPUTACAO_*.md`, notas KILO/AGY, draft do incremento) movidos para GDrive privado em `omni_worker_backups/article_work_20261202/`. Os relatórios finais citados acima permanecem no repo em `staging/` como evidência auditável.

## 3. Estado de verificação

- Suite completa: **628 passed, 1 skipped** (commit `a77e87f`) · ruff limpo · CI verde.
- Artigo integrado: `§5.19` com tags epistêmicas `[DADO]`/`[DERIVADO]`/`[INTERPRETAÇÃO]`/`[LIMITE]`, números conferidos contra os JSONs-fonte, falhas `None` declaradas, novas referências (Oizumi 2014; Oizumi/Tsuchiya/Amari 2016; Mayner et al. 2018; Friston 2013; Parr et al. 2022).

## 4. Pendências abertas (próximas fases)

1. Implementar `sia`-only + `PARALLEL_*` em `compute_phi_empirical` (~10× imediato).
2. Fase 1 fork `Omni_Neuro_System_Gemma` (provider local + rebrand + hook `omni-remember`).
3. Tap SSE `session.step.*` → extração automática de MPS por resposta no opencode.
4. Curvas 1D sanitizadas (`layer_norms`, `adjacent_cos`) nos endpoints `/soul/mps/*` + cache SVD.
5. `pyphi[emd]` + migração dual-report IIT 4.0 quando `2.0` for estável.
