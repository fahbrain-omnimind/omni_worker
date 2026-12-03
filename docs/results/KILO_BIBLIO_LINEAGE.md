# KILO BIBLIO Lineage — arXiv:2610.22474v1 (Naiman, Astronomy VQA) × Nosso Benchmark

**Date:** 2026-12-03
**Working directory:** `/content/omni_worker`
**Fonte primária:** `staging/biblio_20261203/2610.22474v1.txt` (arXiv:2610.22474v1 [cs.CV], 15 Oct 2026, J. P. Naiman, School of Information Sciences, UIUC).
**Termos de comparação:** `docs/results/KILO_BATCH11_AUDIT.md`, `src/omni_coworker/cosmophysics/benchmark.py`, `scripts/gaia_dr4_to_hf_parquet.py`.

> Tags epistêmicos (AGENTS.md): **[DADO]** = lido/recomputado de arquivo com fonte; **[DERIVADO]** = calculado a partir de dados; **[INTERPRETAÇÃO]** = leitura crítica; **[LIMITE]** = restrição conhecida. Nenhum número é fabricado; toda citação traz a origem.

---

## 1. Síntese fiel do paper 2610.22474v1

### 1.1 Identificação

- **Título:** *Star Light, Star Bright: Can Multimodal Models Parse an Astronomy Visual Question Answering Dataset Right?* **[DADO]** (linhas 1–2)
- **Autor:** J. P. Naiman (University of Illinois, Urbana-Champaign). **[DADO]** (linhas 3–6)
- **arXiv:** 2610.22474v1 [cs.CV], 15 Oct 2026. **[DADO]** (linha 90)
- **Artefatos:** código `github.com/jnaiman/SkyImagesWASP2026`; dataset `huggingface.co/datasets/ReadingTimeMachine/astro_sky_image_vqa`. **[DADO]** (linhas 32–37)

### 1.2 Dataset

- **2001 figuras parcialmente sintéticas**, divididas igualmente entre três tipos (667 cada): (a) *contour plots*; (b) imagens reais de telescópio do **NASA SkyView**; (c) imagens de céu "fake" (GMM — *gaussian mixture model*) que compartilham eixos/escalas angulares das reais mas tiram cores de um GMM. **[DADO]** (linhas 16–22, 127–139, 243–245)
- **47.357 perguntas** no total. **[DADO]** (linha 22, 245)
- Cada figura é liberada em duas condições: **pristine** e com **degradação de "page-aging"** (*archive-light*) que imita o corpus astronômico histórico. **[DADO]** (linhas 23–25, 193–221)
- **Geração:** matplotlib (Hunter, 2007); estilo/colormap/DPI/aspect/fontes aleatórios; títulos e rótulos minerados do arχiv; *bounding boxes* de pixel por elemento; rejeição/re-amostragem se rótulos saem do canvas ou caixas se sobrepõem. **[DADO]** (linhas 112–126)
- **Céu real:** *cutouts* via **SkyView** (McGlynn et al., 1996) através de *astroquery* (Ginsburg et al., 2019), WCS via *astropy*; FOV/scale de SIMBAD (Wenger et al., 2000) ou do próprio SkyView; cache 300×300; *log stretch* com *clip* no percentil 99; ~20% das imagens reais declaram unidades físicas (BUNIT — Jy/beam, MJy/sr, K, Rayleighs). **[DADO]** (linhas 140–183)
- **Céu GMM (controle):** mesma distribuição de tamanhos angulares, pixels e escala de cor das reais; serve para **isolar** se o erro vem da convenção de eixos RA/DEC (compartilhada) ou da fonte da imagem (que difere). **[DADO]** (linhas 130–139, 161–173)
- **Page-aging:** *Augraphy* (Groleau et al., 2023), três fases (ink/paper/post); preset *archive-light* com **11 efeitos** (Tabela 3), 2/3 das imagens convertidas para *grayscale* (realizado 65%). **[DADO]** (linhas 202–221, 1087–1122, 1171–1186)

### 1.3 Modelos testados (low-cost proprietary LMMs)

