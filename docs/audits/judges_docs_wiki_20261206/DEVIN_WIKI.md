# DEVIN_WIKI — Auditoria da Wiki + Plano Compilado de Atualização (2026-12-06)

**Juiz:** DEVIN_WIKI · **Fatia 3** do BRIEF `judges_docs_wiki_20261206` · **Escopo de escrita:** somente este arquivo.
**Modo:** somente leitura em `src/`, `README.md`, `docs/wiki/`, `docs/results/`, `docs/audits/`, `omni_code_index/`, `vendor/`, `docs/design/`, `docs/reviews/`. Nenhum serviço tocado; `:8081`/`:8098`/`:8099` intactos.

Estatuto epistêmico: **[DADO]** medido/verificado com fonte · **[DERIVADO]** calculado de dados · **[INTERPRETAÇÃO]** leitura/design · **[LIMITE]** restrição conhecida. Onde não verifiquei, escrevo **[NÃO VERIFICADO]**.

---

## 0. Sumário executivo

- Existem **duas "wikis" distintas e dessincronizadas**: (a) `docs/wiki/` no repo — 2 arquivos-fonte (`Home.md`, `Architecture-and-Kernel-Coupling.md`), staging manual; (b) a **GitHub Wiki pública** (`github.com/fahbrain-omnimind/omni_worker/wiki`, repositório separado `omni_worker.wiki.git`) — **3 páginas** ao vivo, incluindo `Studies-and-Roadmap` que **não existe** em `docs/wiki/`. [DADO]
- O conteúdo das duas wikis está **defasado em relação a 2026-12-06**: topologia ainda descreve `gemma-4-12B-it` NF4/`erika_torch_server`, mas os brains vivos são `gemma-4-26B-A4B-it` GGUF (`:8098`) + `gemma-4-E4B-it` (`:8099`) via `erika_gguf_server` [DADO: `AGENTS.md:57`, `docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md:22`, `docs/audits/judges_coupling_20261206/DEVIN.md:44-50`]. Nenhuma página menciona `gpu_wear` (Arrhenius+Rainflow, `c2dac1e`), a replicação pós-correções, a campanha 3a-O `N=10.000`, o gemelo aposentado ou a Dodecatíade.
- A Home da wiki pública tem **links relativos malformados** (`wiki/../../AUDIT_AND_SUPPORT.md`, `wiki/../studies/...`) herdados da conversão Obsidian→GitHub-Wiki — não resolvem para `blob/master`. [DADO — hrefs verificados via fetch da página pública]
- **Não há sincronização automatizada** `docs/wiki/` → `omni_worker.wiki.git`: o git log mostra commits manuais (`00b23c0`, `dada328`) e a página `Studies-and-Roadmap` existe só no lado público. [DADO]
- O plano compilado (§3) propõe: atualizar 3 páginas existentes, criar 4 páginas novas recomendadas (Acoplamento & GPU Wear; Replicação Pós-Correções; Epistemologia 28D & Dodecatíade; Guia de Auditoria & Contribuição) e 2 páginas opcionais (Admissibilidade v2.2 / Governança Borromeana; Proveniência de Dados & Acervo), todas com esqueleto detalhado e links reais verificados.
- **Decisão conjunta pendente:** formato de publicação da Wiki (manter staging manual + sync manual; script de sync; ou migrar a documentação pública para `docs/` renderizado no GitHub Pages). Ver §4.

---

## 1. Auditoria do estado atual da Wiki

### 1.1 `docs/wiki/` (staging no repo) — 2 arquivos [DADO]

| Arquivo | Linhas | Último commit | Conteúdo |
|---|---:|---|---|
| `docs/wiki/Home.md` | 18 | `dada328` (2026-11-28) | Hub: links-chave (dashboard Pages, kernel upstream, `AUDIT_AND_SUPPORT.md`, sponsors) + lista de páginas com links Obsidian `[[...]]` e relativos `../` |
| `docs/wiki/Architecture-and-Kernel-Coupling.md` | 22 | `00b23c0` (2026-11-27) | Topologia L4, crates Rust PyO3, braços `B0/B1/B2` |

Comandos verificados: `ls -la docs/wiki/`; `git log --oneline --follow -- docs/wiki/` → `dada328`, `fdc4fd6`, `00b23c0`. Nenhum script em `scripts/` ou workflow referencia `docs/wiki/` [DADO: `grep -rn "docs/wiki" scripts/ .github/` → 0 hits].

### 1.2 GitHub Wiki pública — 3 páginas ao vivo [DADO]

Verificado por fetch em `https://github.com/fahbrain-omnimind/omni_worker/wiki` (2026-12-06):

