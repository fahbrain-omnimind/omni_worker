# Estudo cruzado: Neutrosofia (livro 2026) × Corpus *Neuron* 2018 × Runtime omni_worker

- **Data (UTC)**: 2026-12-05
- **Escopo**: apuração somente-leitura sobre fontes locais; nenhum arquivo de `src/`, `tests/` ou `data/` foi alterado por esta auditoria.
- **Status epistêmico**: `[DADO]` = medido/verificado no arquivo citado; `[DERIVADO]` = calculado a partir de `[DADO]` (fórmula declarada); `[INTERPRETAÇÃO]` = leitura do auditor; `[LIMITE]` = restrição conhecida da evidência.
- **Regra de integridade**: nenhum número, DOI ou citação foi inferido. O que não foi encontrado está registrado como **NÃO LOCALIZADO** (§6).

---

## 0. Método de apuração — fontes efetivamente lidas

| # | Fonte | Dimensão verificada |
|---|---|---|
| S1 | `/tmp/neutrosophic_bioinformatics_extracted.txt` | 7.580 linhas, 285 marcadores `--- PAGE`, livro completo (Preface → Bibliography) |
| S2 | `/tmp/neuron_2018_index.json` | 21 obras, 959 chunks, `house12_dist={"1":959}`, `sector15_dist={"7":959}` |
| S3 | `/content/neuron_2018_corpus.jsonl` | 959 linhas; payload com 16 chaves; `text` min 247 / máx 1.800 / média 1.744,7 caracteres `[DADO]` |
| S4 | `src/omni_coworker/psychoanalysis/beta_element.py` (189 l.), `alpha_element.py` (210 l.), `bion_alpha_function.py` (188 l.) | ver §3 |
| S5 | `src/omni_coworker/safety/constitutional_gate.py` (513 l.) + `safety/gate.py` + `safety/cognitive_gate.py` (158 l.) | ver §3 |
| S6 | `src/omni_coworker/psychoanalysis/markov_blanket.py` (481 l.) e `worker_blanket_empirical.py` (549 l.) | ver §4 |
| S7 | `docs/data/dashboard/semiotics_latest.json` | `n_replies_analyzed=4000`, lotes `batch_06`..`batch_13` |
| S8 | `docs/results/falsifiable_cross_studies_c1_c2_c3_20261205.json` | estudos C1/C2/C3 já registrados |
| S9 | Registros vivos: `data/cosmo_queue_erika/batch_*_full500_active_gate/batch_*/checkpoint_records.jsonl` | 4.225 registros no instante da apuração (17:07 UTC) — **crescendo durante a auditoria** `[LIMITE]` |
| S10 | `data/monitor/cognitive_gate_admissibility.jsonl` | 2.183 entradas (17:06 UTC) |
| S11 | `/tmp/omni_coworker_gate.sqlite` | 4 certificados, 4 cicatrizes, 3 holding-chamber |
| S12 | `data/cosmo_audio/parquet_lake/audio_acoustic_features_15faces.parquet` | 1.321 linhas × 33 colunas |
| S13 | `docs/design/ACERVO_NEURO_MATH_CROSS_STUDY_20261205.md`, `LEXEME_VECTOR_STEERING_DESIGN_20261205.md`, `staging/audit_markov_blanket_20261202/KILO_BIBLIO.md` | inventários de acervo pré-existentes |

---

## 1. Mapa do livro *Neutrosophic Bioinformatics* (2026)

### 1.1 Identificação `[DADO]`

- Título: **Neutrosophic Bioinformatics: Biological Data, Computation and Evidence under Indeterminacy**; autores **Sousan Jafari, Saeid Jafari, Florentin Smarandache**; NSIA Publishing House (Gallup, NM, EUA) · University of New Mexico · University of Guayaquil; **1ª edição 2026**; **ISBN 978-1-972502-88-4** (páginas 1–4 da extração).
- Série: *Mathematical and Computational Biology*; revisores declarados: Miguel Caldas (UFRJ) e Samajh Singh Thakur (Jabalpur).
- Preâmbulo (p. ii): *"The thirty chapters span sequence analysis, genomics, transcriptomics, proteomics, networks, machine learning and reproducibility"* e, decisivamente, **"Examples are synthetic"**; a Notation section reitera: *"All values in the numerical laboratories and evidence ledgers are deliberately synthetic. They are not recommended operational cutoffs"* `[DADO]`. **Toda constante numérica do livro é, portanto, ilustrativa e não pode ser transplantada como limiar operacional sem recalibração própria** `[INTERPRETAÇÃO]`.

### 1.2 Arquitetura: 7 partes, 31 capítulos, 7 passos por capítulo `[DADO]`

| Parte | Capítulos | Título |
|---|---|---|
| I | 1–4 | Mathematical and biological foundations |
| II | 5–10 | Sequence analysis and genomic reconstruction |
| III | 11–14 | Genomic variation and evolutionary relationships |
| IV | 15–21 | Functional genomics and molecular profiling |
| V | 22–26 | Biological networks, microbiomes and integration |
| VI | 27–30 | Learning, validation and responsible applications |
| VII | 31 | Outlook: open problems (11 problemas) |

Passos 1–7 de cada capítulo (Figura 2): (1) princípio computacional + *claim* com escopo; (2) método convencional; (3) laboratório numérico; (4) **evidence ledger (T,I,F)**; (5) modelo proposto + sensibilidade; (6) desenvolvimento técnico; (7) validação + problemas. Regra de ouro do livro: *"The conventional analysis always comes first: the neutrosophic record accompanies established statistics and algorithms rather than replacing them"* `[DADO]`.

### 1.3 Formalismo matemático (T, I, F) `[DADO]`

- **Definição**: `N(p) = (T(p), I(p), F(p)) ∈ [0,1]³`, com `p` um *claim* biológico explicitamente escopado; `N(p)` **não é probabilidade por padrão** (Notation section).
- **Ordem parcial** (Cap. 2): `a ⪯ b ⇔ Ta ≤ Tb ∧ Ia ≥ Ib ∧ Fa ≥ Fb`.
- **Retículo**: `L = [0,1] × [0,1]^op × [0,1]^op` é um retículo distributivo completo; topo `(1,0,0)`, base `(0,1,1)`; complemento `c(T,I,F) = (F, 1−I, T)` é involutivo e reversor de ordem, **mas `a ∧ c(a)` não é necessariamente a base → o retículo com esse complemento não é Booleano** (Cap. 2 §2.5).
- **Operação trabalhada**: `a=(.8,.4,.2)`, `b=(.6,.1,.5)` → meet `(.6,.4,.5)`, join `(.8,.1,.2)`; a soma dos componentes **pode exceder 1** (não é vetor de probabilidade categórico).
- **Ledger**: convenção explícita de **máximo por canal entre fontes independentes aplicáveis**; exemplos do livro: `N(p)=(0.82,0.64,0.52)` (soma 1,98), `(0.89,0.77,0.63)` (2,29), `(0.77,0.57,0.37)` (1,71), `(0.75,0.59,0.62)` (1,96). *"A high unresolved degree does not cancel direct counterevidence"*.
- **Independência de evidência**: relatório duplicado preserva *provenance*; duas cópias da mesma observação **não** criam corroboração nova (Cap. 2/3/4, bloco "Evidence independence").
- **Brier / calibração** (Cap. 3): `BS = n⁻¹ Σ (qᵢ − yᵢ)²`; exemplo 0,225; ECE com dois bins `(20/100)(.1) + (80/100)(.05) = .06`. *"A neutrosophic triple is not a posterior probability unless a specific probabilistic construction establishes that interpretation"*.