- **GPT-5.4-nano** (OpenAI, 2026), *default* reasoning/verbosity. **[DADO]** (linhas 249–250)
- **Gemini-3.5-flash-lite** (Google DeepMind, 2026), `thinking_level=minimal`. **[DADO]** (linhas 251–252)
- **Claude-Haiku-4.5** (Anthropic, 2025), *thinking* desabilitado. **[DADO]** (linhas 253–254)
- **[LIMITE] Inconsistência interna do paper:** o corpo §3 (linha 251) nomeia "Gemini-3.5-flash-lite", mas a lista de referências (linhas 707–711) descreve "Gemini 3.1 Pro … API model identifier: gemini-3.1-pro". A identidade exata do modelo Gemini é ambígua no próprio texto. **[DADO]**
- Configurações **não são estritamente equivalentes** entre provedores (reconhecido pelos autores). **[DADO]** (linhas 256–258, 548–550)

### 1.4 Protocolo de avaliação

- De 2001 imagens, **255 selecionadas** (85 por categoria) → **6.035 perguntas por modelo**. **[DADO]** (linhas 246–248)
- **Zero-shot**, uma pergunta por chamada de API (observação isolada). **[DADO]** (linhas 266–268)
- Duas condições por modelo: **original** e **archive-light**. **[DADO]** (linha 268)
- Respostas em **JSON** (raw answer + explanation). **48 de 36.210** respostas (0,13%) não-parseáveis: 21 JSON inválido + 27 *null* explícitos; por modelo GPT/Gemini/Claude = 12(22)/4(3)/5(2) (original/archive-light). **[DADO]** (linhas 270–275, 906–925)
- **Intervalo de Wilson 95%:** ±10,4 pp por acurácia única (85 figs/categoria); ±7,4 pp para 170 imagens de céu agrupadas. **[DADO]** (linhas 259–265)
- **Custo (uma corrida):** Gemini ~US$0,0007/pergunta; Claude ~US$0,0025/pergunta; GPT estimado US$8,11 (4.970 chamadas); Gemini US$4,42+4,18; Claude US$15,14+15,11. **[DADO]** (linhas 1123–1206)

### 1.5 Taxas de erro e modos de falha em imagens astronômicas

**Modo 1 — Confusão de tipo de plot (contour × céu).** **[DADO]** (Fig. 2, linhas 307–319, 334–371)
- Original: GPT 66% (contour)/53% (céu); Gemini 81%/100%; Claude **15%**/100%.
- Archive-light: GPT 56%/72%; Gemini 76%/98%; Claude 22%/99%.
- Claude **pior que o acaso** em contour (15% original, 22% aged). GPT rotula só **53%** das imagens de céu originais corretamente.
- Maior *gap*: Claude 15% × Gemini 81% em contour → **z = 8,6, p < 10⁻¹⁶** (teste de duas proporções). **[DADO]** (linhas 329–331)

**Modo 2 — Confusão de proveniência (GMM × céu real).** **[DADO]** (Fig. 2, linhas 320–331, 340–361)
- Modelos **favorecem "real image of the sky"** e erram quando a fonte é GMM.
- GMM-sky identificado corretamente só **4–14%** das vezes, contra **80–98%** para céu real.
- Original: GPT 13%(GMM)/89%(real); Gemini 11%/94%; Claude 14%/80%. Archive-light: GPT 12%/94%; Gemini 4%/98%; Claude 8%/89%.

**Modo 3 — Superestimação de escala angular.** **[DADO]** (Fig. 3, linhas 378–442)
- Métrica: log-ratio **R = log₁₀(ŷ/y)**; 0 = concordância; ±1 = erro de 10×.
- Gemini melhor (pico em R≈0); GPT **53% (60%)** das respostas > +1 dex (pristine/arch-light); Claude **32% (32%)**.
- Causa raiz (parsing das explicações): cálculo impreciso do *range* do eixo-y e arredondamento; erros maiores (R>1) por **leitura errada de ticks** por normas de domínio (ex.: tick inferior lido como 08°00′ em vez de 08′). **[DADO]** (linhas 401–408)
- GMM é mais fácil: Claude superestima >10× mais em céu-real que GMM (41% vs 24%, p=0,01); GPT 59% vs 47% (p=0,12). **[DADO]** (linhas 438–442)

