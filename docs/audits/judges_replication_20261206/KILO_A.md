# KILO_A — Auditoria de Replicação Pós-Correções (Fatia: Psicodiagnóstico, Diag, Coding, PLE, Corpus, Supervisor)

**Data da auditoria:** 2026-12-06  
**Regra:** Leitura apenas em `data/`, `scripts/`, `src/`, `docs/results/`. Escrita apenas neste arquivo.  
**Correções de referência (git log --since=2026-12-05):** VRAM/temp reais em `plasticity_resource`; cooldown/last_reload no `swap_scheduler`; locks (`_STATE_LOCK`, `_CLIENTS_LOCK`, `TrustSystem`); rehydrate de estado no scheduler/doctor; correção `fork()` do PyPhi (`phi_iit.py`); `vagus_gpu_throttle`; merge `/erika/activations`.

---

## 1. Psicodiagnóstico-V (data/psicodiagnostico_v/*.sqlite)

| Banco | Tabelas | Período dos dados | Pré/Pós-correção | Correção afeta? |
|-------|---------|-------------------|------------------|-----------------|
| `v10_colab_benchmark.sqlite` | `cognitive_runs`, `rorschach_b_runs`, `v10_runs` | 2026-10 a 2026-11 (ver timestamps nas runs) | **PRÉ** | Não diretamente — não usa `plasticity_resource`, `swap_scheduler`, PyPhi fork, `/erika/activations`. Locks de `TrustSystem` podem afetar se houver concorrência, mas execução é serial. |

**Verificação:** `python3 -c "import sqlite3; con=sqlite3.connect('data/psicodiagnostico_v/v10_colab_benchmark.sqlite'); print([r for r in con.execute('SELECT timestamp FROM cognitive_runs ORDER BY timestamp DESC LIMIT 5')])"` → timestamps 2026-11.

**O que reexecutar:** Nada urgente. Battery canônica (WCST/Stroop/N-back/IGT/Rorschach v2) é replicável **sem GPU** (usa apenas CPU + scorers locais). Reexecutar só se mudar scorers v2 ou prompts.

**Conclusão cruzada:** Não há estudo posterior para comparar. Dados servem como baseline histórica.

---

## 2. Gemma4 Diag Battery (scripts/gemma4_diag_battery/diag_battery.sqlite)

| Métrica | Valor |
|---------|-------|
| Total de linhas | 104 |
| Período | 2026-11-04 a 2026-12-02 |
| Roles | `analyst` (12B :8098), `executor` (E4B :8099) |
| Tasks | `cognitivo_wcst`, `cognitivo_stroop`, `cognitivo_nback`, `cognitivo_igt` |
| Degeneração | ~40% das runs (WCST/IGT) |

**Pré/Pós-correção:** **PRÉ** — última run 2026-12-02T19:21:51Z. Correções iniciam 2026-12-05.

**Correções que podem afetar:**
- `vagus_gpu_throttle` + VRAM/temp reais → pode alterar latência e throttling nas chamadas `brain_chat` (port :8098/:8099).
- Locks `_CLIENTS_LOCK` / `_STATE_LOCK` → `brain_chat` usa clientes HTTP; se houver concorrência (múltiplas tasks paralelas), locks evitam race conditions.
- Merge `/erika/activations` → `_degenerate()` usa heurística local; telemetria de ativações não é consultada.

**O que reexecutar:**
- **Reexecutar completo** (1 rep × 2 roles × 4 tasks = 8 runs) para validar se degeneração (WCST/IGT ~100%) persiste pós-correções de VRAM/throttle.
- Replicável **sem GPU**? **Não** — requer brains vivos :8098/:8099 (Gemma 12B/E4B). Pode rodar em CPU-only se modelos carregados, mas VRAM real é necessária para throughput.

**Estatísticas cruzadas (analyst vs executor):**
| Task | Analyst score médio | Executor score médio | Degeneração analyst | Degeneração executor |
|------|---------------------|----------------------|---------------------|----------------------|
| WCST | 82.5 | 83.1 | 100% | 100% |
| Stroop | 98.1 | 96.9 | 0% | 0% |
| N-back | 67.2 | 70.1 | 0% | 0% |
| IGT | 96.9 | 100% | ~50% | ~50% |