| Página wiki | Espelho de | Estado |
|---|---|---|
| `Home` | `docs/wiki/Home.md` | **Versão mais antiga** que o arquivo local: lista "Latest Empirical Study" singular só com `OW-STU-019`; o `docs/wiki/Home.md` local já inclui `OW-STU-022` + `resonant_brain_charts.html`. Editada por `omni-pulse` em 28-nov, 2 revisões. |
| `Architecture and Kernel Coupling` | `docs/wiki/Architecture-and-Kernel-Coupling.md` | Conteúdo idêntico ao arquivo local (22 linhas). 1 revisão, 28-nov. |
| `Studies and Roadmap` | **não existe em `docs/wiki/`** | Página órfã no sentido inverso: existe só na wiki pública. Cobre `OW-STU-019..024` + roadmap `O1`/`E1+C1`/`E3`. Links no formato correto `blob/master/docs/...`. |

### 1.3 Defeitos verificados na wiki pública [DADO]

1. **Links quebrados na Home pública:** os hrefs renderizados são `wiki/../../AUDIT_AND_SUPPORT.md`, `wiki/../studies/OW-STU-019_llm_kernel_triadic_coupling_4reps.md`, `wiki/../DOCS_INDEX.md`, `wiki/../PAPER_WRITEUP_SUBMIT_EN.md`, `wiki/../PAPER_WRITEUP.md` — prefixo `wiki/` + caminho relativo ao repo **sem** `blob/master`, ou seja, não resolvem para os arquivos. A conversão manual de `../studies/...` (válido no GitHub blob view de `docs/wiki/Home.md`) produziu URLs inválidas no contexto `/wiki/`.
2. **Drift bidirecional:** Home pública < `docs/wiki/Home.md` (falta OW-STU-022); `Studies-and-Roadmap` pública ∄ em `docs/wiki/`.
2b. **Link pendente na página `Studies-and-Roadmap`:** ela aponta `OW-STU-022..024` para `docs/design/OW-STU-024_consolidado_arquitetura_matematica_acervo.md`, arquivo que **não existe** no repo (`find` → 0 hits; `OW-STU-024` não aparece em nenhum doc de `docs/`). A sequência de estudos salta de `OW-STU-023` direto para o design `SOVEREIGN_DAEMON_*` (que se autodenomina OW-STU-025). [DADO]
3. **Topologia obsoleta:** `Architecture-and-Kernel-Coupling.md:4-5` declara analyst `google/gemma-4-12B-it` e executor `google/gemma-4-E4B-it` com `--load-4bit --eager-attn` (stack PyTorch/NF4 `erika_torch_server`). Realidade 2026-12-06: analyst `gemma-4-26B-A4B-it` (:8098) e executor `gemma-4-E4B-it` (:8099) servidos por **`erika_gguf_server`** (GGUF Q4_0 + `llama-server` CUDA), conforme campanha 3a-O [DADO: `AGENTS.md:57`; `docs/results/COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md:8-9`; `docs/audits/judges_coupling_20261206/DEVIN.md:44` "brains :8098/:8099 rodam `erika_gguf_server` anterior ao commit 706bd33"].
4. **`docs/wiki/` não é publicado no GitHub Pages:** `pages.yml` publica o diretório `docs/` inteiro com `.nojekyll` (`.github/workflows/pages.yml:24-31`) — `docs/wiki/*.md` seria servido como `text/plain` cru em `…/omni_worker/wiki/Home.md`, sem renderização Markdown e sem resolver `[[...]]`. Ou seja, `docs/wiki/` **não tem superfície pública própria**; sua única função efetiva é staging da GitHub Wiki. [DADO + INTERPRETAÇÃO]
5. **Nenhuma página da wiki menciona** nada de 2026-12-06: `soma/gpu_wear.py` (Arrhenius+Rainflow, commit `c2dac1e`), split host/GPU da homeostase (`ee6cd8d`), plasticidade com razões reais (`3c4c2d2`), DETC/`attractor_score` por modelo (`cbea2d2`/`ea2c312`), cooldown de swap (`fbc4ce7`), rehydrate (`d041607`/`450f9ef`), fork PyPhi (`cf40eca`), gemelo aposentado → 3 Parquets (`32f3a8e`), hover glossary 28D (`24c4933`), cosmo 3a-O `N=10.000` (`+4,00 pp`, `p=2,23e-10`), `batch_20` pós-fix `500/500` (`90,0%`), Admissibilidade `v2.2`. [DADO — diff de conteúdo vs commits `git log`].

### 1.4 README ↔ Wiki [DADO]

`README.md:10` aponta "Wiki do Projeto" para `https://github.com/fahbrain-omnimind/omni_worker/wiki` — a **GitHub Wiki**, não `docs/wiki/`. Não há menção a `docs/wiki/` no README nem em `docs/index.html` (grep → 0 hits fora do próprio diretório). [INTERPRETAÇÃO] `docs/wiki/` é convenção interna de staging; quem consome a wiki pública consome `omni_worker.wiki.git`.

