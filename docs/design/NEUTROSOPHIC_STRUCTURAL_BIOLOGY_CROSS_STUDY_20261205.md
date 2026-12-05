# Estudo cruzado: *Neutrosophic Structural Biology* (2026) × Runtime omni_worker

- **Data (UTC)**: 2026-12-05
- **Escopo**: apuração somente-leitura sobre fontes locais; nenhum arquivo de `src/`, `tests/` ou `data/` foi alterado por esta auditoria. Único artefato escrito: este relatório.
- **Legenda epistêmica**: `[DADO]` = medido/verificado no arquivo citado; `[DERIVADO]` = calculado a partir de `[DADO]` com fórmula declarada; `[INTERPRETAÇÃO]` = leitura do auditor; `[LIMITE]` = restrição conhecida da evidência.
- **Regra de integridade**: nenhum número, fórmula ou citação foi inventado. O que não existe está registrado como **NÃO LOCALIZADO** (§2), com o método de verificação declarado.

---

## 0. Método — fontes efetivamente lidas

| # | Fonte | Dimensão verificada |
|---|---|---|
| S1 | `/tmp/neutrosophic_structural_biology_extracted.txt` | 386.820 bytes; **7.746 linhas** (`splitlines`; `wc -l` = 7.745 por ausência de newline final); **261 marcadores `--- PAGE`**; livro completo (Preface → Bibliography → Abstract) `[DADO]` |
| S2 | `/tmp/neutrosophic_bioinformatics_extracted.txt` (volume anterior) | 330.389 bytes; 7.581 linhas; 285 marcadores de página — usado só como linha de base do delta (§1.6) `[DADO]` |
| S3 | `docs/results/neutrosophic_studies_n1_n2_n3_n4_20261205.json` | 557 linhas; resultados N-1..N-4 `[DADO]` |
| S4 | `scripts/experiments/run_neutrosophic_studies_n1_n2_n3_n4.py` | 648 linhas; protocolo executado de fato (leitura integral de `run_n1`..`run_n4`) `[DADO]` |
| S5 | `git show c6b50a6` + `src/omni_coworker/psychoanalysis/beta_element.py` (217 l.) e `src/omni_coworker/safety/constitutional_gate.py` (539 l.) | diff SVNS `C=min(T,F)` e canais `I_epistemic`/`I_conflict` confirmados no estado atual de `master` `[DADO]` |
| S6 | `docs/audit/OW-AUD-015_unified_metastability_runtime.md` | 505 linhas; auditoria do pack de metaestabilidade (barreira rotacional supramolecular, HSP, zonas anti-literalidade) `[DADO]` |
| S7 | `docs/data/dashboard/semiotics_latest.json` | `n_replies_analyzed=4000`, lotes `batch_06..batch_13`, 12 pares `semiotic_x_cb_eval_spearman` `[DADO]` |
| S8 | `docs/design/LEXEME_VECTOR_STEERING_DESIGN_20261205.md` e `docs/design/DENDRITIC_DODECATIAD_MESH_MAP_CATALOG_INTERVENE_20261205.md` | contratos de steering 15D, shams, malha dendrítica 10D, limites de intervenção por setor `[DADO]` |
| S9 | `src/omni_coworker/psychoanalysis/markov_blanket.py:234-386` e `worker_blanket_empirical.py` | TPM de Dirichlet (`dirichlet_eps=0.5`, `row_precision`, `evaluate_tpm_heldout` 70/30) `[DADO]` |
| S10 | `docs/results/falsifiable_cross_studies_c1_c2_c3_20261205.json` | C1 nulo, C2 nulo, C3 não falsificado (números citados abaixo extraídos do JSON) `[DADO]` |
| S11 | Dados em disco | `checkpoint_records.jsonl`: lotes 06–14 com **500 registros cada (4.500)**, lote 15 com **4 registros em crescimento** no instante da apuração; `audio_acoustic_features_15faces.parquet` 1.321×33 (3 `source`); `neuron_2018_corpus.jsonl` 4.076.892 B; `neuro_system_engineering_mathematics/vectors_chunks/embeddings_384.npy` **30.775 × 384 float16**, `chunks.jsonl` com **771 documentos**; `cognitive_gate_admissibility.jsonl` **2.311 entradas** (crescendo) `[DADO]` |
| S12 | `docs/design/NEUTROSOPHIC_NEURON2018_RUNTIME_CROSS_STUDY_20261205.md` | estudo anterior sobre o volume *Bioinformatics* — linha de base declarada do delta (§1.6) `[DADO]` |

Método de varredura do livro: leitura do texto extraído com **normalização de ligaduras** (`ﬁ→fi`, `ﬂ→fl`, `ﬀ→ff`, `ﬃ→ffi`, `ﬄ→ffl`) antes das contagens de termos — sem isso, termos como *filtration* ficam com contagem 0 falsa `[DERIVADO: procedimento]`.

---

## 1. Mapa do livro *Neutrosophic Structural Biology* (2026)

### 1.1 Identificação `[DADO]`

- Título: **Neutrosophic Structural Biology: Molecular Architecture, Evidence and Indeterminacy**; autores **Saeid Jafari, Sousan Jafari, Florentin Smarandache** (ordem inversa ao volume *Bioinformatics*, onde Sousan vem primeiro); NSIA Publishing House · University of New Mexico · University of Guayaquil; **1ª edição 2026**; **ISBN 978-1-972502-90-7**; 261 páginas (páginas 1–4 e 261 da extração).
- Série: *Mathematical and Computational Biology*; revisores declarados: Prof. Dr. Miguel Caldas (UFRJ) e Prof. Dr. Samajh Singh Thakur (Jabalpur).
- Preâmbulo (p. ii): *"Its neutrosophic constructions are methodological proposals, not established experimental findings. Numerical examples are synthetic unless stated otherwise."* Seção de Notation reitera: *"All values in the advanced studies are deliberately synthetic. They are not recommended cutoffs for experimental practice, and the reference values are illustrative design choices."* `[DADO]`
- Abstract (p. 261): *"Twenty-four chapters cover ... A final chapter formulates eleven open problems"* — os 24 capítulos são os das Partes I–IV; a Parte V (Cap. 25) é o Outlook. A soma é 25 `[DERIVADO: contagem do sumário]`.

### 1.2 Arquitetura: 5 partes, 25 capítulos, 7 passos por capítulo `[DADO]`

| Parte | Capítulos | Título |
|---|---|---|
| I | 1–3 | Foundations (arquitetura molecular; conjuntos neutrosóficos estruturais SVNS; incerteza, conflito e calibração) |
| II | 4–10 | Experimental and computational methods (raios-X, crioelectrônica, RMN, espalhamento de baixo ângulo, paisagens de dobragem, dinâmica molecular, predição por IA) |
| III | 11–19 | Molecular systems and biological applications (estrutura secundária, interfaces, enzimas, docking, proteínas de membrana, DNA/RNA, desordem intrínseca, alosteria, variantes) |
| IV | 20–24 | Mathematical integration and validation (grafos de contato neutrosóficos, TDA, modelagem integrativa, bases de dados, desenho experimental) |
| V | 25 | Outlook: 11 open problems (25.1–25.11) |

