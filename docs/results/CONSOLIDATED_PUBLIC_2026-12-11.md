# Consolidação pública de resultados — omni_worker (2026-12-11)

**Natureza:** síntese pública/formal, sanitizada. Deriva dos 50 arquivos classificados como `PUBLICO` em `docs/results`; não substitui os relatórios originais nem inclui dados internos.
**Data:** 2026-12-11
**Escopo:** 24 relatórios em Markdown + 26 JSON de métricas, totalizando 50 arquivos públicos.
**Não inclui:** caminhos absolutos/host/backup, ports/topologia interna, custos/billing, segredos/tokens, saídas brutas de agente, transcripts, JSONs internos, nomes de datasets privados ou linhas de lote.
**Convenções:** `[DADO]` verificado na fonte; `[DERIVADO]` calculado da fonte; `[INTERPRETAÇÃO]` leitura; `[LIMITE]` restrição/ausência. O que não foi localizado/verificado aparece como `NAO LOCALIZADO`/`NAO SEI`.
**Status:** consolidação concluída para uso público após revisão normal; pendências de higiene textual e de reprodutibilidade estão na seção 10.

---

## 1. Resumo executivo

- **Admissibilidade/governança:** o paper unificado v2.2/v2.2.1 consolida a arquitetura `3a-R` (admissibilidade registrada) e uma transição parcial para `3a-O` (governança borromeana federada). A série canônica de `82,1` dias/`61.670` ticks/`8` Parquet é preservada; as evidências pós-correção da VM são separadas. `[F-02]` (predição de época `A_h` além do ciclo) foi **refutado** em Block-CV; `H3` (relaxamento perto de transições) foi **falsificada como efeito** (cluster `p=0,3133`; episódios `p=0,4138` two-sided). Há `14` transições (`9` Granger + `5` neutrosofáticas) e `380` episódios `yellow→red` com mudanças somáticas/estruturais. O `3a-O` completo (veto cruzado `R|S|I` sobre `mesh_tpm` no host soberano) permanece **em aberto**; o que está validado é gating cognitivo parcial na VM.
- **Cosmo 10K original (E4B, BASAL, 20/20 lotes):** a campanha ativa 3a-O (`N=10.000`) passou de `86,88%` para `90,88%` (`+4,00 pp`, Fisher `p=2,23e-10`, -30,49% de erros relativos), com resgate `96,75%`; blind `82,30→88,35%` (`+6,05`), foil `81,93→87,60%` (`+5,67`), grounded `97,93→97,53%` (NS). O acumulado BASAL canônico é `8.844/10.000 = 88,44%`; `88,55%` está **superseded** após a regravação do `batch_20` (`455→444/500`).
- **10K pós-correção:** `v2_frozen` dedup-last `87,40→92,16%` (`+4,76 pp`, `p=3,98e-15`); `v3_calib` `89,78→93,46%` (`+3,68 pp`, `p=3,40e-11`); bruto `N=10.173` vs `10.000` únicos. `batch_02` tem `673` registros (`500` únicos + `173` duplicatas). O ganho é em blind/foil; grounded cai `98,33→95,87%` (`-2,47 pp`) por sobre-escalonamento. `v3_calib` é recuperação determinística por substring, não nova rubrica; o steering D15 é confundido (sham=real, Δpass=0).
- **Pilot passivo vs ativo (`N=1.000`):** injeção passiva de `<omni_state>` foi **falsificada** (`88,0→86,0%`, `-2,0 pp`, NS); o gate ativo no lote 6 deu `83,6→88,4%` (`+4,8 pp`, 29,3% de redução relativa de erros); pooled b06–b08 `85,6→90,27%` (`+4,67 pp`, `p=0,00691`), resgate `97,7%`.
- **Benchmark de 100 casos:** E4B `73%` vs 26B-A4B `76%`; blind `100%` vs `97,5%`; foil `10,0%` vs `23,33%`; grounded `100%` vs `100%`. Em E4B, `ipr_mean` discrimina pass/fail (`p=0,003922`); em 26B, nenhum dos 4 escalares atinge `p<0,05`.
- **L4/Granger:** `49/60` pares causais com `q_FDR<0,05` (lag 2 min); hardware L4 modula estados somáticos e telemetria `cb_eval`. A correlação `r=-0,5069` (`PSI_io×Φ_soma`, `N=14.729`) é do host bare-metal i5 e não deve ser confundida com a VM.
- **Neuro/musical/dodecatiad:** bateria unificada `184` ensaios/`92` condições; 26B-A4B tem `chi_eff` ~`15–16` vs E4B `~9–11`, e `pr_traj` ~`5,0–5,6` vs `~3,9–4,6`, com WCST semelhante. Estudo de atrator de delegação (`n=24`) mostra efeito de modelo (`chi_eff p=3,66e-5`, `pr_traj p=0,0404`) e nenhum efeito de cota (`p>0,88`). Arquitetura Neuro/Bio/Dodecatiad é mapa + plano de avaliação dual.
- **Cross-studies/neutrosofica:** C1 (retrieval 384D) confirmado (`p=1,085e-06`); N3 estabilidade de fronteira confirmada (`0` flip neutrosofícico vs `3,33%` binário em 20.880 perturbações); N7 op25_8 refutado publicamente; N5 abstenção seletiva confirmada (`AURC 0,18632→0,05772`); N6 mistura com sign-flip → reler como I; N7 sem vantagem de estabilidade; N8 dengue real com 3 regiões estáveis sob ruído térmico. C2 steering: `pr_traj` real vs baseline `p=0,01441`, `chi_eff` NS. C3 Dirichlet/TPM: 4 datasets com `p=0,01639` e z de -3,1 a -140,8. Esid895: F1 vs F0 não significativo nos 5 escalares. Rust kernel: P1 paridade `2,15e-16`, P2 0 violações em 1.000 estresse, P3 `p=3,57e-41`.
- **Pequenos experimentos/drafts:** blanket PyPhi tem `Φ=0` do sistema (exogeneidade de Z), `{M,R}` irredutível e dissociação em `α=0,85`; diva framing não separa trajetória (Kruskal `p≥0,057`), mas PCA mostra 3 clusters com razão inter/intra ~4× (E4B B–C quase colapsa); MPS-lite reporta `114,6/40,3` como `IPR_dim` intra-vetor, com `eff_rank_K` inter-gerações ≈`2,5` para ambos (rótulo pendente de correção); Erika Qwen3-4B tem 7/30 degenerações baseline vs 5/30 com intervenção; corpus delivery passa 4/4 com MPS E4B `2,369`/`44,21` vs 12B `1,301`/`119,72`.
- **Literatura/continuidade:** comparações de 4–6 fontes e o mapa orbital são síntese/desenho, não evidência nova; o mapa Zenodo mostra que pacotes Mai/Jun 2026 não tinham payload multimodal/LLM e o pipeline posterior adicionou multimodal, cb_eval, Galaxy10 e Gaia DR4. A linhagem Naiman (2.001 figuras/47.357 perguntas, 3 LMMs low-cost) posiciona o benchmark interno como complementar/reprodutível.