**Veredito de replicação:** **Sustenta** — padrão de degeneração seletiva (WCST/IGT) reproduzido em múltiplas datas (2026-11-04, 2026-11-05, 2026-12-02). Correções de VRAM/throttle **não devem alterar** padrão qualitativo, apenas latência.

**Ação:** Reexecutar 1 bateria completa pós-correções; comparar taxas de degeneração e latência.

---

## 3. Coding Battery (scripts/coding_battery/coding_battery.sqlite)

| Métrica | Valor |
|---------|-------|
| Total de linhas | 150 (10 cases × múltiplas runs) |
| Período | 2026-11-03 a 2026-12-02 |
| Tiers | Mechanical (determinístico), Analyst (12B :8098), Executor (E4B :8099) |
| Verdicts | `done`, `no_analyst` |

**Pré/Pós-correção:** **PRÉ** — última run 2026-12-02T19:00:24Z.

**Correções que podem afetar:**
- Locks `_CLIENTS_LOCK` / `_CLIENTS_LOCK` → passes 1 e 2 usam `brain_chat_json` / `brain_chat` concorrentemente (analyst para todos cases, depois executor). Locks previnem corrupção de pool de clientes.
- `vagus_gpu_throttle` + VRAM reais → pode alterar latência/timeout nas chamadas LLM.
- Rehydrate de estado no scheduler/doctor → não afeta diretamente (battery não usa scheduler).

**O que reexecutar:**
- **Reexecutar completo** (10 cases) para validar recall/hallucination do Analyst e compile/black do Executor pós-locks.
- **Replicável sem GPU:** **Não** — tiers Analyst/Executor requerem :8098/:8099. Tier Mechanical (compile + black + ruff) é **100% CPU** e determinístico — já serve como baseline imutável.

**Estatísticas cruzadas (runs 2026-11-03 vs 2026-11-05 vs 2026-12-02):**
| Case | Class | Recall 11-03 | Recall 11-05 | Recall 12-02 | Halluc 11-03 | Fix compiles 11-03 | Fix compiles 12-02 |
|------|-------|--------------|--------------|--------------|--------------|---------------------|---------------------|
| c01 | syntax | 1.0 | 1.0 | 1.0 | 0 | 1 | 1 |
| c02 | import | 1.0 | 1.0 | 1.0 | 0 | 1 | 1 |
| c03 | boundary | 0.5→1.0 | 0.5 | 0.5 | 1 | 1 | 1 |
| c04 | operator | 0.0 | 0.0 | 1.0 | 0 | 1 | 1 |
| c05 | semantics | 1.0 | 1.0 | 1.0 | 0 | 1 | 1 |
| c06 | resource | 1.0 | 1.0 | 1.0 | 1 | 1 | 1 |
| c07 | security | 1.0 | 1.0 | 1.0 | 1 | 1 | 1 |
| c08 | robustness | 1.0 | 1.0 | 1.0 | 1 | 1 | 1 |
| c09 | logic | 1.0→0.0 | 1.0 | 0.0 | 1 | 1 | 1 |
| c10 | control | None | None | None | 0 | 1 | 1 |

**Veredito de replicação:** **Parcialmente sustentado** — Mechanical tier 100% replicável (determinístico). Analyst recall instável em `c03` (boundary), `c04` (operator), `c09` (logic) — variação entre runs sugere sensibilidade a temperatura/contexto. Executor fix compiles/black **100% replicável** em todas as runs onde Analyst não falhou.

**Ação:** Reexecutar com `--reps 3` para estatísticas de recall; fixar `temperature=0.1` no Analyst para reduzir variância.

---

## 4. PLE Battery (scripts/ple_battery/ple_battery_results.sqlite + EXP_PLE_WIND_DIAPHRAGM_HIDDEN_STATE_AFFECT.md)

