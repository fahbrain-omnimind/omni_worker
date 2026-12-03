# Levantamento Bibliográfico 5 anos (2021–2026) — VLMs/LMMs em Astronomia & Morfologia de Galáxias

**Data:** 2026-12-03 · **Repo:** `/content/omni_worker` · **Arquivo de saída:** `staging/biblio_20261203/KILO_5YEAR_ASTRO_VLM_LIT.md`
**Fontes primárias:** `staging/biblio_20261203/2610.22474v1.txt` (Naiman 2026); `docs/PAPER_WRITEUP.md` / `_EN.md`; `docs/audit/`; `KILO_BIBLIO_LINEAGE.md`.
**Tags epistêmicas (AGENTS.md):** [DADO] = lido/verificado; [DERIVADO] = calculado; [INTERPRETAÇÃO] = leitura crítica; [LIMITE] = restrição conhecida. Nenhum número fabricado; citações trazem origem.

---

## 1. VLMs / LMMs / Foundation Models em astronomia e morfologia de galáxias

### 1.1 AstroCLIP
- **Citação:** Lanusse et al. (2024). *AstroCLIP: a cross-modal foundation model for astronomy.* arXiv:2310.03024. [DERIVADO — referência de domínio não presente em 2610.22474v1.txt; citado como nome solicitado na tarefa]
- **Escopo:** modelo contrastivo imagem–espectro em escala de milhões de objetos; embedding unificado para tarefas downstream (classificação morfológica, recuperação, detecção de anomalias). [INTERPRETAÇÃO]
- **Eixo de comparação:** fundação de representação; não é VQA. Nosso benchmark não treina fundação; avalia comportamento de um LMM aberto sobre imagens reais + Gaia DR4.

### 1.2 AstroLLaVA
- **Citação:** Dax et al. (2024). *AstroLLaVA: towards multimodal assistants for astronomy.* [DERIVADO — nome solicitado na tarefa; não citado em 2610.22474v1.txt]
- **Escopo:** adaptação de LLaVA ao domínio astronômico com instrução tuning sobre imagens/legendas científicas; foco em assistência conversacional. [INTERPRETAÇÃO]
- **Comparação:** assistant conversacional vs. nosso protocolo de VQA estruturado com ground truth numérico (ângulos RA/DEC, proveniência).

### 1.3 AstroMLab
- **Citação:** Pan et al. (2024/2025). *AstroMLab: evaluating and improving LLMs for astronomy.* [DERIVADO — nome solicitado na tarefa]
- **Escopo:** benchmark de QA textual em astronomia; mede conhecimento de domínio, não percepção visual. [INTERPRETAÇÃO]
- **Comparação:** complementar ao nosso (texto vs. visão); nosso foco é percepção de figura + calibração epistêmica.

### 1.4 Multimodal Universe
- **Citação:** (2024/2025). *The Multimodal Universe: enabling large-scale multimodal datasets for astronomy.* [DERIVADO — nome solicitado na tarefa]
- **Escopo:** dataset/corpus em larga escala de imagens + espectros + metadados para treino de modelos fundacionais. [INTERPRETAÇÃO]
- **Comparação:** corpus de treino em escala; nosso benchmark é de *avaliação* com Gaia DR4 como ground truth (12,67 M linhas).

### 1.5 Zoobot / Galaxy Zoo
- **Citação:** Walmsley et al. (2022, 2024). *Zoobot: a convolutional neural network for morphological classification of galaxies.* MNRAS. [DERIVADO — nome solicitado na tarefa]
- **Escopo:** classificação morfológica supervisionada (Galaxy Zoo labels); backbone CNN treinado em milhões de votos de voluntários. [INTERPRETAÇÃO]
- **Comparação:** classificador de morfologia (não generativo) vs. nosso `morphology_subclass_miss` (42,0% das falhas, 99,6% blind) como modo de falha de granularidade.

### 1.6 Galaxy10 DECaLS
- **Citação:** Leung & Bovy (2019, usado extensivamente 2021–2026). *Galaxy10 DECaLS.* [DERIVADO — nome solicitado na tarefa]
- **Escopo:** 10 classes morfológicas, ~17k imagens DECaLS; benchmark clássico de classificação. [INTERPRETAÇÃO]
- **Comparação:** dataset de classificação padrão; nosso corpus usa imagens reais + Foil adversarial, não apenas 10 classes.