### 1.4 Operadores concretos de indeterminação catalogados (30 propostas, uma por capítulo)

Todos verificados nas seções `X.4 Proposed model and sensitivity` `[DADO]`:

| Cap. | Operador | Fórmula/convenção |
|---|---|---|
| 1 | Mapa molecular pareado `(N_RNA, N_protein)` | sem média entre modalidades |
| 2 | **Índice de conflito** `C(a)=min(Ta,Fa)` e **índice não-resolvido** `U(a)=Ia` | exemplo: `(.8,.2,.7)→C=.7,U=.2`; `(.4,.8,.1)→C=.1,U=.8` |
| 3 | **Codificação por intervalo calibrado** `T=l, F=1−u, I=u−l` | `[.62,.86] → (.62,.24,.14)`; normalizada por construção |
| 4 | Agregação resistente a duplicação | `T = max_{g∈G} max_{j∈g} t_j` (máx por grupo de proveniência) |
| 6 | Ambiguidade de *traceback* | fração de alinhamentos ótimos contendo a correspondência |
| 9 | **Operador de caminho em grafo** | `T_P = min_e T_e`, `I_P = max_e I_e`, `F_P = max_e F_e`; arestas `(.9,.2,.1)` e `(.6,.5,.4)` → `(.6,.5,.4)` |
| 10 | Massa não-atribuída | `T = p_j`, `F = Σ_{k≠j} p_k` |
| 11 | Genótipo por verossimilhança relativa | `T = s_g = L_g/max_h L_h`, `F = max_{h≠g} s_h` |
| 16 | Lógica de intervalo nítido | suporte sse `l>δ`; oposição sse `u≤δ`; caso contrário indeterminado |
| 18 | Média ponderada coordenada a coordenada sobre *spots* | só para região com pesos normalizados |
| 20 | Propagação péptido→proteína | `T(P) = max_{p∈U(P)} T(p)` |
| 23 | **Centralidade preservadora de conflito** | `s_T(v)=Σ_u T_vu`, `s_I(v)=Σ_u I_vu`, `s_F(v)=Σ_u F_vu` (três somas separadas) |
| 27 | Regra de rejeição | aceita se `T≥.8 ∧ I≤.25 ∧ F≤.2` (simétrico para o polo oposto) |
| 28 | **Passagem de mensagens de 3 canais** | `m_C(v) = Σ_u C_uv z_u` para `C∈{T,I,F}`; exemplo `m_T=2.8, m_F=3.0, m_I=1.6` |
| 28 | **Filtragem aninhada** | fixar `I ≤ .3` e `F ≤ .2` e relaxar **só** `T ≥ 1−r` garante aninhamento (persistência de parâmetro único válida) |
| 30 | **Métrica de mudança de versão** | `d_∞(N_v,N_w) = max(|ΔT|,|ΔI|,|ΔF|)` |
| 31 | Escalarização | `S_λ = T − F − λI` (ótimos piecewise-constant em λ) |

Estatística/controle multiplo presentes, porém **como método convencional, não como "estatística neutrosófica"**: Benjamini–Hochberg com quatro p-valores `(.001,.02,.04,.20)` e FDR 0,05 → maior índice satisfatório `k=2` (Cap. 16); FDR por *decoy/target* `5/250 = .02` (Cap. 20); Moran's I (Cap. 18); **Open Problem 31.3**: maximizar descobertas verdadeiras sujeito a `FDR ≤ α` **e** `E|U|/m ≤ β` (fração de adiamentos) — é a formulação de "decidir, adiar, rejeitar" com controle estatístico.

**Open Problems 31.1–31.11** (4 temas) incluem: 31.5 *proper scoring* de triplas (categórico `T+I+F=1` → Brier/log estritamente próprios; `T+F≤1` → imprecisão `1−T−F`, sem regra própria estrita em geral; `T+F>1` = conflito em aberto), 31.7 persistência neutrosófica multiparametro, 31.8 estabilidade de centralidade (lacuna espectral γ), 31.9 previsão conformal em três vias, 31.10 suporte/conflito/indeterminação em consenso filogenômico, 31.11 consistência com ACMG bayesiano `[DADO]`.

### 1.5 O que é **diretamente computável em CPU/GPU** no omni_worker

Tudo abaixo é álgebra sobre `[0,1]³` ou somas/max/min — **custo desprezível, CPU pura, sem torch** `[INTERPRETAÇÃO]`:

1. `NeutrosophicTriplet.normalize/to_dict/from_dict` — **já existe** (`beta_element.py:65-81`).
2. Índices `C=min(T,F)` e `U=I` (Cap. 2) — 1 linha; **não implementado**.
3. Meet/join produto-a-produto (retículo) — `min`/`max` vetorizado; **não implementado**.
4. Codificação por intervalo `T=l, F=1−u, I=u−l` (Cap. 3) — pronta para qualquer intervalo que a telemetria já produza; **não implementado**.
5. Operador de caminho `min/max/max` (Cap. 9) sobre o hipergrafo `acervo_hypergraph.sqlite` (610.040 nós / 705.586 arestas, cf. S13) — `numpy`/SQL; **não implementado**.
6. Três somas de centralidade (Cap. 23) sobre matriz esparsa; **não implementado**.
7. Mensagens em 3 canais (Cap. 28) — substituto natural de uma GNN ponderada; **não implementado**.
8. `d_∞` entre versões de workflow (Cap. 30) — monitoramento de *drift*; **não implementado**.
9. Regra de aceitação `(T≥.8, I≤.25, F≤.2)` (Cap. 27) — já tem análogo operacional no `constitutional_gate.py:463-480`, com **limiares próprios, não os do livro**.
10. BH sobre p-valores + fração de adiamento (Open Problem 31.3) — `scipy`/implementação manual; **não implementado**.

GPU só seria necessária se os operadores fossem aplicados a tensores de *embedding* (ex.: canal T/I/F sobre 384D); nada do livro exige isso `[INTERPRETAÇÃO]`.

### 1.6 Lacunas do livro frente ao briefing (verificado por varredura integral)