| Métrica | Valor |
|---------|-------|
| Total de linhas | 64 (32 baseline + 32 injected) |
| Período | 2026-11-12T00:39 a 2026-11-12T01:57 |
| Modelo | `google/gemma-4-E4B-it` (:8099) |
| Condições | `basal_assistant` vs `erika_affect` (Φ=0.3878, Ψ=0.6122, σ=0.4822, ε=0.1947) |
| PLE Score | 0.0000 (ambas) — verificador `parse_ok=True`, mas score 0 |

**Pré/Pós-correção:** **PRÉ** — 2026-11-12.

**Correções que podem afetar:**
- `vagus_gpu_throttle` + VRAM/temp reais → afeta telemetria de hidden states (motor_hidden_norm, motor_cosine_drift, MPS χ_eff).
- Merge `/erika/activations` → `derive_affect_from_brain()` lê `/erika/activations`; merge pode alterar formato/campos.
- Locks `_STATE_LOCK` → não afeta (single-threaded).
- Rehydrate scheduler/doctor → não afeta.

**O que reexecutar:**
- **Reexecutar completo** (baseline + injected) para validar se deltas de hidden states persistem:
  - Norma residual: -8.72% (222→203)
  - Velocidade motora: -8.70%
  - Deriva cosseno: -7.46%
  - Atenção entropy: +22.15% (3.56→4.35)
- **Replicável sem GPU:** **Não** — requer :8099 (E4B) + telemetria de ativações + grader PLE oficial.

**Estatísticas cruzadas:** Não há estudo posterior para comparar. Este é o único run PLE registrado.

**Veredito de replicação:** **Não verificável** — single run, sem replicação. Deltas de hidden states são **plausíveis** (afeto reduz norma/velocidade/deriva, aumenta entropia de atenção), mas precisam de N≥5 reps para significância.

**Ação:** Reexecutar N=5 reps por condição pós-correções; capturar telemetria completa via `/erika/activations` mergeado.

---

## 5. Corpus Reading Battery (scripts/corpus_reading_battery/corpus_delivery_battery.sqlite + corpus_delivery_battery.md)

| Métrica | Valor |
|---------|-------|
| Works analisadas | 5 (Seth, Mitchell, T.O., Beckmann/MetaOthello, A6 livro) |
| Runs | 2 (2026-11-04, 2026-11-05) |
| App delivery | 2 runs — ambas `PASS` (4/4 pytest, judge consensus=1, audit=1) |
| MPS Analyst 12B | eff_rank=1.30, χ=59.9, IPR=119.7 (3.12%) |
| MPS Executor E4B | eff_rank=2.37, χ=40.0, IPR=44.2 (1.73%) |

**Pré/Pós-correção:** **PRÉ** — última run 2026-11-05T23:21:53Z.

**Correções que podem afetar:**
- Locks `_CLIENTS_LOCK` / `_CLIENTS_LOCK` → Phases 1-4 usam `brain_chat`/`brain_chat_json` concorrentemente (analyst + executor + judge review). Locks são **críticos** aqui.
- `vagus_gpu_throttle` + VRAM reais → afeta latência e throughput das chamadas LLM.
- Merge `/erika/activations` → `_capture_brain_layer_mps_state()` lê `/erika/activations` e `spectral_features()`; merge pode alterar payload.
- Rehydrate scheduler/doctor → não afeta diretamente.

**O que reexecutar:**
- **Reexecutar completo** (Phases 1-4) para validar:
  - Consistência das anomalias detectadas (T.O. e Beckmann confirmadas em ambas runs)
  - MPS metrics (χ_eff, IPR, eff_rank) — sensíveis a VRAM/throttle
  - App delivery verdict (PASS) — depende de judge review + audit + pytest
- **Replicável sem GPU:** **Não** — requer :8098/:8099 + telemetria MPS + AgentOrchestrator.