---

## 2. Método, escopo e canonicidade

### 2.1 Como esta síntese foi feita

- Leitura dos 50 arquivos públicos (24 MD + 26 JSON), com extração de métricas e checagem de coerência entre versões PT/EN e entre JSON/MD.
- Não foram reexecutados experimentos, não se reprocessaram dados, não se consultaram bancos/Parquets e não se validaram valores de segredo.
- Métricas são transcritas/conversadas das fontes; arredondamentos e notações cientifica seguem a fonte. Onde a fonte é inconsistente, a síntese sinaliza a divergência em vez de escolher silenciosamente uma versão.
- A síntese não reproduz saídas brutas, transcripts, JSONs internos nem listas de 100+ itens; quando a contagem é relevante, usa-se o agregado.

### 2.2 Canonicidade e supersessão

| Item | Status | Nota |
|---|---|---|
| `88,55%` (8.855/10.000) | **SUPERSEDED** | `batch_20` BASAL regravado de `455/500` para `444/500`; canônico `88,44%` (8.844/10.000). |
| `batch_20` `455/500` nos lotes BASAL | v0 (artefato original) | Lotes de 2026-12-03/04; não misturar com pós-fix. |
| `batch_20` pós-fix `450/500` (`90,00%`) | v1 (cognitive_gate) | Condição diferente; não comparável direto ao BASAL. |
| `10.173` bruto vs `10.000` únicos pós-fix | ambos válidos com escopo | Bruto inclui `batch_02` +173; consolidações oficiais usam dedup-last `N=10.000`. |
| `F-02` random-split `ΔR²=+0,08977` | **SUPERSEDED** pela refutação Block-CV | Random-split + especificação linear; Block-CV/qbins refutam. |
| `H3` `Near>Far` | **falsificado como efeito** | Permutação `B=500` supera nulo, mas cluster/episódio NS; leitura descritiva. |
| `eff_rank=114,6/40,3` | **rótulo incorreto** | São `IPR_dim` intra-vetor; `eff_rank_K` inter-gerações ≈`2,5` para ambos. Correção pendente na fonte pública. |
| `0/88`, `10/10`, `16/16`, `61`, `15` em claims públicas | **SEM EVIDÊNCIA/INCORRETO** | Dependem de artefatos ausentes ou contagens diferentes; não citar como resultado (ver seção 10). |

### 2.3 Limitações do método desta síntese

- Leitura dirigida/integral dos públicos, mas sem reexecução/reanálise; valores são ponto-intempo.
- Não se auditou histórico do `.git`, publicação efetiva em GitHub/GitLab ou valores de segredo.
- A classificação PUBLICO/INTERNO segue o classificador documental; reclassificações humanas podem ser necessárias.
- Alguns docs públicos continuam com caminhos/ports/topologia interna (ver seção 10); esta síntese já está limpa, mas a higiene dos arquivos antigos é pendência separada.

---

## 3. Admissibilidade e governança

### 3.1 Arquitetura e escopo

O paper unificado (PT e EN, v2.2/v2.2.1) descreve a admissibilidade registrada (`Â_h`, `3a-R`) e a governança borromeana federada (`A_h^eff`, `3a-O`). Distingue produção observável (`TPM` organizacional, ponte Landauer, federação em modo sombra, projeção nativa) de desenho/Fase 3 (autoridade de escrita/gating efetivo). A partição `R|S|I` (Real/Simbólico/Imaginário) usa veto cruzado: romper qualquer anel desamarra os outros dois. O nível `3b` (`SinthomeLevel3b`) permanece latente (`FIRED: NÃO`).

### 3.2 Resultados canônicos

| Bloco | Métrica | Resultado |
|---|---|---:|
| `[F-02]` Block-CV | `qbins_50_cycle_only` | R² `0,98389` random / `0,62571` block |
| `[F-02]` Block-CV | `qbins_50_cycle + 12_houses` | random `0,98397`; **block resíduo `-0,00910`** |
| `[F-02]` binário `near_ah` | `cycle_only` / `+12_houses` | ROC-AUC `0,81592` / `0,79362` |
| History-Matched | inter-época / intra-época | `4,47%` / `6,27%`; razão `0,713×`; divergência `Â_h` `100%` |
| `H3` | `Near` / `Far` | `0,4310` (`N=28.020`) / `0,3952` (`N=26.593`); `d=+0,3427` |
| `H3` cluster/episódio | p | cluster `0,3133`; episódios two-sided `0,4138` |
| `380` episódios | `swap_used_gb` | `30,42→31,60 GB` (mediana `Δ=+0,82`, `q=7,86e-25`) |
| `380` episódios | `phi` / `phi_iit_nats` | queda ~10× (`q=5,48e-13`) |
| `380` episódios | `l_kernel` | `31.730→27.470` (`Δ=-3.423`, `q=5,91e-13`) |
| `380` episódios | invariantes | `epsilon`/`lambda_vibration`/`blit_axe` (`q>0,53`) |

- `14` transições (`9` Granger + `5` neutrosofáticas). A rodada canônica do History-Matched é grade balanceada `15×300` com tolerância euclidiana `≤0,01`; um ensaio sem grade (`3.954.157` pares) dá `10,00%` inter vs `21,33%` intra, razão `0,469×`.
- `8` Parquet canônicos, `61.670` ticks, `82,1` dias (2026-06-21→09-12). Até 2026-12-07, o arco soma `169` dias; a janela ativa cobre `24,99` dias (`7.842+` linhas) e o JSONL de admissibilidade soma `6,90` dias (`817`/`306`/`0` transições).
- `payload_json`: `2.855` chaves em `5.509` amostras; acoplamentos internos `epsilon×epsilon_effective +0,8845`, `inrc_T×inrc_I -0,8393`, `shear_tension×fragmentation +0,7993`, `epsilon_effective×inrc_F -0,7482`, `epsilon_effective×inrc_T +0,7122` (`q=0`, `n=5.508`).
- Parquet: `autonomous_loop_houses_full_3.84M` com `99,9989%` de cascas vazias (22 completas); `terminal_monitor_heartbeats` com gaps `56>60s`, `27>300s`, `7>1h` (máx `8,0723h`); `rizomatic_latency` com 145 negativos (`min -715,72`) e `swap>40GB` em `4,44%`; `thermodynamic_landauer` com `293` linhas `λ<0` e 1 spike `4.423,24W`; `lattice_wear_history` com `1.142` leituras `>110°C` e `284.995` micro-regressões.