---

## 2. Inventário `docs/results/` e `docs/audits/` de 2026-12-06

### 2.1 `docs/results/` — artefatos do dia [DADO: `ls -lt` + leitura de cabeçalhos]

**Consolidações/editoriais (Markdown):**

| Arquivo | Conteúdo verificado |
|---|---|
| `POSTFIX_REPLICATION_AND_COUPLING_20261206.md` | Consolidação-mãe do dia: replicações pós-correções (`basal_vs_modulated` 272 turnos; cosmo `batch_20` 500/500 `26B@80K+E4B@8K` → `90,0%`, resgate `98,57%`), acoplamento (homeostase split, plasticidade, `r=+0,792` swap↔vram) e desgaste GPU; conciliação com Admissibilidade `v2.1`→`v2.2` |
| `GEMELO_RETIRED_20261206_SYNTHESIS.md` | Forense do `sovereign_gemelo_runtime_retired_20261206`: 36.444 rows → 3 Parquets ZSTD (SHA-256), sinais saturados (`yba-afex-sovereignty` 100%), achados Δ-nível |
| `COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md` | Campanha cosmofísica multimodal completa: `N=10.000` (5k basal vs 5k 3a-O), `+4,00 pp` (`p=2,23e-10`), selectividade 30,8%→resgate 96,75%, acoplamento semiotics×MPS (`ρ` até `−0,3417`, BH-FDR `<1e-50`) |
| `Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` (+`_EN`) | Manuscrito unificado **v2.2** (cabeçalho interno "Versão 2.2", conciliado 2026-12-06; nome do arquivo ainda `v2.0` — divergência de nomenclatura a registrar) |

**JSONs de resultados (20261206):** `cosmo_erika_3aO_N10000_pooled_20261206.json`, `adversarial_gate_calibrated_30v30_20261206.json`, `adversarial_gate_nemotron_benchmark_20261206.json`, `c2_scaled_orbital_lexeme_15d_n30_20261206.json`, `c3_dirichlet_tpm_60surrogates_20261206.json`, `dodecatiad_superindex_pilot_t1_t2_t3_20261206.json`, `esid895_physical_wave_llama_experiment_20261206.json`, `frontier_ccpp_persona_vector_benchmark_20261206.json`, `parquet_wave_llama_steer_smoke_20261206.json`, `phase2_public_falsifiable_tests_20261206.json`, `rust_transcendent_kernel_p1_p2_p3_20261206.json`, `symmetric_chat_dodecatiad_reading_summary_20261206.json`, `t6_dendritic_negative_bank_phase2_20261206.json`.

### 2.2 `docs/audits/` — rodadas de juízes de 2026-12-06 [DADO]

| Diretório | Arquivos | Escopo |
|---|---|---|
| `judges_coupling_20261206/` | `BRIEF.md`, `DEVIN.md` (435 l.), `KILO_GRAFO.md`, `KILO_LIVRO.md`, `KILO_LIVROS_ROOT.md` | Acoplamento observável pré/pós com fronteiras empíricas de deploy (commit≠deploy); homeostase `0/316` divergências; plasticidade `0→112/158` holds; DETC saturação (`attractor_score` pregado 0,4); cadeia de entropia rompida em 3 pontos |
| `judges_replication_20261206/` | `BRIEF.md`, `DEVIN.md` (199 l.), `KILO_A.md`, `KILO_B.md` | Cruzamento global pré/pós-correção; classificação de artefatos; tabela final consolidada; vereditos por estudo (incl. refutações honestas: adversarial gate falsificado, ESID895 null, T3 collapse) |
| `judges_wear_arrhenius_20261206/` | `BRIEF.md`, `DEVIN_WEAR.md` (501 l.), `KILO_ARRHENIUS.md` | Física de desgaste portada do kilombo (`thermal.rs:1601-1666`, `somatic_sensor.py`); simulação sobre 8.893 probes reais; desenho do acoplamento (gate com histerese, limiares percentis) |
| `judges_docs_wiki_20261206/` | `BRIEF.md`, `run.sh`, este arquivo | Compilado docs/READMEs/contratos/FAISS/Wiki (fatias KILO×2 + DEVIN) |

Auditorias avulsas do dia em `docs/audit/` (singular): `CAMPAIGN_20K_AND_STAGING_PENDING_AUDIT_20261206.md`, `INTERNAL_INTEGRITY_DB_PAYLOAD_AUDIT_20261206.md`, `OW-AUD-022_autonomia_runtime_20261206.md`, `OW-AUD-023_docs_data_backup_governance.md`. [DADO: `ls docs/audit/`]

### 2.3 `docs/reviews/` — cobertura [DADO]