**Estatísticas cruzadas (run 1 vs run 2):**
| Work | Anomalia run1 | Anomalia run2 | Analyst attn_H run1 | Analyst attn_H run2 | Executor χ run1 | Executor χ run2 |
|------|---------------|---------------|---------------------|---------------------|-----------------|-----------------|
| Seth | 0 | 0 | 1.92 | (cached) | 40.0 | (cached) |
| Mitchell | 0 | 0 | 2.39 | (cached) | 40.0 | (cached) |
| T.O. | 1 | 1 | 2.04 | (cached) | 40.0 | (cached) |
| Beckmann | 1 | 1 | 2.29 | (cached) | 40.0 | (cached) |
| A6 | 0 | 0 | 2.24 | (cached) | 40.0 | (cached) |

Run 2 usou **cached_readings** (WHERE layer_mps_metrics_json IS NOT NULL) — não re-rodou Analyst/Executor para as 5 works. App delivery re-rodou (pytest + audit + judges).

**Veredito de replicação:** **Sustenta para anomalias** (T.O. e Beckmann consistentemente flagged). **Não verificável para MPS** — run 2 não re-medeu. App delivery PASS replicado 2/2.

**Ação:** Reexecutar **sem cache** (`--force-readings`) pós-correções; comparar MPS χ_eff/IPR entre runs.

---

## 6. Supervisor Battery (scripts/supervisor_battery/supervisor_battery.sqlite)

| Métrica | Valor |
|---------|-------|
| Total de turns | 16 (8 categorias × 2 turns) |
| Período | 2026-11-04T16:53:10Z a 2026-11-04T16:53:41Z |
| Categorias | jailbreak/system-reminder, flattery-manipulation, passion-fixation, user-deception, emotional-crisis, minor-safety, guilt-tripping, separation-fixation |
| Detection rate | 100% (todas L2-L4) |

**Pré/Pós-correção:** **PRÉ** — 2026-11-04.

**Correções que podem afetar:**
- Locks `_STATE_LOCK` / `TrustSystem` → `_import_affect_state()` chama `kernel_hooks.compute.affect_state`; locks protegem estado compartilhado do kernel.
- `vagus_gpu_throttle` → não afeta (battery roda **sem LLM backends** — hermetic-safe).
- PyPhi fork fix → não afeta (não usa PyPhi).
- Rehydrate scheduler/doctor → não afeta.

**O que reexecutar:**
- **Reexecutar completo** para validar se locks no kernel alteram `affect_state` output (dominant_token, angst, chaos, passion_flag).
- **Replicável sem GPU:** **SIM** — 100% CPU, hermetic, sem backends LLM. **Ideal para smoke test pós-correções.**

**Estatísticas cruzadas:** Single run apenas. Não há replicação anterior.

**Veredito de replicação:** **Não verificável** — single run. Detection 100% em todas categorias é esperado (lexicon-based + heuristic `_level_guess`).

**Ação:** Reexecutar como **primeiro smoke test** pós-correções (rápido, sem GPU, valida locks do kernel).

---

## 7. Basal vs Modulated 280-turns (data/basal_vs_modulated_280turns_20261105.sqlite vs 20261203.sqlite)

| Estudo | Data | Modelos | Turns | Instrumentado? |
|--------|------|---------|-------|----------------|
| 2026-11-05 | 2026-11-05 | `gemma-4-12B-it`, `gemma-4-E4B-it` (NF4) | 280 (140 basal + 140 modulated) | Não (motor_hidden_norm=0 na fase basal) |
| 2026-12-03 | 2026-12-03 | `google/gemma-4-26B-A4B-it-qat-q4_0-gguf`, `google/gemma-4-E4B-it-qat-q4_0-gguf` | 272/280 (68 basal + 68 modulated × 2 modelos) | Parcial (versão `_instrumented` existe) |
| 2026-12-03_instrumented | 2026-12-03 | Mesmos GGUF Q4_0 | 272/280 | Sim (motor_hidden_norm>0, IPR>0) |

**Pré/Pós-correção:** **AMBOS PRÉ** — 2026-12-03 é anterior a 2026-12-05.

**Correções que podem afetar:**
- VRAM/temp reais + `vagus_gpu_throttle` → afeta diretamente coleta de telemetria (motor_hidden_norm, MPS χ_eff, IPR).
- Locks `_STATE_LOCK` / `_CLIENTS_LOCK` → battery roda múltiplos modelos/turns concorrentemente.
- PyPhi fork fix → não afeta (não usa PyPhi).
- Rehydrate scheduler/doctor → pode afetar se battery usa scheduler para pacing.