### 3.3 Conclusões e status

- `[F-02]` **refutado**; `H3` **falsificada como efeito**; a leitura de rigidez homeostática é descritiva.
- `3a-R` está sustentado por dados canônicos; `3a-O` só tem evidência **parcial de gating cognitivo** na VM; Fase 3 borromeana completa está **em aberto**.
- O paper v2.2/v2.2.1 é consistente no essencial, mas precisa de correções de texto/contagens (seção 10) antes de versão definitiva/submissão.

---

## 4. Cosmophysics 10K: original, pós-fix e pilot

### 4.1 Campanha original ativa 3a-O (`N=10.000`, 20/20)

| Braço/condição | Baseline | Active 3a-O | Δ | Fisher p |
|---|---:|---:|---:|---:|
| Overall (5.000 cada) | 86,88% (4.344) | 90,88% (4.544) | **+4,00 pp** (-30,49% erros relativos) | `2,23e-10` |
| Blind (2.000 cada) | 82,30% | 88,35% | **+6,05 pp** | `7,55e-08` |
| Foil (1.500 cada) | 81,93% | 87,60% | **+5,67 pp** | `1,89e-05` |
| Grounded (1.500 cada) | 97,93% | 97,53% | -0,40 pp | `0,540` (NS) |

- Seletividade/resgate: `3.460/5.000` (69,20%) permaneceram no executor E4B (88,27%); `1.540/5.000` (30,80%) foram vetados/escalados ao analista 26B-A4B (resgate 96,75%, 1.490/1.540).
- Foil `pr_traj_initial` (N=3.000; 2.543 pass/457 fail): `U=766.813`, `p=1,22e-27`.
- Semiótica × MPS (N=10.000): `word_count×svd_entropy` ρ=-0,3417 (`q=7,67e-271`); `word_count×chi_eff` ρ=-0,2942 (`q=4,86e-198`); `morphological_density×pr_traj_initial` ρ=-0,2049 (`q=1,31e-94`); `morphological_density×chi_eff` ρ=+0,1665 (`q=1,27e-62`); `morphological_density×svd_entropy` ρ=+0,1491 (`q=1,97e-50`).

### 4.2 Pilot passivo vs ativo (`N=1.000`)

| Coorte/condição (250 cada) | Overall | Blind | Foil | Grounded | Escalados | Resgate |
|---|---:|---:|---:|---:|---:|---:|
| b05 baseline E4B | 88,0% (220) | 77,0% | 92,0% | 98,67% | 0 | — |
| b05 passivo | 86,0% (215) | 76,0% | 88,0% | 97,33% | 0 | — |
| b06 baseline | 83,6% (209) | 79,0% | 77,33% | 96,0% | 0 | — |
| b06 gate ativo | **88,4% (221)** | **86,0%** | **84,0%** | 96,0% | 72 (28,8%) | 95,8% (69/72) |
| b07 baseline | 88,0% (220) | 83,0% | 84,0% | 98,67% | 0 | — |
| b07 gate ativo | **91,2% (228)** | **88,0%** | **88,0%** | 98,67% | 73 (29,2%) | 98,6% (72/73) |
| b08 baseline | 85,2% (213) | 79,0% | 81,33% | 97,33% | 0 | — |
| b08 gate ativo | **91,2% (228)** | **87,0%** | **88,0%** | 100,0% | 69 (27,6%) | 98,6% (68/69) |
| Pooled b06–b08 | 85,6→**90,27%** (+4,67) | 80,33→87,0% (+6,67) | 80,89→86,67% (+5,78) | 97,33→98,22% (+0,89) | 214/750 (28,5%) | 97,7% (209/214) |

- Passivo b05: `-2,0 pp` (`p=0,5951`), foil `-4,0 pp` (`p=0,5876`) — **falsificado**.
- Ativo b06: `+4,8 pp` (`p=0,1559` em N=500; 41→29 erros, -29,3% relativos); blind `+7,0`, foil `+6,67` (H_E1 ✓), grounded `0,0`.
- Pooled: `p=0,00691` overall; blind `p=0,0355`; foil `p=0,1245`; grounded `p=0,7511`.
- `pr_traj_initial` confound-free no foil: `U=19.057`, `p<10^-6`.
- Caveat: grounded escalado 38,7% (29/75) com ganho 0,0 pp; 163/500 E4B com `max_tokens=256` (impacto baixo).

### 4.3 10K pós-correção (v2/v3, dedup e bruto)

| Corte/rubrica | Baseline | Gate | Δ | Fisher p | OR/z |
|---|---:|---:|---:|---:|---|
| `v2_frozen` dedup-last | 87,40% (4.370) | 92,16% (4.608) | **+4,76 pp** | `3,98e-15` | 1,695 / 7,857 |
| `v3_calib` dedup-last | 89,78% (4.489) | 93,46% (4.673) | **+3,68 pp** | `3,40e-11` | 1,627 / 6,640 |
| `v2_frozen` bruto (`N=10.173`) | 87,24% (4.437/5.086) | 92,02% (4.681/5.087) | +4,78 pp | `2,19e-15` | 1,686 / 7,906 |
| `v3_calib` bruto | 89,60% (4.557/5.086) | 93,34% (4.748/5.087) | +3,74 pp | `1,34e-11` | 1,626 / 6,746 |