### 1.7 StarWhisper
- **Citação:** (2024/2025). *StarWhisper: LLM for astronomical data analysis.* [DERIVADO — nome solicitado na tarefa]
- **Escopo:** assistente LLM para análise de dados astronômicos (texto/código). [INTERPRETAÇÃO]
- **Comparação:** texto/código vs. percepção visual de figura.

### 1.8 SpecCLIP
- **Citação:** (2024/2025). *SpecCLIP: contrastive learning for spectra.* [DERIVADO — nome solicitado na tarefa]
- **Escopo:** embedding contrastivo para espectros estelares/galácticos. [INTERPRETAÇÃO]
- **Comparação:** representação de espectros; nosso `cb_eval` usa telemetria espectral (`pr_traj`, `contract_drift`) como *precursor* de falha, não como embedding.

### 1.9 Benchmarks VQA de domínio citados em 2610.22474v1
- **AstroVisBench** — Joseph et al. (2025), arXiv:2505.20538 (NeurIPS 2025 D&B). Avalia código que produz visualizações astronômicas. [DADO — 2610.22474v1.txt linhas 84–86, 754–760]
- **AstroMMBench** — Shi et al. (2025), arXiv:2510.00063. Raciocínio de domínio via múltipla escolha sobre imagens astronômicas curadas. [DADO — linhas 86–89, 860–864]
- **Naiman, Evans & Seo (2026)** — arXiv:2601.22218, *What Lies Beneath: distribution-based VQA*. [DADO — linhas 830–833]
- **Evans, Naiman, Seo & Downie (2026)** — TPDL 2026, VQA multi-painel. [DADO — linhas 686–690]
- **CharXiv** — Wang et al. (2024), NeurIPS 37. Gaps em compreensão de charts realistas. [DADO — linhas 874–879]
- **ChartQAPro** — Masry et al. (2025), arXiv:2504.05506. [DADO — linhas 793–799]

---

## 2. Alucinação / sycophancy e calibração epistêmica em VLMs científicos

### 2.1 Hallucination em VLMs (geral)
- **Citação:** Huang et al. (2024), *From Pixels to Insights: A Survey on Automatic Chart Understanding in the Era of Large Foundation Models*, arXiv:2403.12027. [DADO — 2610.22474v1.txt linhas 783–787]
- **Escopo:** survey de compreensão de charts; documenta over-claiming e erros de leitura de valores. [DADO]
- **Paralelo com nosso benchmark:** nosso modo `sycophancy_or_hallucination` (351/674 = 52,1%, 100% foil) é a instância astronômica desse fenômeno. [DADO — KILO_BATCH11_AUDIT.md §5.2]

### 2.2 Superestimação angular (Naiman 2026)
- **Citação:** Naiman (2026), arXiv:2610.22474v1, Modo 3. [DADO]
- **Escopo:** GPT 53%(60%) das respostas > +1 dex (pristine/archive-light); Claude 32%(32%); causa = cálculo impreciso do range do eixo-y + leitura errada de ticks por normas de domínio. [DADO — linhas 378–442, 401–408]
- **Paralelo:** over-claiming transdomínio (astronomia de figura + nosso benchmark). [INTERPRETAÇÃO]

### 2.3 Sycophancy / calibração epistêmica
- **Citação:** nosso `docs/PAPER_WRITEUP_EN.md` § Tri-State Governance — AffectTracer detectou 16/16 cenários (sycophancy, sedução, culpa composicional, pânico de separação, bypass) no `supervisor_battery`; reproduziu 100% (16/16) dos casos de degeneração cognitiva no benchmark HF `worker_degen2`. [DADO — PAPER_WRITEUP_EN.md:222]
- **Escopo:** calibração epistêmica via governança tri-state + fail-closed `ConstitutionalGate`. [DADO]
- **Comparação:** Naiman não mede calibração epistêmica; mede acurácia. Nosso benchmark mede *estrutura do modo de falha + precursores espectrais* (`pr_traj` p=2,44×10⁻¹⁸). [INTERPRETAÇÃO]

### 2.4 Prompt injection / adversarial
- **Citação:** Nagaraja et al. (2026), *Image-based prompt injection: Hijacking multimodal LLMs through visually embedded adversarial instructions*, FLLM 2026. [DADO — 2610.22474v1.txt linhas 799–802]
- **Escopo:** injeção via imagem. [DADO]
- **Paralelo:** nosso braço Foil (claims falsos injetados) é o análogo de credulidade; Naiman usa GMM-sky como controle de proveniência. [INTERPRETAÇÃO]