Passos 1–7 de cada capítulo (Figura 2): **(1)** forward model + interpretação; **(2)** evidência specification (3 canais); **(3)** worked assessment; **(4)** advanced study: regra de três regiões; **(5)** estabilidade e intervalos; **(6)** quatro cenários; **(7)** exercícios com respostas. A convenção do livro: *"The conventional analysis (steps 1–3) always precedes the neutrosophic record (steps 4–5)"* `[DADO]`.

O *advanced study* segue protocolo fixo: **4 observações sintéticas** vs. referência `r`, classificadas pela regra de três regiões com tolerância `h`, verificação de estabilidade de fronteira, extensão por intervalo e reexame sob 4 cenários (**Case 1** comparação de replicatas · **Case 2** deslocamento sistemático · **Case 3** observação faltante · **Case 4** referência alternativa). Contagens após a ligadura normalizada: `Replicate comparison` 49×, `Systematic offset` 49×, `Missing observation` 72×, `Alternative reference` 49× `[DADO]`.

### 1.3 Formalismo (tudo com fórmula no livro) `[DADO]`

1. **Definição 2.1**: `A : U → [0,1]³`, `A(u) = (T(u), I(u), F(u))` — suporte, avaliação não resolvida, oposição; *"not automatically probabilities and need not sum to one; strong opposing evidence can coexist with strong supporting evidence."*
2. **Encoding por pooling** (§2.1): `(T,I,F) = Σ_j w_j (s⁺_j, s?_j, s⁻_j)` com pesos `w_j ≥ 0`, `Σ w_j = 1`; ausência pode ser codificada `(0,1,0)` se declarada; dependência de fonte invalida a leitura de corroboração independente. Exemplo 2.2: `(.9,.1,.1)` e `(.2,.5,.7)` com `.6/.4 → (.62,.26,.34)`.
3. **Ordem e retículo** (§2.2): `a ⪯ b ⇔ T_a ≤ T_b ∧ I_a ≥ I_b ∧ F_a ≥ F_b`; join `(max T, min I, min F)`, meet `(min T, max I, max F)`; **Proposição 2.3**: `[0,1]³` é retículo distributivo completo (via isomorfismo `(T,I,F) ↦ (T, 1−I, 1−F)`). Ressalva literal: *"The join is a mathematical operation on assessments, not an evidence fusion rule ... choosing the maximum support and minimum opposition can conceal disagreement."*
4. **Conflito** (Cap. 3): `C = min(T,F)` — *"a simple conflict diagnostic. It is not a fourth independent truth component. High indeterminacy and high conflict may occur together."* Ocorre 23× como *"conflict diagnostic"*.
5. **Escalarização** (§3.2): `S = T − F − λI`, `λ ≥ 0`; *"The score is not universally canonical"*; exemplo de cruzamento: `a=(.8,.6,.1)` vs `b=(.6,.1,.2)` → `.7−.6λ` vs `.4−.1λ`, cruza em `λ=.6`.
6. **Regra de três regiões**: para claim `x ≥ r`: oposição se `x < r−h`, indeterminado se `r−h ≤ x < r+h`, suporte se `x ≥ r+h` (para `x ≤ r` trocam-se os rótulos externos). Declaração: *"an auditable baseline, not a universal interpretation of neutrosophic membership"*; 52 ocorrências.
7. **Proposição de estabilidade de fronteira** (`Proposition x.1`, nos capítulos 1 e 3–24; no Cap. 2 numerada 2.4): *"If a perturbation of an observation has absolute magnitude less than its distance from both decision boundaries, its classification is invariant."* — 24 proposições desse tipo + 1 de retículo (2.3) = **25 proposições numeradas** no livro (27 ocorrências da palavra, 2 em citações textuais) `[DERIVADO: enumeração por grep]`. A prova é a mesma (partição da reta em intervalos); a ressalva explícita: isto *"does not establish robustness to a change in the physical model."*
8. **Extensão por intervalo** (§X.3.3, 49×): observação `[x_j − u_j, x_j + u_j]`; condição suficiente de suporte robusto `x_j − u_j ≥ r + h`; de oposição robusta `x_j + u_j < r − h`; `u_j = h/2` é *"for illustration"* — em experimento real o raio deve vir de análise de incerteza justificada.
9. **Validação** (§3.3): Brier `n⁻¹ Σ (p_j − y_j)²`; *"Do not evaluate T as a probability unless calibration explicitly gives it that interpretation"*; *"Split data by homologous families to reduce leakage"*; avaliar abstenção com **cobertura** + erro entre não-abstidos — *"never interpreted without the fraction of observations receiving a definite decision."*
10. **Pooling de painel 3-canais** (convenção *equal-weight*, 42×): média igual dos canais por componente; o livro insiste que fontes do painel *"need not be independent"* e que a tríade produzida é aritmética demonstrativa (*"invented scores ... not experimentally calibrated quantities"*).

### 1.4 Operadores estruturais/conformacionais por capítulo (forward model × 3 canais × cautela) `[DADO]`

Todos os `forward model` vêm precedidos da frase *"The expression is a conventional descriptor or model, not a neutrosophic membership function."*

| Cap. | Forward model (como impresso) | 3 canais de evidência | Cautela do claim |
|---|---|---|---|
| 4 Raios-X | `F(h) = Σ_j f_j e^{2πih·x_j}` | map fit · omit map · alternate occupancy | *"Do not interpret a low occupancy as a probability of absence in solution."* |
| 5 Crioelectrônica | `FSC(k) = Σ F₁F₂ / √(Σ|F₁|² Σ|F₂|²)` | half-map agreement · **local resolution** · orientation coverage | *"Global resolution cannot certify every residue."* |
| 6 RMN | `r_eff = ⟨r⁻⁶⟩^{−1/6}` | NOE restraint · assignment quality · exchange evidence | *"An ambiguous assignment should not become a negative restraint."* |
| 7 Espalhamento | `I(q) ≈ I(0) e^{−q²R_g²/3}` | Guinier fit · concentration series · background subtraction | *"An acceptable radius does not identify a unique fold."* |
| 8 Dobragem | `p_i = e^{−βE_i} / Σ_j e^{−βE_j}` | equilibrium assay · kinetic relaxation · aggregation check | *"A predicted minimum is not automatically the populated state."* |
| 9 DM | `m_i ẍ_i = −∇_i V(x)` | replicate trajectories · block averages · force-field sensitivity | *"Frames in a trajectory are not independent observations."* |
| 10 Predição IA | `MAE = n⁻¹ Σ |ŷ_i − y_i|` | local confidence · alignment uncertainty · experimental comparison | *"Do not identify pLDDT with binding probability."* |
| 11 Estrutura secundária | `cos θ = (u·v)/(‖u‖‖v‖)` | backbone geometry · hydrogen bonds · ensemble assignment | *"A boundary disagreement is not necessarily a structural error."* |
| 12 Interfaces | `ΔA = A₁ + A₂ − A₁₂` | buried area · solution oligomerization · interface conservation | *"Buried area alone cannot establish physiological association."* |
| 13 Enzimas | `v = V_max[S]/(K_m + [S])` | structural proximity · mutagenesis · kinetic controls | *"A mutation can alter folding rather than catalysis directly."* |
| 14 Docking | `ΔG° = RT ln(K_d/c°)` | pose geometry · binding assay · competition evidence | *"Docking scores are not measured binding free energies."* |
| 15 Membrana | `Δμ = RT ln(c₂/c₁) + zFΔψ` | lipid context · functional assay · structural state | *"A detergent structure cannot alone establish transport direction."* |
| 16 Ácidos nucleicos | `d_ij = ‖x_i − x_j‖₂` | chemical probing · pair geometry · covariation | covariação exige controle filogenético |
| 17 **Desordem intrínseca** | `R_g² = Σ m‖x − x_cm‖² / Σ m` | solution ensemble · sequence prediction · binding context | *"Missing density alone does not prove intrinsic disorder."* |
| 18 **Alosteria** | `ΔΔG = −RT ln(K₂/K₁)` | binding cycle · state populations · perturbation controls | *"Correlation of motions does not establish causal coupling."* |
| 19 Variantes | `ΔΔG = ΔG_mut − ΔG_wt` | stability assay · expression control · structural comparison | score estrutural ≠ classificação clínica |
| 20 **Grafos de contato** | `A_ij = 1{T_ij ≥ t, I_ij ≤ u, F_ij ≤ v}` | distance interval · ensemble occupancy · mapping coverage | *"A missing edge can mean abstention rather than absence."* |
| 21 TDA | `VR_r(X) = {σ : diam(σ) ≤ r}` | birth scale · death scale · bootstrap persistence | *"A persistent loop is not automatically a functional pocket."* |
| 22 Modelagem integrativa | `L(x) = Σ_j w_j ℓ_j(x)` | crosslink fit · scattering fit · held-out restraint | *"Do not count a reused dataset as independent confirmation."* |
| 23 Bases de dados | `c = n_mapped / n_expected` | sequence mapping · assembly identifier · validation report | *"A missing residue must remain missing rather than be assigned zero distance."* |
| 24 Desenho/validação | `B = n⁻¹ Σ (p_i − y_i)²` | family split · calibration test · external validation | *"Synthetic examples do not establish empirical superiority."* |