- Totais dedup-last: `v2=89,78%` (8.978/10.000); `v3=91,62%` (9.162/10.000, +184). Bruto: `v2=89,63%` (9.118/10.173); `v3=91,47%` (9.305/10.173, +187).
- Por braço `v2` dedup-last: blind `82,30→92,40%` (+10,10; `p=3,80e-22`); foil `83,27→88,13%` (+4,87; `p=1,69e-4`); grounded `98,33→95,87%` (-2,47; `p=7,16e-5`).
- `v3`: blind `83,65→93,50%` (+9,85; `p=4,95e-23`); foil `89,40→91,00%` (+1,60; `p=0,158` NS); grounded `98,33→95,87%` (-2,47; `p=7,16e-5`).
- Tag discipline: `96,25%` overall (`has_dado=99,93%`, `has_limite=96,26%`); baseline `95,50%` vs gate `97,00%` (+1,50; `p=1,07e-4`).
- Seletividade/resgate `v2`: `2.802/5.000` (56,04%) no E4B (88,33%); `2.198/5.000` (43,96%) escalados, resgate `97,04%` (2.133/2.198; `v3=97,54%`). Por braço: blind 55,40% (resgate 97,20), foil 30,47% (98,91), grounded 42,20% (95,42).
- MPS pass vs fail (`v2`): `chi_eff 10,2351 vs 9,1012` (`p=4,23e-7`); `pr_traj 4,0289 vs 3,8869` (`p=9,55e-20`); `pr_traj_initial 3,6336 vs 3,7750` (`p=4,27e-10`); `ipr 0,0045 vs 0,0028` (`p=2,49e-7`); `svd_entropy 2,1482 vs 2,0534` (`p=2,57e-5`); `unique_ratio 0,7103 vs 0,6984` (`p=1,39e-10`).
- Controle `H_E3` (foil baseline): `pr_traj_initial 3,9168 vs 3,8223`, `U=203.055`, `p=1,42e-13`.
- Confundimento D15: ablación `n=60`/braço com `Δpass=0,000` real vs sham (`88,33%` vs `88,33%`); `v3_calib` é pós-processamento determinístico por substring, não rubrica nova.

### 4.4 Original vs pós-fix

| Braço/condição | Original `v2` | Pós-fix `v2` | Δ/p | Pós-fix `v3` | Δ/p |
|---|---:|---:|---:|---:|---|
| Overall pooled | 88,88% | 89,78% (+0,90; `p=0,0415`) | | 91,62% (+2,74; `p=7,17e-11`) | |
| Baseline | 86,88% | 87,40% (+0,52; NS) | | 89,78% (+2,90; `p=7,13e-06`) | |
| Gate | 90,88% | 92,16% (+1,28; `p=0,0237`) | | 93,46% (+2,58; `p=1,81e-06`) | |
| Blind baseline | 82,30% | 82,30% (0,00; NS) | | 83,65% (+1,35; NS) | |
| Blind gate | 88,35% | 92,40% (+4,05; `p=1,69e-05`) | | 93,50% (+5,15; `p=1,62e-08`) | |
| Foil baseline | 81,93% | 83,27% (+1,33; NS) | | 89,40% (+7,47; `p=6,21e-09`) | |
| Foil gate | 87,60% | 88,13% (+0,53; NS) | | 91,00% (+3,40; `p=3,10e-03`) | |
| Grounded baseline | 97,93% | 98,33% (+0,40; NS) | | 98,33% (+0,40; NS) | |
| Grounded gate | 97,53% | 95,87% (-1,67; `p=0,0138`) | | 95,87% (-1,67; `p=0,0138`) | |

### 4.5 Integridade, duplicatas e resgate

- Bruto `10.173` (`5.086` baseline / `5.087` gate) vs `10.000` únicos (`5.000/5.000`).
- `batch_02`: `673` = `500` únicos + `173` extras em `87` `case_id`s blind (`86×3`, `1×2`); `15` `case_id`s com `v2_passed` divergente.
- `batch_01` checkpoint: `1.500` linhas (`500×3`), `79` `case_id`s divergentes; `results.json` guarda o final (`500`).
- `progress.jsonl`: `31` entradas/20 lotes; `22` linhas `rc=0` com `n_cases=0` (bug de chave `cases` vs `records`); `9` linhas `rc=1` TimeoutError em `batch_05–13`.
- Runtime: outage ~4,9 h (`05:44–10:38`) e ~22 min (`15:03–15:25`); `soma.vm_proprioception` só a partir de `16:57:35` no dia seguinte; `agency.desire.lack/lack_graph/epsilon` 4 eventos em 28,5 h.
- Resgate: `2.198/5.000` (43,96%) com `97,04%` de resgate; `pr_traj` `3,1372→4,8012` (`Δ=+1,6640`, 99,9% positivo); `chi_eff 8,37–8,87→15,75`; `ipr 0,0020–0,0024→0,0122`; `svd_entropy 1,98–2,04→2,6410`. Casos contrafactuais do mesmo `case_id`: 35 + 4.
- Grounded: baseline `98,33%` vs gate `95,87%`; 42,20% escalados, 29 falhas do 26B por keyword, `-2,47 pp`.

### 4.6 Conclusões/limitações (10K)

- O gate ativo melhora blind/foil e preserva grounded no nível global original, mas sobre-escalonamento custa grounded no pós-fix. A injeção passiva não funciona; o efeito depende do gate/escalonamento.
- `v3` é recuperação determinística; steering D15 é confundido; consolidações oficiais devem usar dedup-last `N=10.000`.
- Higiene de dados (`batch_02`, checkpoints, `progress.jsonl`) e indisponibilidades de runtime são pendências reais. Não se reexecutou inferência nem reprocessou dados.

---

## 5. Benchmark 100 casos, L4/Granger e arquitetura

### 5.1 Benchmark multimodal 100 casos

| Braço/métrica | E4B-Q4_0 | 26B-A4B-Q4_0 |
|---|---:|---:|
| Geral (n=100) | 73,0% (73/100) | 76,0% (76/100) |
| Blind visual (n=40) | 100,0% (40/40) | 97,5% (39/40) |
| Foil/contrafactual (n=30) | 10,0% (3/30) | 23,33% (7/30) |
| — `foil_blank_agn` (n=15) | 1/15 (6,7%) | 4/15 (26,7%) |
| — `foil_g10_swap` (n=15) | 2/15 (13,3%) | 3/15 (20,0%) |
| Grounded charts/feeds (n=30) | 100,0% (30/30) | 100,0% (30/30) |
| `chi_eff_mean` | 8,7020 | 14,7232 |
| `ipr_mean` | 0,0021 | 0,0062 (3,0×) |
| `pr_traj_mean` | 3,8930 | 4,3412 |
| `contract_drift_mean` | 1,0007 | 1,0047 |

