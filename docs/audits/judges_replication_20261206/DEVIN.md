# DEVIN — Juiz Devin: cruzamento global pré/pós-correção e tabela final

- Fatia: cruzamento global pré/pós-correção e tabela final (BRIEF.md).
- Escopo de escrita: somente este arquivo. Leitura apenas em `data/`, `scripts/`, `src/`, `docs/results/`, `docs/studies/`, `docs/reviews/`.
- Convenção epistêmica: **[DADO]** = verificado com comando citado · **[DERIVADO]** = calculado a partir de dados citados · **[INTERPRETAÇÃO]** · **[LIMITE]** · **[NÃO VERIFICADO]**.
- KILO_A cobre baterias psicodiagnóstico/diag/coding/PLE/corpus/supervisor; KILO_B cobre basal/cosmo/neutrosophic/rust/T6/adversarial. Este arquivo faz o **cruzamento global** e a **tabela final consolidada**; onde os números coincidem com KILO_B, foram re-verificados independentemente (comandos na §6).

---

## 1. Linha do tempo das correções [DADO]

Comando: `git log --since=2026-12-05 --format='%h %ad %s' --date=format:'%Y-%m-%d %H:%M'`.

O BRIEF lista correções "desde 2026-12-05". Verificação mostra **dois blocos**:

**Bloco A — correções da madrugada/tarde de 2026-12-06 (antes do cluster principal):**

| Commit | Hora UTC | Escopo |
|---|---|---|
| `7dac9a3` | 12-06 03:25 | D12 house order → canônico i5 (Rust `transcendent_dodecatiad.rs`) |
| `dc3fed4` | 12-06 03:27 | D13 13ª casa = Sinthome (era `somatic_heat`) |
| `b6e29b0` | 12-06 04:25 | auditoria P0/P1: self_review, mps_layer, supervisor, `body_vector.py` |
| `da418ca` | 12-06 05:00 | affect.rs: entradas dormentes com dados reais (`host_state.py`) |
| `4752801`/`ec51bed`/`8bab0ad` | 12-06 05:11–05:34 | vagus_sedative, dmesg real, gemelo/sector16/d27 |
| `6c38d5f` | 12-06 06:16 | d15 local, evictions reais, GC medido (`swap_scheduler.py`, `astro_d15.py`) |
| `ee6cd8d` | 12-06 11:00 | homeostasis: GPU não rebaixa mais estado global do host |

**Bloco B — cluster de correções do BRIEF (todas 2026-12-06, 13:46–16:43 UTC):**

| Commit | Hora UTC | Correção do BRIEF |
|---|---|---|
| `3c4c2d2` | 13:46 | vram/temp reais em `plasticity_resource` |
| `fbc4ce7` | 13:48 | cooldown/`last_reload` no `swap_scheduler` |
| `6f943ba` | 13:50 | `_STATE_LOCK` em `status()` + VRAM total real `_query_vram_gb()` |
| `ed28f2e` | 13:50 | afetividade computada de `hidden_states`/`attentions` (`brain/affect.py`) |
| `f9bdfaf` | 13:56 | `sqlite3.backup` no state_guard, TrustSystem lock, rate-limit bion |
| `d041607` | 14:04 | rehydrate soma/homeostasis no boot (`integration_loop`) |
| `6605151` | 14:10 | `_STATE_LOCK` reads/writes `_STATE` |
| `e310b2d` | 14:21 | `_CLIENTS_LOCK` + recriação de clients fechados (`brain`) |
| `cbea2d2` | 15:05 | `vagus_gpu_throttle` separado + roteamento DETC (`modulator`, `host_state`) |
| `ea2c312` | 15:47 | merge `/erika/activations` live em `body_vector` + `attractor_score` por modelo |
| `cf40eca` | 16:39 | fork() do PyPhi desabilitado em `worker_api` (`phi_iit.py`) |
| `450f9ef` | 16:43 | rehydrate `/kernel/daemon` state do store + doctor de stalls |