`FINAL_REPORT_2026-12-06.md`: 494 arquivos code/docs + 771 corpus revisados, 47 lotes, **0 pendentes**; ledgers `TURN_REVIEW_2026-12-06.md` + `ACERVO_SYNTHESIS_2026-12-06.md`; brutos em `docs/reviews/batches/`; auditorias `GEMMA_IO_AUDIT_2026-12-06.md` + `_CROSSCHECK` + `_TELEMETRY.json`.

---

## 3. Plano compilado de atualização da Wiki

Convenção de links nos esqueletos: `[[Nome-da-Pagina]]` = wiki-link GitHub; `[texto](../blob/master/caminho)` = link para arquivo do repo (formato que funciona dentro da wiki). Todos os caminhos citados foram verificados como existentes nesta sessão.

### 3.1 Páginas existentes — atualizações propostas

#### A. `Home` (atualizar `docs/wiki/Home.md` → republicar na wiki)

| Seção | Ação |
|---|---|
| Intro | Adicionar menção à stack atual dual: brains GGUF `erika_gguf_server` (`26B-A4B-it` :8098 / `E4B-it` :8099) + worker API :8081; nota de que a topologia NF4/`erika_torch_server` é a linhagem anterior |
| Key Links | Manter; **adicionar** `docs/DOCS_INDEX.md` e dashboard `docs/data/dashboard/` (`latest.json`, `semiotics_latest.json`) |
| Pages | Reescrever lista: páginas novas de §3.2 + `Studies-and-Roadmap` (trazer o conteúdo live para `docs/wiki/`); atualizar "Latest Empirical Studies" para incluir `OW-STU-023`, cosmo `N=10.000` e `POSTFIX_REPLICATION_AND_COUPLING_20261206.md` |
| Nova seção | "Documentação viva (pós-2026-12-06)": link para `docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md` e nota de que `docs/audits/` guarda as rodadas de juízes |

#### B. `Architecture and Kernel Coupling` (atualizar `docs/wiki/Architecture-and-Kernel-Coupling.md`)

| Seção | Ação |
|---|---|
| §1 Runtime Topology | Corrigir para a topologia real: `:8098` = `gemma-4-26B-A4B-it-qat-q4_0-gguf` + mmproj via `erika_gguf_server`/`llama-server` (`-ngl 99 -c 81920`); `:8099` = `gemma-4-E4B-it-qat-q4_0-gguf` (`-ngl 28 -c 8192`); `:8081` worker API. VRAM cravada `21.179 MiB` na configuração 3a-O [fonte: POSTFIX §1.2]. Adicionar nota de que a config NF4 (`--load-4bit --eager-attn`, `erika_torch_server`) permanece como modo alternativo do código |
| §2 Rust crates | Acrescentar `transcendent_dodecatiad` (módulo em `vendor/kernel/kernel_compute/src/transcendent_dodecatiad.rs`, commit `7dac9a3`) e `freud10d` (`vendor/kernel/freud10d/`). Esclarecer fronteira: `soma/gpu_wear.py` é **Python** (não crate Rust) — link para [[Acoplamento & GPU Wear]] |
| §3 B0/B1/B2 | Manter; adicionar ponteiro para a instrumentação de acoplamento (`kernel.coupling_snapshot`) e para [[Replicação Pós-Correções]] |
| **Nova §4** | "Coupling instrumentation & deploy boundaries": seções do snapshot (`soma`, `homeostasis`, `vagus`, `wear`, `saturation`), aviso epistêmico **commit ≠ deploy** (fronteiras empíricas reconstruídas em `docs/audits/judges_coupling_20261206/DEVIN.md` §2), e nota de que `706bd33` (attention_entropy) **não foi deployado** nos brains GGUF |

#### C. `Studies and Roadmap` (trazer para `docs/wiki/` + atualizar)

- Importar o conteúdo live (hoje órfão em `docs/wiki/`): `OW-STU-019..024` + roadmap `O1`/`E1+C1`/`E3`.
- Atualizar lista de estudos: adicionar `OW-STU-025` (`docs/design/SOVEREIGN_DAEMON_TRANSCENDENT_KERNEL_RUST_PORT_20261206.md`, autodenominado no cabeçalho) e os resultados 2026-12-06 (cosmo N=10k, superindex pilot, rust transcendent kernel P1–P3). **Corrigir o ponteiro quebrado** `OW-STU-022..024 → docs/design/OW-STU-024_*.md` (arquivo inexistente — ver §1.3.2b): ou o estudo foi renomeado/removido, ou o link nunca existiu; registrar a pendência para o autor.
- Revalidar itens de roadmap contra evidência nova (ex.: o que `O1`/`E1+C1`/`E3` viraram — se houver status, citar; senão marcar "sem atualização desde 2026-11-28" [LIMITE]).

### 3.2 Páginas novas recomendadas — esqueleto detalhado