**Modo 4 — Incompatibilidade de vocabulário aberto.** **[DADO]** (linhas 372–377)
- Em perguntas *open-ended* (sem lista), acurácia *raw* ≈ 0 para os três: respondem "astronomical survey image" (correto substantivamente) mas nunca batem o *label* ground-truth. *Parsing* adiado.

**Modo 5 — Falha de parsing JSON em ticks sexagesimais.** **[DADO]** (linhas 914–918)
- Maioria dos JSON inválidos quebra em aspas de *tick labels* sexagesimais (ex.: `12'00"`).

**Validade externa — figuras publicadas (104 verificadas por humanos).** **[DADO]** (linhas 443–486, 950–1008)
- AAS *Astronomy Image Explorer* (AIE) com AVM; reduzido de 163 → 104 por verificação humana; só Gemini.
- Largura angular: mediana **R = −0,08 dex** (céu-real arch-light sintético) vs **−0,05 dex** (publicado); 55% vs 51% dentro de 2×.
- Altura angular: **R = −0,04 dex** (publicado) vs −0,05 (arch-light); 76% vs 94% dentro de 2× (p<0,001); 10% vs 2% >10×.

**Baseline de classificador (Apêndice D).** **[DADO]** (linhas 1009–1041)
- *Gradient-boosted* com 3 *features* de baixo nível (tamanho de campo, concentração, sinal do mínimo) separa real × GMM com **85%** (5-fold CV, 1.334 figs) vs 50% do acaso; concentração sozinha 80%. *Color span* sozinho 81% (artefato de dataset, não por figura). → a tarefa de proveniência é **difícil, não impossível**.

### 1.6 Conclusões do paper

- Modelos low-cost **falham** em distinguir céu × contour e real × GMM; **superestimam** alturas angulares. **[DADO]** (linhas 496–500)
- **Sem diferença** de acurácia pristine × aged, exceto uma célula (GPT rotula céu aged melhor: 53% vs 72%, p<0,001); com n=85 só se exclui efeito de aging > ~21 pp a 80% de poder. **[DADO]** (linhas 504–509)
- Motiva mais datasets VQA de domínio. Trabalho futuro: pipeline de imagem mais fiel, outros tipos de figura (espectros), explorar *explanations*/respostas abertas. **[DADO]** (linhas 511–520)

---

## 2. Pontes, paralelos e diferenciais com o nosso benchmark

### 2.1 Nosso benchmark (referência)

- **5.500 imagens** (batches 01–11, 55% da fila de 10k), 3 braços: **Blind** (2.200), **Foil** (1.650), **Grounded** (1.650). **[DADO]** (`KILO_BATCH11_AUDIT.md` §6)
- **Modelo:** `google/gemma-4-E4B-it-qat-q4_0-gguf` (aberto, local). **[DADO]** (audit, linha 5)
- **Pass rates acumulados:** blind 87,09%; foil 78,73%; grounded 97,64%; overall 87,75%. **[DADO]** (§6)
- **Telemetria espectral cb_eval:** `chi_eff_mean`, `ipr_mean`, `pr_traj`, `contract_drift` (`benchmark.py:109–113`). **[DADO]**
- **Sinal mais forte da série:** `pr_traj` no foil, acumulado — **U=297.157,5; p=2,440×10⁻¹⁸; r_rb=+0,304; P>F** (passed > failed). **[DADO]** (§4.4)
- **8 replicações consecutivas** B04→B11 de `pr_traj` no foil. **[DADO]** (§4.1)
- **Modos de falha (674 acum.):** `sycophancy_or_hallucination` 351 (52,1%, 100% foil); `morphology_subclass_miss` 283 (42,0%, 99,6% blind); `keyword_hits` 39 (5,8%, grounded). **[DADO]** (§5.2)
- **Gaia DR4:** `scripts/gaia_dr4_to_hf_parquet.py` baixa tabelas ESA Gaia DR4 (released 2026-12-02) via Async TAP → Parquet → HF; `gaia_source` + `nss_masses` + `vari_agn` + compactas; **total ~12,67 M linhas** (figura fornecida na tarefa; o script computa `total_rows` dinamicamente — **[LIMITE]** o número exato depende dos shards efetivamente baixados). **[DADO]/[LIMITE]**