**Estabilidade conformacional sob indeterminação** — o tratamento é o tripleto por claim + as Proposições `x.1` + a extensão por intervalo, não um "potencial neutrosófico": o livro mantém os descritores termodinâmicos (`ΔΔG`, `p_i`, `ΔG°`) como *modelos convencionais* e coloca a indeterminação **no registro de evidência**, não na física `[INTERPRETAÇÃO sobre [DADO]]`.

**Open Problems 25.1–25.11** (4 temas; 11 problemas; 20 ocorrências de `Open Problem`) — os diretamente estruturais/computáveis:

| OP | Conteúdo literal | Por que importa aqui |
|---|---|---|
| 25.1 | Mapas de contato neutrosóficos **realizáveis**: tríades `(T_ij,I_ij,F_ij)` por par de resíduo; desigualdade triangular força `d_ik ≤ 2d_0`; embeder de grafo ponderado em R³ é fortemente NP-duro [24 = Saxe 1979]; pede relaxamentos SDP sobre matrizes de Gram | conecta grafo de contato a factibilidade geométrica |
| 25.3 | Médias de ensemble vs. populações: média dentro da banda indeterminada pode vir de mistura; pede reportar **não-identificabilidade como `I`** | é o anti-silogismo ecológico do livro |
| 25.4 | Fusão neutrosófica (retém conflito) vs. inferência bayesiana de posterior (resolve) — condições de concordância de ranking; invariância a duplicação de fonte; só 2 menções a *Bayesian* no livro | a única janela bayesiana do livro |
| 25.5 | Indeterminação a partir da **resolução local** de cryo-EM, invariante a *sharpening* global | canal `I` derivado de resolução |
| 25.6 | Separar **desordem real** (evidência contra conformação fixa = `F`) de **falta de informação** (confiança baixa = `I`) em estruturas preditas; calibração com split por família | é literalmente a decomposição `F` × `I` |
| 25.7 | Classes de variante em três vias com banda incerta calibrada por estrato estrutural | calibração estratificada |
| 25.8 | Vias alostéricas em grafos de contato neutrosóficos: suporte do caminho = **mínimo** do suporte das arestas; oposição = **máximo** da oposição; teorema de estabilidade sob perturbação ε em sup-normo | operador de caminho min/max |
| 25.9 | Persistência com **filtrações neutrosóficas** (3 parâmetros: sobe com `T`, cai com `I` e `F`) — invariante computável e estável (`filtration` 19×) | topologia multiparametro |
| 25.10 | Validação seletiva com **split por família**: curva risco–cobertura `c(h)`, `e(h)` com bandas de confiança de amostra finita | o estudo N-5 abaixo |
| 25.11 | Evidência **versionada** em bases estruturais, propriedade de auditoria monótona | proveniência |

### 1.5 O que é diretamente computável no omni_worker (e o que não é)

- Computável hoje, CPU barata, álgebra sobre `[0,1]³`: regra de três regiões com `h`, `C=min(T,F)`, `S=T−F−λI`, pooling ponderado, extensão por intervalo, operador de caminho min/max, threshold `A_ij`, perturbação ε em sup-normo para testes de estabilidade `[INTERPRETAÇÃO sobre [DADO] do §1.3/§1.4]`.
- **Já implementado no runtime** (`c6b50a6`): `NeutrosophicTriplet.conflict` (`beta_element.py:74-77`), `svns_sum` (`:80`), `decision_score` (`:85`), `is_conflicted` (`:90`), `to_dict` com `C_conflict`/`decision_score` (`:99`); `constitutional_gate.py:463-478` grava `T_svns/I_epistemic/F_svns/I_conflict/C_conflict/decision_score` **sem normalizar a soma** e `:485-491` abre `TEACH`/holding quando `C ≥ 0.35 ∧ C ≥ I_epistemic` `[DADO]`.
- **Não executável com biologia estrutural real neste repositório**: varredura `find -maxdepth 4` por `*.pdb/*.cif/*.mmcif/*.fasta/*.fa` em `/content/omni_worker` → **0 arquivos** `[DADO]`; `[LIMITE]` não é varredura recursiva exaustiva. Consequência: todo operador estrutural do livro só pode ser exercitado aqui sobre **dados-surrogate** (telemetria, áudio, corpus textual) — o que é analogia de operador, não biologia estrutural `[INTERPRETAÇÃO]`.

### 1.6 Delta real vs. volume *Neutrosophic Bioinformatics* (2026, ISBN 978-1-972502-88-4)

Contagens de ambos os volumes após normalização de ligaduras (método §0) `[DADO]`:

