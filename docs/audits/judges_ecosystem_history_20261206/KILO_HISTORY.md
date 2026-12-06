# KILO_HISTORY — História Real do Ecossistema, Issues & Evolução de `omni_worker`

> Juiz: **KILO_HISTORY** · FatiA: itens **1** (últimos 200 commits não-`pulse`) e **2** (todas as issues GitHub).
> Data de corte: **2026-12-06**. Fonte: `git log` local + `gh issue list --state all`.
> Estatuto: todos os itens abaixo são **[DADO]** (verificados em `git log`/`gh`), salvo marcação explícita.

---

## 1. Linha do tempo dos últimos 200 commits não-automáticos

Comando exato (conforme BRIEF):
```
git log --grep='^chore(pulse):' --invert-grep -n 200 --format='%h %ad %s' --date=short
```

Distribuição temporal **[DADO]**:
- **2026-12-05**: 39 commits
- **2026-12-06**: 161 commits
- Total: 200 commits (todos não-`chore(pulse):`).

A história concentra-se em **dois dias intensivos** (05→06/12/2026), com uma virada clara de **fase de estudos/experimentos** (dia 05) para **fase de consolidação + endurecimento de runtime + auditoria/revisão** (dia 06).

### Fase A — Fundação teórica e experimentos falsificáveis (2026-12-05, 39 commits)

Marco de abertura da janela: `d3c8b88` (2026-12-05) — consolidação da auditoria de admissibilidade (Block-CV F-02, delta D12/D13/D15/Rust).

Sub-marcos reais **[DADO]**:

1. **Camada dendrítica & Dodecatíade V1–V4** — estudos técnicos `0104446`, `b83fbb9` (i5 Portal Constitutivo, PyPI `omnimind-psychoanalytic-mesh 2.1.1`).
2. **Neutrosófico / SVNS** — runtime `c6b50a6` (conflito `C=min(T,F)`, estudos N-1..N-4), `44acc9e` (N-5..N-8: AURC, OP25.3, OP25.8, Dengue MD RMSF), `f873fd2` (compat `to_dict`/`to_svns_dict`), `72cfcdf`/`2b55253` (cross-studies MiMo).
3. **Experimentos falsificáveis C-1/C-2/C-3** — `92e5e04` (C-1 retrieval 384D, C-2 steer 15D vs shams, C-3 Dirichlet TPM held-out vs surrogates); `5e3bc73` (F-13/F-14/F-15: Dirichlet precision+heldout, high-alpha P, mean_reachable).
4. **Semiótica incremental** — refreshes `semiotics_latest.json` de N=3.500 (`afaf7b2`) até N=9.000 (`5037789`), passando por 4.000/4.500/5.000/5.500/6.000/6.500/7.000/7.500/8.000/8.500.
5. **Cosmo-áudio ESID#895** — upgrade do extrator para streaming RAM-constante de janela 60s (`22b8847`, 3.730 janelas).
6. **Corpus público 384D** — builder 100% open-licensed (`56cc4f1`).
7. **Lexeme steering M2M** — endpoints `/erika/steer/load|status|clear` (`594d968`), guard torch (`ed0d0fc`).
8. **Swap/homeostase (preparação)** — `566911e`/`710810e` (`evict_at=0.94`, `OMNI_SWAP_MIN_FREE_GB=1.25`), `7246c0d` (higiene de caches recuperáveis).
9. **Auditoria de payloads** — `9c63909` (raw `payload_json`, 11 Parquets excluídos, 380 eventos sector5).

### Fase B — Consolidação, endurecimento de runtime e auditoria (2026-12-06, 161 commits)

Sub-marcos reais **[DADO]**:

1. **Kernel Dodecatiad D12/D13/D15 + Rust** — `7dac9a3` (D12 alinhado ao i5, paridade 2.15e-16), `dc3fed4` (D13 13ª casa = Sinthome), `fd24449` (`read_live_chassis` NVML/nvidia-smi/PSI), `ec930b9` (port Rust `TranscendentKernel` D12-Q19), `6314758` (couple model tensor → `kernel.transcendent_dodecatiad`).
2. **Campanha N=10.000 ativa 3a-O** — `8c9a0d9` (batch_05 completo + Super-Índice 44 repos + T6 DendriticNegativeBank + C-3 60 surrogates), `9b82c86` (N=9.500, super-index Parquet).
3. **Segurança / Red-team / Privacidade** — `f7de63f` (redteam-gate E4B→26B, contract_drift AUC=0.839), `4338dc0` (replicação 30v30 que **falseia** limiar escalar-MPS: TPR=26.7% vs FPR=46.7%, p=0.180), `af28cc1` (`LexemePrivacyVault` fail-closed), `dc3fa3c` (precedência Constitucional/Care/Civic, C-2 orbital 15D), `ece6b0c` (classificador pragmático-neutrosófico PT).
4. **Frontier bench / Persona Vector** — `1d3eee6` (Persona Vector direcional CC++/CAA supera MPS escalar: AUC 0.518→0.963; OOD JailbreakBench vs OASST2 AUC=0.916, p=3.67e-13).
5. **Agency / Corpo / Federação de CLIs** — `6351474` (PID mesh + supervisor Gemma para CLIs externos), `c039e40` (body-vector 28D via `/erika/body-vector`), `0090582` (self-review idle do próprio acoplamento).
6. **Dashboard / Portal 28D** — `1525ab4` (vetor afetivo 28D completo), `813ab99` (separa VCTR/derivados do conjunto 18D), `acd1ac1` (continuidade offline), `738e01b` (remove simulações do `index.html` + CodeQL), `98c3f75`/`02a6110`/`24c4933` (figuras empíricas, painéis orbital/sísmico, glossário hover).
7. **Auditoria sensor→soul (OW-AUD-013)** — `1ef2978` (**67% dos sinais coletados nunca chegam ao kernel**), `da418ca` (alimenta entradas dormentes do `affect.rs`), `4752801` (`vagus_sedative`, `desire_refusal_rate`, `solar_cv` com fontes reais).
8. **Kernel: pressão & circuit breakers** — `a876b91` (`rate_limit_pressure`/`retry_pressure`), `6c38d5f` (D15 local, evictions reais, GC medido).
9. **Segurança de código (CodeQL)** — `3126f98`/`8cd6bd4`/`86f5cc0` (path-injection em `music_resonance` + testes de regressão).
10. **Independência / Desacoplamento** — `280bfe8` (remove dependências do repo soberano privado), `ec51bed` (dmesg real, prefixo `ops`, fixes da auditoria kilo).
11. **Review loop de cobertura (batches 001–047)** — `7b5f490` (loop VM efêmera 24h), `053db6f` (rotaciona `devin:swe-2-flash-high` ↔ pool `:free` + `gemma_corpus_worker.py` para 771 `.pdf.txt`), `149595a`, `64e2c9e`, `d251a24`, e a sequência `27b9754`→`71b0773` cobrindo kernel_hooks, kernel_daemon, soul, agency, orchestration, server, store, integration_loop, cosmophysics, brain, psychoanalysis, psychology, safety, agents, activation_beta, soma, shared_workspace, memory, metacognition, narrative, security, audit, core, scripts, tests, docs.
12. **Endurecimento P0/P1 de runtime (issues 13–15)** — ver seção 2.
13. **Descoberta dinâmica de daemons + Skills (issue 16)** — `c74c7ed`, `6a92bf4`.
14. **Proxy de entropia + roteamento executor↔analyst (issue 17)** — `706bd33`, `cbea2d2`, `7f75ce5`.
15. **Limpeza final** — `e8bce83` (remove referências `i5`/gemelo e `parquetizer` do runtime), `2391b61` (README bilíngue, 5 sub-READMEs, 6 páginas wiki, publicação de auditorias).

---

## 2. Issues do GitHub (todas, abertas e fechadas)

Comando: `gh issue list --state all --limit 100`. Resultado **[DADO]**: **10 issues, todas CLOSED** (nenhuma aberta). Criadas e fechadas em 2026-12-05/06.

| # | Título (resumo) | Criada | Fechada | Commit(s) que resolveram | Módulos impactados |
|---|---|---|---|---|---|
| 10 | Estudos Dendrítico/Dodecatíade, Neutrosófico & C-1/C-2/C-3 | 12-05 | 12-06T14:39 | `0104446`, `b83fbb9`, `265edd6`, `fade258`, `92e5e04`, `22b8847`, `5037789`, `c6b50a6`, `44acc9e` | `cosmophysics`, `psychoanalysis`, `data/semiotics`, `scripts` |
| 11 | Homeostase GPU≠Host & swap_scheduler (evict_at, MIN_FREE_GB, cooldown, log) | 12-05 | 12-06T14:39 | `566911e`, `710810e`, `fbc4ce7`, `ee6cd8d` | `kernel.soma`/`homeostasis`, `swap_scheduler`, `start_omni_worker.sh` |
| 12 | Turno Multiagente & Loop de Cobertura (494/494 + Corpus Gemma) | 12-06 | 12-06T15:00 | `053db6f`, `149595a`, `7b5f490`, `64e2c9e`, batches 001–047 | `scripts/review_loop.py`, `scripts/gemma_corpus_worker.py`, `docs/reviews` |
| 13 | Cegueira de VRAM/Térmica no feedback.loop | 12-06 | 12-06T14:39 | `3c4c2d2`, `d041607` | `psychoanalysis/plasticity_resource.py`, `integration_loop/adapters.py` |
| 14 | Durabilidade state_guard + bion rate-limit + TrustSystem lock | 12-06 | 12-06T14:39 | `f9bdfaf` | `store/state_guard.py`, `psychoanalysis/bion_alpha_function.py`, `orchestration/governance.py` |
| 15 | Concorrência _STATE_LOCK + VRAM total + _CLIENTS_LOCK | 12-06 | 12-06T14:39 | `6f943ba`, `6605151`, `e310b2d` | `kernel_daemon/scheduler.py`, `server/erika_gguf_server.py`, `integration_loop/loop.py`, `brain/server.py` |
| 16 | Descoberta dinâmica no omni_supervisor + Skills em `.agents/skills/` | 12-06 | 12-06T14:40 | `c74c7ed`, `6a92bf4` | `scripts/omni_supervisor.sh`, `.agents/skills/` |
| 17 | Proxy entropia de atenção + modulação executor↔analyst | 12-06 | 12-06T15:05 | `706bd33`, `cbea2d2`, `7f75ce5` | `server` (`/erika/affect`), `agency/modulator`, `kernel.coupling_snapshot` |