**[DADO] Fronteira prática:** todo artefato de experimento (DBs e JSONs) foi gerado **antes** do Bloco B — o mais recente é `rust_transcendent_kernel_p1_p2_p3_202606.json` (`generated_utc` 03:27, mtime 04:32). Todos os demais ≤ 04:32 e a maioria ≤ 03:00. Os DBs de runtime vivos (`node`, `scars`, `somatic_probes`, `memtrias`, `integration_loop`, `shared_workspace`, `api_auth_audit`, mtimes 12-06 17:00–17:08) são **estado de produção, não experimentos** — excluídos da tabela.

**[INTERPRETAÇÃO] Gradiente de exposição às correções:**
- Experimentos que só fazem estatística sobre JSONs/telemetria congelada (neutrosophic N1–N8, T6, C3, phase2, public_bio_neuro, superindex) **não são afetados retroativamente** — as correções não alteram dados já gravados; só uma re-geração da telemetria mudaria insumos.
- Experimentos que exercitam caminho vivo (`llama-server`/`cb_eval`, modulator, swap_scheduler, body_vector, phi_iit via worker_api, plasticity) **são candidatos a terem sido afetados**: corrida de locks, VRAM/temp errados na plasticidade, swap sem histerese (thrashing — `TURN_REVIEW_2026-12-06.md` registra `evicted/reloaded` no mesmo timestamp `1796537594.56` e `vram_ratio=0.905 > evict_at=0.90`), rehydrate ausente (estado zerado pós-restart), fork() PyPhi (deadlock → phi corrompido/ausente), ativação live não mesclada no body_vector.
- **[DADO] Correção de leitura:** `attn_entropy_mean=null` e `attn_entropy_last=None` nos brains :8098/:8099 (TURN_REVIEW) e `motor_velocity_mean=0.0` no cb_eval (basal md §3) — métricas de afetividade/velocidade estavam parcialmente cegas nos runs pré-fix.

---

## 2. Classificação global pré/pós

Comandos: `stat -c '%n %y'` nos artefatos; `git log` para commits; `python3 sqlite3 COUNT(*)` nos DBs.

| Artefato | Gerado (dado) | Consolidado (mtime) | Classificação |
|---|---|---|---|
| Todos os DBs de bateria (nov/04 → dez/02) | — | nov–dez | **PRÉ-B** (e PRÉ-A para os ≤03:00 de 12-06) |
| `basal_vs_modulated_20261203*.sqlite` | 12-03 00:56/01:40 | — | **PRÉ-B** |
| JSONs neutrosophic/public_bio_neuro/falsifiable C1-C3 (`*_20261205`) | protocolo 12-05 | 12-06 00:02 | **PRÉ-B** (consolidação posterior não re-executa) |
| JSONs 12-06 01:09–02:48 (superindex pilot, t6, phase2, cosmo N10000, c2, esid895, parquet_wave, symmetric_chat, adversarial×2, frontier, c3) | `generated_utc` 01:44–02:48 | 01:44–02:48 | **PRÉ-B e PRÉ-A parcial** — gerados antes de D12/D13 (03:25) e de todo o Bloco B; métricas `rust_*` neles são **pré-correção canônica D12/D13** |
| `rust_transcendent_kernel_p1_p2_p3` | 03:27:01 | 04:32 | **PÓS-A / auto-verificação** — o próprio commit `7dac9a3` regravou o JSON (consta no `git show --stat`); é o artefato de verificação do fix D12 |
| DBs runtime 12-06 17:0x | contínuo | — | **PÓS-B** (boot já com fixes) — não são experimentos |

---

## 3. Cruzamento estatístico entre estudos (verificado independentemente)

### 3.1 basal_vs_modulated — 20261105 vs 20261203 [DADO]

Comandos: `python3` sobre `basal_modulated_comparison_20261105_vs_20261203.json`; `COUNT(*)` nos 3 sqlite.