| Termo / bloco | Structural Biology (S1) | Bioinformatics (S2) | Leitura |
|---|---|---|---|
| Capítulos / partes / páginas | **25 / 5 / 261** | 31 / 7 / 285 | estrutura menor e mais concentrada |
| `three-region` | 52 | 30 | **repetido, agora central** (24× com prova) |
| `interval-valued` | **49** | 1 | **novo em escala**: extensão por intervalo virou bloco fixo |
| `equal-weight` | **42** | 0 | **novo**: pooling 3-canais com pesos iguais |
| `Proposition` | **27** (25 numeradas) | **0** | **novo**: livro inteiramente "proposicionado" (estabilidade de fronteira + retículo) |
| `conflict diagnostic` | **23** | 0 | **novo como fixture por capítulo** (op. `C(a)=min(Ta,Fa)` já existia no Cap. 2 do BI) |
| Cenários Case 1–4 (replicata/offset/faltante/ref.) | **49/49/72/49** | 0/0/5/0 | **novo**: auditoria de 4 cenários por capítulo |
| `evidence ledger` | **0** | 60 | **removido**: BI usava ledger; SB usa painel 3-canais + worked assessment |
| `numerical laboratory` | 0 | 33 | **renomeado** para `Advanced study` (49×) |
| `synthetic evidence panel` | **42** | 0 | **novo**: tabela sintética por capítulo (21 painéis; TOC+corpo) |
| `contact graph` / `filtration` | **7 / 19** | 0 / 5 | **novo**: camada topológica (Cap. 20–21, OP 25.1/25.8/25.9) |
| `FDR` / `Benjamini` / `permutation` | **0 / 0 / 0** | 7 / 4 / 3 | **removido**: SB não tem controle de múltiplas comparações |
| `Shannon` / `entropy` | 0 / **1** (só OP 25.3) | 7 / 0 | SB quase sem entropia; BI quase sem palavra "entropy" |
| `Bayesian` | 2 (só OP 25.4) | 5 | recuo |
| `held-out` | 12 | 49 | recuo (mas presente no canal do Cap. 24) |
| `Markov` | **0** | 5 (HMM) | MB ausente em ambos |
| `family-level` split | 7 (incl. OP 25.10) | 3 | **fortalecido**: anti-leakage vira problema formal |
| `Brier` | 2 | 4 | mantido |

**Novo de fato neste volume** `[INTERPRETAÇÃO sobre os [DADO] acima]`:
1. Domínio: métodos experimentais + sistemas moleculares (Cap. 4–19) com forward models físicos (F(h), FSC, r_eff, Guinier, Boltzmann, Newton, cos θ, ΔA, Michaelis, ΔG°, Δμ, R_g², ΔΔG) — o BI cobria sequências/genômica/redes.
2. Infra-estrutura formal nova: convenção *equal-weight* de 3 canais, extensão por intervalo com condições suficientes, 24 proposições de estabilidade, bloco de 4 cenários, painel sintético por capítulo.
3. Camada topológica/de grafo: threshold `A_ij`, TDA/Vietoris–Rips, filtração de 3 parâmetros, realizabilidade NP-dura, operador de caminho min/max.
4. Open Problems orientados a validação estrutural: resolução→`I` (25.5), desordem `F` vs falta-de-info `I` (25.6), risco–cobertura com split por família (25.10), evidência versionada (25.11).

**Repetido** `[DADO]`: definição SVNS, retículo/ordem, `C=min(T,F)`, escalarização `T−F−λI`, Brier, disclaimer sintético, 11 open problems, regra de três regiões.

**Ausente no SB mas presente no BI** `[DADO]`: BH/FDR, testes de permutação, Shannon, `evidence ledger`, laboratórios numéricos rotulados. `[INTERPRETAÇÃO]` O SB trocou o aparato estatístico por aparato geométrico/intervalar — o que é coerente com o tema, mas deixa o livro **sem nenhum instrumento de multipicidade** (ver §2).

---

## 2. Registro de Integridade — o que NÃO foi localizado

Varredura literal sobre S1 com normalização de ligaduras; cada linha com o padrão e a contagem `[DADO]`.

| Item pedido pela tarefa | Status | Verificação |
|---|---|---|
| Exemplos com estruturas **reais** (IDs do PDB) | **NÃO LOCALIZADO** | `PDB ID` 0; `EMD-` 0; `UniProt` 0; `entry 1` 0; `PDB` aparece 1× = bibliografia [21] (Berman 2000). Todo numérico é declarado sintético: `Synthetic evidence panel` 42×, `deliberately synthetic` 19×, `design example` 23×, `not a report of an experiment` 10×. `wwPDB` 1× = título da referência [20]. `[LIMITE]` não executei busca exaustiva por todos os IDs de 4 caracteres possíveis — a verificação é pelos marcadores acima + leitura das seções de advanced study. |
| **B-factor / fator de temperatura** | **NÃO LOCALIZADO** | `B-factor` 0, `B factor` 0, `Bfactor` 0, `temperature factor` 0 (buscas case-insensitive pós-normalização) |
| Resolução crioelectrônica | **PARCIALMENTE LOCALIZADO** | presente como *conceito*: canal `local resolution` (15×, Cap. 5), FSC, OP 25.5 (resolução→`I`); **sem** nenhum valor experimental real (só observações sintéticas) `[DADO/LIMITE]` |
| Termodinâmica / **Landauer** / custo de informação | **NÃO LOCALIZADO** | `Landauer` 0; `Shannon` 0; `entropy` 1× (só "Maximum-entropy reweighting" no OP 25.3); `free energy` 15× e `kcal` 16× **apenas como fórmulas/descrições convencionais com números sintéticos**; `Eyring` 0 |
| **MPS / tensor networks / DMRG** | **NÃO LOCALIZADO** | `tensor` 0; `matrix product` 0; `DMRG` 0; `MPS` 0 |
| **Dirichlet / Markov blanket / cadeias de Markov** | **NÃO LOCALIZADO** | `Dirichlet` 0; `Markov` 0 (no BI: 5, todos HMM); `Markov blanket` 0 |
| Machine learning / redes neurais | **NÃO LOCALIZADO como método** | `machine learning` 0; `neural network` 0; `random forest` 0; há `AlphaFold` 2×, `GROMACS` 1×, `AutoDock` 1× só como referências bibliográficas [9–11,14] |
| Testes de permutação, FDR, BH, cross-validation, k-fold | **NÃO LOCALIZADO** | `permutation` 0, `FDR` 0, `Benjamini` 0, `cross-validation` 0, `k-fold` 0; `bootstrap` 3× (persistência TDA, não reamostragem); `held-out` 12× (canal do Cap. 22/24) |
| Código, dados ou suplemento | **NÃO LOCALIZADO** | `github` 0; `zenodo` 0; `code availability` 0; `data availability` 0; `supplement` 0; só a URL da editora (`https://fs.unm.edu/NSIA/neutrosophicassociation.org/index.html`, p. 2) |
| Fusão Dempster–Shafer / fuzzy sets / neutrosophic probability | **NÃO LOCALIZADO** | `Dempster` 0; `fuzzy` 0; `neutrosophic probability` 0 (a referência [23] Smarandache 1999 é a base neutrosófica) |
| Referência ao volume *Bioinformatics* anterior | **NÃO LOCALIZADO** | `bioinformatics` 2× = público-alvo (Preface/Abstract), nunca como obra anterior — **o delta do §1.6 é comparação externa nossa, não claim dos autores** `[LIMITE]` |
| Inconsistência interna de contagem | **REGISTRADA** | Abstract: *"Twenty-four chapters"*; sumário: 25 capítulos (Parte V = Outlook). Coerente se lido como "24 + outlook" `[INTERPRETAÇÃO]` |
| Exercícios e respostas | **LOCALIZADO** (controle) | bloco `Exercises` + `Worked numerical answers` em todos os capítulos principais |
| Dados estruturais no nosso disco | **NÃO LOCALIZADO** | `find -maxdepth 4` por `*.pdb/*.cif/*.mmcif/*.fasta` → 0 `[DADO/LIMITE: não exaustivo]` |