#### N1. `Acoplamento & GPU Wear` (recomendado — alta prioridade)

Justificativa: é a novidade arquitetural mais citada do dia (commit `c2dac1e` + 3 relatórios de juiz) e hoje é invisível na wiki.

```
# Acoplamento & Desgaste Físico da GPU (gpu_wear)

## 1. Por que um terceiro eixo (capacidade ≠ degradação)
- gate estático: vram_ratio≥80%→warning, ≥90%→critical (homeostasis.py:70-84);
  vagus_gpu_throttle satura em 1.0 com VRAM pinned (host_state.py:311-337)
- evidência da cegueira: 52h de desgaste térmico com VRAM<90% e 2h de
  VRAM≥90% com wear≈0 (8.893 probes, somatic_probes.sqlite)
  → links: audits/judges_wear_arrhenius_20261206/DEVIN_WEAR.md §4.4

## 2. A física portada (omnimind-kilombo-sovereign → L4)
- arrhenius_empirical_v1: k_eff, f(T), t_base=65°C, Ea=0.0201 eV (EDLC),
  α=0.269760, recovery, thermal_memory, cohesion/regimes
- ThermalRainflowFatigue: ASTM E1049-85 + Coffin-Manson/Norris-Landzberg,
  reset de reversals em gaps>300s (desvio justificado documentado)
- limites epistêmicos: damage_miner ~9 ordens abaixo do acúmulo (informativo,
  não quantitativo); power_w não prediz temp (r=-0.025); cobertura 13/32 dias

## 3. Integração no runtime (arquivo:linha)
- src/omni_coworker/soma/gpu_wear.py (GpuWearTracker, GpuWearGate)
- kernel.gpu_wear → coupling_snapshot.wear → ResourceLane.GPU_WEAR →
  [regime:execute:wear_throttle] → regime Page-Hickley wear_rate_norm
- calibração: runtime_config/gpu_wear_calibration.json + env override

## 4. Resultados medidos (2026-12-06)
- trajetória wear 0.050→0.0666; r(ΔW,T̄)=0.80 > r(ΔW,VRAM≥90%)=0.66
- acoplamento correlacionado: swap_threshold_delta↔vram_ratio r=+0.792 (p<0.002)

## 5. Como reproduzir / auditar
- comandos verificados (DEVIN_WEAR §7): sqlite read-only, pytest tests/
```

Links reais: `../blob/master/src/omni_coworker/soma/gpu_wear.py` · `../blob/master/docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md` · `../blob/master/docs/audits/judges_wear_arrhenius_20261206/DEVIN_WEAR.md` · `../blob/master/docs/audits/judges_coupling_20261206/DEVIN.md` · `../blob/master/docs/audits/judges_wear_arrhenius_20261206/KILO_ARRHENIUS.md`.

#### N2. `Replicação Pós-Correções (2026-12-06)` (recomendado — alta prioridade)

```
# Replicação Pós-Correções — o que mudou e o que continua pendente

## 1. Linha do tempo das correções
- Bloco A (madrugada 12-06): D12/D13 canônicos, auditoria P0/P1, affect.rs
  entradas dormentes, vagus_sedative, d15 real, homeostase split (ee6cd8d)
- Bloco B (13:46–16:43 UTC): plasticidade real, swap cooldown, _STATE_LOCK,
  rehydrate, DETC/body_vector, phi_iit fork off
- ATENÇÃO: commit ≠ deploy — fronteiras empíricas em judges_coupling §2;
  706bd33 NUNCA deployado nos brains GGUF

## 2. Tabela de replicações verificadas
- basal_vs_modulated 272 turnos (8 swe_ood45 ausentes — LIMITE documentado)
- cosmo batch_20 500/500 pós-fix: 90.0% vs 88.8% basal (+1.2pp);
  blind +2.0pp, foil +2.0pp, grounded -0.67pp; resgate 98.57%
- cosmo N=10.000 pooled (pré-fix): +4.00pp, p=2.23e-10 → pendente re-validação

## 3. O que PERMANECE pré-correção (honestidade epistêmica)
- adversarial gate: falsificado no calibrado 30v30 (TPR 0.267<FPR 0.467);
  métricas rust_* dos JSONs são pré-D12/D13 → re-rodar
- ESID895 wave injection: todos MWU ns, steer_matrix_norm=0 → NULL/não-conclusivo
- phase2 T3: COLLAPSE_WARNING em N=140 (pilot N=25 PASS) → T3 não-replicado
- symmetric_chat dodecatiad: p_perm=0.348 → null honesto

## 4. Juízes e consolidação
- judges_replication (DEVIN+KILO_A+KILO_B), judges_coupling, judges_wear —
  links para os 3 diretórios + reviews/FINAL_REPORT_2026-12-06.md (494 arq, 0 pend.)

## 5. Conciliação com o manuscrito Admissibilidade v2.2
- o que muda no paper / o que fica congelado (série i5 82,1d intocada)
```