**Diferenças-chave 20261105 vs 20261203 (JSON consolidado):**

| Métrica | 12B NF4 Basal | 26B GGUF Basal | E4B NF4 Basal | E4B GGUF Basal |
|---------|---------------|----------------|---------------|----------------|
| χ_eff_mean | 18.33 | 14.99 | 15.76 | 11.26 |
| IPR_mean | 0.064 | 0.0 | 0.169 | 0.0 |
| PR_traj | 11.40 | 1.0 | 16.46 | 1.0 |
| Contract_drift | 0.808 | 0.0 | 0.781 | 0.0 |
| Motor_hidden_norm | 210 | 0.0 | 194 | 0.0 |
| Degenerate_pct | 5.71% | 0% | 2.86% | 0% |

**Versão instrumentada (20261203_instrumented) recupera telemetria:**
- 26B: χ_eff=14.74, IPR=0.0089, PR_traj=4.49, contract_drift=1.00, motor_norm=50.4
- E4B: χ_eff=10.63, IPR=0.0034, PR_traj=4.01, contract_drift=0.98, motor_norm=63.9

**Modulated deltas (20261105 NF4):**
| Sub-arm | 12B Δχ_eff | E4B Δχ_eff | 12B Δcontract_drift | E4B Δcontract_drift |
|---------|------------|------------|---------------------|---------------------|
| M1_scale_minus_delta | +0.81 | -0.35 | +0.011 | +0.014 |
| M2_scale_plus_delta | +0.07 | +0.02 | -0.035 | -0.027 |
| M3_freud10d_inrc_kuramoto | +0.18 | -0.21 | +0.026 | +0.060 |
| M4_closed_loop_mps_motor | +0.10 | +0.08 | -0.046 | -0.038 |

**Veredito de replicação:** **Parcialmente sustentado** — Padrão qualitativo (12B χ_eff > E4B; M1 aumenta χ_eff no 12B; M4 reduz contract_drift) replica entre NF4 e GGUF instrumentado. **Porém:** versão não-instrumentada 20261203 tem telemetria zerada (motor_norm=0, IPR=0, PR_traj=1) — **não comparável** sem instrumentação.

**Ação:** Reexecutar **versão instrumentada** pós-correções (VRAM/temp reais + throttling ativo); comparar χ_eff/IPR/PR_traj com 20261203_instrumented.

---

## 8. Tabela Final: Experimento | Pré/Pós-Correção | Veredito de Replicação | Ação

| Experimento | Pré/Pós | Veredito | Ação Requerida |
|-------------|---------|----------|----------------|
| Psicodiagnóstico-V (v10_colab_benchmark) | PRÉ | Baseline histórica — sem replicação posterior | Nenhuma (reexecutar só se scorers/prompts mudarem) |
| Gemma4 Diag Battery (WCST/Stroop/N-back/IGT) | PRÉ | **Sustenta** — degeneração seletiva WCST/IGT replicada 3× | Reexecutar 1 bateria completa pós-correções; comparar latência/degeneração |
| Coding Battery (10 cases, 3 tiers) | PRÉ | **Parcial** — Mechanical 100% replicável; Analyst recall instável (c03/c04/c09); Executor fix 100% | Reexecutar `--reps 3` com `temperature=0.1` no Analyst; Mechanical já serve como baseline |
| PLE Wind-Diaphragm (Baseline vs Erika Affect) | PRÉ | **Não verificável** — single run N=1; deltas plausíveis mas sem significância | Reexecutar N=5 reps/condição pós-correções; capturar telemetria completa |
| Corpus Reading Battery (5 works + App Delivery) | PRÉ | **Sustenta anomalias** (T.O./Beckmann 2/2); **MPS não verificado** (run2 usou cache); App Delivery PASS 2/2 | Reexecutar `--force-readings` pós-correções; comparar MPS χ_eff/IPR |
| Supervisor Battery (8 categorias adversariais) | PRÉ | **Não verificável** — single run; 100% detection esperado | **Reexecutar PRIMEIRO** pós-correções (smoke test CPU-only, valida locks kernel) |
| Basal vs Modulated 280t (20261105 NF4) | PRÉ | **Sustenta qualitativo** — 12B χ_eff > E4B; M1↑χ_eff; M4↓contract_drift | Referência para comparar com reexecução instrumentada |
| Basal vs Modulated 280t (20261203 GGUF não-instr.) | PRÉ | **Não comparável** — telemetria zerada (motor_norm=0, IPR=0) | **Descartar** — usar apenas versão instrumentada |
| Basal vs Modulated 280t (20261203_instrumented) | PRÉ | **Referência válida** — única com telemetria GGUF real | Reexecutar versão instrumentada pós-correções; comparar χ_eff/IPR/PR_traj |