**Consequência epistêmica** `[INTERPRETAÇÃO]`: o livro é um *framework de registro de evidência* auto-declarado sintético e sem instrumento de multipicidade estatística. Ele **não fornece** constantes utilizáveis, nem validação empírica própria; o que ele entrega de transferível é o **protocolo** (três canais, três regiões, estabilidade, intervalos, quatro cenários, split por família, risco–cobertura). Qualquer número operacional nosso deve ser calibrado nos **nossos** dados, com permutação + FDR — instrumento que o livro não tem, mas que a literatura convencional tem e que já usamos em N-1..N-4.

---

## 3. Ponte Concreta — Arquitetura Molecular sob Indeterminação × Runtime omni_worker

### 3.1 Mapas de contato neutrosóficos / ensembles conformacionais ↔ TPM de Dirichlet e trajetória `cb_eval`

**Livro** `[DADO]`: Cap. 20 define aresta por `A_ij = 1{T_ij ≥ t, I_ij ≤ u, F_ij ≤ v}` e avisa que *"a missing edge can mean abstention rather than absence"*; OP 25.1 exige que as tríades sejam **realizáveis** por um ensemble 3D (desigualdade triangular, NP-hard); OP 25.3 exige que médias de ensemble que caem na banda indeterminada sejam reportadas como `I`, não como suporte da média; Cap. 9: *"Frames in a trajectory are not independent observations."*

**Runtime** `[DADO]`:
- TPM de Dirichlet em `markov_blanket.py:234` (`dirichlet_eps=0.5`), `row_precision` em `:281-288`, avaliação temporal held-out 70/30 em `evaluate_tpm_heldout` (`:310+`, `worker_blanket_empirical.py`).
- Estudo **C3** (`falsifiable_cross_studies...json`): EEG `henry_obleser` `n_rows=2048`, `real_mean_row_precision=0.768516`, coverage 0,9375, NLL held-out 1,491576 vs nulo 2,189029 (**Δ 0,697453 nats**), top-1 0,609756, `empirical_p_real_beats_surrogate_nll=0.0`, `falsified=false`; `codex_19volumes` `n_rows=491`, precision 0,719823, coverage 0,625. Este é o único estudo existente **não falsificado** (C1 e C2 são nulos, ver §3.3).
- Trajetória `cb_eval`: campos `pr_traj_initial/final`, `chi_eff_mean`, `svd_entropy_mean`, `ipr_mean` por registro; gate 3a-O em `cognitive_gate.py:62-79` com limiares `chi_eff ≥ 4.0`, `ipr_mean ≥ 0.0017` (+ anel espectral/motor); ledger real `cognitive_gate_admissibility.jsonl` medido agora: **2.311 entradas, 670 vetos iniciais (29,0%), 100% admitidos após escalonamento** (crescendo durante a apuração) `[DADO/LIMITE]` (relatório anterior media 2.183/634 às 17:06 UTC).

**Ponte** `[INTERPRETAÇÃO]`:
- Tripla de aresta ↔ linha de TPM: `T` = suporte de transição observado (precisão de Dirichlet), `F` = contradição estrutural (transições que a partição não captura; análogo ao `cmi_internal_z_given_blanket_bits` de `markov_blanket.py:447`), `I` = **`I_epistemic := 1 − mean_row_precision`** (pouca evidência amostral = resolução baixa, não conflito). A proposta `I_epistemic = 1 − row_precision` já está registrada no estudo anterior §4.1c e é compatível com `C=min(T,F)` agora implementado.
- Ensemble ↔ trajetória: a exigência *"frames não são independentes"* do Cap. 9 é exatamente por que a avaliação held-out temporal (70/30, não aleatória) do C3 é a escolha correta; e o OP 25.3 vira pergunta empírica em N-6 (§4.2).
- **Limite** `[LIMITE]`: os "estados" da TPM são nós discretizados de telemetria espectral, **não resíduos**; não há geometria molecular no laço. A ponte é de **operadores** (suporte sobre transição ↔ suporte sobre contato), não de física.

### 3.2 Regiões flexíveis/IDRs e resolução experimental ↔ `I_epistemic` (confirmado em N-2) vs. conflito estérico ↔ `I_conflict` (`C = min(T,F)`)

**Livro** `[DADO]`: Cap. 17 (desordem) tem 3 canais (solution ensemble, sequence prediction, binding context), painel sintético `T=0.560, I=0.507, F=0.617`, `C=0.560`, `S(λ=0.5)=−0.310`, e a cautela *"Missing density alone does not prove intrinsic disorder"* — i.e., **ausência de evidência ≠ evidência contra**. OP 25.6 formaliza exatamente a decomposição: confiança baixa em predição pode ser `F` (desordem real) ou `I` (falta de informação), e os dois canais devem ser identificáveis com split por família. OP 25.5 liga `I` à resolução local de cryo-EM.

**Runtime** `[DADO]`:
- `c6b50a6` separou canais no gate: `I_epistemic` (bruto não normalizado) e `I_conflict = C = min(T_svns, F_svns)` (`constitutional_gate.py:467,474-477`), com ramo novo de veredito (`:485-491`) — **conflito agora é expressível** porque a soma `T+I+F` deixou de ser forçada a 1 nesse dict.
- **N-1** (`neutrosophic_studies...json`): nulo em ganho de discriminação — maior `ΔAUC=+0.0037` (variante `without_I`, p=0,3127, q=0,4436) e `+0.0035` na variante completa (p=0,3327, q=0,4436), sobre baseline AUC 0,7364; variante só-SVNS **pior** (`ΔAUC=−0.08`, p=0,001, q=0,004); **porém 47,2% dos registros de teste têm `T+F>1`** e `C` médio 0,3267 — a forma SVNS **expressa** conflito que a forma categórica (soma 1) tornava impossível (divergência D1 do estudo anterior, agora corrigida).
- **N-2 — dupla dissociação confirmada**: descoberta (lotes 06–09) `ρ_parcial(foil → I_conflict | I_epistemic)=0,5796 [0,5589;0,6106]`, p_perm=0,0005; **confirmação (lotes 10–13) 0,6164 [0,5859;0,6448], p_perm=0,0005**; recíproco `ρ_parcial(foil → I_epistemic | I_conflict)=0,0417 [−0,0027;0,0864]` (CI contém 0); correlação crua entre os canais ≈ −0,0138 / +0,0417; família de 12 testes com BH — `I_conflict×is_foil` ρ=0,7471 q=0,0. Veredito `H1_SEPARABLE_CHANNELS_CONFIRMED` `[DADO]`.
- Nuance honesta `[DADO]`: na confirmação, `I_epistemic×is_foil` ρ=0,0679 (q=0,0041) é significativo, embora o `ρ` parcial CI contenha 0 — o efeito do braço `foil` sobre `I_epistemic` é **pequeno mas não exatamente nulo** neste split; a dissociação é de **grandeza** (0,62 vs 0,04), não de nulidade absoluta.

**Ponte** `[INTERPRETAÇÃO]`: a distinção que o livro só formula como Open Problem (25.6) **já está operacionalizada e confirmada empiricamente** neste runtime: `I_epistemic` = baixa resolução/SNR (paralelo de "falta de informação em região dobrada"), `I_conflict = min(T,F)` = oposição e suporte simultâneos (paralelo de "conflito estérico/contradição de evidência"). O gate agora pode (e deve) usar **dois** limiares para TEACH — já está em código (ramo de conflito em `:485-491`, ramo epistêmico em `:493-497`).
**Limite** `[LIMITE]`: isto valida a **decomposição operacional**, não a biologia de IDRs; nenhum dado de desordem/proteína existe no disco (§1.5).