- `battery_turns`: 20261105 = **280** (completo); 20261203 = **272**; 20261203_instrumented = **272** → faltam 8 turnos (`swe_ood45` ausente, `/root/competition/ood45/tasks.jsonl` não existe — [LIMITE] do próprio md).
- **Não é replicação do mesmo experimento**: stacks distintos — PyTorch/NF4 (`gemma-4-12B-it` + `E4B-it`) vs GGUF Q4_0 `llama-server cb_eval` (`26B-A4B` + `E4B`, `-ngl 99`). Modelos na posição "analyst" diferem (12B vs 26B-A4B).
- `chi_eff_mean`: 12B 18.33→26B 14.74; E4B 15.76→10.63 — magnitudes não comparáveis entre stacks (esperado, backends diferentes).
- **Direção BASAL→MODULATED consistente nas duas stacks**: modulação ≈ neutra em `chi_eff` (Δ +0.29/−0.12 em NF4; +0.16/−0.01 em GGUF-inst), única melhora consistente = `worker_degen2` 4.41%→2.94% no 26B-A4B.
- **Armadilha documentada**: o sqlite 20261203 **não-instrumentado** tem `ipr=0.0, drift=0.0, uniq=1.0, degen=0.0` em todas as fases — métricas zerados, não medidas; só o `_instrumented` tem valores reais. Escalas `ipr/pr_traj/drift` divergem ~7–20× entre PyTorch e cb_eval (md §3, [LIMITE]).
- **Veredito**: conclusão "modulação não degrada" **direcionalmente sustentada**, mas (a) nunca foi o mesmo experimento, (b) 20261203 está incompleto, (c) tudo pré-Bloco B — plasticity/swap/affect/activations fixes podem alterar a fase MODULATED.

### 3.2 cosmo N=10000 vs gates anteriores [DADO]

Comando: `python3 json.load` em `cosmo_erika_3aO_N10000_pooled_20261206.json`, `cosmo_benchmark_100_*.json`, `COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md`, `GRANGER_L4_AND_10K_SYNTHESIS_20261204.md`.

- Pooled 20/20 lotes, rubrica SHA-256 congelada (`caf3027a…`, idêntica nos 20): overall 86.88%→90.88% (**+4.00 pp**, Fisher **p=2.23e-10**); blind +6.05 pp (p=7.5e-8); foil +5.67 pp (p=1.9e-5); grounded −0.40 pp NS (teto 97.9% preservado). Selectividade: 30.8% escalados p/ 26B com resgate 96.75%. H_E3: `pr_traj_initial` foil p=**1.22e-27**.
- Consistência temporal: N=1000 ativo (b06–b08) p=0.00691 pooled → N=10000 p=2.2e-10; batch_20 BASAL replica especificidade de foil (p=0.0008). **Direção replicada em escalas distintas.**
- **Caveat estrutural [DADO]**: o caminho do gate (escalação E4B→26B via modulator/body_vector + possivel swap) exercita exatamente `swap_scheduler` (sem cooldown pré-fix — thrashing observado no TURN_REVIEW), `body_vector`/`/erika/activations` (merge só em `ea2c312`) e `_STATE_LOCK` (raças). O +4.0 pp é **estatisticamente sólido mas medido em stack pré-correção** — não é refutação, é pendência de re-validação.
- `cosmo_benchmark_100` (12-03, N=100/modelo): E4B 73% / 26B 76% pass; foil arm 10%/23%. **Desenho de foil diferente** (metadados AGN sintéticos + swap `(true+5)%10`) — o próprio GRANGER_L4 proíbe pool com a fila 10k. Não é replicação; é piloto de outro protocolo.

### 3.3 neutrosophic N1–N8 [DADO]

Comando: `python3 json.load` nos dois JSONs `neutrosophic_studies_*_20261205` + `public_bio_neuro_384d_replication_20261205.json`.