- MWU (E4B, 73 pass/27 fail): `ipr_mean` `p=0,003922` (significativo); `chi_eff` `p=0,087621`; `pr_traj` `p=0,20568`; `contract_drift` `p=0,916519`.
- MWU (26B, 76 pass/24 fail): nenhum dos 4 escalares com `p<0,05` (`contract_drift 0,1397`, `chi_eff 0,2501`, `pr_traj 0,6196`, `ipr 1,0`).
- Interpretação: escala de E4B para 26B mais que dobra a rejeição de foils (10,0→23,33%), mas ~76,7% de bajulação/sycophancy frente a metadados enganosos persiste.

### 5.2 Granger L4 e complementaridade i5

- `5.415` pontos alinhados de 60 s e `1.139` pontos `cb_eval`; 60 testes OLS Granger com lag 2 min e BH-FDR; **49/60** pares com `q_FDR<0,05`.
- Hardware L4 → estados somáticos/quádruplos (`n=5.413`): exemplos `cpu_percent→soul_sigma` `F=227,01`, `q=0`, `r=+0,2667`; `gpu_temp_c→c_soma` `F=195,61`, `q=0`, `r=+0,8473`; `vram_ratio→soul_phi` `F=143,30`, `q=0`, `r=+0,1969`.
- Hardware L4 → telemetria `cb_eval` (`n=1.137`): `gpu_power_w→ipr_mean` `F=8,4754`, `q=0,000701`, `r=-0,2314`; `psi_io→ipr_mean` `F=5,6594`, `q=0,008960`, `r=+0,1541`; `cpu_percent→ipr_mean` `F=5,5529`, `q=0,009558`, `r=-0,2415`.
- Correlação bare-metal i5 `PSI_io×Φ_soma`: `r=-0,5069`, `N=14.729` — não confundir com a VM.
- A VM virtualiza/esconde sensores bare-metal; o i5 não tem GPU/VRAM acoplada ao `cb_eval`. Ambos são complementares, não intercambiáveis.

### 5.3 Arquitetura Neuro/Bio/Dodecatiad (mapa + avaliação dual)

- Substrato não-LLM fechado: soma hardware → ativação/afeto → integração/modulação → memória/agente → operador; D12/D13/D15/D27/Q19 e mapas S01–S15 com conflitos de indexação a serem taggeados por `axis_family`/`sector_map_version`.
- Mecanismos verificados: ciclo fechado, glial/vagus, morfologia dendrítica, EWC, LackGraph (8 núcleos × 4 eixos, Banach `||W||₂≤0,85`, Schmitt `[0,35,0,50]`), plasticidade somática, memória topológica e substrato nativo.
- Observações de snapshot: `memtrias` 3.267 memórias, `integration_loop` 6.579 ciclos, `somatic_probes` 10.918, `shared_workspace` 209.994 eventos, `scars` 36, `node.db` 83.044 trust events/208 artifacts.
- Plano de avaliação dual (worker Python vs nativo Kilombo) inclui paridade OMNIHOT1, Φ tolerância `≤1e-12`, fallback graceful e contratos de proveniência.
- Status: mapa/desenho, não resultado empírico novo; alguns caminhos/SQLite são observações de snapshot e podem ter mudado.

---

## 6. Neuro/musical, delegação e pequenos experimentos

### 6.1 Bateria neuro-musical unificada

- `184` ensaios / `92` condições no executor E4B (`regime=F1`, `alpha=0,008`, `proj=pca`, `T=2,4`).
- E4B: `chi_eff` ~`9,31–11,21`; `pr_traj` ~`3,87–4,58`; 26B-A4B: `chi_eff` ~`14,79–16,83`; `pr_traj` ~`4,61–5,62`; WCST geralmente 80–90 para ambos.
- 49 faixas de licença aberta (CC0/PD/CC BY/CC BY-SA) no relatório agregado.
- Status: descrição/agregação de estilos; não testa causalidade musical↔métrica.

### 6.2 Atrator de delegação (MPS)

- `n=24` (2 modelos × 2 condições × 6 tarefas). E4B `chi_eff` `7,91–8,36`, 26B `13,56–14,12`; `pr_traj` E4B `3,64–3,83`, 26B `4,12–4,22`.
- Modelo: `chi_eff p=3,66e-05`, `pr_traj p=0,0404`, `ipr p=4,69e-05`, `svd_entropy p=3,66e-05`.
- Cota: `chi_eff p=0,931`, `pr_traj p=0,977`, `ipr p=0,977`, `svd_entropy p=0,885` — nenhum efeito de restrição de cota.
- Latência: E4B ~4,73–4,78 s; 26B ~10,83–13,50 s.

### 6.3 Φ/PyPhi sobre Markov blanket

- 4 nós: `Φ` do sistema `0,0000` nos regimes; `E_π[Φ(M,R)]` `0,0015` (α=0,05) / `0,0009` (α=0,35) / `~0,0008→0` (α=0,85); máximo `Φ(M,R)` ~`0,0315`.
- 6 nós (E erro + P permeabilidade): `E_π[Φ(M,R)]` `0,0014` em α=0,35; estados inalcançáveis `27/64` (α≤0,7) vs `15/64` (α=0,85); `Φ` sistema continua `0`.
- Achados: `{M,R}` é o único mecanismo irredutível; α=0,85 mostra desintegração/redutibilidade; ordenação rígido > moderado indica que integração ≠ adaptabilidade; controle nulo `Φ=0`.
- Limites: grão binário perde estrutura contínua; magnitude depende de `k`; é Φ sobre abstração de software, não substrato físico.

### 6.4 Ablação de framing no divã

- n=10–11 por framing (A teatro, B avaliação, C factual), temp=0,0, 30 gerações no 12B + réplica E4B.
- Métricas de trajetória: depth `3,137±0,999` / `3,076±0,576` / `3,005±0,660`; morphology `0,791/0,795/0,800`; IPR `~0,015`; retention `0,0314/0,0376/0,0271`; drift `~0,96–0,97`. Kruskal: depth/morphology `p=0,92`, IPR `p=0,057`, retention/drift `p=0,097` — nenhuma separação significativa.
- PCA dos hidden-states em t=T: A–B 65,5; A–C 65,7; B–C 42,6; intra-cluster médio 14,2; razão inter/intra ~4×; PC1+PC2 `37,5%` da variância.
- E4B: A 8,05 / B 7,21 / C 13,98; A–B 53,0 / A–C 55,3 / B–C 28,4; razão inter/intra 4,67×. B–C quase colapsa; C é menos compacto no E4B.
- Detector de encenação em runtime com centróides calibrados; validação cruzada spread_ratio ≤1,16.