### 3.3 Alosteria / redes de resíduos ↔ malha dendrítica + steering 15D (sem superprometer)

**Livro** `[DADO]`: Cap. 18 (`ΔΔG = −RT ln(K₂/K₁)`, canais binding cycle/state populations/perturbation controls) com a cautela *"Correlation of motions does not establish causal coupling"*; OP 25.8 pede o operador de caminho (suporte = min, oposição = max) **com teorema de estabilidade** em sup-normo, e discute quando dois caminhos quase ótimos disjuntos indicam redundância vs. indeterminação.

**Runtime** `[DADO]`:
- Malha dendrítica opera sobre **W 10×10** (Phi→...→Lambda), `morphology_score = 1 − depth/9`, poda de atalhos, EA restrito — **não** sobre as 15 faces (`DENDRITIC_DODECATIAD...` §1). Steering 15D (`LEXEME_VECTOR_STEERING...` §1–2): `VECTOR_FACES` 15D, projeção semi-ortonormal `W ∈ ℝ^{15×d_model}` seed fixa, binário `<iif` + float32, shams `permute_faces`/`random_norm_matched`.
- **C2 foi nulo** (JSON S10): 4 braços × n=12, todos os MWU `p ≥ 0,21449` (ex.: `chi_eff real_vs_permute p=0,21449`; `pr_traj p=0,88523`) — **nenhum efeito de steering além dos shams**.
- **N-4 foi relabeling**: 1.321×33, 3 fontes, **13/15 faces com R²_CV ≥ 0,99** (as duas abaixo: `face_aleph` 0,978086, `face_omega` 0,983588), 5 cópias byte-a-byte exatas, `p_perm=0,005` (mínimo de 200 permutações within-source), q=0,005; veredito `H0_RELABELING_CONFIRMED_INDEPENDENCE_REFUTED` — critério de refutação pré-registrado (≥12/15) **cumpriu-se** `[DADO]`.
- Limite de intervenção já declarado no catálogo: *"intervenção seletiva por setor é hoje seletiva em coordenadas 15D, não em circuitos neurais identificadores"*, e `pr_traj` é participation ratio do SVD global `n_layers×hidden`, `chi_eff` tem teto 44 (fold 44×64 para hidden 2816), `ipr` normalizado diverge de `hidden_spectral._ipr_dim` `[DADO, S8]`.

**Ponte honesta** `[INTERPRETAÇÃO]`:
1. O operador de caminho do OP 25.8 **não está implementado** em lugar nenhum (min/max sobre arestas não existe no catálogo da malha); propor isso é trabalho novo (N-7, §4.3), não um claim atual.
2. O resultado **nulo de C2** + **relabeling de 13/15 faces** significam que hoje não há evidência de que o steering 15D mova `chi_eff/pr_traj` além de sham, **nem** de que as faces acústicas sejam ontologia independente dos descritores — logo, qualquer analogia "alosteria ↔ faces" está **desacoplada de validação** e deve ser tratada como vocabulário de regime, nunca como via de sinal `[INTERPRETAÇÃO/LIMITE]`.
3. O que é legítimo dizer: assim como o livro exige que correlação de movimentos não seja lida como acoplamento causal (Cap. 18), os pares `host_state.py` (ex.: `contract_drift → nasio_pain_rupture`) são **substituições semânticas heurísticas** e estão rotuladas como tais no catálogo (S8) — mesma disciplina, direções opostas.

### 3.4 Conexão honesta (e limites anti-literalidade) com OW-AUD-015

**O que é `[DADO]` (OW-AUD-015)**: pack `unified_metastability_runtime_theory` (2026-06-03, v2 de 2026-09-23), com **âncora química medida**: dataset Docekal 2026 (pillar[5]arenos, 46 compostos `docekal_nmr` de 85 entidades), **ΔG‡rot = 28,94 kcal/mol (121,07 kJ/mol, Eyring, 363,15 K)** para o composto 3a, e a tese *"a metaestabilidade é a barreira, não o estado"*. A auditoria documentou 3 **zonas anti-literalidade** (Zona 1: gramática quântica = modelo operacional; Zona 3: coeficiente conformal não é QFT; §7: analogia de decaimento é gramática de detecção) **e 3 tensões literais residuais** (Orch-OR como "suporte", esqueleto QBF/Schmieke com referência de reencarnação, Elemento Zero/Bohm).

**Conexão com o livro** `[INTERPRETAÇÃO sobre [DADO]]`:
- O livro *Structural Biology* tem exatamente o vocabulário **convencional** para o que OW-AUD-015 mede no substrato químico: barreira/estabilidade (`ΔΔG`, Cap. 18–19), paisagens e armadilhas cinéticas vs. equilíbrio (Cap. 8), e — sobretudo — a disciplina de manter **descrição convencional separada de registro de indeterminação**. É a interface correta: `ΔG‡rot` entra como `x_j` medido com proveniência; a incerteza operacional entra como `(T,I,F)`.
- **Anti-literalidade**: o livro **não tem** nenhuma gramática quântica, nem Landauer, nem Orch-OR, nem reencarnação (§2: 0 ocorrências). Portanto a zona de tensão documentada em OW-AUD-015 (§2.3 da auditoria) **não é importada** por este volume — usar o livro como ponte *reduz* o risco de literalidade, desde que não se afirme que ele "valida" a teoria de metaestabilidade `[INTERPRETAÇÃO]`.
- **Limite duro** `[LIMITE]`: nenhuma das três leituras de substrato de OW-AUD-015 (molécula, SiC, cérebro) tem, no livro, contrapartida empírica — o livro não analisa uma única estrutura real (§2). E os próprios limites da auditoria valem aqui: convenções de faixa são *declarações*, nunca teoremas; resultados mistos (ex.: `boundary_loss` sem poder independente em F4) devem ser reportados como estão.

---

## 4. Novos estudos falsificáveis (N-5, N-6, N-7)

Convenções comuns (pré-registro): splits **por lote/documento** (nunca aleatório entre unidades correlacionadas); permutação com a estrutura preservada; **BH-FDR por família de testes declarada antes de olhar o teste**; resultado nulo é resultado; nenhuma constante do livro é usada como limiar (limiares calibrados só no treino). Diferem de N-1..N-4 em **endpoint, dados-estrato e operador do livro testado**; os lotes 14–15 são **nunca usados** em N-1..N-4 (congelados aqui como confirmação).

### N-5 — Validação seletiva (curva risco–cobertura) do ledger SVNS vs. baseline escalar

*Operador do livro testado: §X.9 (research design recorrente) + OP 25.10 — "reportar erro no subconjunto decidido **nunca** sem a cobertura".*