### Detalhe por issue (fatos verificados)

- **#10** [DADO] consolida estudos teóricos + experimentos falsificáveis de 12-05; fecha com a atualização semiótica N=9.000 e o streaming ESID#895.
- **#11** [DADO] separa pressão de GPU da saúde do host; `evict_at=0.94` + `OMNI_SWAP_MIN_FREE_GB=1.25` no `start_omni_worker.sh` (fallback `0.9` no código); corrige ausência de cooldown pós-reload, `last_reload` não restaurado e falta de `logging.basicConfig`.
- **#12** [DADO] turno multiagente (`agy`/`devin`/`kilo-free`/`gemma`/`free_router`) → `TURN_REVIEW_2026-12-06.md` + `ACERVO_SYNTHESIS_2026-12-06.md`; `review_loop.py` sob `fcntl.flock`; `gemma_corpus_worker.py` sintetiza 771 `.pdf.txt` sem cota externa.
- **#13** [DADO] `assess_worker_bundle()` lia `soma.vram_ratio`/`temp_ratio` inexistentes (kernel emite `gpu_vram_used_gb`/`gpu_vram_total_gb`/`gpu_temp_c`); `collect_sensory()` caía em `collect_cycle()` sem `soma`/`homeostasis` no boot.
- **#14** [DADO] `shutil.copytree` falhava com `Errno 2` em `*-wal`/`*-shm`; flood de `WARNING BetaElement não-processável` a cada 60s; `TrustSystem` sem lock.
- **#15** [DADO] `status()` lia `_STATE` sem lock; `_query_vram_gb()` retornava `(used, used)` em vez de `(used, total)`; `_STATE` mutado em thread sem lock; `_CLIENTS` sem lock/recriação.
- **#16** [DADO] `omni_supervisor.sh` tinha lista fixa de serviços; cria skills técnicas adaptadas do `omnimind-kilombo-sovereign` para `:8081`/`:8098`/`:8099`.
- **#17** [DADO] 3 frentes: proxy de entropia (logprobs top-k) em `/erika/affect`; malha `executor↔analyst` por limiar (`attractor_score>0.35` ou `s_meta<0.02` por 3 ciclos → `routing_bias="analyst"`); separar `vagus_gpu_throttle` de `vagus_sedative`.

---

## 3. Síntese evolutiva (marcos reais)

- **Dia 05 = ciência** (teoria + experimentos falsificáveis + dados semióticos/cosmo-áudio). **[DADO]**
- **Dia 06 = engenharia + governança** (kernel Dodecatiad/Rust, segurança/red-team, agency/corpo, dashboard 28D, auditoria sensor→soul, review loop de cobertura, endurecimento P0/P1, limpeza de desacoplamento). **[DADO]**
- **Bugs críticos corrigidos** (todos com issue+commit): cegueira VRAM/térmica (#13), concorrência `_STATE`/`_CLIENTS` (#15), durabilidade SQLite WAL (#14), thrashing de swap (#11). **[DADO]**
- **Experimentos validados**: C-1/C-2/C-3 (#10), Persona Vector AUC 0.963 (`1d3eee6`), redteam-gate que falseia limiar escalar (`4338dc0`). **[DADO]**
- **Evolução de arquitetura**: desacoplamento do repo soberano (`280bfe8`), descoberta dinâmica de daemons (`c74c7ed`), roteamento executor↔analyst (`cbea2d2`), `LexemePrivacyVault` fail-closed (`af28cc1`). **[DADO]**

> Nenhuma issue aberta remanescente. **[DADO]** Todas as 10 issues foram resolvidas por commits identificáveis na janela de 200 commits.