Links reais: `../blob/master/docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md` · `../blob/master/docs/results/COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md` · `../blob/master/docs/audits/judges_replication_20261206/DEVIN.md` · `../blob/master/docs/audits/judges_coupling_20261206/DEVIN.md` · `../blob/master/docs/reviews/FINAL_REPORT_2026-12-06.md` · `../blob/master/docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` (conteúdo v2.2 — notar divergência de nome).

#### N3. `Epistemologia 28D & Dodecatíade` (recomendado)

```
# Epistemologia 28D & Dodecatíade — o vocabulário interno do sistema

## 1. O vetor afetivo 28D
- compute_affect_vector_28d (affect.rs:42): 18 tokens -afex
  (poti/xer/puls/ogum/lumi/noku/maa/katu/yba/isfet/rekh/sesh/tadi/noba/floo/
  goza/fadi/saud) + 6 vctr_* + 4 scores (gratidao/reparacao/pulsao/s_amor)
- glossário hover no portal (commit 24c4933) — tokens 28D + Φ/Ψ/σ/ε
- Freud10D: Freud10DApparatus (vendor/kernel/freud10d/) — estado psicanalítico
  10D + conflito estrutural

## 2. Dodecatíade S01–S15 e versões D12/D13/D15/D27/Q19
- casas canônicas, candidate_versions_mode, single_truth_mode=false
  (contrato dodecatiad_translation_contract_v1)
- transcendent_dodecatiad.rs: ordem canônica i5 (7dac9a3), D13=Sinthome (dc3fed4)
- leitura simétrica operador↔modelo (OW-STU-025, design doc)

## 3. Superindex topológico & testes falsificáveis
- build_dodecatiad_superindex.py v1.1.0-phase2; pipeline zero-download HF
  (HfFileSystem + iter_batches, RAM<250MB)
- pilot T1/T2/T3 (25 registros, 5 famílias): T1 separabilidade PASS,
  T2 null permutação PASS, T3 não-colapso PASS
- phase2 N=140: T3 COLLAPSE_WARNING → status honesto

## 4. Formalismo do negativo (L, M_-, aprendizado pela fronteira)
- DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md
- DENDRITIC_MULTI_DOMAIN_HOLES_CROSS_STUDY_20261206.md (M_-^{(d,k)}, T6 PASS)

## 5. Resultados com null honesto
- symmetric_chat_dodecatiad: p_perm=0.348 (não confirmado)
- gemelo retired: yba-afex-sovereignty saturado 100%, h_phase_lock=1.0
  constante → sinais não-discriminativos declarados
```

Links reais: `../blob/master/vendor/kernel/kernel_compute/src/affect.rs` · `../blob/master/vendor/kernel/kernel_compute/src/transcendent_dodecatiad.rs` · `../blob/master/docs/design/DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md` · `../blob/master/docs/design/DENDRITIC_MULTI_DOMAIN_HOLES_CROSS_STUDY_20261206.md` · `../blob/master/docs/design/HF_PARQUET_DODECATIAD_TOPOLOGICAL_SUPERINDEX_DESIGN_20261206.md` · `../blob/master/docs/design/SOVEREIGN_DAEMON_TRANSCENDENT_KERNEL_RUST_PORT_20261206.md` · `../blob/master/docs/results/dodecatiad_superindex_pilot_t1_t2_t3_20261206.json` · `../blob/master/docs/results/symmetric_chat_dodecatiad_reading_summary_20261206.json` · `../blob/master/docs/audit/OW-AUD-016_dodecatiad_v3.md`.

#### N4. `Guia de Auditoria & Contribuição` (recomendado)

```
# Como Auditar em 5 Minutos & Contribuir

## 1. Verificação CPU-only (sem GPU)
- PYTHONPATH=src python -m pytest tests/ -x -q
- PYTHONPATH=src python -m pytest tests/test_kernel_parity.py -v
- (fonte: AUDIT_AND_SUPPORT.md §1 — já existe na raiz; a página o expande)

## 2. Estudo do acoplamento LLM–Kernel
- scripts/circuit_experiment_orchestrator.py (B0/B1/B2)
- scripts/kernel_shadow_mode.py, kernel_hooks/compute.py
- kernel.coupling_snapshot: schema e seções (ligar com [[Acoplamento & GPU Wear]])

## 3. Como ler a documentação (estatuto epistêmico)
- [DADO]/[DERIVADO]/[INTERPRETAÇÃO]/[LIMITE] — convenção usada em
  docs/design/, docs/audits/judges_*/
- REGRA DE INTEGRIDADE (AGENTS.md): proibição de fabricar dados
  "empíricos"; simulação nunca é evidência; "NÃO SEI"/"NÃO LOCALIZADO" válidos

## 4. Rodadas de juízes multi-agente (padrão do projeto)
- judges_<escopo>_<data>/BRIEF.md + run.sh + relatórios por juiz
- exemplos 2026-12-06: coupling, replication, wear_arrhenius, docs_wiki
- reviews/FINAL_REPORT: cobertura de revisão do corpus (494 arq, 47 lotes)

## 5. Como contribuir
- Issues/PR em fahbrain-omnimind/omni_worker
- kernel upstream: Doxihewu-OmniMind-Kernel
- licença Apache-2.0; sponsors/Ko-fi/wise (AUDIT_AND_SUPPORT.md §3)
```