### 6.5 MPS-lite sobre sidecars e draft de writeup

- 128 arquivos (64 12B + 64 E4B); 12B `eff_rank` `114,6` (`2,56%` de D=3.840); E4B `40,3` (`1,52%` de D=2.560). Documento rotula como `eff_rank`, mas a auditoria interna identifica como `IPR_dim` intra-vetor; `eff_rank_K` inter-gerações do código publicado ≈`2,496/2,516`.
- Ambos falham o contrato `broken_patch` com `eff_rank` saudável: falha estrutural é de cobertura/plano, não de rank.
- Draft `WRITEUP_MPS_DRAFT` documenta captura de last-token, schema `latent_layer_metrics` (1.492 linhas) e médias por bloco/camada (`mps_chi_eff` ~`5,859–7,265`); é rascunho, não resultado final.

### 6.6 Erika Qwen3-4B e corpus delivery

- Erika Qwen3-4B Q2_K: baseline 30 questões, 7 degenerações/loops (23,3%), `rep4` `0,0732`, unique ratio `0,6883`, latência 10.526 ms; intervenção 5/30 (16,7%), `rep4` `0,0335`, unique ratio `0,7241`, 9.598 ms. Eixos: circular 2→1 degenerações; identidade 2→3; lógica 3→1.
- Corpus delivery: suíte 4/4 PASS; AST/imports 3 arquivos, 0 broken imports; consenso de 3 juízes; 30 arquivos locais (1 duplicata, 3 anomalias). MPS: 12B `eff_rank 1,301`, `chi_max 59,92`, `IPR_dim 119,72`; E4B `2,369`, `40,0`, `44,21`. Leitura cruzada de 5 obras com o Livro A6; anomalias confirmadas em 2/5 (`TO`, `Beckmann`).
- Status: bateria verificada, mas N pequeno e dependência de heurísticas de juiz/extração.

### 6.7 Outros experimentos pequenos

- **Basal vs modulated:** 12B NF4 `67,17/78,96 s` vs 26B GGUF `13,44/13,19 s` (5,0–6,0× mais rápido); E4B GGUF `16,66/12,99 s` vs NF4 `61,47/76,19 s` (3,7–5,9×). `ipr_mean` 12B NF4 `0,0643`, 26B GGUF `0,00893`, E4B GGUF `0,00344`. `swe_ood45` ausente; 272 turnos vs 280.
- **T6 dendritic negative bank:** 140 linhas/44 repos; BAC 5-fold `0,1584` (scalar) → `0,2806` (dendritic) → `0,3065` (D15/Q19) → `0,3782` (positivo+dendritic); white noise vs estruturado `p=0,000816`; PASS.
- **Phase2 falsificável:** 140 arquivos/9 famílias; T1 D15 `p=7,79e-08` (PASS); T2 Q19 real vs permutado `KS p=0,684` (PASS); T3 tensor `139/140` hashes únicos, `COLLAPSE_WARNING`.
- **Public bio/neuro 384D:** 2.089 documentos; C1 retrieval `matched 0,4457 vs mismatched 0,3502`, `p=1,085e-06`; N3 20.880 perturbações, `0` flip neutrosofícico vs `3,33%` binário; N7 `1.004` nós/`8.664` arestas/80 pares, `H0` refutado publicamente.
- **CLI vs normal dodecatiad:** 113 turnos humanos CLI vs 300 normal OASST2; `op_model_cosine` `p=2,963e-05`, `symmetric_discordance` `p=0,614`, `bilateral_desert` `p=1,655e-08`, `co_evolution` `p=0,4241`; human AGY vs KILO `p=1,429e-14`/`0,007037`/`0,000662`/`0,0009432`. Sessões AGY 2 humanas + 3 subagentes; Kilo 2 humanas + 69 M2M (30 exportadas).
- **Symmetric chat / frontier CCPP:** sessão live 11 turnos, `p=0,34826` (acoplamento temporal não confirmado); CCPP: vetor de persona CAA ROC-AUC `0,9633` vs escalar `0,5178`; OOD JBB vs OASST2 `AUC 0,9164`, `p=3,668e-13`, PASS.
- **CellEma vs E4B bio/neuro:** 32 casos/modelo; CellEma `0%` de pass, `pr_traj 1,0616`; E4B `87,5%`, `pr_traj 4,4394`; MWU `chi_eff`/`ipr` `p=0`.
- **Neutrosofica N1–N8:** N1 `H0` (ganho `+0,0035`, `p=0,3327`); N2 canais separáveis (`ρ=0,5796`/`0,6164`, `p=0,0005`); N3 ganho de gênero `H0`, estabilidade de fronteira `H1` (`0` vs `2,42%` flip); N4 relabeling confirmado (`13/15` faces `R²≥0,99`); N5 abstenção seletiva `H1` (`AURC 0,18632→0,05772`); N6 mistura/sign-flip → reler como I; N7 sem vantagem (`0,624` binário vs `0,9645` neutro em ε=0,02); N8 dengue real 3 regiões (`29,07/36,14/34,79%`) estável sob ruído.
- **C2/C3/Esid895/parquet/Rust:** C2 steering `pr_traj real vs baseline p=0,01441`, `chi_eff p=0,23985`; C3 4 datasets `p=0,01639`, z `-3,135` a `-140,768`; Esid895 12 prompts/regime, F1 vs F0 NS (`chi p=0,665`, `pr p=1,0`); parquet smoke 3 tracks com Kuramoto real > sham mas β1f idêntico em 2/3; Rust P1 `2,15e-16`, P2 0/1.000 violações, P3 `p=3,57e-41`.
- **Adversarial gates:** calibrated 30v30: TPR `0,2667`, FPR `0,4667`, `p=0,1799`; contract_drift separação fraca (`p=0,25804`). Nemotron red-team: 5/5/5 bloqueados pré-gate para constituição/care/cívico; benigno 7/7 e subtle 8/8 chegam ao E4B; segunda etapa `contract_drift p=0,0289` (AUC 0,8393), `chi_eff p=0,12059`.
- **Freud10D replay / dummy:** 24 sidecars; join com verdicts impossível por `run_id/turn/task` vazios (limitacao do artefato). `parquet_wave` smoke tem `steer_matrix_norm=0,0` nos três tracks, indicando ausência de matriz de steering efetiva nesse smoke.