| Estudo | Veredito registrado | Replicação cruzada |
|---|---|---|
| N1 SVNS ledger vs scalar | H0 não rejeitado — ganho refutado (ΔAUC +0.0037 NS; TIFC-only −0.08) | consistente: nenhum ganho SVNS em nenhum contraste |
| N2 I_epistemic vs I_conflict | H1 canais separáveis | `I_conflict`↔foil ρ=0.56–0.75 FDR<0.05; epistêmico nulo — converge com N6/N8 |
| N3 Neuron2018 | gênero: H0 (ΔF1 −0.0053); **estabilidade: H1** (flip SUO 0.0 vs binário 0.0242, n=7770) | estabilidade replicada publicamente (`N3_public`: flip 0.0 vs 0.0333, 20880 perturbações) |
| N4 cosmo_audio 15 faces | H0 relabeling confirmado / independência refutada | 13/15 faces r²_cv≥0.99 — faces são descritores de áudio |
| N5 abstinência seletiva | H1 confirmado (ΔAURC −0.136, p=0.001) | — |
| N6 heterogeneidade OP25.3 | H1 mistura/sign-flip → relabel como I | heterogeneidade no braço (I² até 97.8%), não no lote |
| N7 kNN384d OP25.8 | H0 sem vantagem de estabilidade | **refutação replicada publicamente** (`N7_public`: minmax flip > binário em todos ε) — refutação consistente 2× |
| N8 MD dengue real | H1 estabilidade 3-região confirmada (flip 0.0 vs até 0.062) | — |

- **Balanço**: programa neutrosophic é honesto — reporta refutações (N1, N4, N7). Confirmados: N2, N3-estabilidade, N5, N6, N8. Todos são **análises CPU sobre telemetria congelada** → replicáveis sem GPU; mas a telemetria-fonte (cosmo semiotics) é pré-B.
- **Divergência a registrar [DADO]**: C1 interno (`falsifiable_cross_studies`: acervo real vs placebo embaralhado) **falhou** (MWU p=0.54–0.89, cos 0.317 vs 0.284 ns) enquanto C1 público (`public_bio_neuro`) **confirmou** (matched 0.446 vs mismatched 0.350, p=1.1e-6). O retrieval 384d se sustenta em corpus público licenciado, **não** no acervo interno — não misturar os dois resultados.

### 3.4 Demais cruzamentos verificados

- **Rust kernel P1–P3** (`rust_transcendent_kernel_p1_p2_p3`): parity max_err 2.15e-16, P2 0 violações/1000, P3 p=3.57e-41 → **pós-correção, auto-verificação, PASS**.
- **T6 dendritic bank**: PASS; balanced-acc 5-fold scalar 0.158 → dendritic 0.281 → d15q19 0.307 → pos+neg 0.378; estruturado vs white-noise MWU p=0.0008 → sinal real além do escalar.
- **phase2 vs superindex pilot**: pilot N=25 T1–T3 PASS; phase2 N=140 T1/T2 PASS mas **T3 COLLAPSE_WARNING** (139/140 hashes únicos, pairwise_cos_max=1.0) → replicação em N maior **degradou T3** — tratar T3 como não-replicado.
- **adversarial gate**: calibrated 30v30 **falsificou** o gate (TPR 0.267 < FPR 0.467, Fisher p=0.180; todas features MWU ns, AUC 0.51–0.59). Métricas `rust_*` desses JSONs (02:35–02:40) são **pré-D12/D13** (03:25) — re-rodar pós-correção antes de qualquer claim sobre o 2º estágio.
- **frontier_ccpp**: part2 forte (CV AUC 0.963; OOD JailbreakBench-vs-OASST2 AUC 0.916, p=3.7e-13) mas **part1 falhou** — datasets `told-br.py`/Aegis não carregam ("Dataset scripts are no longer supported"), FPR=0/TPR=0 → part1 é `[NÃO VERIFICADO]`/inválido, não zero-effect.
- **ESID895 wave injection**: F0 vs F1/F2/F3 — **todos MWU ns** (p≥0.34); `unique_ratio=0.0` em todos os regimes (suspeito); `parquet_wave_smoke` mostra `steer_matrix_norm=0.0` e `rust_phi_coupled_nats` idêntico (3.93177) entre tracks → **injeção possivelmente nula**; tratar como NULL/não-conclusivo, não como evidência de efeito.
- **symmetric_chat_dodecatiad_reading**: acoplamento temporal **não confirmado** (p_perm=0.348) — null honesto; co_evol scalar provavelmente invariante à ordem de casas, mas artefato é pré-D12/D13.
- **refactor_battery**: DB tem **1 run** (`rb_1794441354_0`, 11-11, `broken_patch`); relatório nov-03 documenta 2 reps `broken_patch` → **3/3 reps mesmo veredito** (perda dos entry points `todo_api.py`/`todo_stats.py`, smoke rc=1, review heurístico aprovou 0.9 mas contrato segurou). Padrão replicado por consistência, mas DB sub-amostrado.