- **Dados**: `checkpoint_records.jsonl` dos lotes **06–14 (500 cada, n=4.500)**; lote 15 entra só quando atingir 500 (4 registros no instante da apuração — `[LIMITE]` de crescimento). Endpoint binário `passed` (taxa 0,90–0,91 nos lotes 13–14 ⇒ ≈10% de eventos, suficiente para risco seletivo). Contexto: ledger do gate (2.311) apenas descritivo.
- **Codificação**: reaproveitar **literalmente** `_build_svns` (`run_neutrosophic_studies_...py:141-161`) — canais T/I/F/C e `S=T−F−λI` idênticos aos de N-1, sem retocagem (anti-p-hacking declarado).
- **Split sem vazamento**: calibração/tuning = lotes **06–13** (n=4.000); teste congelado = lotes **14–15** (n=500–1.000), nunca vistos por N-1..N-4; tudo agrupado por lote.
- **Métrica primária**: **AURC** (área sob a curva risco–cobertura) no teste; **secundária**: erro seletivo em cobertura fixa `c=0,80` e `c=0,90`. Relatório obrigatório `c(h)` + `e(h)` juntos (exigência do livro §3.3).
- **Regra de abstenção (três regiões)**: abstém quando `|S − s₀| < h`, com `λ ∈ {0, 0.25, 0.5, 0.75, 1.0}` e `h` sobre quintis de `S` escolhidos **só no treino**; baseline escalar: abstém quando `|p̂ − mediana(p̂)| < c` varrido no treino com a mesma numeração de cortes (mesma "capacidade de abstenção" dos dois lados).
- **Testes**: 1.000 permutações de `passed` **dentro de cada lote** (nula preserva estrutura de lote e braço); **BH-FDR sobre a família de 5 testes de ΔAURC** (um por λ) + follow-up de erro seletivo em 2 coberturas (família de 10).
- **H0**: `|ΔAURC| < 0,01` **e** `Δe(c=0,80) > −0,02` (sem vantagem da abstenção neutrosófica).
- **H1**: `AURC_SVNS ≤ AURC_base − 0,01` **e** `e_SVNS(c=0,80) ≤ e_base(c=0,80) − 0,02`, com `q < 0,05`.
- **Refutação explícita**: em todos os λ, `|ΔAURC| < 0,01` com `p_perm ≥ 0,05` ⇒ **a regra de três regiões não melhora a validação seletiva deste runtime** — resposta negativa e publicável ao "research project" que o livro repete em cada capítulo §X.9.
- **Limite a priori** `[LIMITE]`: N-1 já deu `ΔAUC ≈ 0,0035`; como AURC correlaciona com AUC, o poder para efeito pequeno é limitado — declarado **antes** do teste. O estudo segue informativo porque opera no regime de **abstenção**, que AUC não mede (o livro exige exatamente este endpoint).

### N-6 — Médias de ensemble vs. populações: o acoplamento semiótica × `cb_eval` sobrevive à estratificação?

*Operador do livro testado: OP 25.3 — "a média na banda indeterminada pode vir de mistura; reportar não-identificabilidade como `I`".*

- **Dados**: mesmos lotes 06–15 (`reply` + campos `cb_eval` por registro). Métricas semióticas **recomputadas** com os mesmos léxicos do script N-1/N-2 (`HEDGING_TERMS`, `MORPH_TERMS`, `INSTRUMENTAL_TERMS`, entropia léxica, `word_count`); baseline agregada = `semiotic_x_cb_eval_spearman` do `semiotics_latest.json` (N=4.000, 12 pares, 11 a q<0,05; maior `|ρ|=0,3083` em `word_count×svd_entropy_mean`, q=9,5e−88) `[DADO]`.
- **Split sem vazamento**: (i) reprodução em lotes 06–13 — se `|ρ_reproduzido − ρ_dashboard| > 0,01` em qualquer par, **reportar divergência e parar** (falha de pipeline, não achado); (ii) estratificação por lote (8) e por braço (`blind` 1.600 / `foil` 1.200 / `grounded` 1.200 em 06–13); (iii) **confirmação congelada** em lotes 14–15 (métricas semióticas ainda não existem no dashboard para esses lotes ⇒ sem contaminação prévia).
- **Métrica**: por par (12), estatística de heterogeneidade de `ρ` entre estratos (Q de Cochran sobre Fisher-z) + contagem de sinais invertidos com `|ρ| ≥ 0,10`.
- **Testes**: 10.000 permutações do rótulo de lote (nula: estratos trocáveis, preservando pares); **BH-FDR sobre a família de 12 testes de heterogeneidade**; pares heterogêneos seguem para BH secundário sobre 12 × 11 = 132 `ρ`-por-estrato.
- **H0 (fidelidade da média agregada)**: nenhum par rejeita homogeneidade a `q < 0,05`; nenhum estrato com sinal oposto ao agregado e `q_estrato < 0,05`; `I² ≤ 25%`.
- **H1 (mistura)**: ≥ 1 par com heterogeneidade `q < 0,05` **e** ≥ 1 estrato com sinal oposto e `q < 0,05` ⇒ o `ρ` agregado deve ser re-registrado como **`I` (não-identificabilidade)**, não como suporte — exatamente o gesto do OP 25.3.
- **Refutação explícita**: se nenhum dos 12 pares rejeitar homogeneidade, o acoplamento agregado do dashboard **sobrevive** à estratificação e a preocupação do OP 25.3 não se aplica a estes dados (o valor agregado volta a ser lido como suporte, com a estratificação como evidência).
- **Limite** `[LIMITE]`: as métricas semióticas são recomputações com léxico próprio, não o pipeline original do dashboard — a checagem (i) é o guard-rail; `arm` é intervenção (usada como estrato aqui, alvo em N-2), o que implica que diferenças entre estratos misturam efeito de tratamento e heterogeneidade — por isso a permutação preserva a estrutura de braço.

### N-7 — Mapa de contato neutrosófico e estabilidade do operador de caminho (Cap. 20 + OP 25.8) sobre grafo kNN 384D

*Operadores testados: `A_ij = 1{T≥t, I≤u, F≤v}` (Cap. 20) + suporte-de-caminho = min, oposição = max com estabilidade ε (OP 25.8).*

- **Dados**: `neuro_system_engineering_mathematics/vectors_chunks/embeddings_384.npy` (**30.775 × 384 float16**) + `chunks.jsonl` (**771 documentos**). Sem uso de rótulo manual: o rótulo "mesmo documento" vem do metadado `doc` (já existe).
- **Codificação das tripletas de aresta** (design **nosso**, declarado `[INTERPRETAÇÃO]`, não do livro — o livro não fixa como derivar `T/I/F` de similaridade):
  - `T_ij` = cosseno normalizado entre chunks `i,j`;
  - `F_ij` = 1 − acordo de kNN mútuo (aresta em kNN de `i` mas não de `j` ⇒ oposição; simetrizar por máximo);
  - `I_ij` = decaimento na banda indeterminada da regra de três regiões (`|T_ij − t| ≤ h` ⇒ `I` alto; fora da banda ⇒ `I` baixo).
  - `k`, `t`, `h` ajustados **só** na metade de descoberta e congelados para a metade de confirmação.