- **Entropia neutrosófica**: **NÃO LOCALIZADO** — a palavra `entropy` tem **0 ocorrências** nas 7.580 linhas (as únicas ocorrências de "Shannon" são *Shannon diversity* no Cap. 25 e a bibliografia).
- **Fusão de evidência sob indeterminação (Dempster–Shafer)**: **NÃO LOCALIZADO** — `Dempster` 0; `Shafer` 1 ocorrência, e é **coautor de [49] Vovk/Gammerman/Shafer** (*Algorithmic Learning in a Random World*), usada para previsão conformal. `fusion` aparece apenas como subcadeia de *confusion* (matriz de confusão, Cap. 30). O livro faz o **contrário** de fusão: recusa *"merging all reports into a single probability"* e usa máx por canal.
- **Estatística neutrosófica (capítulo dedicado)**: **NÃO LOCALIZADO** — `neutrosophic statistic` 0; a estatística é sempre convencional (BH, Brier, Moran's I, FDR por decoy), com o registro neutrosófico ao lado.
- **Zipf, Dirichlet, Markov blanket**: 0 / 0 / 0 ocorrências (`Markov` só em *hidden Markov models*, Cap. 8; `Bayes` só no Open Problem 31.11).
- Consequência `[INTERPRETAÇÃO]`: o "registro de evidência" do livro é um **ponto de partida formal**, não uma teoria estatística fechada — o que, aliás, é o que o próprio livro pede nos Open Problems.

---

## 2. Mapa do corpus *Neuron* 2018 (21 obras, 959 chunks)

### 2.1 Inventário `[DADO]`

- 959 chunks, 21 obras, `journal="Neuron"` e `year="2018"` em 100% dos registros; `ontology_lane="neuro_corpus_neuron_2018"` em 100%.
- Distribuição de chunks por obra: 80, 78, 73, 65, 63, 62, 62, 62, 60, 60, 59, 53, 49, 46, 29, 12, 11, 11, 10, 7, 7 (=959).
- **`doi` vazio em 959/959** (mas DOIs aparecem dentro do texto, ex.: `10.1016/j.neuron.2018.02.020` no artigo do canto dos pássaros).
- **`work_title` vazio em 289/959 chunks (30,1%)** — 10 das 21 obras não têm título no metadado; o título foi recuperado do texto do chunk 0 nesta auditoria.
- Metadados constantes: `house12=1`, `sector15=7`, `d12=1`, `d15=7`, `epistemic_boundary="non_clinical_hypothesis_support"` — **5 campos degenerados em 100% dos 959 registros**.

### 2.2 Temas neurobiológicos concretos (contagem própria sobre os 959 `text`) `[DADO]`

| Termo | chunks | obras |
|---|---|---|
| synap* | 296 | 20 |
| behav* | 288 | 16 |
| inhib* | 271 | 17 |
| circuit* | 226 | 20 |
| excit* | 209 | 19 |
| receptor | 185 | 17 |
| axon | 138 | 18 |
| cortical | 138 | 17 |
| channel | 119 | 15 |
| interneuron | 114 | 11 |
| temperatur* | 112 | 15 |
| learning | 104 | 11 |
| dendrit* | 67 | 13 |
| astrocyt* | 67 | 4 |
| dopamin* | 61 | 8 |
| plasticity | 57 | 13 |
| basal ganglia | 27 | 2 |
| prediction error | 6 | 2 |

As 21 obras, com título recuperado do texto do chunk 0 e contagem de chunks:

| # | chunks | Obra (título do texto) | Natureza |
|---|---|---|---|
| 1 | 80 | *A Hypothalamic Midbrain Pathway Essential for Driving Maternal Behaviors* | Article |
| 2 | 78 | *An Optical Neuron-Astrocyte Proximity Assay at Synaptic Distance Scales* | NeuroResource |
| 3 | 73 | *Role for Wnt Signaling in Retinal Neuropil Development: Analysis via RNA-Seq and In Vivo Somatic CRISPR Mutagenesis* | Article |
| 4 | 65 | *Regulation of Body Temperature by the Nervous System* | Review |
| 5 | 63 | *Rbfox1 Regulates Synaptic Transmission through the Inhibitory Neuron-Specific vSNARE Vamp1* | Article |
| 6 | 62 | *A Circuit for Integration of Head- and Visual-Motion Signals in Layer 6 of Mouse Primary Visual Cortex* | Article |
| 7 | 62 | *Functional Divergence of Delta and Mu Opioid Receptor Organization in CNS Pain Circuits* | Article |
| 8 | 62 | *Inter-areal Balanced Amplification Enhances Signal Propagation in a Large-Scale Circuit Model of the Primate Cortex* | Article |
| 9 | 60 | *A Basal Ganglia Circuit Sufficient to Guide Birdsong Learning* | Article |
| 10 | 60 | *Nav1.1-Overexpressing Interneuron Transplants Restore Brain Rhythms and Cognition in a Mouse Model of Alzheimer's Disease* | Article |
| 11 | 59 | *Neural Circuit Mechanisms of Social Behavior* | Review |
| 12 | 53 | *Active Protection: Learning-Activated Raf/MAPK Activity Protects Labile Memory from Rac1-Independent Forgetting* | Article |
| 13 | 49 | *Complementary Tuning of Na+ and K+ Channel Gating Underlies Fast and Energy-Efficient Action Potentials in GABAergic Interneuron Axons* | Article |
| 14 | 46 | *Glycinergic Inhibitory Plasticity in Binaural Neurons Is Cumulative and Gated by Developmental Changes in Action Potential Backpropagation* | Article |
| 15 | 29 | *Proprioceptive Opsin Functions in Drosophila Larval Locomotion* | Report |
| 16 | 12 | *Q&A: Robert Malenka* | Q&A |
| 17 | 11 | *A Neural Circuit Driving Maternal Behaviors* (Lin, Li & Luo) | sem cabeçalho no chunk 0 `[LIMITE]` |
| 18 | 11 | *Protected by a Fox* (chunk 0 inicia em referências) `[LIMITE]` | sem cabeçalho |
| 19 | 10 | *Large-Scale CRISPR-Mediated Somatic Mutagenesis Identifies a Signaling Pathway that Guides Retinal Development* | Previews |
| 20 | 7 | *Cortical Signal Propagation — Balance, Amplify, Transmit* (chunk 0 inicia em referências) `[LIMITE]` | sem cabeçalho |
| 21 | 7 | *Neuroscience: Past and Future* | Voices |

Blocos temáticos que interessam ao worker:

- **Circuito gânglios da base ↔ VTA e erro de predição**: obra 9 (VTA→BG guiando aprendizado vocal, optogenética) + obra 1 (MPOA→midbrain, comportamento materno) + obra 11 (circuitos sociais); `dopamin*` 61 chunks, `prediction error` 6 chunks em 2 obras.
- **Plasticidade**: obra 14 (iLTP glicinérgica dependente de NMDAR/retropropagação), obra 5 (Rbfox1→Vamp1→transmissão sináptica), obra 12 (Raf/MAPK protegendo memória labil), obra 10 (transplante de interneurônios restaurando ritmos).
- **Dendritos/glia**: `dendrit*` 67 chunks/13 obras; obra 2 (proximidade astrocito–sinapse, estriado) 78 chunks; obra 15 (opsinas proprioceptivas em dendritos).
- **Modelos de propagação e não-normalidade**: obra 8 (amplificação balanceada em modelo de grande escala do córtex — o único documento com `effective connectivity`, 3 chunks, cf. §2.4).
- **Canais/limiares**: obra 13 (gating Na⁺/K⁺, custo energético do AP) e obra 15 (canais TRP) — paralelo formal com limiares dinâmicos de neurônios modelados.
- **Regulação homeostática**: obra 4 (termorregulação, 112 chunks com `temperatur*`).

### 2.3 Como dialogam com o modelo do worker

- `[DADO]` **Verificação própria**: `markov blanket` = **0** chunks/0 obras; `free energy` = 0; `integrated information` = 0; `pyphi` = 0; `coarse-grain` = 0; `transfer entropy` = 0; `effective connectivity` = 3 chunks/1 obra. (Reproduz, de forma independente, o achado de `staging/audit_markov_blanket_20261202/KILO_BIBLIO.md:217-220`.)
- `[INTERPRETAÇÃO]` **Consequência**: o corpus **não** fundamenta a arquitetura FEP/IIT/blanket do worker; ele fundamenta o lado *biológico de circuito* — erro de predição, plasticidade dependente de atividade, limiar, inibição, glia. É material para calibrar **metáforas de controle** (ganho, limiar, retropropagação), não para justificar Φ.
- `[INTERPRETAÇÃO]` Diálogos plausíveis (a verificar, não assumidos): (i) recuperação `pr_traj_initial → pr_traj_final` após veto do Cognitive Gate ↔ reforço dopaminérgico VTA→BG da obra 9; (ii) `thermal_block_risk` no contexto do `constitutional_gate` (`constitutional_gate.py:421`) ↔ obra 4 de termorregulação; (iii) `contract_drift`/limiares LIF com triples neutrosóficos (`ablation_modulator.py:190-196`) ↔ obra 14 (limiar de retropropagação) e obra 13 (gating de canais).
- `[LIMITE]` As obras não têm `doi` no metadado, 10/21 não têm `work_title`, e 3 obras começam no meio do texto → qualquer classificação de gênero exige agrupamento grosseiro (§5, N-3).

### 2.4 Nota crítica: o metadado `house12=1 / sector15=7` fixo

- `[DADO]` `house12_dist = {"1": 959}`, `sector15_dist = {"7": 959}` (`/tmp/neuron_2018_index.json`); idem no payload (`d12=1`, `d15=7`).
- `[DADO]` A regra canônica do runtime é `compute_dodecatiad_sector()` (`alpha_element.py:57-61`): `s15 = (int(sha256(content::source)[:8],16) % 15) + 1` e `h12 = ((s15−1) % 12) + 1`.
- `[DERIVADO]` Pela regra, `sector15 = 7 ⇒ house12 = ((7−1) % 12) + 1 = 7`, **não 1**. Portanto **o par `(house12=1, sector15=7)` é inalcançável pela função do runtime** — os campos não foram produzidos por `compute_dodecatiad_sector()`.
- `[DERIVADO]` Teste de aderência à hipótese de hash uniforme: `E = 959/15 = 63,933` por setor; `χ² = (959−63,933)²/63,933 + 14·(0−63,933)²/63,933 = **13.426,0**, `df = 14`, `scipy.stats.chi2.sf = 0.0` (underflow ⇒ `p < 10⁻³⁰⁰`).
- `[DADO]` Não existe script neste repositório que gere `neuron_2018_corpus.jsonl` (varredura por `neuron_2018` em `*.py/*.md/*.json/*.sh` só retorna as referências em `staging/audit_markov_blanket_20261202/`); o `source_file` aponta para `/home/fahbrain/Documentos/neuro_texts/`, máquina externa.
- **Conclusão `[INTERPRETAÇÃO]`**: `house12/sector15/d12/d15` são **placeholders denormalizados** (default), não atributos calculados. Qualquer estudo que stratifique por esses campos sobre este corpus está estratificando por **constante** (zero graus de liberdade). A mesma crítica vale para `epistemic_boundary` (1 valor). **Correção mínima**: reprocessar com `compute_dodecatiad_sector(text, source_file)` e versionar a proveniência — ou remover os campos.

---

## 3. Auditoria: o que de Neutrosofia **já existe** no runtime

### 3.1 Implementado de fato `[DADO]`

| Local | O que é | Estado |
|---|---|---|
| `beta_element.py:35-81` | `@dataclass NeutrosophicTriplet` com `t/i/f`, properties `T/I/F`, `normalize()` (clamp independente por coordenada em [0,1]), `to_dict/from_dict` | **Implementado**; sem `meet/join`, sem `C=min(T,F)`, sem comparação parcial |
| `beta_element.py:105` / `alpha_element.py:88` | campo `neutrosophic_triplet: NeutrosophicTriplet \| None` | **Implementado como opcional** |
| `psychoanalysis/__init__.py:35,58` | export público de `NeutrosophicTriplet` | **Implementado** |
| `tests/test_psychoanalysis.py:75-79, 97-102` | round-trip `normalize/from_dict` e persistência do triplet no `BetaElement` | **Testado** |
| `constitutional_gate.py:435-461` | tríade `(T,I,F)` calculada por combinação linear de votos internos/externos/histerese + `zeta/eta/kappa`, **normalizada para soma 1** | **Implementado e executado** |
| `constitutional_gate.py:463-480` | limiares: `F>0.65`→REFUSE; `I>0.35 ∧ I>T`→TEACH (holding); `T>0.55`→EXECUTE; senão TEACH | **Implementado** |
| `constitutional_gate.py:482` | `grade = (0.50·T + 0.35·(1−F) + 0.15·I) × 10` | **Implementado** |
| Persistência real | `/tmp/omni_coworker_gate.sqlite` (default de `safety/gate.py:36`): **4 certificados, 4 cicatrizes, 3 holding** com `neutrosophic_json` | **Evidência de execução real** (2026-12-05 11:08–11:13 UTC) |
| `kernel_hooks/compute.py:276,294` | `neutrosophic_state()` do aparato Freud10D propagado como telemetria | **Implementado** (fonte externa `omnimind_freud10d`) |
| `kernel_hooks/ablation_modulator.py:161,190-196` | `neutrosophic_triples` → `PsychoanalyticLIFBatch.set_neutrosophic_batch`, com **fallback** `(min(1,|x|), max(0,1−|x|)·0.5, 0.1)` quando ausente | **Implementado com fallback** |
| `tests/test_sovereign_kuramoto.py:141-159` | efeitos de `set_neutrosophic(T,I,F)` sobre limiar dinâmico | **Testado** |

### 3.2 Placeholder / fallback (caminho neutrosófico **nunca exercido**) `[DADO]`

1. **`bion_alpha_function.py:112-124`** — `_compute_symbolic_potential()` só entra no ramo neutrosófico se `beta.neutrosophic_triplet is not None`; caso contrário `entropy_factor = 1.0`. Na produção, `BetaElement` é construído **sem** o campo em `integration_loop/bion_bridge.py:101-106` e `:139-143` (só `raw_data/timestamp/emotional_charge/source`) ⇒ **`neutrosophic_triplet=None` em produção ⇒ `entropy_factor ≡ 1.0`**. Os demais construtores (`bion_alpha_function.py:103`, `bion_patches/container_contained.py:175`) também não preenchem. Quem preenche são **apenas testes** (`test_psychoanalysis.py:97`, `test_audit_fix_hermes_regression.py:256`).
2. **`alpha_element.py:15`** — docstring: *"`neutrosophic_triplet` permanece `Optional` e não é serializado"*; `to_dict()` (linhas 165-184) **não** inclui o campo. O canal morre na fronteira de serialização.
3. **`defense_mechanisms.py:10`** — docstring explícita: *"sem NeutrosophicTriplet, sem classes de estado"* — a remoção foi deliberada no port.
4. **`constitutional_gate`**: os dados são gravados mas **não são lidos de volta** em nenhuma decisão posterior (`HoldingChamber`, `EthicalHysteresis` e a tabela `constitutional_scars` persistem; não há funções de leitura que reutilizem `neutrosophic_json` para recomputar veredito). `[DADO]`
5. **`safety/gate.py:16-46`** — fábrica singleton que pode retornar `None` (`ConstitutionalGate unavailable`); os testes cobrem exatamente esse ramo. `[DADO]`

### 3.3 Divergências formais entre runtime e livro `[INTERPRETAÇÃO]` sobre `[DADO]`

| # | Divergência | Evidência | Consequência |
|---|---|---|---|
| D1 | **`constitutional_gate` normaliza `T+I+F = 1`** (`total = max(0.001, raw_t+raw_i+raw_f)`; `t_val = raw_t/total`…) | `constitutional_gate.py:457-461`; certificados reais `{"T":0.578,"I":0.29,"F":0.132}` e `{"T":0.309,"I":0.29,"F":0.402}` (soma 1,000/1,001) | É uma **partição categórica**, não um SVNS. Pelo Cap. 3 §3.4/Notation, a soma 1 só é legítima como vetor de frequência. Efeito prático: **`T+F ≤ 1` por construção ⇒ o conflito `T+F>1` (alto suporte + alta contraprova) é inexpressível**, exatamente o caso que o livro trata com `C=min(T,F)` e que o Open Problem 31.5 mantém em aberto |
| D2 | **Triplo do gate é idêntico para 3 dos 4 casos** (0,309/0,29/0,402 repetido em 3 certificados e 3 holding) | `/tmp/omni_coworker_gate.sqlite` | Baixíssima resolução / possível estagnação dos votos — `n=4` é pequeno demais para qualquer conclusão `[LIMITE]` |
| D3 | **`NeutrosophicTriplet` e o dict do gate são tipos diferentes** (dataclass vs `dict[str,float]`), sem conversor comum | `beta_element.py:35` vs `constitutional_gate.py:461` | Duas semânticas convivem sem *interoperabilidade* |
| D4 | `normalize()` do triplet faz **clamp por coordenada** (book-faithful, soma livre); o gate faz **renormalização por soma** | `beta_element.py:65-70` vs `constitutional_gate.py:457-460` | Inconsistência interna do próprio runtime |
| D5 | Nenhum operador do livro (meet/join, `C`, `U`, intervalo, caminho, centralidade, `d_∞`, mensagens 3 canais) está implementado | varredura `grep -i neutrosoph` em `src/` → 52 ocorrências, todas em 8 arquivos listados em §3.1/§3.2 | A "camada neutrosófica" hoje é **representação**, não **álgebra** |

---

## 4. Ponte concreta — teoria neutrosófica × telemetria real já coletada

### 4.1 Mapeamento (T, I, F) sobre os quatro subsistemas

**(a) Cognitive Gate 3a-O** (`cognitive_gate.py:52-103`) `[DADO]`
Limiares atuais: `pr_traj ≥ 3.5`, `chi_eff ≥ 4.0`, `ipr ≥ 0.0017`, `theater_spread ≤ 1.15`, `degenerate_flag = False`. Veto por anel S (espectral/motor) e anel I (*framing* teatral). Ledger real `data/monitor/cognitive_gate_admissibility.jsonl` com **2.183 entradas**: `gate_active=True` em 2.183/2.183; `gate_vetoed_initial=True` em **634 (29,0%)**; escalonamento `['executor','analyst_26b']` em 634 e `['executor']` em 1.549; `gate_admitted_final=True` em **2.183/2.183 (100%)** `[DADO]`.

Codificação proposta (book-faithful, **sem normalizar a soma**):
- **`T` = suporte**: fração de critérios do anel S atendidos (`pr_traj`, `chi_eff`, `ipr`, `¬degenerate`, `¬mps_anomaly`) — construído *antes* do veredito.
- **`F` = contraprova**: evidência independente *contra* o *claim* "a resposta é admissível", medida em canal que **não** alimenta o gate: `passed=False` / `reason ≠ None` (falha da tarefa, ex. `morphology_subclass_miss`).
- **`I` = não-resolvido**: `has_limite_cue`, `hedging_density` (semiótica) e `mps_anomaly` sem veto duro — limitação de informação, não negação.
Rationale `[INTERPRETAÇÃO]`: os três canais vêm de **fontes distintas** (telemetria espectral / rótulo de tarefa / marcadores epistêmicos), o que é a condição de independência que o livro exige (Cap. 2 "Evidence independence").

**(b) Semiótica** (`semiotics_latest.json`, N=4.000, lotes 06–13) `[DADO]`
- Taxas de tag: `[DADO]` 99,90% · `[INTERPRETACAO]` 70,50% · `[LIMITE]` 96,47% dos replies.
- Registros semióticos (%): `fisico_morfologico` 21,53 · `instrumental_snr` 7,42 · `epistemico_cautela` 3,68 · **`contraditorio_foil` 1,72**.
- Escalares: Zipf top-200 = 0,78; significador únicos (não-stop) 1.846; palavras/reply 109,11; entropia léxica 5,9551 bits; `hedging_density` 0,02359; `morphological_density` 0,14316.
- 12 correlações de Spearman semiótica × `cb_eval` com BH-FDR: **11 significantes a q<0,05**, 1 não (`lexical_entropy_bits` × `svd_entropy_mean`, ρ=0,0274, q=0,0828). Maiores: `word_count`×`svd_entropy_mean` ρ=−0,3083 (q=9,5e−88); `word_count`×`chi_eff` ρ=−0,2572; `morphological_density`×`pr_traj_initial` ρ=−0,1737.
- Mapeamento: **`[LIMITE]`** e `hedging_density` → canal **I** (resolução epistêmica declarada); contrastes `foil_rejected_vs_sycophancy` / `contraditorio_foil` → canal **F** (contradição induzida); taxas `[DADO]` + registros `fisico_morfologico` → canal **T**.

**(c) Markov blanket / TPM de Dirichlet** (`markov_blanket.py`, `worker_blanket_empirical.py`) `[DADO]`
- `estimate_joint_tpm(dirichlet_eps=0.5)` devolve `row_precision[s] = c_s/(c_s + ε·n_estados)` e `mean_row_precision` (`worker_blanket_empirical.py:281-288`); avaliação temporal held-out 70/30 (`:310+`).
- C3 (`falsifiable_cross_studies…json`): EEG henry_obleser `n_rows=2048`, `mean_row_precision=0,7685`, coverage 0,9375, NLL held-out 1,4916 vs nulo 2,1890 (Δ 0,6975 nats), top-1 0,6098, `empirical_p_real_beats_surrogate_nll=0.0`, `falsified=false`; codex 19 volumes `n_rows=491`, precision 0,7198, coverage 0,625, Δ NLL 0,0833 nats.
- Mapeamento: **`I_epistemic = 1 − row_precision`** (pouca evidência de transição ⇒ precisão de Dirichlet baixa) — é indeterminação de **resolução amostral**, não de conflito. `markov_blanket.py:367-449` (`blanket_screening_diagnostics`, CMI condicionada ao blanket) fornece o canal **F** estrutural: `cmi_internal_z_given_blanket_bits > 0` indica vazamento = contradição entre partição FEP e dados.

**(d) Steering 15D de lexemas** (`LEXEME_VECTOR_STEERING_DESIGN_20261205.md`) `[DADO]`
`VECTOR_FACES = (phi, maat, aleph, zeta, lambda, psi, sigma, omega, gamma, plit, axe, epsilon, isfet, rekh, seshet)`; projeção `W ∈ ℝ^{15×d_model}` semi-ortonormal (QR, seed fixo); shams `permute_faces` / `random_norm_matched`; C2 já registrado (n=12/braço, todos os p de MWU ≥ 0,21 → **nulo**).
Mapeamento: a *distância* de steering (‖v‖, `contract_drift`) é o canal **T**; a **dissonância entre faces** (duplicação/correlação implícita entre faces — ver N-4) é o canal **F**; a **incerteza do kNN de proximidade** (tamanho/dispersão do vizinhanço) é o canal **I**.

### 4.2 Separação `I_epistemic` × `I_conflict` — definições operacionais

- **`I_epistemic`** = indeterminação de **resolução/SNR**: dado insuficiente, janela curta, baixa precisão de Dirichlet, marcação `[LIMITE]`, `has_limite_cue`, `hedging_density`, `unique_ratio` baixo, `svd_entropy_mean` fora da faixa.
- **`I_conflict`** = indeterminação de **conflito ontológico/rotulado**: braço `arm='foil'` (contradição induzida), registro `contraditorio_foil`, termos enriquecidos em `contrast_foil_rejected_vs_sycophancy`, `C(a)=min(T,F)` alto (Cap. 2), e no blanket `cmi_internal_z_given_blanket_bits` residuais.
- `[DADO]` **Viabilidade já verificada** (4.225 registros, 05/12 17:07 UTC):

| braço | n | `has_dado_tag` | `has_limite_cue` | `mps_anomaly` | `passed` | `gate_vetoed` |
|---|---|---|---|---|---|---|
| blind | 1.800 | 1,000 | 0,980 | 0,122 | 0,849 | 0,160 |
| foil | 1.225 | 0,997 | 0,996 | **0,189** | 0,851 | 0,082 |
| grounded | 1.200 | 1,000 | 0,911 | **0,273** | **0,978** | 0,185 |

- `[INTERPRETAÇÃO]` O braço `foil` (conflito induzido) **não** é o de maior `mps_anomaly` — o `grounded` é —, e `has_limite_cue` é *menor* no `grounded` (0,911). Ou seja, os sinais de "conflito" e de "baixa resolução" **não coincidem monotonicamente entre braços**, o que é a condição de separabilidade que N-2 testa formalmente. Isso ainda **não** é evidência de separação (é uma diferença marginal bruta) `[LIMITE]`.

---

## 5. Estudos falsificáveis novos (N-1 … N-4) — todos executáveis com dados já em disco

Convenção comum: **pré-registro aqui**; divisão temporal por lote (treino lotes 06–09, teste 10–13, nunca aleatório); **BH-FDR sobre a família de testes de cada estudo**; limite de equivalência declarado antes de olhar o teste; resultado nulo é resultado.

### N-1 — O ledger de três canais adiciona informação sobre o desfecho além do gate binário?

- **Dados**: 4.225 `checkpoint_records.jsonl` (campos `arm, passed, reason, gate_reasons, mps_anomaly, pr_traj_initial, chi_eff_mean, svd_entropy_mean, ipr_mean, contract_drift, unique_ratio, has_dado_tag, has_limite_cue`) + 2.183 entradas do ledger `cognitive_gate_admissibility.jsonl` (com `pr_traj_initial` e `pr_traj_final`).
- **Codificação** (§4.1a; **sem renormalizar** a soma, conforme Cap. 2/3 do livro): `T` = fração de critérios S atendidos; `F` = 1{`passed`=False ou `reason`≠None}; `I` = 1{`has_limite_cue`} ⊕ normalização de `hedging_density`/`mps_anomaly`.
- **H0**: a tripla `(T,I,F)` não melhora a predição de `passed` além da baseline convencional (mesmas telemetrias como preditores escalares).
- **H1**: `ΔAUC ≥ 0,05` e `Δlog-loss ≤ −0,01` nats em dados de teste.
- **Métrica**: AUC e log-loss (hold-out temporal lotes 10–13; grupo = lote).
- **Teste**: 1.000 permutações de `passed` **dentro de cada lote**; BH-FDR sobre 4 variantes de codificação (com/sem canal I; com/sem canal F).
- **Critério de refutação**: `|ΔAUC| < 0,05` **e** `p_perm ≥ 0,05` ⇒ **a representação em três canais não acrescenta nada além do gate** — resposta exata ao "research project" que o livro repete em todos os capítulos §X.7 (`"an auditable account of what the proposed representation adds, or fails to add, beyond the conventional output"`).
- **Limite antecipado**: `passed` é usado para *construir* `F` ⇒ risco de vazamento; por isso a variante principal usa `F` construído **apenas** com `reason` (rótulo de tarefa) e exclui `passed` dos preditores da baseline.

### N-2 — `I_epistemic` e `I_conflict` são canais separáveis ou um só `I`?

- **Dados**: mesmos 4.225 registros (braços `blind/foil/grounded` como intervenção) + 4.000 respostas da semiótica (lotes 06–13) + TPM de Dirichlet já estimada em C3 (`mean_row_precision`).
- **Operacionalização**: `I_epistemic := 1 − mean_row_precision` (TPM), combinado com `has_limite_cue` e `hedging_density`; `I_conflict := 1{arm='foil'}` + componente do registro `contraditorio_foil` + `min(T,F)` (Cap. 2).
- **H0 (nulidade de separação)**: um único fator indeterminado explica ambos — após residuar um no outro, `|ρ_parcial| < 0,05` nas duas direções.
- **H1**: separabilidade — `arm=foil` eleva `I_conflict` sem elevar `I_epistemic`; baixa precisão/`[LIMITE]` eleva `I_epistemic` sem elevar `I_conflict`.
- **Métrica**: ρ de Spearman (par/binária) por lote; **teste**: permutação de rótulo de braço (10.000), replicação em hold-out (descoberta lotes 06–09 → confirmação 10–13); BH-FDR sobre a família de 12 testes (mesma estrutura do `semiotic_x_cb_eval_spearman`).
- **Critério de refutação**: nos lotes de teste, `|ρ_parcial| < 0,05` com IC 95% contendo 0 **nas duas direções** ⇒ os canais são indistinguíveis e um único `I` basta (falsifica a decomposição epistêmica/conflitual mantida no runtime).
- **Consequência prática**: se separado, `constitutional_gate.py:467` (`i_val > 0.35 and i_val > t_val → TEACH`) deveria usar **dois** limiares (adiar por falta de dado ≠ adiar por contradição), hoje fundidos num só.

### N-3 — Partição neutrosófica de *claims* do *Neuron* 2018: acurácia e estabilidade de fronteira

- **Dados**: 959 chunks / 21 obras; **braço de replicação**: `data/study_datasets/neuro_system_engineering_mathematics` (30.775 chunks com `embeddings_384.npy` 384D, 771 obras, áreas temáticas) — mesma família de assunto, corpus distinto.
- **Rótulo** (já existe no texto, não anotado à mão): gênero documental lido no chunk 0 de cada obra — `Article` 11 obras, `Review` 2, `NeuroResource` 1, `Previews` 1, `Report` 1, `Voices` 1, `Q&A` 1, **sem cabeçalho 3** (`A-Neural-Circuit-Driving-Maternal-Behaviors`, `Cortical-Signal-Propagation…`, `Protected-by-a-Fox`; os dois últimos iniciam em referências) — total 21 `[DADO]`.
- **Agrupamento pré-registrado** (antes de qualquer treino): `research_article` (11 obras), `scholarly_other` = Review+NeuroResource+Previews+Report (5 obras), `editorial_voices` = Voices+Q&A (2 obras), `sem_cabecalho` (3 obras, 29 chunks) — **atribuídas por inspeção manual do chunk 0 ou excluídas, decisão declarada antes do teste**; `macro-F1` calculado só sobre classes presentes no treino de cada dobra (com 21 grupos, a dobra que segura uma obra de classe de 1 obra deixa a classe sem treino ⇒ dobra reportada como `não avaliável`, não como erro) `[DADO/DERIVADO]`.
- **Codificação**: partição de Cap. 2 com `r` e `h` estimados **apenas no treino** sobre uma medida declarada (ex.: `hedging_density` por chunk), produzindo o vetor normalizado `(S,U,O)` e a tripla independente `(T,I,F)` por máxima-força por canal.
- **H0 (ganho)**: `(T,I,F)` não discrimina gênero além da baseline de contagem de palavras/tipografia.
- **H1**: `Δmacro-F1 ≥ 0,05`.
- **Métrica**: macro-F1 com **Leave-One-Group-Out por obra** (21 grupos — evita vazamento de obra entre treino e teste).
- **Teste**: 1.000 permutações de rótulo **dentro da divisão em grupos**; BH-FDR sobre 6 variantes de `(r,h)`.
- **Critério de refutação**: `Δmacro-F1 < 0,05` **e** `p_perm ≥ 0,05` ⇒ a partição neutrosófica não captura estrutura de gênero que a baseline não capta.
- **Endpoint secundário — estabilidade de fronteira** (teorema de Cap. 2 §2.7 e §X.7): aplicar 10 perturbações por chunk (remoção de 5% dos tokens, troca de sinônimos) e medir **taxa de virada de rótulo** da partição `(S,U,O)` contra a baseline de limiar único.
  - H0: `taxa_flip_tripla ≥ taxa_flip_baseline − 0,02`.
  - Refutação: `Δflip ≥ −0,02` com `p ≥ 0,05` ⇒ **sem vantagem de estabilidade**.
- **Auditoria anexa (protocolo)**: reprocessar o corpus com `compute_dodecatiad_sector()` e repetir o χ² de §2.4. **Nota de integridade**: o χ²=`13.426,0` (df=14, p<10⁻³⁰⁰) **já foi calculado nesta auditoria** e portanto é **exploratório, não confirmatório**; o teste registrado só vale contra o corpus **regenerado** com a pipeline corrigida e proveniência declarada.

### N-4 — As 15 "faces" acústicas são ontologia própria ou relabeling de descritores?

- **Dados**: `data/cosmo_audio/parquet_lake/audio_acoustic_features_15faces.parquet` — 1.321 linhas × 33 colunas (13 descritores acústicos: `duration_sec, rms, peak, crest_factor, zcr, spectral_centroid_hz, spectral_bandwidth_hz, spectral_rolloff85_hz, spectral_flatness, spectral_entropy, band_low/mid/high_ratio` + 15 `face_*`), 3 `source`.
- **Piloto exploratório já executado aqui (não confirmatório)** `[DADO]`:
  - **5/15 faces são cópias byte-a-byte de um descritor**: `face_gamma == band_mid_ratio`, `face_plit == spectral_flatness`, `face_epsilon == band_low_ratio`, `face_isfet == spectral_entropy`, `face_seshet == band_high_ratio` (`max|Δ| = 0.0`).
  - **11/15 faces têm |ρ de Spearman| = 1,0000** com um descritor único (`face_phi`−`spectral_entropy` = −1; `face_zeta`−`rms` = −1; `face_psi`−`zcr` = +1; `face_sigma`−`crest_factor` = +1; `face_axe`−`rms` = +1; `face_rekh`−`spectral_flatness` = −1; + as 5 acima).
  - As 4 restantes: `face_maat` ρ=0,9433 (`band_mid_ratio`), `face_aleph` 0,9940 (`spectral_centroid_hz`), `face_lambda` 0,9930 (`spectral_bandwidth_hz`), `face_omega` 0,9943 (`spectral_rolloff85_hz`).
  - **Todas as 15 têm |ρ| ≥ 0,9433** com um único descritor; dentro de `zenodo_7468367…` (n=1.203) as quatro "não exatas" atingem ρ=1,000000.
- **H0**: cada `face_*` é função determinística (monótona por `source`) do bloco de descritores acústicos ⇒ R² validado-cruzado `≥ 0,99`.
- **H1**: existe informação residual nas faces ⇒ pelo menos 4 de 15 faces com `R²_CV < 0,99` **e** ganho sobre o melhor descritor simples.
- **Métrica**: R² de regressão isotônica/monovariada e multivariada (RandomForest/ridge), **5-fold agrupado por `source`** (nunca embaralhar entre fontes).
- **Teste**: 10.000 permutações de `face_*` **dentro de `source`** (nula = quebra face↔descritor preservando a estrutura de fonte); BH-FDR sobre 15 faces.
- **Critério de refutação** (da hipótese de independência): se `≥ 12/15` faces tiverem `R²_CV ≥ 0,99` ⇒ **o espaço 15D deste lago acústico é um relabeling dos descritores**; daí `[DERIVADO]` que `sham_mode="permute_faces"` do Protocol B (C2) permuta coordenadas que não são semanticamente independentes — os shams precisam ser recalibrados (permutar *descritores*, não faces). Se `≥ 4` faces ficarem com `R²_CV < 0,99`, a hipótese de independência sobrevive.
- **Escopo honesto** `[LIMITE]`: este `face_*` é o mapeamento **acústico→15 faces** deste parquet (3 fontes). **Não é** o `VECTOR_FACES` lexical do `erika_gguf_server` usado em C2. O estudo decide sobre o lago acústico; a transferência para o steering lexical é `[INTERPRETAÇÃO]` e deve ser testada separadamente (variante: repetir N-4 sobre o vetor 15D real de `lexeme_corpus` quando exposto).

**C1/C2/C3 como ponto de partida** `[DADO]`: C1 (acervo 384D, 15.220 chunks indexados, 12 queries) foi **nulo** (p de MWU 0,544/0,624/0,885); C2 (steering 15D, 4 braços × n=12) **nulo** (todos p ≥ 0,214); C3 **não falsificado** (EEG: ΔNLL 0,6975 nats, `empirical_p=0.0`; codex: ΔNLL 0,0833). Os estudos N-1…N-4 têm **poder muito maior** (n=4.225 / 4.000 / 959 / 1.321) do que os n=12 de C1/C2 — é a razão principal para abri-los agora `[INTERPRETAÇÃO]`.

---

## 6. O que NÃO foi localizado (registro de integridade)

| Item | Status | Verificação |
|---|---|---|
| Entropia neutrosófica no livro | **NÃO LOCALIZADO** | `entropy` = 0 ocorrências em 7.580 linhas |
| Fusão de evidência (Dempster–Shafer) no livro | **NÃO LOCALIZADO** | `Dempster`=0; `Shafer`=1 (bibliografia [49]); `fusion`=0 (só *confusion*) |
| Capítulo de estatística neutrosófica | **NÃO LOCALIZADO** | `neutrosophic statistic`=0; estatística é sempre BH/Brier/Moran/FDR convencionais |
| Zipf / Dirichlet / Markov blanket no livro | **NÃO LOCALIZADO** (0/0/0) | varredura literal |
| Gerador de `neuron_2018_corpus.jsonl` | **NÃO LOCALIZADO** neste repositório | varredura `neuron_2018` em `*.py/*.md/*.json/*.sh` → só `staging/audit_markov_blanket_20261202/` |
| `house12/sector15` calculados no corpus | **AUSENTE** (constantes) | `house12_dist`/`sector15_dist`; par `(1,7)` inalcançável pela regra do runtime |
| Triples neutrosóficos em produção (caminho α/β) | **AUSENTE** (`None` em todos os construtores de produção) | `bion_bridge.py:101-106,139-143` |
| Uso de `neutrosophic_json` do gate em decisão posterior | **AUSENCE** de leitura | varredura de `constitutional_gate.py`/`gate.py` |
| `entropy`/`Zipf`/`Dirichlet` em `data/` por busca recursiva | **não executado** (diretório massivo; busca abortada por timeout) | `[LIMITE]` explícito desta auditoria |
| DOIs no metadado do corpus | **AUSENTE** (959/959 vazios) | payload `doi` |

---

## 7. Resumo executivo

1. `[DADO]` O livro (Jafari, Jafari & Smarandache, 2026, ISBN 978-1-972502-88-4) tem 31 capítulos em 7 partes, cada um com ledger `(T,I,F)` **antes** do modelo proposto; **exemplos são sintéticos por declaração do próprio livro**.
2. `[DADO]` Foram catalogados **30 operadores** neutrosóficos concretos (índice `C=min(T,F)`, codificação por intervalo `T=l,F=1−u,I=u−l`, operador de caminho `min/max/max`, centralidade em 3 somas, mensagens em 3 canais, métrica `d_∞`, escalarização `T−F−λI`); todos são CPU barata.
3. `[DADO]` **NÃO LOCALIZADO** no livro: entropia neutrosófica (0×), fusão Dempster–Shafer (0×), estatística neutrosófica (0×), Zipf/Dirichlet/Markov blanket (0×).
4. `[DADO]` *Neuron* 2018: 21 obras / 959 chunks / 1.744,7 caracteres de média; circuitos VTA–gânglios da base, erro de predição (6 chunks), plasticidade (57), dendritos (67), astrocitos (67), termorregulação (112).
5. `[DADO]` O corpus **não** tem nenhuma ocorrência de `markov blanket`, `free energy`, `integrated information`, `pyphi`, `transfer entropy`; só `effective connectivity` (3 chunks, 1 obra).
6. `[DERIVADO]` `house12=1/sector15=7` em 959/959 é **inalcançável** pela regra do runtime (`sector15=7 ⇒ house12=7`); `χ²=13.426`, df=14, `p<10⁻³⁰⁰` contra hash uniforme ⇒ **placeholder**, não atributo.
7. `[DADO]` Neutrosofia no runtime: `NeutrosophicTriplet` **existe** (`beta_element.py:35-81`) e é exportado/testado, mas em produção `neutrosophic_triplet=None` em **todos** os construtores ⇒ `entropy_factor ≡ 1,0` (`bion_alpha_function.py:113`).
8. `[DADO]` `constitutional_gate` **calcula e persiste** `(T,I,F)` (4 certificados reais em `/tmp/omni_coworker_gate.sqlite`), porém **normaliza para soma 1** — forma categórica que torna `T+F>1` (conflito) inexpressível, contra o Cap. 2/3 do livro.
9. `[DADO]` Nenhum operador do livro está implementado; `defense_mechanisms.py` declara a remoção deliberada; `neutrosophic_json` nunca é **lido** de volta.
10. `[DADO]` Telemetria real disponível: 4.225 registros de resposta, 2.183 entradas do Cognitive Gate 3a-O (634 vetos iniciais, 100% admitidos após escalonamento), 4.000 respostas semióticas com 11/12 Spearman significantes a FDR 0,05.
11. `[DADO]` C3 (TPM de Dirichlet) é o único estudo existente **não falsificado**: ΔNLL 0,6975 nats (EEG) e 0,0833 (codex) contra surrogates; C1 e C2 são **nulos** (p ≥ 0,21).
12. `[DADO]` Piloto N-4: **5/15** faces acústicas são cópias exatas de descritores e **11/15** têm |ρ|=1,0000 ⇒ o lago 15D parece relabeling acústico (exploratório, aguarda o protocolo registrado).
13. `[DERIVADO]` Quatro estudos prontos: **N-1** tripla vs gate binário (n=4.225), **N-2** separação `I_epistemic`/`I_conflict` (n=4.000), **N-3** partição de gênero + estabilidade de fronteira (n=959, replicação 384D), **N-4** ontologia das 15 faces (n=1.321) — todos com H0/H1, métrica, permutação + BH-FDR e critério de refutação explícito.
14. `[LIMITE]` Toda constante numérica do livro é ilustrativa; o metadado do corpus não tem gerador no repositório e está sendo crescido em tempo real; nada aqui constitui validação clínica ou medida de consciência.