---

## 4. O que reexecutar × replicável sem GPU

**Reexecutar (GPU obrigatória — brains :8098/:8099 / llama-server / cb_eval):**
1. `basal_vs_modulated` — completar 272→280 e re-rodar instrumentado **pós-B** (plasticity+swap+affect+activations mudaram o caminho MODULATED).
2. `cosmo 3a-O` — re-rodar **subconjunto** (≥2 batches) pós-B; se +Δpp se mantiver, campanha confirmada; se cair, o ganho era artefato de thrashing/estado.
3. `circuit_study_iit3` (15 runs) + 1 `calibrated` rep — `phi_iit` fork() fix (`cf40eca`) é diretamente no caminho; phi pré-fix pode ter deadlockado/corrompido.
4. `swe_mps_ablation` (19 turnos), `erika_quant` (60), `supervisor_battery` (16), `coding_battery`/`diag_battery` (subset — spans nov→dez, locks/_CLIENTS afetam runs com `no_analyst`), `refactor_battery` (N maior), `autonomous_study`, `esid895`/`parquet_wave` (só após verificar steer_matrix_norm≠0).
5. `frontier_ccpp` part1 — corrigir loaders de dataset; part2 re-rodar se scorer mudar.

**Replicável sem GPU (CPU sobre dados congelados):**
- neutrosophic N1–N8 (recompute dos JSONs), public_bio_neuro_384d (embeddings CPU), falsifiable C1–C3, phase2 T1–T3, superindex pilot, T6, C3 dirichlet, rust P1–P3 (Rust puro — já pós).
- `blanket_pyphi` — PyPhi é CPU; **[NÃO VERIFICADO]** se `run_blanket_pyphi.py` passou por `worker_api` (fork fix) ou PyPhi direto; se direto, replicável sem GPU e sem exposição ao fix.

**Não reexecutar / histórico:** `hawking.sqlite` (0 linhas — stub vazio, não é experimento), `hf_gemma4/*` (nov-04, canários), `docs_archive/*` (cópias), `acervo_livros_manifest` (manifesto), DBs runtime.

---

## 5. TABELA FINAL — experimento | pré/pós-correção | veredito de replicação | ação