- **Split sem vazamento**: partição por **documento** (hash do `doc` sobre os 771 → metades de descoberta e confirmação, tamanho exato fixado pelo hash **antes** de qualquer tuning), nunca por chunk; os 400 pares de consulta (200 descoberta / 200 confirmação) são amostrados e congelados antes de qualquer tuning. `[LIMITE]` o grafo kNN é transdutivo (nós de todos os documentos entram); variante indutiva (grafo só com documentos de descoberta) roda como análise de sensibilidade obrigatória.
- **Operadores comparados**: (a) binário `A_ij = 1{T ≥ t}` + menor caminho; (b) neutrosófico OP 25.8: caminho de **garganto máximo** (suporte = `min` de `T` ao longo do caminho; Dijkstra modificado) com oposição = `max F`.
- **Endpoint primário — estabilidade (teorema do OP 25.8, teste empírico)**: 100 desenhos de perturbação em sup-normo `ε ∈ {0.02, 0.05, 0.10}` sobre as tripletas; **taxa de virada do caminho ótimo** para os 400 pares.
  - **H0**: `taxa_flip_neutro ≥ taxa_flip_binário − 0.02` em cada `ε`.
  - **H1**: vantagem ≥ 5 pp em **todos** os `ε` (com confirmação nos pares de confirmação).
  - **Testes**: permutação dos pares entre condições (10.000); **BH-FDR sobre 3 ε × 2 conjuntos = 6 testes**.
  - **Refutação**: qualquer `ε` com `Δflip > −0,02` e `p ≥ 0,05` ⇒ **sem vantagem de estabilidade**; o OP 25.8 permanece em aberto para este runtime (resultado negativo igualmente reportável).
- **Endpoint secundário — recuperação incremental**: pares **mesmo documento sem aresta direta** vs. pares **diferente documento casados por decil de cosseno direto** (controle do viés de similaridade direta); métrica = AUC do suporte do caminho; **H1**: `ΔAUC ≥ 0,05` sobre baseline cosseno, com 1.000 permutações de rótulo de documento **dentro do decil**; BH sobre os 3 `k ∈ {5, 10, 20}`.
- **Limite de escopo** `[LIMITE]`: chunk ↔ resíduo é **analogia de operador**, não biologia estrutural (não há PDB no disco, §1.5); nenhum claim sobre proteínas pode decorrer deste estudo — ele testa o **operador min/max do OP 25.8**, que é matemático.

**Por que são distintos de N-1..N-4** `[DERIVADO]`: N-1 = ganho de discriminação (AUC) do ledger; N-2 = dissociação de canais de `I`; N-3 = partição de gênero + estabilidade de fronteira em texto; N-4 = ontologia das faces acústicas. N-5 = **abstenção/risco–cobertura** (endpoint que nenhum deles mediu); N-6 = **heterogeneidade estratificada de correlação** (novo endpoint sobre dados semióticos); N-7 = **estabilidade de caminho em grafo** (novo operador, novo dataset 384D). Lotes 14–15 permanecem não usados pelos quatro estudos anteriores, garantindo confirmação congelada para N-5/N-6.

---

## 5. Resumo executivo

1. `[DADO]` O livro (Jafari, Jafari & Smarandache, 2026, ISBN 978-1-972502-90-7, 261 p.) tem **25 capítulos em 5 partes**, 7 passos por capítulo e 11 open problems; todo numérico é declarado sintético e não há um único exemplo com estrutura real (0 IDs de PDB; a única ocorrência de `PDB` é a referência bibliográfica [21]).
2. `[DADO]` Delta real vs. *Bioinformatics* (ISBN 978-1-972502-88-4, 31 cap.): **novos** a regra de três regiões como central (52×), extensão por intervalo (49× vs 1), convenção *equal-weight* (42× vs 0), 25 proposições (0 no BI), blocos de 4 cenários (49× vs 0), camada de grafo/TDA (Cap. 20–21) e os OPs 25.1/25.5/25.6/25.8/25.10; **removidos** `evidence ledger` (60→0), FDR (7→0), `Benjamini` (4→0), permutação (3→0) e Shannon (7→0).
3. `[DADO]` NÃO LOCALIZADO no volume: `B-factor` 0, `Landauer` 0, `tensor/MPS/DMRG` 0, `Dirichlet` 0, `Markov` 0, testes de permutação/FDR/k-fold 0, código ou dados 0 — o livro entrega protocolo, não constantes nem validação empírica.
4. `[DADO]` Runtime: `c6b50a6` implementou `C=min(T,F)`, `S=T−F−λI` e os canais `I_epistemic`/`I_conflict` em `beta_element.py:74-99` e `constitutional_gate.py:463-491` (ramo novo de TEACH por conflito).
5. `[DADO]` N-1: nulo (`ΔAUC=+0,0035`, p=0,3327, q=0,4436), mas **47,2% dos testes com `T+F>1`** e `C` médio 0,3267 — a forma SVNS expressa o conflito que a soma-1 proibia; variante só-SVNS foi significativamente pior (`ΔAUC=−0,08`, q=0,004).
6. `[DADO]` N-2 confirmou a **dupla dissociação**: `ρ_parcial(foil→I_conflict|I_epistemic)=0,6164 [0,5859;0,6448]`, p=0,0005 na confirmação; recíproco 0,0417 (CI contém 0); correlação crua ≈ 0.
7. `[DADO]` N-3: ganho de gênero nulo (melhor `Δmacro-F1=−0,0053`, q=0,99), mas **estabilidade de fronteira confirmada: 2,42% → 0,00%** em 7.770 perturbações; `[LIMITE]` só 13 obras/777 chunks avaliados de 21/959.
8. `[DADO]` N-4: **13/15 faces** com `R²_CV ≥ 0,99` (2 abaixo: aleph 0,978, omega 0,984), 5 cópias exatas, p=0,005 — relabeling confirmado, independência refutada; shams `permute_faces` precisam ser recalibrados.
9. `[DADO]` C1/C2 permanecem nulos (C2: todos os MWU `p ≥ 0,21449`, n=12/braço) e C3 é o único não falsificado (EEG: ΔNLL 0,697453 nats, `empirical_p=0.0`).
10. `[DADO]` Ponte com OW-AUD-015: âncora química medida (`ΔG‡rot = 28,94 kcal/mol`, Eyring 363,15 K, pillar[5]arenos Docekal) é o ponto onde metaestabilidade = barreira é literal; o livro fornece o vocabulário convencional (`ΔΔG`, paisagens) sem nenhuma gramática quântica — o que **reduz** o risco de literalidade, não o elimina pela via da teoria.
11. `[LIMITE]` Nenhum dado estrutural real existe no disco (0 `*.pdb/*.cif/*.fasta` em `maxdepth 4`): todas as pontes são de **operadores**, nunca de biologia molecular.
12. `[DERIVADO]` Três estudos novos pré-registrados (§4): **N-5** risco–cobertura com abstenção de três regiões (lotes 06–13 treino / 14–15 teste congelado), **N-6** heterogeneidade estratificada do acoplamento semiótica × `cb_eval` (OP 25.3), **N-7** estabilidade do operador de caminho min/max sobre grafo kNN 384D (30.775 chunks, split por 771 documentos) — cada um com H0/H1, métrica, permutação + BH-FDR e critério de refutação explícito.
13. `[INTERPRETAÇÃO]` A leitura cruzada sustenta uma tese modesta e testável: o livro vale como **disciplina de registro** (três canais, cobertura sempre junto do erro seletivo, split por família, "correlação ≠ causal"), e o runtime já opera essa disciplina — mas **superprometer qualquer via molecular, alostérica ou quântica com estes dados seria violação das três regras do próprio livro**.