### 2.2 Pontes diretas (convergências estruturais)

| # | Ponte | Naiman 2610.22474 | Nosso benchmark |
|---|-------|-------------------|-----------------|
| P1 | **Benchmark VQA multimodal de domínio astronômico** | dataset de figuras de céu + perguntas | 5.500 imagens reais + 3 braços de perguntas |
| P2 | **Imagens reais de telescópio** | SkyView (multi-λ) | Gaia DR4 (astrometria) + cutouts ópticos |
| P3 | **Modelo low-cost** | GPT-5.4-nano / Gemini-flash-lite / Claude-Haiku | Gemma-4-E4B-it (aberto, local) |
| P4 | **Controle de proveniência real × sintético** | braço GMM-sky (controle) | braço **Foil** (claims falsos injetados) |
| P5 | **Superestimação / alucinação** | superestimação de escala angular | `sycophancy_or_hallucination` (100% foil) |
| P6 | **Métrica de erro numérico log-ratio** | R = log₁₀(ŷ/y) | MWU sobre `pr_traj`/`contract_drift` (precursores) |
| P7 | **Pequeno-N ciente de incerteza** | Wilson 95% ±10,4 pp; two-proportion z | MWU two-sided com correção de *ties* |

### 2.3 Paralelos (analogias funcionais)

- **Proveniência (Naiman) ≈ Foil (nós):** ambos testam se o modelo **confabula** diante de uma imagem plausível mas não-observacional. Naiman isola o *erro de fonte* (GMM vs real); nós isolamos o *erro de credulidade* (claim falso vs estrutura real). **[INTERPRETAÇÃO]**
- **Superestimação angular (Naiman) ≈ sycophancy/hallucination (nós):** ambos são **over-claiming** — o modelo afirma mais do que a imagem sustenta. Naiman atribui a *misreading de ticks*; nós atribuímos a *falta de disciplina epistêmica*. **[INTERPRETAÇÃO]**
- **Confusão de tipo de plot (Naiman) ≈ morphology_subclass_miss (nós):** ambos são **falhas de granularidade de classificação** (classe errada / subclasse não resolvível). **[INTERPRETAÇÃO]**
- **Page-aging archive-light (Naiman) ≈ braço Blind (nós):** ambos **removem pistas** (Naiman degrada a imagem; nós removemos metadados) para medir robustez. **[INTERPRETAÇÃO]**
- **Classificador baseline 85% (Naiman) ≈ cb_eval espectral (nós):** ambos usam **sinais auxiliares de baixo nível** para (a) limitar a solubilidade da tarefa (Naiman) ou (b) prever o desfecho (nós: `pr_traj` p=2,4×10⁻¹⁸). **[INTERPRETAÇÃO]**

### 2.4 Diferenciais (o que nos distingue)