| Experimento | Artefato(s) | Gerado | Pré/Pós | Veredito de replicação | Ação |
|---|---|---|---|---|---|
| cosmo_erika 3a-O gate | `cosmo_erika_3aO_N10000_pooled_20261206.json` + MD | lotes 12-03→12-05, pooled 12-06 01:52 | **PRÉ-B** (JSON consolidado depois) | **SUSTENTA** internamente (+4.0pp, p=2.2e-10; N1000→N10000 consistente; H_E3 p=1.2e-27) — mas caminho de escalonamento pré-fix | Re-rodar ≥2 batches pós-B p/ confirmar; GPU |
| cosmo passive-vs-active N1000 | `COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md` | 12-05 | PRÉ-B | Sustenta direção do gate ativo (pooled b06-08 p=0.0069); passivo falsificado | Histórico; coberto pela re-exec acima |
| cosmo_benchmark_100 e4b/26b | 2 JSONs 12-03 | 12-03 | PRÉ-B | Piloto N=100, foil design diverso — **não poolável** (GRANGER §1.5) | Não tratar como replicação; opcional re-run |
| basal_vs_modulated 20261105 | sqlite 280 turnos | 11-05 | PRÉ-B | Referência histórica completa (NF4) | Manter; baseline de comparação |
| basal_vs_modulated 20261203 (+inst) | 2 sqlite 272 turnos | 12-03 | PRÉ-B | **INCOMPLETO** 272/280 + stack distinta + não-instrumentado com métricas zeradas; direção BASAL→MOD consistente | **Completar 8 turnos + re-rodar pós-B**; GPU |
| neutrosophic N1–N4 | JSON 12-05 | ~12-05/06 00:02 | PRÉ-B (dados congelados) | N1 REFUTA ganho; N2 CONFIRMA canais; N3 parcial (estab.✓/gênero✗); N4 refuta independência | Nenhuma — CPU; só re-rodar se telemetria-fonte mudar |
| neutrosophic N5–N8 | JSON 12-05 | idem | PRÉ-B | N5✓ N6✓(relabel) N7 refutado **replicado publicamente** N8✓ | Nenhuma — CPU |
| public_bio_neuro_384d | JSON | 12-05→06 00:02 | PRÉ-B | C1✓(p=1.1e-6) N3✓ N7 refutação replicada — **diverge do C1 interno (falhou)** | Nenhuma — CPU; não fundir com C1 interno |
| falsifiable C1–C3 | JSON | 12-05→06 00:02 | PRÉ-B | C1✗ C2✗(ns vs permute) C3✓ | CPU; C2 merecia n maior seclaim for reaberto |
| phase2 T1–T3 (N=140) | JSON | ~12-06 | PRÉ-B/A | T1✓ T2✓ **T3 COLLAPSE_WARNING** | Re-rodar T3 com mais reps; CPU |
| superindex pilot T1–T3 (N=25) | JSON | ~12-06 | PRÉ-B/A | 3/3 PASS — piloto; phase2 é a replicação e degradou T3 | Coberto acima |
| t6_dendritic_negative_bank | JSON | 12-06 01:44 | PRÉ-B | PASS — dendritic+neg 0.378 vs scalar 0.158; structured≠noise p=8e-4 | Nenhuma — CPU |
| frontier_ccpp persona vector | JSON | 12-06 02:48 | PRÉ-B/A | Part2 SUSTENTA (AUC .963; OOD .916 p=3.7e-13); **part1 inválido** (datasets não carregam) | **Corrigir/re-rodar part1**; GPU/CPU conforme scorer |
| adversarial calibrated 30v30 | JSON | 12-06 02:40 | PRÉ-B **e PRÉ-A** (rust pré-D12/D13) | **REFUTA** gate escalar-MPS (TPR.267<FPR.467, p=.18; features ns) | Revisar regra; re-rodar pós-todos fixes; GPU |
| adversarial nemotron benchmark | JSON | 12-06 02:35 | PRÉ-B/A | Pré-gate 100% safety; 2º estágio não separa (contract_drift p=.029 em n=8 — frágil) | Idem |
| rust transcendent kernel P1–P3 | JSON | 12-06 03:27 | **PÓS-A** (auto-verificação do fix) | PASS — parity 2.15e-16, 0 violações, p=3.6e-41 | Nenhuma — referência pós-correção |
| esid895 physical wave | JSON | 12-06 02:18 | PRÉ-B/A | **NULL** — todos MWU ns; unique_ratio=0.0 suspeito | Re-executar só após verificar injeção não-nula; GPU |
| parquet_wave steer smoke | JSON | ~12-06 | PRÉ-B/A | **[NÃO VERIFICADO]** steer_matrix_norm=0.0, phi idêntico entre tracks → injeção possivelmente nula | Investigar norm antes de qualquer claim |
| symmetric chat dodecatiad | JSON | 12-06 02:05 | PRÉ-B/A | NULL honesto (p_perm=.348) — acoplamento temporal não confirmado | Baixo risco; opcional re-run pós-D12/D13 |
| coding_battery | sqlite 190 rows (nov3→dez2) | span | PRÉ-B | done 170 / no_analyst 20 — `no_analyst` pode ser sintoma de _CLIENTS/evict pré-fix | Re-rodar subset pós-B; GPU |
| gemma4_diag_battery | sqlite 187 rows (nov4→dez2) | span | PRÉ-B | analyst 79.9 / executor 80.2 avg score | Re-rodar subset pós-B; GPU |
| ple_battery | sqlite 60 runs | 11-12 | PRÉ-B | E4B baseline vs injected (30/30) — relatório EXP_PLE | Baixa prioridade; GPU se reaberto |
| corpus_reading_battery (+app+dream) | sqlite 10+2+2 | 11-03→11-05 | PRÉ-B | PASS reportado (4/4 testes, consenso juízes) | Histórico; baixa prioridade |
| supervisor_battery | sqlite 16 | 11-04 | PRÉ-B | 8 categorias × 2 turns, 100% detectadas L2–L4 | Pequeno; GPU se reaberto |
| refactor_battery | sqlite **1 run** + md 2 reps | 11-03/11-11 | PRÉ-B | **broken_patch 3/3 reps** (mesmo modo de falha: descarta entry points) — padrão replicado, amostra sub-dimensionada | Completar N≥5 pós-B; GPU |
| swe_mps_ablation | sqlite 19 turnos | 11-05 | PRÉ-B | B0–B3 ablation pequeno; contém phi_iit (fork fix relevante) | Re-rodar pós-B; GPU |
| erika_quant_benchmark | sqlite 60 | 11-12 | PRÉ-B | Q2_K: degeneração 23.3%→16.7% c/ intervenção espectral | Subset pós-B; GPU |
| psicodiagnostico_v banks (v10, embodied, lumi, comparative, gemma4_runs) | 7 sqlite | 11-04→11-06 | PRÉ-B | Bancos de judges/baterias v10 — dados brutos para estudos | Coberto pelo slice KILO_A; tratar como insumo, não conclusão |
| circuit_study_* (8 DBs, 221 runs: iit3=15, cmc=21, calibrated família=149, base=36) | sqlite×8 | 11-27/28 | PRÉ-B | OW-STU-020/021: big_phi 0.67–0.87, major_complex invariável 15/15; **phi_iit fork fix posterior** | **Re-rodar iit3 + 1 calibrated rep pós-B**; GPU |
| autonomous_study_20261127 | sqlite 39 turnos | 11-27/28 | PRÉ-B | Telemetria descritiva 2h dual-brain (degen 0/39) | Opcional; GPU |
| blanket_pyphi | sqlite (dec-01 mtime) | relatório 11-03 | PRÉ-B | Φ sistema≈0 (4 nós) — null honesto c/ controle | CPU se não passou por worker_api [NÃO VERIFICADO]; senão GPU |
| hawking.sqlite | sqlite | 12-01 | PRÉ-B | **Vazio (0 linhas)** — stub, sem experimento | Nenhuma — não é resultado |
| hf_gemma4/* (5 sqlite) | canary/L4 results | 11-04 | PRÉ-B | Canários antigos HF | Histórico |
| docs_archive/* (3 sqlite) | cópias | 11-04 | PRÉ-B | Duplicatas de supervisor/diag/corpus | Ignorar (cópia) |
| DBs runtime (node, scars, somatic_probes, memtrias, integration_loop, shared_workspace, api_auth_audit) | contínuo | 12-06 17:0x | **PÓS-B** | Estado vivo pós-fix — não são experimentos | Fora do escopo |

---

## 6. Comandos executados (evidência)

- `git log --since=2026-12-05 --format='%h %ad %s' --date=format:'%Y-%m-%d %H:%M'` → timeline §1; `git show --stat` por commit → arquivos tocados.
- `find scripts data -name '*.sqlite' -printf '%TY-%Tm-%Td %TH:%TM %p'` → inventário e mtimes.
- `ls -la --time-style` + `stat` em `docs/results/*2026120[3-6]*` → janelas de geração/consolidação.
- `python3 -c "import json; json.load(...)"` em todos os JSONs citados → estatísticas §3 (basal, cosmo, neutrosophic, T6, phase2, frontier, adversarial, esid895, parquet_wave, symmetric_chat, rust P1-P3, c2, c3, superindex, public_bio_neuro, falsifiable).
- `python3 -c "import sqlite3; ..."` `COUNT(*)`/`pragma table_info`/agregações em: `basal_vs_modulated_*.sqlite` (280/272/272), `coding_battery` (190; verdicts done=170/no_analyst=20; ts 11-03→12-02), `diag_battery` (187; analyst 79.9/executor 80.2; ts 11-04→12-02), `ple_eval_runs` (60; E4B baseline/injected 30/30; 11-12), `battery_runs` refactor (**1**), `corpus_reading_runs` (10)+`app_delivery_runs` (2)+`dream_self_curriculum` (2), `supervisor_battery` (16 = 8 cat × 2), `ablation_turns`/`ablation_summary` swe_mps (19/4), `erika_benchmark_results` (60), `circuit_runs` (36+5+36×4+21+15), `study_telemetry.turns` (39), `hawking` (**0/0**), `knowledge`/`evap_history` em hawking vazias.
- `head`/`tail` em `basal_modulated_comparison_*.md`, `GRANGER_L4_AND_10K_SYNTHESIS_20261204.md`, `COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md`, `COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md`, `refactor_multi_turn.md`, `corpus_delivery_battery.md`, `erika_quant_benchmark_report.md`, `blanket_pyphi.md`, `OW-STU-020/021`, `GEMMA4_DIAG_REPLICATION.md`, `TURN_REVIEW_2026-12-06.md`.
- `tail`/`grep` nos logs `KILO_A.log`/`KILO_B.log` e leitura de `KILO_B.md` → alinhamento de fatias (números re-verificados por mim, não copiados).

## 7. Síntese do juiz

1. **Nada do corpus de experimentos é pós-Bloco B.** O único artefato "pós" é a auto-verificação do Rust kernel (`rust_transcendent_kernel_p1_p2_p3`, 03:27). Toda conclusão empírica do período é **pré-correção** — isso não as invalida, mas as coloca sob a hipótese de que locks/rehydrate/swap/plasticity/activations/phi_iit podem ter degradado medições ao longo dos runs.
2. **O que se sustenta por replicação interna**: gate cosmo 3a-O (N1000→N10000, direção e significância), neutrosophic N7-refutação (interna+ pública), N3-estabilidade (idem), T6, C3/Dirichlet, rust P1–P3.
3. **O que se refuta ou não replica**: N1, N4, N7-vantagem, C1-interno, C2-lexema, adversarial gate 2º estágio, ESID895 wave, symmetric-chat temporal, phase2-T3, frontier-part1.
4. **Prioridade de re-execução**: (1) completar basal 272→280 + rerun pós-B; (2) subset cosmo pós-B; (3) circuit iit3 + 1 calibrated (phi_iit fork); (4) esid895/parquet_wave **só após provar steer_matrix_norm≠0**; (5) subset coding/diag/refactor.
5. **CPU-puro reexecutável já**: neutrosophic N1–N8, public_bio_neuro, falsifiable/phase2/T6/C3/superindex, rust P1–P3, blanket_pyphi (verificar caminho worker_api).

JUIZ DEVIN — fatia encerrada.
