# Muitos Furos por Domínio: o Negativo Indexado $\mathcal{M}_-^{(d,k)}$, o Banco Dendrítico de Detectores e o Teste Falsificável T6

**Documento de estudo/design — `omni_worker`**
**Data:** 2026-12-06
**Versão:** 1.0 (extensão do formalismo do Negativo de `DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md` para uma família indexada por domínio)
**Referência read-only:** `/content/omnimind-kilombo-sovereign`
**Contrato em vigor:** `dodecatiad_translation_contract_v1`
**Motor em vigor:** `ENGINE_VERSION = "1.1.0-phase2"` (`build_dodecatiad_superindex.py:38`)

**Estatuto probatório.** Cada bloco é marcado `[DADO]` (lido de arquivo/medido em artefato local), `[DERIVADO]` (calculado por mim a partir dos dados citados, com o comando no Apêndice A), `[INTERPRETACAO]` (tese formal), `[LIMITE]` (restrição conhecida ou lacuna). Nenhuma citação foi inferida de memória: toda obra citada foi lida em arquivo local e o arquivo/linha/trecho está indicado. Onde o dado não existe, está escrito que não existe.

---

## 0. Base probatória e notação

### 0.1 Fontes efetivamente lidas

| # | Arquivo | O que foi extraído | Tag |
|:--|:--|:--|:--|
| F1 | `omni_worker/docs/design/DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md` | operador $\mathcal{L}$; $\mathcal{M}_-=(\rho,\delta,\chi,\eta)$; Proposições 1–4; NSS; T4 e T5; regra de abertura de casa com `candidate_versions_mode: true`; limites | `[DADO]` |
| F2 | `omni_worker/docs/design/DENDRITIC_DODECATIAD_MESH_MAP_CATALOG_INTERVENE_20261205.md` | camada dendrítica é grafo 10D, não camada do transformer; `morphology_score = 1 − depth/9`; INC-1 (atalhos aleatórios → SNR 0.08); quatro versões D12/D13/D15/D27; mapa canônico S01..S15 | `[DADO]` |
| F3 | `omnimind-kilombo-sovereign/src/consciousness/freud10d/dendritic_morphology.py` | `dendritic_depth` (BFS, `W>0.01`), `morphology_score` (l.85), `prune_deep_connections`, `evolve_morphology` (pares permitidos $i\to i+1..3$), `_snr_discrimination` ($\tanh(Wx+u)$), tese de Giseli de Sousa | `[DADO]` |
| F4 | `omni_worker/scripts/build_dodecatiad_superindex.py` | definições exatas de `d12/d13/d15/d27/q19`; `residual_energy_unexplained`, `cross_version_discordance`, `negative_structuredness` (l.~228–238); T1–T3; `--phase2-public` (46 no help, 44 reais no inventário); `classify_repo` | `[DADO]` |
| F5 | `omni_worker/data/hf_parquet_schemas_20261206.json` + `data/dodecatiad_superindex_phase2/` | 62 itens de inventário; **44 alvos públicos** após filtro `rows≥2, cols≥1`; diretório Phase 2 **vazio** | `[DADO]` |
| F6 | `omni_worker/data/dodecatiad_superindex_pilot/superindex_catalog.parquet` + `pilot_falsifiable_tests_20261206.json` | 25 registros, 5 famílias, 27 colunas; T1/T2/T3 | `[DADO]` |
| F7 | `/content/neuron_2018_corpus.jsonl` | 959 chunks, **21 arquivos-fonte** (11 com `work_title` preenchido, 10 sem); leitura de trechos reais sobre dendritos, compartimentos, NMDA, backpropagação, coincidência | `[DADO]` |
| F8 | `/content/neuro_system_engineering_mathematics/audit.csv` (772 linhas, 767 arquivos), `manuscripts/livro_vfinal.md`, `graph_math/INDEX_matematica.md`, `graph_math/math_units_papers.json` | biblioteca local heterogênea; §8.7 (FCI × Allen); referência Aizenbud et al. 2026 (l.5554); projeção de Stiefel $P:\mathbb{R}^{368}\to\mathbb{R}^{47}$ (§15.1, l.2101); Procrustes via SVD (§10, l.1848); unidades Kaplan/Kreyszig | `[DADO]` |

### 0.2 Notação

- $X_d\in\mathbb{R}^{n_d\times d_d}$: laje do domínio $d$ (linhas = observações, colunas = canais medidos).
- $Z=USV^\top$: SVD de $X_d$ robustamente padronizado; $s_k$ valores singulares; $E_k=s_k^2$.
- $\Pi=(\Pi_{12},\Pi_{13},\Pi_{15},\Pi_{27},\Pi_{19})$: as cinco projeções do motor (F4). Pela Proposição 1 de F1, $\Pi_{13}=\Pi_{12}\oplus\omega$, $\Pi_{15}=\Pi_{12}\oplus\lambda_3$, $\Pi_{27}=\Pi_{12}\oplus\sigma_{15}$, $\Pi_{19}=Q\circ(\Pi_{15}\oplus\Pi_{27})$.
- $w(X)=[\operatorname{triu}(\operatorname{corr}Z);\lambda_3]$: descritores de disposição usados no resíduo contextual de F1 §2.1(a2).
- $\mathcal{A}$: atlas dos registros já indexados.
- $\mathcal{M}_-^{(d,k)}$: o $k$-ésimo furo (componente do Negativo) do domínio $d$. O documento anterior definia um único vetor $\mathcal{M}_-(x)=(\rho,\delta,\chi,\eta)$; aqui esse vetor é o caso $K_d=4$ de uma família maior e **dependente de domínio**.

### 0.3 O que já estava provado e o que este documento acrescenta

`[DADO]` F1 provou que o positivo colapsa: $\Pi_{12}$ é invariante a $O(n)\times O(d)$ e, para $d\le12$, seu núcleo é exatamente a órbita de gauge (Prop. 2); no piloto, astrofísica e EEG diferem de $0.0068$ em distância cosseno. `[DADO]` F1 também mostrou que o triplo neutrosófico degenera ($C\equiv F$, $I\propto H$, Prop. 4). `[INTERPRETACAO]` Este documento **não repete** essas provas; ele responde a uma pergunta que F1 deixou aberta: se $\mathcal{M}_-$ é um vetor de 4 componentes globais, por que não um único escalar? E por que esse vetor deveria ter o mesmo significado em astrofísica, neuro, HEP, geo, bio e no domínio soberano?

A resposta, em uma frase: **porque o núcleo de uma projeção é um espaço vetorial, e um escalar tem núcleo de codimensão 1.** Um domínio cujo "não-lido" tem $K_d\ge2$ geradores independentes não pode ser resumido por um escalar sem *aliasing* — dois mecanismos distintos produzem o mesmo valor. A prova está em §1.2; a evidência local de aliasing está em §1.4.

---

## 1. Por que o Negativo NÃO é um escalar global — taxonomia de multi-furos $\mathcal{M}_-^{(d,k)}$

### 1.1 O operador de domínio e a fibra do não-lido

`[INTERPRETACAO]` Para cada domínio $d$, separe três objetos que F1 tratava juntos:

1. **Operador de geração/observação** $A_d:\mathcal{X}_d\to\mathcal{Y}_d$ — o que o mundo do domínio faz com o dado antes de qualquer leitura (seleção de céu, amostragem temporal, censura de cauda, máscara de missingness, seleção de eventos do detector, latência do chassi).
2. **Carta** $\Pi:\mathcal{Y}_d\to\mathcal{M}_+$ — a projeção do motor (a mesma para todos os domínios, por construção: é o `d12..q19`).
3. **Fibra** $\mathcal{F}_d(x)=\{y\in\mathcal{Y}_d:\Pi(y)=\Pi(A_d x)\}$ — tudo o que a carta não distingue.

O "furo" não é a fibra inteira (que é enorme e inclui gauge trivial); é a **parte estruturada e compressível** da fibra. Formalmente, seja $R_d:\mathcal{Y}_d\to\mathbb{R}^{K_d}$ um operador de residuais com componentes $r_{d,1},\dots,r_{d,K_d}$. Dizemos que $\{r_{d,k}\}$ é uma **base de furos** do domínio $d$ se:

- **(i) ortogonalidade ao positivo:** cada $r_{d,k}$ é invariante sob a carta, isto é, não é função de $\Pi$ (ou é ortogonal às direções de $\Pi$ no espaço de $w$);
- **(ii) não-redundância:** os funcionais $\nabla r_{d,k}$ são linearmente independentes no espaço de perturbações estruturadas;
- **(iii) compressibilidade:** cada $r_{d,k}$ tem espectro não-plano (não é ruído branco) quando medido sobre um cluster;
- **(iv) estabilidade:** cada $r_{d,k}$ persiste em $\ge3$ ciclos/corpora do mesmo sub-regime (critério de F1 §3.2).