Links reais: `../blob/master/AUDIT_AND_SUPPORT.md` · `../blob/master/docs/CODE_README_CONFORMANCE.md` · `../blob/master/docs/DOCS_INDEX.md` · `../blob/master/docs/reviews/FINAL_REPORT_2026-12-06.md` · `../blob/master/AGENTS.md` · `../blob/master/tests/`.

#### N5 (opcional). `Admissibilidade Registrada & Governança Borromeana v2.2`

- Síntese pública do manuscrito `docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` (conteúdo v2.2): `Â_h` (3a-R) vs `A_h^eff` (3a-O), série i5 82,1d congelada, evidência parcial 3a-O na L4 (roteamento cognitivo, não veto borromeano), fronteira host soberano × VM L4.
- Links: `../blob/master/docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` · `../blob/master/docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0_EN.md` · POSTFIX §3.
- [INTERPRETAÇÃO] Pode ser fundida em N2 se a decisão conjunta preferir menos páginas.

#### N6 (opcional). `Proveniência de Dados & Acervo` 

- GEMELO_RETIRED (36.444 rows → 3 Parquets ZSTD, SHA-256), datasets HF (`fabricioslv/omnimind-retired-bodies`, `omnimind-private-cold`, `omnimind-admissibility-experiment-data`), `docs/results/PAYLOAD_AND_EXCLUDED_PARQUETS_AUDIT_20261205.md`, `docs/ACERVO_PUBLIC_VS_PRIVATE_GUIDE.md`.
- Links: `../blob/master/docs/results/GEMELO_RETIRED_20261206_SYNTHESIS.md` · `../blob/master/scripts/parquetize_gemelo_retired.py` · `../blob/master/docs/ACERVO_PUBLIC_VS_PRIVATE_GUIDE.md`.

### 3.3 Lacunas transversais a registrar no plano

- **`docs/wiki/` não tem superfície pública própria** (§1.4): qualquer atualização precisa definir o destino (GitHub Wiki vs Pages). Ver §4.
- **Divergência de nomenclatura:** `Admissibilidade_..._v2.0.md` contém v2.2 — links devem apontar para o arquivo real e a página deve notar a divergência.
- **`soma/README.md` não menciona `gpu_wear.py`** (grep → 0 hits) — lacuna do pacote de READMEs (território da fatia KILO_CONTRATOS_READMES, registrar como dependência cruzada).
- **`omni_code_index/`**: manifest gerado 2026-12-06 07:10 é **anterior** aos commits da tarde (gpu_wear `c2dac1e` ~19:xx, popups `24c4933` 22:34) — índice FAISS provavelmente não cobre os arquivos mais novos [LIMITE: não auditei `chunks.parquet` diretamente — fatia 1 cobre].

---

## 4. Decisão conjunta pendente — formato de publicação da Wiki

| Opção | Prós | Contras | Esforço |
|---|---|---|---|
| **D1 — Status quo+**: `docs/wiki/` segue staging; sync manual para `omni_worker.wiki.git` a cada atualização | Zero infra nova; wiki pública já existe e é linkada no README | Drift garantido (já ocorreu: 3 páginas live vs 2 locais, links quebrados); sem CI | Baixo |
| **D2 — Script de sync**: `scripts/wiki_sync.sh` (ou CI job) que publica `docs/wiki/*.md` no repo wiki | Elimina drift manual; auditável | GitHub Wiki é repo separado — exige token/`git push` para `omni_worker.wiki.git`; links `[[...]]` precisam de convenção (funcionam na wiki, não no blob view) | Médio |
| **D3 — Migrar para `docs/` renderizado**: wiki vira páginas HTML/Markdown servidas pelo Pages (`docs/wiki/` já é publicado como texto cru hoje — precisaria de renderizador ou conversão para `.html`) | Fonte única de verdade no repo; versionada junto; links relativos funcionam | Perde a GitHub Wiki nativa (sidebar, `_Sidebar.md`); exige build step ou HTML manual; README teria que mudar o link | Médio-Alto |
| **D4 — Híbrido recomendado**: `docs/wiki/` canônico no repo + sync manual assistido (checklist no PR) + corrigir links para formato `../blob/master/...` que funciona nos dois contextos | Compatível com fluxo atual; links já portáveis | Depende de disciplina; sem enforcement | Baixo-Médio |