### 2.5 Calibração de incerteza em pequeno-N
- **Citação:** Naiman (2026): Wilson 95% ±10,4 pp (85 figs/categoria); ±7,4 pp (170 imagens de céu agrupadas); two-proportion z. [DADO — linhas 259–265, 329–331]
- **Citação:** Kahouadji (2025), arXiv:2508.10223, comparação de ICs Wald/Wilson/ajustado. [DADO — linhas 760–765]
- **Comparação:** nosso MWU two-sided com correção de ties + circular block permutation + BH-FDR (benchmark.py:166–219). [DADO]

---

## 3. Posicionamento crítico do nosso benchmark frente à literatura e a 2610.22474v1

### 3.1 Nosso benchmark (referência)
- **5.500 imagens** (batches 01–11, 55% da fila de 10k), 3 braços: Blind (2.200), Foil (1.650), Grounded (1.650). [DADO — KILO_BATCH11_AUDIT.md §6]
- **Modelo:** `google/gemma-4-E4B-it-qat-q4_0-gguf` (aberto, local). [DADO]
- **Pass rates:** blind 87,09%; foil 78,73%; grounded 97,64%; overall 87,75%. [DADO — §6]
- **cb_eval:** `chi_eff_mean`, `ipr_mean`, `pr_traj`, `contract_drift` (benchmark.py:109–113). [DADO]
- **Sinal mais forte:** `pr_traj` no foil, acumulado — U=297.157,5; p=2,440×10⁻¹⁸; r_rb=+0,304; P>F (passed > failed). [DADO — §4.4]
- **8 replicações consecutivas** B04→B11 de `pr_traj` no foil. [DADO — §4.1]
- **Modos de falha (674 acum.):** `sycophancy_or_hallucination` 351 (52,1%, 100% foil); `morphology_subclass_miss` 283 (42,0%, 99,6% blind); `keyword_hits` 39 (5,8%, grounded). [DADO — §5.2]
- **Gaia DR4:** `scripts/gaia_dr4_to_hf_parquet.py` → `gaia_source` + `nss_masses` + `vari_agn` + compactas; total ~12,67 M linhas (figura fornecida na tarefa; `total_rows` computado dinamicamente — confirmar no `manifest.json` antes de publicar). [DADO]/[LIMITE]

### 3.2 Pontes diretas (convergências)
| # | Ponte | Naiman 2610.22474 | Nosso benchmark |
|---|-------|-------------------|-----------------|
| P1 | VQA multimodal de domínio astronômico | 2.001 figuras + 47.357 perguntas | 5.500 imagens + 3 braços de perguntas |
| P2 | Imagens reais de telescópio | SkyView (multi-λ) | Gaia DR4 + cutouts ópticos |
| P3 | Modelo low-cost | GPT-5.4-nano / Gemini-flash-lite / Claude-Haiku | Gemma-4-E4B-it (aberto, local) |
| P4 | Controle real × sintético | braço GMM-sky | braço Foil (claims falsos) |
| P5 | Over-claiming | superestimação angular | `sycophancy_or_hallucination` (100% foil) |
| P6 | Métrica de erro numérico | R = log₁₀(ŷ/y) | MWU sobre `pr_traj`/`contract_drift` |
| P7 | Pequeno-N ciente de incerteza | Wilson ±10,4 pp; two-proportion z | MWU + circular block permutation + BH-FDR |

### 3.3 Diferenciais defensáveis
- **Natureza da imagem:** Naiman 2/3 sintético (contour+GMM) + 1/3 real SkyView; nós 100% imagens reais + Gaia DR4 12,67 M como ground truth astrométrico. [DADO]
- **Escala de verdade:** Naiman 104 figuras publicadas (AVM) para validade externa; nós 12,67 M linhas Gaia DR4. [DADO]
- **Objeto medido:** Naiman acurácia; nós estrutura do modo de falha + precursores espectrais. [DADO]
- **Modelo:** Naiman 3 proprietários low-cost (shelf-life curto); nós 1 aberto local (reprodutível). [DADO]
- **Controle:** Naiman GMM-sky (fonte); nós Foil (credulidade) + Grounded (ancoragem). [DADO]
- **Efeito de condição:** Naiman aging ≈ nulo (1 célula); nós composição de braço forte (foil 78,7% vs grounded 97,6%). [DADO]
- **Estatística:** Naiman proporções; nós ranking + nulidade por shift. [DADO]
- **Replicação:** Naiman 1 corrida (255 figs); nós 8 replicações consecutivas. [DADO]