`[DADO]` F1 §2.1 já construiu o caso $K_d=4$: $\rho_{\text{spec}}$ (perda de agregação), $\rho_{\text{ctx}}$ (resíduo frente ao atlas), $\chi$ (discordância entre incrementos D15×D27) e $\eta$ (déficit neutrosófico). `[INTERPRETACAO]` A tese deste documento é que esse $K_d=4$ é **apenas o piso comum**, e que cada domínio acrescenta geradores próprios. O número $K_d$ não é universal; é uma propriedade do par (domínio, carta).

### 1.2 Teorema 1 (aliasing do escalar único)

**Teorema 1.** Seja $s:\mathcal{Y}_d\to\mathbb{R}$ um Negativo escalar $C^1$ que depende de $y$ apenas através de um número finito de funcionais lineares $\langle\phi_i,y\rangle$, $i=1,\dots,m$ (em particular, $s=f(\Pi(y))$ para uma carta linear $\Pi$). Se o espaço de furos estruturados do domínio $d$ tem dimensão $K_d>m$, então existem $y,y'\in\mathcal{Y}_d$ com $\Pi(y)=\Pi(y')$ e $s(y)=s(y')$, mas com mecanismos de furo distintos (isto é, $R_d(y)\neq R_d(y')$).

*Prova.* Como $s$ depende de $y$ por $m$ funcionais lineares, o diferencial $ds$ é combinação linear de $m$ covectores: $ds=\sum_{i=1}^m a_i\,\phi_i^\top$. Logo $\operatorname{rank}(ds)\le m$, e $\ker(ds)$ tem codimensão $\le m$ em $\mathcal{Y}_d$. Seja $H_d\subset\mathcal{Y}_d$ o subespaço $K_d$-dimensional dos furos estruturados. Então
$$
\dim\big(H_d\cap\ker(ds)\big)\;\ge\;\dim H_d-\operatorname{codim}\ker(ds)\;\ge\;K_d-m\;>\;0.
$$
Escolha $\delta\in H_d\cap\ker(ds)$, $\delta\neq0$, e $\delta'\in H_d$ independente de $\delta$ com $ds(\delta')=0$ (existe porque a interseção tem dimensão $\ge K_d-m\ge1$; para $K_d-m\ge2$ há dois). Então $s(y+t\delta)=s(y)+o(t)$ e $s(y+t\delta')=s(y)+o(t)$ ao primeiro ordem, enquanto $R_d$ distingue $\delta$ de $\delta'$ pela independência (ii). Logo $s$ alia dois mecanismos. $\square$

**Corolário 1.1 (número mínimo de detectores).** Para separar $K_d$ tipos de furo independentes, é necessário um banco de pelo menos $K_d$ funcionais cujos gradientes gerem o dual de $H_d$. Um escalar ($m=1$) só é suficiente quando $K_d\le1$ — o caso do ruído branco puro, que não tem furo estruturado.

`[INTERPRETACAO]` Este é o conteúdo matemático da pergunta do operador. "Vários furos por domínio" não é uma licença poética: é o número de geradores independentes do núcleo estruturado. Um único $\rho$ global é o caso $m=1$ e, pelo Teorema 1, **não pode** separar dois geradores independentes.

**Observação 1.2 (por que não basta "um vetor de 4").** Mesmo $\mathcal{M}_-=(\rho,\delta,\chi,\eta)$ é um vetor de 4 escalares, mas F1 o definiu com os **mesmos** quatro funcionais para todos os domínios. O Teorema 1 aplica-se a cada componente: se o gerador específico de um domínio (e.g., máscara de seleção de céu) não estiver no span dos quatro gradientes, ele é invisível ao vetor inteiro. A família correta é $\{\mathcal{M}_-^{(d,1)},\dots,\mathcal{M}_-^{(d,K_d)}\}$, com $K_d$ e os funcionais **indexados por domínio**.

### 1.3 Taxonomia: modo ortogonal violado, gerador e furo por domínio

`[DADO]` A classificação real de famílias e classes epistêmicas vem de `classify_repo` (F4, l.44–57) e do inventário F5. A tabela abaixo usa **apenas** domínios que existem no inventário Phase 2 (44 alvos) e valores do piloto (F6) onde medidos.

| Domínio (família real) | $n$ datasets Phase 2 | Modo ortogonal que $\Pi$ não lê | Gerador $g_{d,k}$ (perturbação estruturada) | Furo $\mathcal{M}_-^{(d,k)}$ | Evidência local |
|:--|:--:|:--|:--|:--|:--|
| `astro_catalog_sky` | 6 | **seleção/censura de céu**: máscara de footprint, completeness, `ZWARN`, `SUBPIX` | $S=\operatorname{diag}(\sigma_1,\dots,\sigma_n)$ aplicado às linhas; duas seleções distintas com mesmo espectro | $r_{\text{sel}}$ (massa fora do footprint) e $r_{\text{agg}}$ (perda de agregação) | piloto: $\chi=0.625\pm0.024$, $H=0.677$, $F=0.051$; DESI 11 020 470×116 (F5) |
| `neuro_timeseries_fmri_eeg` | 15 | **coincidência temporal / não-linearidade de fase**: $\Pi_{27}$ é média de energia em 15 setores, linear no tempo | $g_{\text{time}}$: reordenação/phase-randomization dentro dos setores; $g_{\text{coin}}$: correlação de 2ª ordem entre canais | $r_{\text{time}}$ (surpresa temporal) e $r_{\text{coin}}$ (coincidência estruturada) | piloto: $\chi=0.637\pm0.132$ (maior variância), $H=0.518$ (menor entre as nomeadas) |
| `hep_particle_cascade` | 2 | **esparsidade/suporte de estado**: $\Pi_{12}$ agrega 76 valores singulares em 12 bins; $\ell_0$ e multiplicidade se perdem | $g_{\text{supp}}$: mudança do suporte (quais colunas/partículas são não-nulas) com mesmo espectro agregado | $r_{\text{sparse}}$ ($\ell_0$/PR) e $r_{\text{agg}}$ | piloto: $PR=12.24$, $n_{\text{cols}}=76$, $H=0.699$; LHC 63 488×32 e 40 MHz 250 000×76 (F5) |
| `geo_spatial` | 1 | **caudas raras não-estacionárias**: `kurt_squash` é um escalar global | $g_{\text{tail}}$: índice de cauda variando por região; $g_{\text{nonstat}}$: não-estacionariedade espacial | $r_{\text{tail}}$ e $r_{\text{nonstat}}$ | zenodo 1 599 696×15 (F5) |
| `bio_genomics_structural` | 8 | **estrutura de missingness / composição**: `missing_frac` é uma fração, não uma máscara | $g_{\text{miss}}$: padrão MNAR (matriz de máscara) com a mesma fração; $g_{\text{comp}}$: fechamento composicional | $r_{\text{miss}}$ e $r_{\text{comp}}$ | dengue 13 736 416×8; tissue-hydro 128 732×22 (F5) |
| `sovereign_runtime_telemetry` | 5 | **gauge + chassi**: órbita $O(n)\times O(d)$ e estado somático não unido | $g_{\text{gauge}}$ (permutação/rotação) e $g_{\text{chassi}}$ (latência/térmica) | $r_{\text{gauge}}$ e $r_{\text{chassi}}$ (este `NaN` sem join) | piloto: D13 nativo ausente (F1 Cor. 1.1); F1 §1.4 |
| `waveform_strain_acoustic` (referência de **ruído**) | 3 | **quase nada estruturado**: o modo dominante é isotrópico | $g_{\text{noise}}$: permutação de colunas; ruído i.i.d. | $K\approx1$: só $r_{\text{agg}}$; o "furo" é não-compressível | piloto: $H=0.357$, $F=0.149$, $\chi=0.666$; GW autoencoders 25 003×16 384 (F5) |
| `vector_embeddings_384d` | 3 | **posto efetivo alto**: $PR=29$; a carta de 12 bins não vê a distribuição de posto | $g_{\text{rank}}$: espectro de corpo pesado com mesmo $PR$ agregado | $r_{\text{rank}}$ | piloto: $PR=29.02$, $H=0.899$ |

`[INTERPRETACAO]` A coluna "modo ortogonal" não é retórica: os geradores atuam em **fatores tensoriais distintos** de $X$ — índice de linha (seleção), índice de coluna (suporte), ordem temporal (fase), magnitude (cauda), máscara (missingness), base (gauge). Por isso são linearmente independentes no espaço de perturbações e não colapsam uns nos outros.

### 1.4 Evidência local de aliasing: o mesmo $\chi$, mecanismos diferentes

`[DERIVADO]` (Apêndice A.2) Recalculei $\chi$ pela definição **operacional do motor** (F4 l.237), que é a variação total $\tfrac12\sum|p-q|$ entre `d12` interpolado a 15 pontos e os 15 setores `d27[12:27]`, ambos normalizados por $L_1$. (F1 §2.3(c1) propõe uma JS/log 2; são normalizações distintas — uso a do código, e o valor não é comparável ao de F1 sem reescala.) No piloto (n=25):

- $\chi$ global: faixa $0.369$–$0.925$, média $0.624$.
- Kruskal–Wallis de $\chi$ entre as 5 famílias: $H=4.988$, $p=0.289$ — **não significativo**. `[DERIVADO]`
- $\operatorname{corr}(\chi,F)=-0.051$; $\operatorname{corr}(\chi,H)=-0.589$; $\operatorname{corr}(\chi,PR)=-0.552$ (Spearman). `[DERIVADO]`

A Tabela seguinte mostra o aliasing diretamente: registros de domínios diferentes com **o mesmo $\chi$** (±0.02) mas $F$ (pressão de anomalia) muito diferente.

| Registro A | $\chi$ | $F$ | Registro B | $\chi$ | $F$ |
|:--|--:|--:|:--|--:|--:|
| `waveform_strain_acoustic` | 0.585 | 0.171 | `astro_catalog_sky` | 0.602 | 0.029 |
| `waveform_strain_acoustic` | 0.585 | 0.171 | `astro_catalog_sky` | 0.603 | 0.056 |
| `waveform_strain_acoustic` | 0.585 | 0.171 | `hep_particle_cascade` | 0.594 | 0.040 |
| `neuro_timeseries_fmri_eeg` | 0.369 | 0.178 | `vector_embeddings_384d` | 0.388 | 0.005 |

`[DERIVADO]` `[INTERPRETACAO]` Um escalar $\chi$ atribui o mesmo "grau de furo" a uma série de strain (ruído quase branco, $H=0.357$), a um catálogo de céu (seleção, $H=0.677$) e a uma cascata de partículas (suporte esparso, $PR=12.24$). Pelo Teorema 1, isso é inevitável: $\chi$ é um covector e o espaço de furos tem dimensão $\ge2$ em cada um desses domínios. A família indexada é a única saída.

### 1.5 Definição formal da família indexada

`[INTERPRETACAO]` Definimos, para o domínio $d$ e o registro $x$:

$$
\boxed{\ \mathcal{M}_-^{(d,k)}(x)=\phi_k\big(r_{d,k}(x)\big)\in[0,1],\qquad k=1,\dots,K_d\ }
$$

com $r_{d,k}$ a base de furos de §1.1 e $\phi_k$ uma normalização monotônica **específica do ramo** (não global). A coleção
$$
\mathbf{M}_-^{(d)}(x)=\big(\mathcal{M}_-^{(d,1)},\dots,\mathcal{M}_-^{(d,K_d)}\big)\in[0,1]^{K_d}
$$
é o **vetor de multi-furos** do domínio. O caso de F1 é $d=\text{genérico}$, $K_d=4$, com $(\phi_1,\dots,\phi_4)$ as identidades de $(\rho,\delta,\chi,\eta)$.

`[INTERPRETACAO]` Três consequências imediatas:

1. **$\mathcal{M}_-$ deixa de ser comparável numericamente entre domínios.** Comparar $\chi$ de astro com $\chi$ de neuro não tem sentido (aliasing, §1.4); compara-se o *perfil* $\mathbf{M}_-^{(d)}$ de um registro contra o perfil de outro registro **do mesmo domínio** (ou contra o nulo do mesmo domínio).
2. **O NSS de F1 precisa ser por ramo.** O escore $\mathrm{NSS}=\bar\rho(1-\hat H)(1-\max_h|\cos|)$ era um produto escalar; na versão indexada, cada ramo $k$ tem seu próprio $\mathrm{NSS}_k$, e a decisão de "estrutura nova" exige **coincidência estruturada entre ramos** (§2.3), não a soma.
3. **$K_d$ é estimável, não postulado.** $K_d$ é o posto efetivo da matriz de resíduos estruturados $[r_{d,1};\dots;r_{d,m}]$ sobre um cluster — o mesmo $\widehat H_{\text{spec}}$ de F1 §2.5 aplicado por ramo. Um domínio com $K_d=1$ (ruído branco) não deve abrir casa; um domínio com $K_d\ge3$ pode.

### 1.6 Por que $K_d\ge2$ nos domínios nomeados (argumento de não-colapso)

`[INTERPRETACAO]` Para cada domínio da tabela §1.3, exibo dois geradores independentes e mostro que nenhum escalar os separa:

- **astro:** $g_{\text{sel}}$ (máscara de linha) e $g_{\text{agg}}$ (binning espectral). $\Pi_{12}$ é invariante a permutação de linhas, logo não vê $g_{\text{sel}}$; mas $g_{\text{agg}}$ é exatamente a perda de $\Pi_{12}$ (F1 Prop. 3). Um escalar $\rho_{\text{spec}}$ mede $g_{\text{agg}}$ e é cego a $g_{\text{sel}}$; um escalar de seleção mediria $g_{\text{sel}}$ e seria cego a $g_{\text{agg}}$. $K_{\text{astro}}\ge2$.
- **neuro:** $g_{\text{time}}$ (fase) e $g_{\text{coin}}$ (correlação de 2ª ordem). $\Pi_{27}$ é média de energia por setor, linear, portanto invariante a permutação dentro do setor (vê $g_{\text{time}}$ só pela variância, não pela fase) e cego a $g_{\text{coin}}$. $K_{\text{neuro}}\ge2$.
- **hep:** $g_{\text{supp}}$ ($\ell_0$) e $g_{\text{agg}}$. Dois vetores com mesmo espectro agregado e suportes diferentes têm o mesmo $\Pi_{12}$ e o mesmo $\rho_{\text{spec}}$, mas $\ell_0$ diferente. $K_{\text{hep}}\ge2$.
- **geo:** $g_{\text{tail}}$ (índice de cauda) e $g_{\text{nonstat}}$ (não-estacionariedade). `kurt_squash` global é um escalar que confunde cauda com não-estacionariedade. $K_{\text{geo}}\ge2$.
- **bio:** $g_{\text{miss}}$ (máscara MNAR) e $g_{\text{comp}}$ (fechamento composicional). `missing_frac` é a média da máscara; duas máscaras com a mesma fração e estruturas diferentes colapsam. $K_{\text{bio}}\ge2$.
- **soberano:** $g_{\text{gauge}}$ (órbita $O(n)\times O(d)$, F1 Prop. 2) e $g_{\text{chassi}}$ (latência/térmica). $\Pi_{12}$ é exatamente invariante ao primeiro e não contém o segundo (F1 §1.4). $K_{\text{soberano}}\ge2$.
- **waveform (controle):** $g_{\text{noise}}$ é isotrópico; o único furo estruturado é $g_{\text{agg}}$. $K_{\text{waveform}}\approx1$ — é o controle negativo do desenho.

`[INTERPRETACAO]` O argumento é de **independência algébrica**, não de medição: cada par de geradores atua em um fator tensorial diferente (linha, coluna, tempo, magnitude, máscara, base). Isso satisfaz a condição (ii) de §1.1. A verificação empírica de que os perfis $\mathbf{M}_-^{(d)}$ realmente se separam é o objeto do teste T6 (§4).

---

## 2. Ponte com camadas dendríticas

### 2.1 Neurônio pontual $\leftrightarrow$ projeção global única $\Pi$

`[INTERPRETACAO]` Um neurônio pontual com soma linear e não-linearidade de disparo calcula
$$
y=\sigma\big(\langle w,x\rangle+c\big),\qquad \sigma:\mathbb{R}\to\mathbb{R}\ \text{monotônica}.
$$
A pré-ativação $u=\langle w,x\rangle+c$ tem diferencial $du=w^\top dx$; o conjunto de perturbações invisíveis ao primeiro ordem é $\ker(w)$, de codimensão 1. Em outras palavras: **o neurônio pontual tem exatamente um "furo" escalar** — uma única direção de surpresa que ele não distingue de outra. Isto é o análogo exato de um Negativo escalar $s=f(\Pi)$ com $m=1$ no Teorema 1.

`[DADO]` F1 §2.1 já mostrou que, para $d\le12$, o núcleo de $\Pi_{12}$ é *inteiramente* a órbita de gauge — um espaço de dimensão $>1$ que nenhum levantamento recupera. `[INTERPRETACAO]` Logo, um motor que usa $\Pi_{12}$ como carta e um escalar como negativo é formalmente um **neurônio pontual**: lê uma direção, tem um núcleo grande, e não pode separar os geradores desse núcleo.

### 2.2 Neurônio dendrítico multicompartimental $\leftrightarrow$ banco de ramos detectores de furos

`[INTERPRETACAO]` Um neurônio com $B$ ramos, cada um com não-linearidade local $\varphi_b$ e condutância de acoplamento $g_b$, calcula
$$
y=\sigma\!\left(\sum_{b=1}^{B} g_b\,\varphi_b\big(\langle w_b,x\rangle\big)+c\right).
$$
O diferencial da pré-ativação é
$$
dy=\sigma'(\cdot)\sum_{b=1}^{B} g_b\,\varphi_b'(u_b)\,w_b^\top dx,
\qquad u_b=\langle w_b,x\rangle.
$$
**Teorema 2 (capacidade do banco dendrítico).** A dimensão das direções residuais detectáveis ao primeiro ordem é
$$
\dim\operatorname{span}\big\{\,w_b:\ g_b\,\varphi_b'(u_b)\neq0\,\big\}\ \le\ B.
$$
Um neurônio pontual ($B=1$) detecta no máximo 1 direção; um banco com $B$ ramos independentes detecta até $B$. Se $\operatorname{span}\{w_b\}$ contém o dual da base de furos $\{r_{d,k}\}_{k=1}^{K_d}$, o banco separa os $K_d$ tipos de furo; se $B<K_d$, não separa.

*Prova.* Imediata da regra da cadeia: o gradiente é combinação linear dos $w_b$ com coeficientes $g_b\varphi_b'(u_b)$; o posto é no máximo $B$, e igual a $B$ se os $w_b$ são independentes e os coeficientes não-nulos. $\square$

`[INTERPRETACAO]` Este é o paralelo formal rigoroso que o operador pediu:

- **soma linear** = projeção global única $\Pi$ = **1 resíduo global** $\ker(\Pi)$;
- **ramos com não-linearidade local** = **banco $\{\mathcal{M}_-^{(d,b)}\}_{b=1}^{B}$**, cada ramo monitorando um tipo de resíduo;
- **gating $g_b$** = o limiar que decide *quando* o ramo contribui;
- **potencial de platô** = $\varphi_b$ com histerese (satélite: $\varphi_b(u)=u$ para $u<\theta$, $\varphi_b(u)=\bar u$ para $u\ge\theta$ com histerese) — uma não-linearidade **supralinear seguida de saturação**;
- **shunting/sublinear** = $\varphi_b(u)=u_+^{p}$ com $p<1$.

`[INTERPRETACAO]` Não há misticismo nisso: é a diferença entre um classificador linear (um hiperplano) e um classificador com features não-lineares por bloco (um banco de hiperplanos). O ganho de um neurônio dendrítico sobre um pontual é, literalmente, o ganho de posto do Teorema 2.

### 2.3 Coincidência estruturada dispara plasticidade; ruído branco não

`[INTERPRETACAO]` A condição de disparo do banco não é "algum ramo alto", é **coincidência estruturada**. Defina a ativação gateada do ramo $b$:
$$
a_b=\mathbb{1}\big[u_b>\theta_b\big]\cdot g_b(u_b),\qquad g_b(u)=\operatorname{sigmoid}\big(\beta(u-\theta_b)\big),
$$
e a coincidência
$$
C(x)=\Big(\prod_{b=1}^{B} a_b\Big)^{1/B}\quad\text{ou}\quad C(x)=\min_{b} a_b .
$$
`[INTERPRETACAO]` Sob ruído branco isotrópico, os $u_b$ são aproximadamente independentes e centrados; a probabilidade de que **todos** os $B$ gates disparem simultaneamente decai como $\prod_b \Pr[u_b>\theta_b]$, que é exponencialmente pequena em $B$ para limiares moderados. Sob um resíduo estruturado novo, os $u_b$ são **correlacionados** (a mesma estrutura latente excita vários ramos), e $C$ é grande. Esta é a tradução formal de "apenas a coincidência estruturada, não ruído branco, dispara plasticidade / proposta de nova casa".

`[DADO]` Esta não é uma analogia biológica importada: o corpus real descreve o mecanismo. Winters & Golding, *Neuron* 98:166–178 (2018), DOI `10.1016/j.neuron.2018.03.001`, no trecho lido: *"iLTP requires NMDAR-mediated calcium influx and action potential firing"*; *"iLTP is proportional to stimulus frequency and number but not fine-scale timing"*; *"iLTP is gated developmentally by reductions in action potential backpropagation"*; e *"Invasion of the dendrites by distally propagating APs (BPAPs) can trigger local calcium influx and long-term plasticity at excitatory and inhibitory synapses that were active just prior to the spike"*. `[DADO]` Isto é, literalmente: (a) um detector local (NMDA + BPAP) de coincidência; (b) um **gate** de desenvolvimento (redução de backpropagation); (c) plasticidade proporcional à **frequência/número**, não ao timing fino — ou seja, o gate integra coincidência estruturada, não ruído de fase. O banco de §2.2 é a versão computacional desse circuito.

`[INTERPRETACAO]` O contraste com ruído branco é o mesmo que F1 §2.5 usou no NSS: ruído branco tem massa residual e novidade, mas **não compressibilidade**; estrutura conhecida tem compressibilidade, mas **não massa nem novidade**; estrutura nova tem as três. No banco, isso vira: ruído branco acende ramos isolados (não-coincidentes); estrutura nova acende **ramos coincidentes**.

### 2.4 Ancoragem nas obras reais de `/content/neuron_2018_corpus.jsonl`

`[DADO]` O corpus tem 959 chunks e 21 arquivos-fonte distintos (11 com `work_title`; 10 sem). As obras com conteúdo dendrítico/compartimental relevante, lidas diretamente, são:

| Obra (título real) | Autores (payload) | Localização real | Trecho lido (paráfrase fiel) | Uso neste documento |
|:--|:--|:--|:--|:--|
| **Glycinergic Inhibitory Plasticity in Binaural Neurons Is Cumulative and Gated by Developmental Changes in Action Potential Backpropagation** | Bradley D. Winters, Nace L. Golding | *Neuron* 98:166–178, 4 abr 2018; DOI `10.1016/j.neuron.2018.03.001` | iLTP exige influxo de Ca²⁺ via NMDAR + disparo; é proporcional a frequência/número, não a timing fino; é gated por redução de backpropagation; BPAPs invadem dendritos e disparam Ca²⁺ local e plasticidade em sinapses ativas logo antes do spike | **Ancora primária** do detector de coincidência local + gate + plasticidade (§2.3) |
| **Complementary Tuning of Na⁺ and K⁺ Channel Gating Underlies Fast and Energy-Efficient Action Potentials in Fast-Spiking Interneurons** | Hua Hu, Fabian C. Roth, David Vandael, Peter Jonas | *Neuron* 98:156–165, 4 abr 2018; DOI `10.1016/j.neuron.2018.02.024` | $g_{Na}$ aumenta >10× ao longo do eixo dendrito–soma–axônio, enquanto $g_K$ é mais uniforme (medianas de $g_K$: 113.1/145.1/115.9/80.0 pS·µm⁻² em axônio proximal/distal/soma/dendrito); usam um modelo de **compartimento único** para simular eficiência energética do AP | **Ancora** da heterogeneidade de ganho por compartimento e do contraste ponto-vs-compartimento |
| **Inter-areal Balanced Amplification Enhances Signal Propagation in a Large-Scale Cortical Network** | Madhura R. Joglekar, Jorge F. Mejias, Guangyu Robert Yang, Xiao-Jing Wang | *Neuron* 98:222–234, 4 abr 2018; DOI `10.1016/j.neuron.2018.02.031` | *"Here we consider the dynamics of a 2 population nonlinear rate model..."*; discute NMDA e *"Gating mechanisms to control propagation"* | **Ancora** de não-linearidade e gating em rede (§2.2–2.3) |
| **A Circuit for Integration of Head- and Visual-Motion Signals in Layer 6 of Mouse Primary Visual Cortex** | Mateo Vélez-Fort et al. | *Neuron* 98:179–191, 4 abr 2018; DOI `10.1016/j.neuron.2018.02.023` | *"intersect the dendritic tree of a subset of RSP cells"*; *"judgments of spatiotemporal coincidence"*; *"L6 could be used to detect unexpected motion events"* | **Ancora** de árvore dendrítica como seletor de entrada e de "evento inesperado" (surpresa) |
| **Role for Wnt Signaling in Retinal Neuropil Development** | Sumeet Sarin et al. | *Neuron* 98:109–126, 4 abr 2018; DOI `10.1016/j.neuron.2018.03.004` | *"rod and cone photoreceptor axons on rod and cone bipolar dendrites, respectively"*; *"Connectivity within the OPL is specific"* | **Ancora** de especificidade ramo-a-ramo (cada dendrito lê um tipo de terminal) |
| **A Hypothalamic Midbrain Pathway Essential for Driving Maternal Behaviors** | Yi-Ya Fang et al. | *Neuron* 98:192–207, 4 abr 2018; DOI `10.1016/j.neuron.2018.02.019` | *"increases in soma size and dendritic length"*; plasticidade dependente de estrogênio | **Ancora** de plasticidade estrutural (morfologia muda com regime) |

`[LIMITE]` O corpus **não** contém as palavras "supralinear", "sublinear", "dendritic spike" nem "NMDA spike"; contém "coincidence detection" apenas em referências de Winters & Golding (Myoga et al. 2014, *Nat. Commun.* 5:3790; Franken et al. 2015, *Nat. Neurosci.* 18:444–452, ambos citados no texto real) e "nonlinear" em Joglekar et al. e numa referência de Active Protection. Portanto, **não atribuo** "potencial de platô" ao corpus: trato-o como construto de modelagem `[INTERPRETACAO]`, ancorado em NMDA/BPAP/gNa-gK, que são os mecanismos realmente descritos.

### 2.5 Ancoragem em `/content/neuro_system_engineering_mathematics`

`[DADO]` O acervo local contém 772 arquivos auditados (`audit.csv`) e um manuscrito-mãe (`manuscripts/livro_vfinal.md`). A âncora mais forte para a ponte dendrítica é a referência bibliográfica real, presente no manuscrito:

> **Aizenbud I., Yoeli D., Beniaguev D., de Kock C.P.J., London M., Segev I.** (2026). *Dendritic morphology and synaptic nonlinearities enhance functional complexity in human cortical neurons.* **PNAS** 123(28), e2533168123. DOI: 10.1073/pnas.2533168123. Dataset HF: `fabricioslv/omnimind-fci-rat-l6-upc-sample`. (`livro_vfinal.md`, l.5554; citado em §8.7.)

`[DADO]` §8.7 do mesmo manuscrito (l.1736–1750) descreve os dois corpos de dados reais: Allen Cell Types com **413 células humanas**, 56 features eletrofisiológicas, $R_I=54$–$310$ MΩ, $\tau=14$–$25$ ms, slope $f$–$I=0{,}175$ Hz/pA, repouso $\approx-69{,}6$ mV; e FCI com **50 simulações** do modelo Rat L6 UPC (NEURON, Poisson ~1000 excitatórias + ~1000 inibitórias, calibrado para ~1 Hz), com morfologias e biophysics de camada 6. `[DADO]` O inventário Phase 2 (F5) confirma que ambos são datasets reais do super-índice: `omnimind-fci-rat-l6-upc-sample` (50×15) e `omnimind-allen-cell-types-human-baseline` (413×54). `[DADO]` As colunas reais do FCI incluem `exc_shape_rows`, `exc_shape_cols`, `inh_shape_rows`, `inh_shape_cols`, `n_spikes`, `output_firing_rate_hz`, `average_somatic_voltage_mv`, `input_average_exc_spikes_per_s` — isto é, **morfologia (shape) e um escalar somático (voltagem média)** no mesmo registro.

`[INTERPRETACAO]` Este dataset é a evidência empírica de que "morfologia dendrítica + não-linearidades sinápticas aumentam complexidade funcional" (título de Aizenbud et al.) e de que o **escalar somático** (`average_somatic_voltage_mv`) coexiste com a **forma multi-ramo** (`exc_shape_*`, `inh_shape_*`). É a versão de dados do par "soma linear vs. banco de ramos" de §2.1–2.2.

`[DADO]` O manuscrito também formaliza operadores de projeção reais que sustentam o formalismo de núcleo/fibra: a **projeção de Stiefel** $P\in V_{47}(\mathbb{R}^{368})$, $\Psi_{Body}=P\cdot\Psi_{Mesh}^{368}$, descrita como *"colapso projetivo não-linear"* (§15.1, l.2101); e o **alinhamento ortogonal de Procrustes via SVD** (§10, l.1848), com similaridade de cosseno média 0,7994. `[DADO]` `graph_math/INDEX_matematica.md` fornece as unidades reais de álgebra linear/espectral que o formalismo usa: Kaplan cap.1 (vetores/matrizes/autovalores), Kaplan cap.7 (séries de Fourier e funções ortogonais), Kreyszig cap.4 (sistemas de EDOs, plano de fase), Kreyszig cap.8 (problemas de autovalor), Kreyszig cap.20 (mínimos quadrados, número de condição).

`[INTERPRETACAO]` A ponte formal, então, tem três pernas reais no acervo: (i) a projeção de Stiefel como precedente de $\Pi$ com núcleo; (ii) Procrustes/SVD como o operador que neutraliza a rotação arbitrária (o análogo de gauge); (iii) FCI/Allen como o dado morfológico-vs-somático. Nada disso é citação de memória: cada item está em arquivo local com linha.

### 2.6 O que `dendritic_morphology.py` realmente é (e o que não é)

`[DADO]` O arquivo `dendritic_morphology.py` **não** implementa um neurônio multicompartimental biofísico. Ele implementa um **grafo de 10 dimensões psíquicas** (Phi→Psi→…→Lambda) e mede:
- `dendritic_depth(W)`: caminho médio mais curto por BFS sobre adjacência binária `W>0.01` (l.52–78);
- `morphology_score(W)=1-\text{depth}/9` (l.81–85);
- `prune_deep_connections`: atalhos de comprimento 2 e 3 **ao longo do eixo funcional** (l.88–130);
- `evolve_morphology`: EA restrito a pares permitidos $i\to i+1,i+2,i+3$ (l.133–210);
- `_snr_discrimination`: dinâmica $x\leftarrow\tanh(Wx+u)$ entre dois atratores, 5 sementes (l.264–303).

`[DADO]` O próprio documento F2 (§1.2) afirma: *"A camada dendrítica é um modelo de topologia de um grafo de 10 subsistemas, não uma camada neural do transformer. Ela não lê ativações do Gemma; lê uma matriz W de projeto."* `[DADO]` E registra INC-1: atalhos aleatórios quebravam a estrutura e davam SNR 0.08 (F2 §1.2; F3 l.145).

`[LIMITE]` Portanto, a ponte entre `dendritic_morphology.py` e o banco de furos é **estrutural/formal**, não uma reutilização literal de código. O arquivo fornece três coisas que o banco precisa: (a) a noção de que **profundidade/roteamento** determina discriminabilidade; (b) a restrição de que **conexões só podem ser feitas ao longo do eixo funcional** (nunca entre dimensões rivais) — o análogo de "gating deve respeitar a topologia do domínio"; (c) o teste de discriminação por SNR entre atratores. O que ele **não** fornece é a não-linearidade de ramo $\varphi_b$; essa é uma extensão proposta (§3), não código existente. Dizer o contrário seria alucinação.

### 2.7 Tabela de paralelo formal (sem misticismo)

| Objeto biológico/computacional | Objeto formal neste documento | Onde está ancorado |
|:--|:--|:--|
| Soma linear, um potencial de ação | $\Pi$ única, $\ker(\Pi)$ de codimensão 1, 1 resíduo global | §2.1; F1 Prop. 2 |
| Ramo dendrítico com NMDA/BPAP | detector local $\varphi_b(\langle w_b,x\rangle)$ com gate $g_b$ | Winters & Golding 2018 (real) |
| Gradiente de $g_{Na}$ dendrito→soma→axônio | ganho $g_b$ específico do ramo | Hu et al. 2018 (real) |
| Plasticidade local (iLTP) | atualização de $w_b$ quando $C(x)>\tau$ | Winters & Golding 2018 (real) |
| Morfologia (shape) + voltagem somática | `exc_shape_*`/`inh_shape_*` + `average_somatic_voltage_mv` | FCI dataset (real, F5; §8.7) |
| Profundidade do grafo / atalhos funcionais | restrição de gating à topologia do domínio | `dendritic_morphology.py` l.88–130; F2 INC-1 |
| coincidência estruturada | $C(x)=\min_b a_b$ (ou média geométrica) | §2.3 |
| ruído branco | $u_b$ independentes ⇒ $C\approx0$ | §2.3; F1 §2.5 |

---

## 3. Acoplamento ao `omni_worker` (`build_dodecatiad_superindex.py` v1.2/v1.3) e ao i5

### 3.1 Contrato de separação (worker vs. soberano)

`[INTERPRETACAO]` A camada `DendriticNegativeBank` deve viver no **worker**, não no soberano. Razões:

1. `[DADO]` O motor já é `v1.1.0-phase2` e produz o `superindex_catalog.parquet`; o pós-passe do negativo (F1 §4.1) é naturalmente um estágio do worker.
2. `[DADO]` O i5/`dendritic_morphology.py` opera sobre a matriz $W$ de 10 dimensões do Freud10D e sobre o runtime somático; misturá-lo ao pós-passe do catálogo violaria a separação que F2 §1.2 e F1 §4.3 exigem (`raw_payload_is_primary_evidence`, `single_truth_mode: false`).
3. `[INTERPRETACAO]` A interface é **unidirecional e read-only**: o worker escreve apenas escalares derivados (nenhum payload bruto), e o i5 consome as propostas via um arquivo de contrato. O i5 nunca escreve no Parquet; o worker nunca chama o Freud10DSystem.

### 3.2 `DendriticNegativeBank`: ramos, não-linearidades e gating

`[INTERPRETACAO]` Proposta de banco com $B=8$ ramos, cada um um detector de um tipo de furo, sobre o vetor do Sobre-Índice (`d12,d13,d15,d27,q19` + `svns_*` + `spectral_entropy` + `pr_effective`):

| Ramo $b$ | Sinal de entrada $u_b$ | $\varphi_b$ (não-linearidade) | Furo detectado | Disponível hoje? |
|:--|:--|:--|:--|:--|
| `b1_agg` | $\rho_{\text{spec}}$ (ou `residual_energy_unexplained`) | identidade + $\tanh$ | perda de agregação espectral | **não** no Parquet piloto (só no motor v1.1.0) |
| `b2_ctx` | $\rho_{\text{ctx}}$ (Nadaraya–Watson sobre $w$) | identidade | resíduo frente ao atlas | **não** (pós-passe) |
| `b3_time` | $\chi$ (JS D15×D27) | identidade | discordância temporal | **sim** (recomputável de `d12`,`d27`) |
| `b4_tail` | `svns_F` | $\tanh(\beta F)$ saturante | cauda/anomalia | **sim** |
| `b5_sparse` | `pr_effective`, `num_cols` | $\log(1+\cdot)$ sublinear | esparsidade/suporte | **sim** |
| `b6_entropy` | `spectral_entropy` | identidade | compressibilidade | **sim** |
| `b7_missing` | `1-\text{missing\_frac}` (se disponível) | identidade | máscara MNAR | **não** no Parquet (não persistido) |
| `b8_chassi` | $\delta_{\text{chassi}}$ | identidade | órfão de chassi | **não** (sem join, F1 §1.4) |

`[INTERPRETACAO]` Gates: $g_b(u)=\operatorname{sigmoid}\big(\beta_b(u-\theta_b)\big)$ com $\theta_b$ calibrado **por domínio** no atlas de treino (não global). Coincidência: $C(x)=\big(\prod_{b\in\mathcal{B}_{\text{ativo}}}g_b\big)^{1/|\mathcal{B}_{\text{ativo}}|}$, restrita aos ramos disponíveis. Plasticidade/proposta: se $C(x)>\tau_C$ **e** o ramo $b$ tem $\mathrm{NSS}_b$ acima do nulo de permutação do mesmo domínio, o ramo contribui para uma `AdmissibilityProposal` de abertura de casa.

`[INTERPRETACAO]` Esta é a tradução direta do Teorema 2: o banco só supera o escalar se os $w_b$ (aqui, os funcionais $r_{d,b}$) forem independentes e os gates não forem colineares. Se todos os ramos forem funções afins do mesmo $\rho$, o posto é 1 e o banco degenera — exactamente o que T6 deve falsificar (§4).

### 3.3 Colunas exatas a adicionar (v1.3)

`[INTERPRETACAO]` Sobre o esquema de F1 §4.1, acrescentar:

| Coluna | Tipo | Fórmula | Nulo quando |
|:--|:--|:--|:--|
| `negative_bank_b1..b8` | `float32[8]` | $\mathcal{M}_-^{(d,b)}=\phi_b(r_{d,b})$ | ramo indisponível → `NaN` na posição, com flag |
| `negative_bank_gate` | `float32[8]` | $g_b(u_b)$ | idem |
| `negative_bank_coincidence` | `float32` | $C(x)$ sobre ramos disponíveis | $<2$ ramos disponíveis → `NaN` |
| `negative_bank_k_eff` | `int8` | posto efetivo de $[r_{d,1};\dots;r_{d,B}]$ no cluster | cluster $<m_0$ → `NaN` |
| `negative_bank_domain` | `string` | $d$ (de `payload_family`) | nunca |
| `negative_bank_provenance` | `string` | ex. `b1:missing;b8:unjointed;d=15` | nunca |

`[DADO]` Regra de integridade herdada de F1 §4.1: `NaN` é informação, nunca imputação; `negative_bank_coincidence` é propriedade de cluster/registro com $\ge2$ ramos, não de linha isolada.

### 3.4 Algoritmo do pós-passe (executável)

`[INTERPRETACAO]` Pseudo-código (a implementar em `scripts/dendritic_negative_bank.py`, sem tocar no motor existente):

```
1. Ler superindex_catalog.parquet (Phase 2, 44 datasets).
2. Para cada registro r:
   a. reconstruir u_b a partir de d12/d27/svns/pr/H (e, se presentes, rho_spec/rho_ctx).
   b. padronizar u_b POR DOMÍNIO (média/desvio do payload_family no atlas de treino).
   c. aplicar phi_b e gate g_b com theta_b por domínio.
3. Construir matriz R (n x B) de resíduos; por cluster (payload_family x schema_sha256):
   a. k_eff = posto efetivo (participation ratio) de R centrado.
   b. NSS_b = rho_b * (1 - H_spec(R_b)) * (1 - max_h |cos(R_b, e_h)|).
4. C = média geométrica dos gates ativos; se C > tau_C e NSS_b > nulo_b: emitir proposta.
5. Escrever colunas negative_bank_*; NaN onde indisponível; provenance_flags.
6. NÃO alterar d12..q19, svns_*, nem qualquer coluna existente.
```

`[INTERPRETACAO]` Complexidade: $\mathcal{O}(N B)$ para os gates e $\mathcal{O}(N_{\text{cluster}} B^2)$ para o posto — desprezível frente ao $\mathcal{O}(N k d^2)$ do pós-passe de F1.

### 3.5 Regra de proposta, MDL e `candidate_versions_mode: true`

`[DADO]` F1 §3.2 registra que o sistema opera com `candidate_versions_mode: true` e que a genealogia D15/D27 é um precedente real de expansão por necessidade (F1 §3.2, citando F1/F2 do doc anterior). `[INTERPRETACAO]` A regra de abertura passa a ser **por ramo**:

$$
\text{(i) }\ \mathrm{NSS}_b(C)>\tau\,\mathrm{NSS}_b(C^{\pi});\quad
\text{(ii) }\ m\ge m_0=8;\quad
\text{(iii) }\ \text{estabilidade em }\ge3\text{ ciclos};\quad
\text{(iv) }\ \Delta^*=\arg\min_{\Delta\in\{1,2,3\}}\mathcal{C}\big(\mathcal{M}_-^{(C)}\mid D_{12+\Delta}\big).
$$

`[INTERPRETACAO]` A diferença em relação a F1 é que (i)–(iii) são avaliados **por ramo** $b$, e (iv) escolhe $\Delta$ pelo comprimento de código do vetor de multi-furos, não de um escalar. Um domínio com $K_d=2$ pode propor $D_{14}$; um domínio com $K_d=1$ (ruído) não propõe nada. O banco **propõe**; o veto continua em `3a-O`, que F1 §3.4 registra como não existente. `[LIMITE]` Portanto, hoje o banco pode registrar e testar, não governar.

### 3.6 Interface com o i5 sem modificar o soberano

`[INTERPRETACAO]` O i5 (`dendritic_morphology.py`) continua sendo o modelo de topologia do grafo psíquico 10D. A integração é por **artefato**, não por importação:

- o worker grava `data/dodecatiad_superindex_phase2/dendritic_bank_proposals.json` (lista de `{domain, branch, k_eff, NSS, C, delta_star, provenance}`);
- o i5 lê esse arquivo como *input* read-only para modular `morphology_score`/`prune_deep_connections` no próximo ciclo, e registra a decisão no seu próprio log;
- nenhum módulo do soberano importa `scripts/build_dodecatiad_superindex.py`; nenhum script do worker importa `src/consciousness/freud10d/*`.

`[DADO]` Esta separação é coerente com F2 §1.2 (a camada dendrítica não lê ativações do transformer) e com F1 §4.3 (o negativo é metadado derivado, não substitui o dado bruto).

---

## 4. Experimento falsificável T6 (Multi-Furo Dendrítico vs. Resíduo Escalar Único)

### 4.1 Hipóteses

`[INTERPRETACAO]`

- $H_0$ (nula): o `DendriticNegativeBank` **não** acrescenta discriminação além do melhor resíduo escalar único; qualquer ganho observado é compatível com ruído de rotulagem/permutação.
- $H_1$: o banco separa melhor que o escalar único as três populações — (a) ruído branco, (b) domínios conhecidos, (c) sub-regimes estruturalmente novos — porque o espaço de furos tem $K_d\ge2$ (Teorema 1) e o banco tem posto $B\ge K_d$ (Teorema 2).

### 4.2 Populações (reais, não sintéticas onde possível)

`[DADO]` A Fase 2 tem 44 alvos públicos, 9 famílias, 3 classes epistêmicas (F5; contagem `[DERIVADO]` no Apêndice B.1). Definem-se:

| População | Definição operacional | Fonte real |
|:--|:--|:--|
| **P_white** (ruído) | (a) os 3 datasets `waveform_strain_acoustic` (GW/áudio), incluindo `gravitational-wave-autoencoders` 25 003×16 384; (b) 20 surrogados por permutação **independente de colunas** de cada registro; (c) ruído i.i.d. $\mathcal{N}(0,1)$ com mesmo $(n,d)$ | F5; F1 §4.2 T4 |
| **P_known** (domínios) | os 44 datasets com rótulo `payload_family` (9 classes) e `epistemic_class` (3 classes) | F5; F4 `classify_repo` |
| **P_novel** (sub-regime novo) | partições *held-out* por `repo_id` e por `schema_sha256`: um registro é "novo" se, no atlas de treino, (i) seus 5-NN vêm de outra família **e** (ii) $\mathrm{NSS}_b$ excede o nulo de permutação do mesmo domínio em $\ge2$ ramos. Operacionaliza "estrutura ainda sem nome" sem usar rótulo humano | F1 §2.5; §1.5 |

`[LIMITE]` P_novel não é um conjunto de rótulos verdadeiros: é uma *construção* a partir do próprio escore. Para evitar circularidade, o T6 usa **validação cruzada por repo**: o atlas é treinado em 80% dos repos e o escore é avaliado nos 20% nunca vistos; a "novidade" é definida **antes** de olhar o alvo, por distância no positivo + compressibilidade do resíduo.

### 4.3 Features: escalar único vs. banco

`[INTERPRETACAO]` Para comparar de forma justa, ambos os modelos recebem o **mesmo** vetor positivo $P(x)=[d12;(1-\cos\text{ ao atlas});H;PR;F]$ padronizado. A diferença é só o negativo:

- **Modelo S (escalar único):** $P(x)\oplus s(x)$, com $s(x)$ = melhor escalar único escolhido por validação (candidatos: $\rho$, `negative_structuredness`, $\chi$, $F$, $H$, $PR$). Escolha do melhor escalar é parte do baseline, não um espantalho.
- **Modelo D (banco dendrítico):** $P(x)\oplus[\mathcal{M}_-^{(d,1)},\dots,\mathcal{M}_-^{(d,B)}]\oplus C(x)$, com $\varphi_b$ e $g_b$ de §3.2, e $B=8$ (ramos indisponíveis → `NaN` + máscara de disponibilidade).

`[INTERPRETACAO]` Classificadores: (i) 1-NN com distância euclidiana em $z$-score (a métrica que F1 §1.5 declarou correta, não cosseno); (ii) regressão logística multinomial com regularização $L_2$; (iii) Random Forest como sonda não-linear. Reportar os três, com o mesmo split.

### 4.4 Procedimento e nulos (pré-registrado)

`[INTERPRETACAO]` Para cada repetição $r=1,\dots,200$:

1. **Split por repo** (não por linha): 80% repos treino / 20% teste, estratificado por família. Isso impede que variantes do mesmo repo vazem.
2. **Atlas** = registros de treino. Para cada teste $x$: computar $P(x)$, $s(x)$, $\mathbf{M}_-^{(d)}(x)$, $C(x)$.
3. **Nulos:**
   - $N_1$: permutação independente de colunas dentro de cada laje (destrói alinhamento entre canais, preserva marginais) → gera $x^{\pi}$; recalcular tudo.
   - $N_2$: permutação de **rótulos de ramo** (embaralha qual sinal alimenta qual $\varphi_b$) → testa se a *estrutura de gating* importa, não só o número de features.
   - $N_3$: ruído i.i.d. com mesmo $(n,d)$ → o nulo espectral de F1 §4.2 (Marchenko–Pastur para $\rho_{\text{spec}}$).
4. **Métricas:**
   - $A_{\text{white}}$: AUC de separar P_white de P_known (quanto maior, melhor o detector de ruído).
   - $A_{\text{known}}$: acurácia balanceada de 9 classes em P_known.
   - $A_{\text{novel}}$: AUC de separar P_novel de P_known.
   - $\Delta = A_D-A_S$ para cada métrica.
   - $\tau_K$ de Kendall entre as ordenações induzidas por $D$ e $S$ (redundância).

### 4.5 Critério explícito de rejeição de $H_0$

`[INTERPRETACAO]` **T6 PASS (rejeita $H_0$)** se, e somente se, todas valem:

1. **Ganho em ruído:** $A_{\text{white}}(D)-A_{\text{white}}(S)\ \ge\ 0.10$, com IC95% bootstrap (200 reamostragens por repo) excluindo 0.
2. **Ganho em domínios:** $A_{\text{known}}(D)-A_{\text{known}}(S)\ \ge\ 0.05$.
3. **Ganho em novidade:** $A_{\text{novel}}(D)-A_{\text{novel}}(S)\ \ge\ 0.10$.
4. **Não-redundância:** $\tau_K(D,S)<0.70$.
5. **Especificidade do gating:** $A_{\text{white}}(D)$ cai ao menos $0.05$ sob $N_2$ (permutação de ramos), provando que a estrutura de ramos — não só a dimensionalidade — carrega o sinal.
6. **Correção de múltiplas comparações:** BH-FDR $\alpha=0.01$ sobre as 3 métricas principais.

**T6 FAIL (não rejeita $H_0$)** se qualquer: $\Delta A_{\text{white}}<0.03$; ou $\Delta A_{\text{known}}<0.02$; ou $\Delta A_{\text{novel}}<0.03$; ou $\tau_K\ge0.85$; ou o modelo $D$ não supera o melhor escalar em **nenhuma** das três métricas.

**T6 INCONCLUSIVE** se o Parquet Phase 2 não existir, ou se $<2$ ramos estiverem disponíveis para um domínio, ou se o poder for insuficiente (ver §4.7).

`[INTERPRETACAO]` O critério é **comparativo e pré-registrado**: não há limiar absoluto de NSS (F1 §2.5 mostrou que a escala varia 0.13–0.48). Tudo é relativo ao nulo do mesmo domínio e ao baseline escalar escolhido por validação.

### 4.6 Tabela de decisão

| Cenário observado | Leitura | Veredito |
|:--|:--|:--|
| $D$ supera $S$ em ruído, domínio e novidade; $N_2$ derruba $D$ | banco dendrítico carrega estrutura de furos | **PASS** |
| $D\approx S$ em tudo | o "multi-furo" é redundante; o escalar basta | **FAIL** ($H_0$ sobrevive) |
| $D$ só supera em domínio, não em novidade | banco é um bom classificador supervisionado, não um detector de furo | **FAIL** parcial |
| $D$ supera em novidade, mas $N_2$ não derruba | ganho é dimensional, não de gating | **FAIL** (mecanismo errado) |
| Phase 2 ausente / $<2$ ramos | não executável | **INCONCLUSIVE** |

### 4.7 Executabilidade real hoje (e o que falta)

`[DADO]` O diretório `data/dodecatiad_superindex_phase2/` está **vazio** (F5). O único catálogo materializado é o piloto de 25 registros/5 famílias (F6), e ele tem **27 colunas**, sem `residual_energy_unexplained`, `cross_version_discordance` nem `negative_structuredness` — embora o motor v1.1.0 as calcule (F4 l.232–239). `[DADO]` Isto é uma inconsistência de schema real: o código produz as colunas, o Parquet piloto não as contém.

`[DERIVADO]` Dry-run no piloto (Apêndice B.2), usando `χ` recomputado + `H` + `F` + `PR` como banco mínimo e `d12` como positivo:

| Modelo | Acurácia 1-NN LOO (5 famílias) |
|:--|--:|
| `d12` apenas (positivo) | 0.760 |
| `d12` + escalar `χ` | 0.720 |
| `d12` + banco `(χ,H,F,PR)` | 0.760 |
| melhor escalar único `PR` | 0.680 |
| `I`+`PR` | 0.720 |

`[DERIVADO]` No piloto, o banco **não** supera o positivo sozinho (0.760 vs 0.760) e o escalar `χ` até piora (0.720). Isto **não refuta** $H_1$: $n=25$, 5 famílias, uma com $n=1$, e o teto é 0.960; o poder é baixo (F1 §4.2 já dizia isso de T5). `[LIMITE]` O piloto é um dry-run de plumbing, não o teste. T6 só tem poder na Fase 2 (44 datasets, 9 famílias).

`[INTERPRETACAO]` Para executar T6 de fato, é preciso: (1) rodar `python scripts/build_dodecatiad_superindex.py --phase2-public --out-dir data/dodecatiad_superindex_phase2` (44 alvos); (2) implementar `scripts/dendritic_negative_bank.py` com os 8 ramos e `NaN`-discipline; (3) rodar o protocolo §4.4 com splits por repo e os três nulos. Nenhum download novo é necessário: os repos são os 44 do inventário F5.

### 4.8 Pré-registro

`[INTERPRETACAO]` Congelar antes de rodar: (i) a lista dos 44 repos e o split por repo (semente 42); (ii) a escolha do melhor escalar por validação interna apenas no treino; (iii) $\tau=2$, $m_0=8$, $\alpha=0.01$, BH-FDR; (iv) as 3 métricas e os 6 critérios de §4.5; (v) a definição de P_novel por distância+compressibilidade, **sem** usar o rótulo de família no teste. Qualquer mudança após ver o resultado invalida o teste.

---

## 5. Limites

1. `[LIMITE]` **Phase 2 não materializada.** O diretório está vazio (F5); o único catálogo é o piloto de 25 registros (F6). T6 é desenho executável, não resultado.
2. `[LIMITE]` **Schema gap.** O motor v1.1.0 calcula `residual_energy_unexplained`, `cross_version_discordance`, `negative_structuredness` (F4), mas o Parquet piloto tem 27 colunas e não as contém (F6). T6 exige regeneração ou recomputação explícita.
3. `[LIMITE]` **Poder estatístico.** $n=25$, 5 famílias, uma com $n=1$; o dry-run não distingue banco de escalar (0.760 vs 0.760). Nenhuma conclusão sobre $H_1$ pode ser tirada do piloto.
4. `[LIMITE]` **Chassi ausente.** $\delta_{\text{chassi}}$ é `NaN` sem join (F1 §1.4); o ramo `b8` fica indisponível, e a metade somática da tese não é testada pelo motor.
5. `[LIMITE]` **D13 nativo ausente em 93.5% da malha** (190/2909 coleções; F1 Cor. 1.1). O ramo temporal usa incrementos D15×D27, não D13.
6. `[LIMITE]` **`dendritic_morphology.py` é grafo 10D, não neurônio biofísico.** Não implementa $\varphi_b$, nem compartimentos, nem NMDA. A ponte é formal; o código do banco é uma extensão nova, não reutilização.
7. `[LIMITE]` **Aizenbud et al. 2026 lido via manuscrito, não via PDF.** A referência, o DOI e os dados FCI/Allen foram lidos em `livro_vfinal.md` (§8.7, l.5554; l.1736–1750) e no inventário F5; o PDF do PNAS não está em `raw_pdfs` (busca por "Aizenbud"/"dendrit" em `audit.csv` retornou 0). Não afirmo ter lido o artigo.
8. `[LIMITE]` **`audit.csv` é biblioteca heterogênea.** 772 arquivos, 767 nomes únicos, majoritariamente neurociência/biomedicina/química computacional; não é um corpus curado de dendritos. As âncoras dendríticas vêm do corpus Neuron 2018 e do manuscrito, não de um subconjunto "dendrítico" do audit.
9. `[LIMITE]` **O banco não governa.** `3a-O` não existe (F1 §3.4); a proposta é `3a-R`. Registro ≠ efetivação.
10. `[LIMITE]` **A tese central é interpretativa.** "O negativo é multi-furo por domínio" é demonstrado algebricamente (Teorema 1) e motivado por aliasing medido (pilot), mas a superioridade preditiva do banco só será medida em T6.

---

## Apêndice A — Reprodutibilidade

### A.1 Comandos executados (todos locais)

```bash
# 1) inventário e contagem real da Fase 2 (44 alvos)
cd /content/omni_worker && python - <<'EOF'
import json,collections,sys
d=json.load(open('data/hf_parquet_schemas_20261206.json'))
sys.path.insert(0,'scripts'); from build_dodecatiad_superindex import classify_repo
pub=[]
for it in d:
    if it.get('private'): continue
    s=it.get('sample_schema') or {}
    if s.get('num_rows',0)<2 or s.get('num_cols',0)<1: continue
    cols=[c[0] for c in (s.get('cols_head') or [])]
    pub.append((it['id'],*classify_repo(it['id'],cols)))
print(len(pub), collections.Counter(x[1] for x in pub))
EOF

# 2) chi recomputado + tabela por família + LOO 1-NN (piloto)
cd /content/omni_worker && python - <<'EOF'
import pandas as pd,numpy as np
df=pd.read_parquet('data/dodecatiad_superindex_pilot/superindex_catalog.parquet')
V=lambda c: np.vstack(df[c].apply(lambda x: np.asarray(x,float)))
d12,d27=V('d12_vec'),V('d27_vec')
def chi(a,b):
    a=a/(a.sum()+1e-12); x=np.interp(np.linspace(0,1,15),np.linspace(0,1,12),a); x/=x.sum()+1e-12
    p=b[12:27]; p/=p.sum()+1e-12; return .5*np.abs(x-p).sum()
df['chi']=[chi(d12[i],d27[i]) for i in range(len(df))]
print(df.groupby('payload_family').agg(chi=('chi','mean'),H=('spectral_entropy','mean'),
      PR=('pr_effective','mean'),F=('svns_F','mean')).round(4))
EOF

# 3) corpus: obras e trechos (959 chunks, 21 arquivos-fonte)
python - <<'EOF'
import json,collections
t=collections.OrderedDict()
for line in open('/content/neuron_2018_corpus.jsonl'):
    o=json.loads(line); t.setdefault(o['payload'].get('work_title'),o['payload'].get('author'))
print(len(t)); [print(k,'||',v) for k,v in t.items()]
EOF
```

### A.2 Valores derivados citados

- $\chi$ recomputado: faixa 0.369–0.925, média 0.624; Kruskal $H=4.988$, $p=0.2886$.
- Correlações de Spearman: $\chi$–$F$ = −0.051; $\chi$–$H$ = −0.589; $\chi$–$PR$ = −0.552.
- Perfil padronizado por família (média $z$): astro $(0.01,0.57,-0.25,-0.28)$ em $(\chi,H,F,PR)$; hep $(-0.16,0.69,-0.54,0.87)$; neuro $(0.12,-0.33,0.00,-0.56)$; vector $(-2.04,1.82,-0.79,3.27)$; waveform $(0.37,-1.24,0.91,-0.58)$.
- Aliasing: waveform $\chi=0.585,F=0.171$ vs astro $\chi=0.602,F=0.029$; vs hep $\chi=0.594,F=0.040$; neuro $\chi=0.369,F=0.178$ vs vector $\chi=0.388,F=0.005$.
- LOO 1-NN: `d12` 0.760; `d12+χ` 0.720; `d12+banco` 0.760; escalares isolados: $\chi$ 0.360, $H$ 0.440, $F$ 0.400, $PR$ 0.680, $I$ 0.480; `I+PR` 0.720.

### A.3 Fase 2 (contagem real)

`[DERIVADO]` 44 alvos públicos; famílias: `neuro_timeseries_fmri_eeg` 15, `bio_genomics_structural` 8, `astro_catalog_sky` 6, `sovereign_runtime_telemetry` 5, `waveform_strain_acoustic` 3, `vector_embeddings_384d` 3, `hep_particle_cascade` 2, `geo_spatial` 1, `tabular_general` 1. Classes epistêmicas: `A_native_physical` 22, `B_homomorphic_structural` 17, `C_structural_formal_projection` 5.

---

## Apêndice B — Achados de auditoria (inconsistências reais)

1. `[DADO]` O help de `--phase2-public` diz "46 public HF Parquet datasets" (F4 l.440), mas o filtro real do inventário produz **44** (F5, Apêndice A.3). O número 44 do operador está correto para o inventário atual; 46 é uma promessa de help desatualizada.
2. `[DADO]` O motor v1.1.0 retorna `residual_energy_unexplained`, `cross_version_discordance` e `negative_structuredness` (F4 l.232–239), mas o `superindex_catalog.parquet` piloto tem 27 colunas e **não** as contém (F6). Ou o Parquet foi gerado por uma versão anterior, ou o `build_records` as descartou. Isso precisa ser resolvido antes de T6.
3. `[DADO]` `data/dodecatiad_superindex_phase2/` está vazio; não há `phase2_public_falsifiable_tests_20261206.json`. A Fase 2 não foi executada neste snapshot.
4. `[DADO]` O corpus Neuron 2018 tem 21 arquivos-fonte, mas 10 sem `work_title` (incluindo a preview "A Neural Circuit Driving Maternal Behaviors", DOI `10.1016/j.neuron.2018.03.025`). A contagem "11 obras" em §2.4 é só as com título; a extração por `source_file` recupera 21 arquivos-fonte.
5. `[DADO]` `audit.csv` tem 772 linhas e 767 nomes únicos; 5 nomes repetem. Não há PDF de Aizenbud/FCI/dendritos no acervo (busca por nome: 0). A âncora é o manuscrito + inventário HF, não o PDF.

---

## Apêndice C — Síntese em uma página

`[INTERPRETACAO]`

1. **O Negativo é uma família, não um escalar.** Um escalar tem núcleo de codimensão 1 (Teorema 1); domínios com $K_d\ge2$ geradores independentes (astro: seleção+agregação; neuro: fase+coincidência; hep: suporte+agregação; geo: cauda+não-estacionariedade; bio: máscara+composição; soberano: gauge+chassi) não podem ser resumidos por um número. A família $\{\mathcal{M}_-^{(d,1)},\dots,\mathcal{M}_-^{(d,K_d)}\}$ é a única representação sem aliasing.
2. **O aliasing é medido, não só provado.** No piloto, $\chi=0.585$–$0.602$ é compartilhado por waveform (ruído), astro (seleção) e hep (suporte) com $F$ variando 0.14; um escalar os confunde.
3. **A ponte dendrítica é o Teorema 2.** Soma linear = 1 direção detectável; $B$ ramos independentes = até $B$ direções. O neurônio dendrítico é, formalmente, um banco de detectores de furos locais; o gate de coincidência $C(x)$ é o que separa estrutura nova de ruído branco. Isso está ancorado em Winters & Golding 2018 (NMDA+BPAP+gate), Hu et al. 2018 ($g_{Na}$/$g_K$ por compartimento) e Aizenbud et al. 2026 (morfologia + não-linearidades → complexidade; dataset FCI/Allen real).
4. **`dendritic_morphology.py` contribui topologia, não biophysica.** Ele dá profundidade/roteamento/restrição funcional; o banco acrescenta $\varphi_b$ e $g_b$. Não confundir os dois.
5. **T6 é o juiz.** Um banco de 8 ramos sobre o Sobre-Índice, comparado ao melhor escalar único, com splits por repo e três nulos, decide se o multi-furo é real ou redundante. Critério pré-registrado: ganho $\ge0.10$ em ruído e novidade, $\ge0.05$ em domínio, $\tau_K<0.70$, e queda sob permutação de ramos. Hoje: desenho executável; Phase 2 vazia; piloto sem poder.