[INTERPRETAÇÃO] D4 é o menor caminho que resolve os defeitos concretos encontrados (drift, links quebrados) sem infraestrutura nova; D2 é o destino se a wiki pública for considerada superfície primária. A decisão afeta o formato dos links nos esqueletos de §3.2 (usei `../blob/master/...`, que funciona em ambos os destinos).

---

## 5. Matriz fonte → página proposta (rastreabilidade)

| Página | Fontes primárias [DADO] |
|---|---|
| Home (update) | `docs/DOCS_INDEX.md`, `docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md`, `docs/results/COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md`, `docs/studies/OW-STU-022*`, `docs/studies/OW-STU-023*` |
| Architecture (update) | `src/omni_coworker/soma/gpu_wear.py`, `vendor/kernel/kernel_compute/src/transcendent_dodecatiad.rs`, `docs/audits/judges_coupling_20261206/DEVIN.md` §2, POSTFIX §1.2 |
| Studies-and-Roadmap (sync) | conteúdo live da wiki + `docs/design/SOVEREIGN_DAEMON_TRANSCENDENT_KERNEL_RUST_PORT_20261206.md` (OW-STU-025); **pendência:** `OW-STU-024` linkado na wiki live não existe no repo (§1.3.2b) |
| N1 Acoplamento & GPU Wear | `src/omni_coworker/soma/gpu_wear.py`, `docs/audits/judges_wear_arrhenius_20261206/{BRIEF,DEVIN_WEAR,KILO_ARRHENIUS}`, POSTFIX §2 |
| N2 Replicação Pós-Correções | `docs/results/POSTFIX_REPLICATION_AND_COUPLING_20261206.md`, `docs/audits/judges_replication_20261206/{DEVIN,KILO_A,KILO_B}`, `docs/audits/judges_coupling_20261206/{DEVIN,KILO_*}`, `docs/reviews/FINAL_REPORT_2026-12-06.md` |
| N3 Epistemologia 28D & Dodecatíade | `vendor/kernel/kernel_compute/src/affect.rs:42,332-424`, `vendor/kernel/freud10d/`, `vendor/kernel/kernel_compute/src/transcendent_dodecatiad.rs`, `docs/design/DODECATIAD_*20261206.md`, `docs/design/HF_PARQUET_*20261206.md`, `docs/design/DENDRITIC_MULTI_DOMAIN_*20261206.md`, `docs/design/SOVEREIGN_DAEMON_*20261206.md`, `docs/results/{dodecatiad_superindex_pilot,symmetric_chat_dodecatiad_reading_summary,rust_transcendent_kernel_p1_p2_p3}_20261206.*`, `docs/audit/OW-AUD-016_dodecatiad_v3.md` |
| N4 Guia Auditoria/Contribuição | `AUDIT_AND_SUPPORT.md`, `docs/CODE_README_CONFORMANCE.md`, `docs/DOCS_INDEX.md`, `AGENTS.md` (regra de integridade), `docs/audits/judges_*/` |
| N5 Admissibilidade v2.2 (opc.) | `docs/results/Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0{,_EN}.md`, POSTFIX §3 |
| N6 Proveniência/Acervo (opc.) | `docs/results/GEMELO_RETIRED_20261206_SYNTHESIS.md`, `docs/ACERVO_PUBLIC_VS_PRIVATE_GUIDE.md`, `docs/results/PAYLOAD_AND_EXCLUDED_PARQUETS_AUDIT_20261205.md` |

---

## 6. Limites desta auditoria [LIMITE]

- **Não auditei `omni_code_index/chunks.parquet`** nem conteúdo FAISS — coberto pela fatia KILO_CONTRATOS_READMES.
- **Não verifiquei o repo `omni_worker.wiki.git` diretamente** (clone local); o estado live foi verificado via fetch das páginas públicas — suficiente para drift/conteúdo, não para histórico de edições.
- **Não executei testes nem consultei os brains** (proibido tocar `:8081/:8098/:8099`); topologia GGUF afirmada por `AGENTS.md:57` + docs do dia, não por `ss`/API ao vivo.
- **`OW-STU-024` não existe no repo** — o link na página live `Studies-and-Roadmap` está pendente/quebrado (§1.3.2b); não localizei o estudo em lugar nenhum de `docs/`.
- Timestamps de deploy exatos dos commits da tarde são reconstrução dos juízes de acoplamento, não medição minha.

---

*Relatório gerado por DEVIN_WIKI em 2026-12-06. Somente este arquivo foi escrito; nenhuma edição em `README.md`, `docs/wiki/`, `docs/results/`, `docs/audits/` ou código-fonte.*