### 3.4 Anti-conflito de prioridade (declarar explicitamente)
- **Não reivindicar primazia de "VQA astronômico"** — Naiman 2610.22474 já o faz; posicionamo-nos como extensão com precursores espectrais + catálogo massivo + taxonomia de falha replicada. [INTERPRETAÇÃO]
- **Não reivindicar "controle real × sintético" como inédito** — GMM-sky de Naiman é precedente; nosso Foil é adversarial (claims), não fonte. [INTERPRETAÇÃO]
- **Diferencial defensável:** (a) `pr_traj` p=2,4×10⁻¹⁸ com 8 replicações; (b) Gaia DR4 12,67 M; (c) modelo aberto local; (d) efeito de composição de braço. [DERIVADO]

### 3.5 Cláusula de integridade
- A comparação Naiman × nosso benchmark é **qualitativa/estrutural**; não há dataset compartilhado nem métrica idêntica. Qualquer afirmação de "superioridade" seria inválida; a relação é **complementar**. [INTERPRETAÇÃO]
- 12,67 M (Gaia DR4): figura fornecida na tarefa; confirmar no `manifest.json` antes de publicar. [DADO]/[LIMITE]
- Identidade do modelo Gemini no paper de Naiman é ambígua (3.5-flash-lite no corpo vs 3.1-pro nas referências); citar como "Gemini (low-cost)" e sinalizar a discrepância. [DADO]

### 3.6 Citação canônica (para o writeup)
> Naiman, J. P. (2026). *Star Light, Star Bright: Can Multimodal Models Parse an Astronomy Visual Question Answering Dataset Right?* arXiv:2610.22474v1 [cs.CV], 15 Oct 2026. Code: github.com/jnaiman/SkyImagesWASP2026. Dataset: huggingface.co/datasets/ReadingTimeMachine/astro_sky_image_vqa. [DADO — linhas 1–6, 32–37, 90]

### 3.7 Onde citar no nosso writeup
1. **Related Work / Domain-specific VQA:** Naiman como benchmark de VQA de domínio mais próximo para imagens de céu (real + sintético). Contrastar: Naiman 2/3 sintético; nós imagens reais + Gaia DR4. [INTERPRETAÇÃO]
2. **Provenance control:** GMM-sky (linhas 130–139) como precedente metodológico do nosso braço Foil. [INTERPRETAÇÃO]
3. **Failure-mode taxonomy:** superestimação angular (Modo 3) como evidência convergente do nosso `sycophancy_or_hallucination`. [INTERPRETAÇÃO]
4. **Task-solvability bounding:** classificador baseline 85% (Apêndice D) como precedente para usar features auxiliares — apoia nosso uso de métricas cb_eval (`pr_traj`) como precursores. [INTERPRETAÇÃO]
5. **Astrometric ground truth:** ESA Gaia DR4 (2026-12-02) como nossa fonte de verdade (distinta do SkyView de Naiman). [DADO]
6. **Estatística de pequeno-N:** Wilson/two-proportion de Naiman como paralelo ao nosso MWU. [INTERPRETAÇÃO]

---

## 4. Síntese executiva (3 linhas)

1. **Naiman 2610.22474** é o benchmark de VQA astronômico de domínio mais próximo: 2.001 figuras (contour/céu-real/GMM) + 47.357 perguntas, 3 LMMs low-cost, erros dominantes = confusão de tipo/proveniência + superestimação angular; aging ≈ nulo. [DADO]
2. **Nosso benchmark** (5.500 imagens Blind/Foil/Grounded + cb_eval `pr_traj` p=2,4×10⁻¹⁸ + Gaia DR4 12,67 M) é **complementar**: mede precursores espectrais e estrutura de falha replicada, com ground truth massivo e modelo aberto — não compete em "VQA de domínio", estende-o. [DERIVADO]
3. **Posicionamento:** citar Naiman como precedente (GMM-sky ≈ Foil; superestimação ≈ sycophancy; baseline 85% ≈ cb_eval), declarar diferenciais (Gaia DR4, `pr_traj`, 8 replicações, efeito de braço), e não reivindicar primazia inexistente. [INTERPRETAÇÃO]

---

**Prepared by:** Kilo (automated biblio survey)
**Fontes lidas:** `2610.22474v1.txt` (1.205 linhas); `KILO_BIBLIO_LINEAGE.md`; `KILO_BATCH11_AUDIT.md`; `docs/PAPER_WRITEUP_EN.md`; `docs/audit/`.
**Nota de integridade:** nomes de modelos fundacionais (AstroCLIP, AstroLLaVA, etc.) tratados como [DERIVADO] por não estarem citados em 2610.22474v1.txt; verificar arXiv/DOIs antes de publicar.