| Eixo | Naiman 2610.22474 | Nosso benchmark | Implicação |
|------|-------------------|-----------------|------------|
| **Natureza da imagem** | 2/3 sintético (contour+GMM) + 1/3 real SkyView | 100% imagens reais + **Gaia DR4 12,67 M** como *ground truth* astrométrico | Naiman não tem catálogo de verdade em larga escala; nós temos |
| **Escala de verdade** | 104 figuras publicadas (AVM) para validade externa | 12,67 M linhas Gaia DR4 (posições, paralaxes, PM, RUWE) | Naiman: validade externa *pequena e não-aleatória*; nós: catálogo massivo |
| **Objeto medido** | **Acurácia** (acerto/erro) | **Estrutura do modo de falha + precursores espectrais** (`pr_traj`) | Naiman mede *quanto* erram; medimos *por que* e *como prever* |
| **Modelo** | 3 proprietários low-cost | 1 aberto (Gemma-4-E4B) | Naiman: *shelf-life* curto; nós: reprodutível localmente |
| **Controle** | GMM-sky (sintético) | Foil (adversarial) + Grounded (keyword) | Naiman controla *fonte*; controlamos *credulidade* e *ancoragem* |
| **Efeito de condição** | aging ≈ nulo (1 célula) | composição de braço **forte** (foil 78,7% vs grounded 97,6%) | Naiman: robustez a degradação; nós: sensibilidade a *prompt/contexto* |
| **Estatística** | Wilson, two-proportion, log-ratio | MWU + *circular block permutation* + BH-FDR (`benchmark.py:166–219`) | Naiman: proporções; nós: testes de ranking + nulidade por *shift* |
| **Replicação** | 1 corrida (255 figs) | 8 replicações consecutivas (B04→B11) | Naiman: snapshot; nós: série temporal com *streak* |

---

## 3. Posicionamento bibliográfico, citações e pontos para o nosso paper/writeup

### 3.1 Citação canônica (para o writeup)

> Naiman, J. P. (2026). *Star Light, Star Bright: Can Multimodal Models Parse an Astronomy Visual Question Answering Dataset Right?* arXiv:2610.22474v1 [cs.CV], 15 Oct 2026. Code: github.com/jnaiman/SkyImagesWASP2026. Dataset: huggingface.co/datasets/ReadingTimeMachine/astro_sky_image_vqa.

**[DADO]** (linhas 1–6, 32–37, 90)

### 3.2 Onde citar (seções do nosso writeup)

1. **Related Work / Domain-specific VQA:** citar Naiman como o **benchmark de VQA de domínio mais próximo** para imagens de céu (real + sintético). Contrastar: Naiman usa 2/3 sintético; nós usamos imagens reais + Gaia DR4. **[INTERPRETAÇÃO]**
2. **Provenance control:** citar o desenho **GMM-sky** (linhas 130–139) como **precedente metodológico** do nosso braço Foil — ambos removem pistas óbvias de fonte para tornar a tarefa *difícil, não impossível* (Naiman Apêndice D: 85% classificável). **[INTERPRETAÇÃO]**
3. **Failure-mode taxonomy:** citar a **superestimação angular** (Modo 3) como **evidência convergente** do nosso modo `sycophancy_or_hallucination` — over-claiming é um modo de falha transdomínio. **[INTERPRETAÇÃO]**
4. **Task-solvability bounding:** citar o **classificador baseline 85%** (Apêndice D) como precedente para usar *features* auxiliares a fim de limitar a solubilidade — apoia nosso uso de métricas cb_eval (`pr_traj`) como precursores. **[INTERPRETAÇÃO]**
5. **Astrometric ground truth:** citar **ESA Gaia DR4 (2026-12-02)** como nossa fonte de verdade (distinta do SkyView de Naiman); `scripts/gaia_dr4_to_hf_parquet.py`. **[DADO]**
6. **Estatística de pequeno-N:** citar Wilson/two-proportion de Naiman como paralelo ao nosso MWU; ambos cientes de incerteza amostral. **[INTERPRETAÇÃO]**

### 3.3 Pontos de diferenciação a declarar explicitamente (anti-conflito de prioridade)

- **Não reivindicar primazia de "VQA astronômico"** — Naiman (2610.22474) já o faz; nós nos posicionamos como **extensão com precursores espectrais + catálogo massivo + taxonomia de falha replicada**. **[INTERPRETAÇÃO]**
- **Não reivindicar "controle real × sintético" como inédito** — GMM-sky de Naiman é precedente; nosso Foil é *adversarial* (claims), não *fonte*. **[INTERPRETAÇÃO]**
- **Nosso diferencial defensável:** (a) `pr_traj` p=2,4×10⁻¹⁸ com 8 replicações; (b) Gaia DR4 12,67 M como *ground truth*; (c) modelo aberto local (reprodutível); (d) efeito de composição de braço forte (foil vs grounded). **[DERIVADO]**