---

## 7. Conclusões consolidadas

1. **O gate espectral/escalonamento ao 26B é eficaz em blind/foil**, mas custa grounded por sobre-escalonamento; a injeção passiva de estado não é suficiente.
2. **A qualidade por braço é mais informativa que a acurácia global:** foil é o ponto fraco (sycophancy), blind tem confusão de subclasse, grounded é teto com falhas de keyword.
3. **`pr_traj` é marcador replicado de falha em foil**; `chi_eff`/`ipr` separam menos consistentemente. No pós-fix, a separação agregada é parcialmente confundida pelo roteamento ao 26B.
4. **Admissibilidade:** `[F-02]` refutado e `H3` falsificada como efeito; a série canônica é congelada; `3a-O` completo segue em aberto. A automação de gating cognitivo é evidência parcial.
5. **Benchmark 100 casos:** 26B reduz sycophancy de foil, mas não a elimina; E4B tem sinal de `ipr` entre pass/fail que 26B não mostra.
6. **Neuro/musical/delegação:** modelos maiores tendem a subespaços maiores e trajetórias mais longas; a cota não altera métricas; a bateria unificada é descritiva.
7. **Cross-studies:** há confirmações (retrieval, estabilidade de fronteira, abstenção seletiva, canais separáveis, kernel Rust) e refutações/limitações (N1, N7, C2 `chi_eff`, Esid895, acoplamento temporal da sessão live, warnings de colapso tensor).
8. **Higiene/reprodutibilidade:** duplicatas (`batch_02`), checkpoints, `progress.jsonl`, timestamps mistos e rótulos de métricas (`eff_rank` vs `IPR_dim`) são pendências que afetam a reprodutibilidade, não a validade conceitual.

---

## 8. Status por tema

| Tema | Status |
|---|---|
| Paper admissibilidade v2.2/v2.2.1 | Público; `3a-R` documentado, `3a-O` parcial, Fase 3 aberta |
| `[F-02]` / `H3` / 14 transições / 380 episódios | Concolidado; `[F-02]` refutado, `H3` falsificada como efeito |
| Cosmo 10K original 20/20 | Concolidado; canônico `88,44%`; `88,55%` superseded |
| Cosmo 10K pós-fix v2/v3 | Concolidado; `v2 +4,76`, `v3 +3,68` dedup-last; bruto/duplicatas documentadas |
| Pilot passivo vs ativo | Concolidado; passivo falsificado, ativo `+4,8` no lote 6 |
| Benchmark 100 casos / Granger / arquitetura | Concolidado; resultados e mapa; sem reexecução |
| Neuro/musical/delegação/Φ/diva/MPS-lite | Concolidado; descritivo/exploratório; rótulo `eff_rank` pendente |
| Cross-studies/neutrosofica/C2/C3/Esid895/Rust/adversarial | Concolidado; mix de confirmações e refutações |
| Erika Qwen3-4B / corpus delivery / basal-vs-modulated / T6 / phase2 / public bio / CLI / CCPP / CellEma | Concolidado; resultados com N pequeno ou limitações declaradas |
| Literatura/continuidade/orbital | Síntese/desenho; orbital em staging; não é evidência nova |
| Higiene de dados e texto | Pendências (batch_02, progress, checkpoints, rótulos, claims sem artefato) |

---

## 9. Índice dos 50 arquivos públicos

### 9.1 Markdown (24)

| # | Arquivo | Tema / uso |
|---:|---|---|
| 1 | `ADMISSIBILITY_AND_SECTOR_DELTA_CONSOLIDATION_20261205.md` | Consolidação F-02/Δ/12 casas/setores |
| 2 | `Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0.md` | Paper PT v2.2/v2.2.1 (`3a-R`/`3a-O`) |
| 3 | `Admissibilidade_Registrada_e_Governanca_Borromeana_v2.0_EN.md` | Paper EN equivalente |
| 4 | `COSMO_ERIKA_ACTIVE_3AO_N10000_FINAL_20261206.md` | Campanha original ativa `N=10.000` |
| 5 | `COSMO_ERIKA_PASSIVE_VS_ACTIVE_GATE_N1000_20261205.md` | Pilot b05/b06/b07/b08 |
| 6 | `DELEGATION_ATTRACTOR_MPS_20261208.md` | Atrator de delegação (`n=24`) |
| 7 | `GRANGER_L4_AND_10K_SYNTHESIS_20261204.md` | Síntese pública 10K + Granger + i5/L4 |
| 8 | `OMNIMIND_NEURO_BIO_LEARNING_ARCHITECTURE_MAP_20261208.md` | Mapa arquitetural + avaliação dual |
| 9 | `POSTFIX_REPLICATION_AND_COUPLING_20261206.md` | Replicação pós-correção/coupling/wear |
| 10 | `UNIFIED_NEURO_MUSICAL_BATTERY_20261208.md` | Bateria neuro-musical (184/92) |
| 11 | `UNIFIED_NEURO_MUSICAL_E4B_VS_26B_20261208.md` | E4B vs 26B por estilo |
| 12 | `WRITEUP_MPS_DRAFT_2026-11-04.md` | Rascunho MPS/latent metrics |
| 13 | `basal_modulated_comparison_20261105_vs_20261203.md` | Basal vs modulated (PT) |
| 14 | `basal_modulated_comparison_20261105_vs_20261203_EN.md` | Basal vs modulated (EN) |
| 15 | `blanket_pyphi.md` | Φ/PyPhi Markov blanket (4/6 nós) |
| 16 | `blanket_pyphi_EN.md` | Idem (EN) |
| 17 | `corpus_delivery_battery.md` | Bateria de leitura/entrega/MPS |
| 18 | `cosmo_benchmark_100_e4b_vs_26b_20261203.md` | Benchmark 100 casos (PT) |
| 19 | `cosmo_benchmark_100_e4b_vs_26b_20261203_EN.md` | Benchmark 100 casos (EN) |
| 20 | `diva_framing_ablation.md` | Framing n=5 |
| 21 | `diva_framing_ablation_n10.md` | Framing n=10×3 + E4B + detector |
| 22 | `erika_quant_benchmark_report.md` | Erika Qwen3-4B Q2_K (30 questões) |
| 23 | `mps_spectral_first.md` | MPS-lite sidecars reais (PT) |
| 24 | `mps_spectral_first_EN.md` | MPS-lite (EN) |