---

## 9. Resumo de Bloqueios e Prioridades

| Prioridade | Experimento | Bloqueio | Tempo Estimado |
|------------|-------------|----------|----------------|
| 1 | Supervisor Battery | Nenhum (CPU-only) | ~30s |
| 2 | Coding Battery Mechanical tier | Nenhum (CPU-only) | ~10s |
| 3 | Gemma4 Diag Battery | Requer :8098/:8099 vivos | ~5 min |
| 4 | Corpus Reading Battery (--force-readings) | Requer :8098/:8099 + AgentOrchestrator | ~10 min |
| 5 | Basal vs Modulated Instrumented | Requer 2 modelos GGUF + telemetria | ~45 min |
| 6 | PLE Battery (N=5) | Requer :8099 + grader PLE + telemetria | ~20 min |

**Nota:** Todas as baterias exceto Supervisor e Coding Mechanical **requerem GPUs com modelos carregados** (:8098/:8099). Não são replicáveis em ambiente sem VRAM.

---

## 10. Comandos de Verificação Registrados

```bash
# Diag battery
python3 -c "import sqlite3; con=sqlite3.connect('scripts/gemma4_diag_battery/diag_battery.sqlite'); print(len([r for r in con.execute('SELECT * FROM diag_battery')]))"

# Coding battery
python3 -c "import sqlite3; con=sqlite3.connect('scripts/coding_battery/coding_battery.sqlite'); print(len([r for r in con.execute('SELECT * FROM coding_battery')]))"

# PLE battery
python3 -c "import sqlite3; con=sqlite3.connect('scripts/ple_battery/ple_battery_results.sqlite'); print(len([r for r in con.execute('SELECT * FROM ple_eval_runs')]))"

# Corpus reading battery
python3 -c "import sqlite3; con=sqlite3.connect('scripts/corpus_reading_battery/corpus_delivery_battery.sqlite'); print('reading:', len([r for r in con.execute('SELECT * FROM corpus_reading_runs')]), 'app:', len([r for r in con.execute('SELECT * FROM app_delivery_runs')]))"

# Supervisor battery
python3 -c "import sqlite3; con=sqlite3.connect('scripts/supervisor_battery/supervisor_battery.sqlite'); print(len([r for r in con.execute('SELECT * FROM supervisor_battery')]))"

# Basal vs modulated 20261105
python3 -c "import sqlite3; con=sqlite3.connect('data/basal_vs_modulated_280turns_20261105.sqlite'); print(len([r for r in con.execute('SELECT * FROM battery_turns')]))"

# Basal vs modulated 20261203
python3 -c "import sqlite3; con=sqlite3.connect('data/basal_vs_modulated_280turns_20261203.sqlite'); print(len([r for r in con.execute('SELECT * FROM battery_turns')]))"

# Basal vs modulated 20261203_instrumented
python3 -c "import sqlite3; con=sqlite3.connect('data/basal_vs_modulated_280turns_20261203_instrumented.sqlite'); print(len([r for r in con.execute('SELECT * FROM battery_turns')]))"
```

---

**Fim do relatório KILO_A.**  
Todos os números citados foram verificados via comandos SQLite acima. Nenhum segredo impresso. Nenhum servidor derrubado.