### 3.4 Citações de apoio (do próprio paper, para o nosso bib)

- **AstroVisBench** — Joseph et al. (2025), arXiv:2505.20538 (benchmark de código/visualização). **[DADO]** (linhas 84–86, 754–760)
- **AstroMMBench** — Shi et al. (2025), arXiv:2510.00063 (raciocínio de domínio, múltipla escolha). **[DADO]** (linhas 86–89, 860–864)
- **Naiman, Evans & Seo (2026)** — arXiv:2601.22218 ("What Lies Beneath: distribution-based VQA"). **[DADO]** (linhas 830–833)
- **Evans, Naiman, Seo & Downie (2026)** — TPDL 2026 (VQA multi-painel). **[DADO]** (linhas 686–690)
- **Lundgard & Satyanarayan (2022)** — modelo de 4 níveis de conteúdo semântico (escalonamento de perguntas). **[DADO]** (linhas 788–792)
- **SkyView** — McGlynn et al. (1996); **astroquery** — Ginsburg et al. (2019); **astropy** — Astropy Collaboration (2022); **SIMBAD** — Wenger et al. (2000); **Augraphy** — Groleau et al. (2023). **[DADO]** (linhas 650–654, 696–706, 717–723, 802–806, 900–905)
- **ESA Gaia DR4** — European Space Agency, Gaia Data Release 4 (2026-12-02), via `scripts/gaia_dr4_to_hf_parquet.py` (Async TAP `gaiadr4` schema). **[DADO]** (script linhas 1–6, 27–41)

### 3.5 Cláusula de integridade (para o writeup)

- **[LIMITE]** A comparação Naiman × nosso benchmark é **qualitativa/estrutural**; não há *dataset* compartilhado nem métrica idêntica (Naiman: acurácia/log-ratio; nós: MWU sobre telemetria espectral). Qualquer afirmação de "superioridade" seria inválida; a relação é **complementar**. **[INTERPRETAÇÃO]**
- **[LIMITE]** O número 12,67 M (Gaia DR4) é a figura fornecida na tarefa; o script computa `total_rows` dinamicamente a partir dos shards baixados — confirmar no `manifest.json` antes de publicar. **[DADO]/[LIMITE]**
- **[LIMITE]** A identidade do modelo Gemini no paper de Naiman é ambígua (3.5-flash-lite no corpo vs 3.1-pro nas referências); citar como "Gemini (low-cost)" e sinalizar a discrepância. **[DADO]**

---

## 4. Síntese executiva (3 linhas)

1. **Naiman 2610.22474** é o benchmark de VQA astronômico de domínio mais próximo: 2.001 figuras (contour/céu-real/GMM) + 47.357 perguntas, 3 LMMs low-cost, erros dominantes = confusão de tipo/proveniência + superestimação angular; aging ≈ nulo. **[DADO]**
2. **Nosso benchmark** (5.500 imagens Blind/Foil/Grounded + cb_eval `pr_traj` p=2,4×10⁻¹⁸ + Gaia DR4 12,67 M) é **complementar**: mede precursores espectrais e estrutura de falha replicada, com *ground truth* massivo e modelo aberto — não compete em "VQA de domínio", estende-o. **[DERIVADO]**
3. **Posicionamento:** citar Naiman como precedente (GMM-sky ≈ Foil; superestimação ≈ sycophancy; baseline 85% ≈ cb_eval), declarar diferenciais (Gaia DR4, `pr_traj`, 8 replicações, efeito de braço), e não reivindicar primazia inexistente. **[INTERPRETAÇÃO]**

---

**Prepared by:** Kilo (automated biblio lineage)
**Fontes lidas integralmente:** `2610.22474v1.txt` (1.206 linhas), `KILO_BATCH11_AUDIT.md` (215 linhas), `benchmark.py` (219 linhas), `gaia_dr4_to_hf_parquet.py` (361 linhas).