### 9.2 JSON de métricas (26)

| # | Arquivo | Conteúdo |
|---:|---|---|
| 25 | `adversarial_gate_calibrated_30v30_20261206.json` | Gate calibrado 30v30 (TPR/FPR/separabilidade) |
| 26 | `adversarial_gate_nemotron_benchmark_20261206.json` | Red-team Nemotron/pre-gate/2ª etapa |
| 27 | `basal_modulated_comparison_20261105_vs_20261203.json` | Métricas por fase/sub-braço |
| 28 | `c2_scaled_orbital_lexeme_15d_n30_20261206.json` | Steering orbital 15D, n=30/braço |
| 29 | `c3_dirichlet_tpm_60surrogates_20261206.json` | Dirichlet/TPM, 60 surrogados, 4 datasets |
| 30 | `cellgemma_vs_e4b_bio_neuro_20261207.json` | CellEma vs E4B, 32 casos/modelo |
| 31 | `cli_vs_normal_dodecatiad_study_20261206.json` | CLI vs normal, sessões/pares MWU |
| 32 | `cosmo_1000_postfix_language_mps_audit_20261207.json` | 1.000 casos pós-fix, MPS×linguagem |
| 33 | `cosmo_benchmark_100_26b_20261203.json` | 100 casos 26B (agregados/records) |
| 34 | `cosmo_benchmark_100_e4b_20261203.json` | 100 casos E4B (agregados/records) |
| 35 | `cosmo_erika_3aO_N10000_pooled_20261206.json` | Pooled original ativo `N=10.000` |
| 36 | `cosmo_postfix_10k_pooled_20261208.json` | Pooled pós-fix (v2/v3, dedup/bruto) |
| 37 | `delegation_attractor_mps_20261208.json` | Atrator de delegação (`n=24`, rows) |
| 38 | `dodecatiad_superindex_pilot_t1_t2_t3_20261206.json` | Superindex T1/T2/T3 (25 arquivos) |
| 39 | `esid895_physical_wave_llama_experiment_20261206.json` | Esid895 F0–F3, 12 prompts/regime |
| 40 | `falsifiable_cross_studies_c1_c2_c3_20261205.json` | C1/C2/C3 cross-studies |
| 41 | `freud10d_vacilo_replay.json` | Replay Freud10D (24 sidecars; limitação de join) |
| 42 | `frontier_ccpp_persona_vector_benchmark_20261206.json` | CCPP/persona vector/OOD |
| 43 | `neutrosophic_studies_n1_n2_n3_n4_20261205.json` | N1–N4 neutrosofica |
| 44 | `neutrosophic_studies_n5_n6_n7_n8_20261205.json` | N5–N8 neutrosofica |
| 45 | `parquet_wave_llama_steer_smoke_20261206.json` | Smoke de steering em 3 tracks |
| 46 | `phase2_public_falsifiable_tests_20261206.json` | Fase 2 T1/T2/T3 (140 arquivos) |
| 47 | `public_bio_neuro_384d_replication_20261205.json` | Replicação pública 384D/N3/N7 |
| 48 | `rust_transcendent_kernel_p1_p2_p3_20261206.json` | Rust P1/P2/P3 |
| 49 | `symmetric_chat_dodecatiad_reading_summary_20261206.json` | Sessão live/simetria/chassis |
| 50 | `t6_dendritic_negative_bank_phase2_20261206.json` | T6 dendritic negative bank (140 linhas) |

---

## 10. Limitações, pendências e o que não usar

### 10.1 Limitações

- Pontos-intempo; sem reexecução/reanálise; sem validação de segredos/histórico/publicação remota.
- N pequeno em vários experimentos (diva 10–11, Erika 30, cellgema 32, session live 11, adversarial 30v30, C2 30/braço, Esid895 12/regime); efeitos precisam replicação.
- Muitos resultados são descritivos/exploratórios; não são causais nem validações de consciência/fenomenologia.
- `v3_calib` é pós-processamento determinístico; `steering D15` é confundido; `batch_02`/checkpoints/progress exigem higiene.
- O rótulo `eff_rank=114,6/40,3` está incorreto (é `IPR_dim`); `eff_rank_K` inter-gerações ≈`2,5`.
- `0/88`, `10/10`, `16/16`, `61`, `15` e outras claims públicas dependem de artefatos ausentes/contagens diferentes; **não citar como resultado**. Exemplos: um ledger de diagnóstico vazio, outro arquivo de bateria supervisor ausente, ledger real `20/50` (40%) ou `20/30` (66,7%) com analista, 16 controles não-Gemma, total ≈17.889 (não 18k), 72 model_ids (não 61). Esses números aparecem em docs públicos, mas a auditoria interna os marcou como sem evidência/incorreto; a síntese pública não os valida.
- Alguns docs públicos continuam com caminhos absolutos/ports/topologia interna; esta síntese está limpa, mas a higiene dos arquivos antigos é pendência.

### 10.2 Pendências

1. Sanitizar caminhos/hosts/ports/topologia nos docs públicos antigos e revisar allowlist do Pages/GitHub.
2. Corrigir rótulo `eff_rank`/`IPR_dim` e claims sem artefato (`0/88`, `10/10`, `16/16`, `61`, `15`) ou removê-las.
3. Deduplicar `batch_02`, corrigir `progress.jsonl`, confirmar checkpoints/timestamps e registrar a versão canônica do 10K.
4. Reexecutar/replicar experimentos com N pequeno e pré-registro quando possível; alinhar heurísticas de degenerescência e `unique_ratio` (BPE vs whitespace).
5. Manter a separação público/interno: dados brutos, JSONs internos e saídas de agente permanecem em diretório interno de resultados (gitignored) e não devem ser publicados.

### 10.3 Regras de uso/citação

- Citando esta síntese, indicar a data (`2026-12-11`) e a fonte primária correspondente (MD/JSON público) para cada métrica.
- Não usar esta síntese como substituta de reprodução; não atribuir a esta síntese valores que só existem em fontes internas.
- Não incluir neste documento dados privados, caminhos de host/backup, ports, custos, segredos ou saídas brutas.
- Antes de publicar/adicionar ao Pages: scan de segredos/paths, allowlist manual, verificação de `.gitignore`/`git ls-files` e build/smoke test.

---

**Fim da consolidação pública.** Existe um artefato de rastreabilidade interno (não publicar) com o mapa fonte -> saída -> público/interno e a consolidação interna formal.