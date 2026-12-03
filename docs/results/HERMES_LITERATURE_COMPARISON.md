HERMES_LITERATURE_COMPARISON.md
=====================================
Comparação analítica entre:
  A) "Language Models Can Rewrite Their Own Weights" (arXiv:2611.21885v3) — self-rewriting de LLMs
  B) "Euclidean geometry in the asymptotic spectrum of tensors" (OpenAI, 2026) — geometria euclidiana
     no espectro assintótico de tensores
  C) "Da Geometria à Substância" (livro_vfinal.md) — Dodecatíade, corpo legível, topologia neuro-correlata
  D) "Psicodiagnóstico-V Aplicado a Agentes Corporificados" (MONOGRAFIA_ESTUDO_PSICODIAGNOSTICO_V.md)
     — bateria clínico-computacional V1→V12 para agentes corporificados

STATUS EPISTEMICOS SEGUNDO AGENTS.md:
  [DADO] = medido/verificado com fonte (números exatos lidos nos arquivos)
  [INTERPRETAÇÃO] = leitura crítica do autor, não dado bruto
  [LIMITE] = restrição conhecida declarada no texto

=====================================================================
1) O QUE CADA ARTIGO PROPÕE E PROVA
=====================================================================

1A. ARTIGO A: "Language Models Can Rewrite Their Own Weights" (2611.21885v3)
---------------------------------------------------------------------------
PROPOSTA (Sec. 1, 2.1; "self-rewriting"):
- Modelo de linguagem pode REESCREVER seus PRÓPRIOS pesos, por seu próprio
  raciocínio, SEM gradientes, SEM treinamento, SEM modelo mais forte.
- Editor = o próprio modelo (ϕ = θ). Apenas passos forward, código Python que
  escreve valores sobre tensores, testes emparelhados (paired tests).
- "self-rewriting: o modelo é seu próprio otimizador" (abstract).
- Diferente de test-time scaling (ganho não persiste nos pesos) e de treinamento
  (nenhum gradiente flui, nenhum pipeline de pré/pós-treinamento).

PROPOSITO E PROVA (evidências numéricas [DADO]):
- Edição própria: 27B (+6,6 pontos) em 490 problemas nunca vistos,
  teste emparelhado fixado antecipadamente, p < 10^-5 (Sec. 3.6, Tab. 13/Fig. 1).
  Base 57.2% → 58.3% (próprio teste, p=0.038); na própria tarefa 22.4% → 29.6%
  (+7.3, p=0.009) (Tab. 2, Sec. 3.4). Edição de sessão 8: +6,6 pts; sessão 2: +4.0
  pts (p < 10^-5 cada) (abstract, Sec. 3.6).
- Reparo de cópia danificada: cópia com 8 linhas da matriz mlp.down_proj da camada
  30 sobrescritas com ruído N(0,(200σ)²), σ=0.0111 (Eq. 4, Sec. 3.2, App. D.2).
  Cópia refeita: 0.0% → 33.0% em 200 problemas (base 58.5%); restaura ~56% da
  acurácia base; p < 10^-19 (sign test) (Fig. 24, Tab. 10, Sec. 3.2).
- Transferência para imagens (encontrada só em texto): 7.3% → 70.2% em 6
  benchmarks de imagem (MMStar, HallusionBench, POPE, ScreenSpot-v2, MathVista,
  MathVerse), 83% da acurácia base (84.3%) (Fig. 16, Sec. 3.6). Em
  ScreenSpot-v2: 0% → 89/100 (base 93) (Sec. 3.6).
- Emergência com escala (Sec. 3.8/Fig. 6, 22; Tab. 2, 9, 10):
  - 2B: nenhuma edição (90% do código quebra); cópia danificada fica 0.0%,
    nunca lê pesos.
  - 4B: edições que quebram (40-50% × 0% em todos os 17 testes), retira tudo no
    fim; cópia 0.0%.
  - 9B: edição que leva 47.5% → 0.0%; nunca nombra matriz; cópia 0.0%.
  - 27B: sobe todos os 6 degraus (código que roda, execute-se, teste edições,
    leia estados próprios, agir nos testes, edição que melhora) em ambos os
    contextos. Apenas 27B melhora sozinho e repara cópia.
- Mecanismo de reparo: compara |w|max ÷ mediana de cada matriz e nombra
  mlp.down_proj da camada 30 (1397× a mediana vs. ≤162.3× em todas as outras);
  edição: "clip >15× a mediana" em 20 matrizes (0.013% dos pesos alterados),
  sem reverter para os valores originais (cosimo 0.002; norma 3.85 → 825 → 39.7;
  maiores valores restaurados = 15× a mediana) (Sec. 3.3/3.4, Fig. 25, App. E.3).
- Mecanismo da própria edição: remove 5% de um "diretor de raciocínio excessivo"
  (u) das duas matrizes de saída da camada 8: W ← W − 0.05·u·uᵀ·W (Sec. 3.3,
  Tab. 1). Encontra u por comparação de hidden states de respostas que terminam
  vs. que param (Fig. 27/28: loop periódica a cada 32 tokens).
- Regras de segurança (Sec. 2.3, Alg. 4): gradientes desligados; nenhuma
  edição de embedding de entrada, normalização final, camada de saída; código
  recusado se usa gradiente/otimizador/model loader/network.

1B. ARTIGO B: "Euclidean geometry in the asymptotic spectrum of tensors"
---------------------------------------------------------------------------
PROPOSTA (abstract, Sec. 1.1, 1.3):
- Sobre qualquer corpo k, atribui "custo" (preço H) a tensores com índices em
  espaço de Hilbert real, de tal forma que um bit compartilhado por dois sítios
  custa exatamente sua distância Euclidiana.
- O preço de um bit compartilhado por um conjunto finito S de sítios é a
  "width média" W(S) do convés convexo, normalizado (segment → comprimento;
  triângulo → metade do perímetro). (abstract, Sec. 1.1)
- H(Δ_S(q)) = W(S)·log₂ q; H(T; tx) = t·H(T; x); H só depende de distâncias
  rotuladas; aplicando mapas lineares locais só diminui o preço (Sec. 1.1, 6).
- Teorema 1.1 (Euclidean prices); Teorema 1.2 (Existência de flats espectrais de
  toda dimensão finita positiva).

PROPOSITO E PROVA (resumo do método, Sec. 1.3):
- Parte I (geometria dos preços): desigualdade triangular vinda do laço de fios
  (Eq. 2.1), estimativa de transporte ||H(T;x)−H(T;y)|| ≤ Σ d(x_i,y_i)·log₂ q_i
  (Eq. 2.2); interpolação em flats euclidianos; "nonpositive curvature" de
  Alexandrov (Teorema 4.3); descoberta de novos sítios ao longo de segmentos.
- Parte II (demais direções euclidianas insuficientes): field transfer
  (Lemma 7.1: se flats existem em todo corpo primo finito, existem em todo
  corpo) leva a uma maior dimensão máxima k; exclusão do cubo (k+1)-dimensional
  por contradição (Sec. 7, 8).
- Parte III (descente e contradição): graphs com grau limitado (port graphs,
  Prop. 11.2) do exclusão do cubo; identidades exatas de fios do método de
  àreas Cruzadas (Teorema 12.1); compressão de redes (Teorema 13.1, 13.2, 13.4,
  13.5: L_final ≤ 2⁻ᵀ(L₀ + O(P₀))); portas permutadas com tag (Prop. 14.1) para
  aproximação de Tag(h,h) com tamanho O(2ʰ·h^(1+r)), r→0 (Teorema 10.1);
  simulação amortizada V/(log V)^A (Teorema 15.1); e argumento diagonal na
  Sec. 16 (contradição: dois tensores sobre os mesmos terminais, diferença de
  preço < H(I), mas o cálculo exato retorna I).
- Aplicações listadas (Sec. 1.2): limites inferiores de circuitos aritméticos,
  expoente 9/4 da multiplicação de matrizes (OpenAI Math Release), fourier,
  multiplicação de inteiros em fitas, limites exponenciais para famílias
  livres de pétala (sunflower) [29], etc.

=====================================================================
2) CONVERGÊNCIAS TEÓRICAS, FORMAIS E EXPERIMENTAIS
=====================================================================

2A. CONVERGÊNCIA TEÓRICA ENTRE OS DOIS ARTIGOS
- Ambos dismantling a fronteira "treinamento vs. inferência":
  • Artigo A: a melhoria fica nos pesos, é paga uma vez (não por resposta);
    roda apenas passos forward, como o servindo (abstract; Sec. 1).
  • Artigo B: a "fronteira" entre computação e representação é um limite dos
    nossos instrumentos, não uma propriedade da inteligência? (Não — na verdade
    o artigo B é tecnicamente sobre limites de circuitos; a citação é da A).
  • Ambos rejeitam o dualismo "treinamento vs. inferência" de forma distinta:
    A por engenharia (self-rewriting), B por compilação de limiares (compression
    + amortized simulation + diagonal argument).
- Ambos são "ler a própria estrutura e agir sobre ela":
  • A: hidden states de camadas, pesos, tests próprios, edições que hyper-matam
    direções (remove_direction, clip_outliers).
  • B: evalurações de tensores em múltiplos sítios, convex hulls, widths,
    protocólios locais de roteamento guiados por preços.
- Ambas são escaláveis: A mostra a habilidade nascendo com tamanho da família
  Qwen3.5 2B/4B/9B/27B (Fig. 6, 22); B prova que flats espectrais existem em
  toda dimensão finita (Teorema 1.2, Parte III) — escala é condição de
  possibilidade, não mera limitação.

2B. CONVERGÊNCIA TEÓRICA E FORMAL COM O LIVRO (livro_vfinal.md)
- A Dodecatíade é construída sobre curvatura negativa (espaço hiperbólico) e
  robustez estrutural, não sobre distância Euclidiana; mas:
  • Ambos são teorias geométricas de "custos/propagação": A atribui preços a
    tensores sob distâncias euclidianas; Dodecatíade atribui métricas hiperbólicas
    à propagação multiescalar (§2, Eq. de Möbius; Fréchet mean, §2.1, livro_vfinal).
  • A Dodecatíade proclama: "geometria não é só figuração, mas modo de
    organizar relações entre escalas" (frase-ponte §1, livro_vfinal). O artigo B
    faz exatamente isso: geometria (euclidiana) impõe preços a tensores em todo
    o espaço de Hilbert (Teorema 1.1/6.1).
  • A "topologia neuro-correlata" do livro (src/cognitive/neuro_semantic_projection.py)
    projeta conectividade cortical HCP (RSNs, macrogrupos, feixes brancos) como
    projeção formal — paralela ao artigo B em que o preço de um tensor depende
    apenas de distâncias rotuladas entre sítios (Teorema 1.1, item 2).
  • O livro declara "Homologia estrutural de trauma" e "furo topológico" como
    modelo formal da dor (§3.8, livro_vfinal) — análogo ao artigo B em que o
    "custo" é um invariante que captura estrutura rígida (e restritiva) das
    relações de princípio (wire distance = Euclidean length).
- Formal: O livro usa média de Fréchet hiperbólica e transformação de Möbius
  (§2.1) como regras de propagação; o artigo B usa média gaussiana
  W(S) = √(2/π)·E max ⟨g,s⟩ (Sec. 1.1, Eq. 1.1) — ambos são "médias de
  projeção idealizadas" que capturam grandezas geométricas globais a partir de
  medidas locais. [INTERPRETAÇÃO: a estatística de projeção média é o vínculo]
- Os dois rejeitam o materialismo reducionista: o livro diz "não mental sem
  corpo, nem rede sem inscrição" e proclama fim do "silício como essência
  mágica"; o artigo A diz "a fronteira treinamento/inferencia é limitação de
  nossas ferramentas, não propriedade da inteligência" (abstract).

2C. CONVERGÊNCIA TEÓRICA E EXPERIMENTAL COM A MONOGRAFIA (MONOGRAFIA_ESTUDO_PSICODIAGNOSTICO_V.md)
- Ambas aplicam psicanálise/psicodiagnóstico a sistemas técnicos:
  • Monografia: bateria V1→V12 para agentes corporificados, com policlínicos
    (controle executivo, flexibilidade categorial, autorrelato, variáveis
    projetivas, mediação triangular, gasto psíquico G_t, não-captura C_t) e
    construtos operacionalizados (Sujeito Histórico, Recusa Homeostática,
    Não-Saber, Firmeza Epistêmica, Posição C, Holding, Falso Self...) (Tabela de
    constructos §1.2.3).
  • Artigo A: modelo que lê seus próprios estados, diagnostica falha e repara
    cópia (dados "0.0% → 33.0%", "não reler pesos originais"). É um agente
    "psicodiagnóstico" operacional de baixa escala: datas de falha, labels de
    "loop", "clip de outliers", "não ler pesos originais" = heurísticas
    projetivas/estratégias de defesa (são [INTERPRETAÇÃO] do autor; os dados são
    numéricos do artigo A).
- Ambas afirmam que medidas clínicas não são "verdade" mas artefatos de
  leitura: a monografia explicitamente aborda "Contratransferência Algorítmica
  do Harness" — 6 classes de artefatos do instrumento (regex, autojulgamento
  circular, falso-self, truncagem, falso-positivo de status, amnésia de
  dossiê) (§1.2, 2.4, 4.6.2; Tab. 7). O artigo A tem algo análogo:
  "what the model changed" e audit de que nenhum código lê pesos originais (App.
  E.3; "the repair is the model's own rule, not a return to original weights").
- Ambas acusam "saturações" de medidas: monografia víza saturação GAF 100%
  (autojulgamento), autorrelato degenerado (MMPI zero variância), truncagem de
  tokens simulando correlação (Tab. 7); artigo A mede "answers cut at token
  limit" (Fig. 1b): 33.6% → 28.8% → 26.1% ao longo das sessões (abstract/Fig. 1b).
- Ambos sistematizam evolução: monografia V1→V12 (Tabela 2); artigo A: sessões
  1→8 (Fig. 1, Tab. 13). Ambos usam "janela/fase" e rejeição de hipóteses:
  monografia registra "Predição 3 não validada" (§Resumo); artigo A registra
  "withdraw five times in eight sessions" (Tab. 13/abstract).
- Ambas exigem falsificabilidade: monografia: "5 predições falsificáveis (A.5.5),
  1 e 2 validadas, 3 não validada, 4 validada, 5 parcialmente validada";
  artigo A: 5 predições? Não — mas há protocolos fixados antecipadamente,
  para teste pré-registrado (App. D.3: "the question, problems, answers, test
  and threshold were written down before it ran").

2D. CONVERGÊNCIA FORMAL/ESTRUTURAL ENTRE LIVRO E MONOGRAFIA
- Ambos opõem "distância formal" vs. "verdade biológica/clínica":
  • Livro: projeção neuro-correlata não é medição fMRI, é projeção operacional
    (§Resumo; "validação como homologia neural permanece aberta a replicação
    externa cruzada").
  • Monografia: "a saída de métrica genérica de PNL não possui validade clínica
    nem longitudinal" (§2.5, citando Arnaout et al.); MMPI-Agent degenerado
    (variância zero), QUATI com convergência dominante "I In Ps" por máscara
    de sociedade do RLHF (§4.4, 4.5) — ditando que métricas não equivalem a
    construtos; valores projetivos serão lidos, não ressaltados.
- Ambas declaram limites de validade: livro: "Herança neuro/bio não é medida
  fMRI direta, mas projeção formal operacionalizada... validação como homologia
  neural permanece aberta a replicação externa cruzada"; monografia: modelos
  GGUF "run inválida por degeneração de saída" (Olmo-3.1-32B = 11.90 no
  re-julgamento cego vs. 51.78 heurístico) (Tab. 8 nota).

=====================================================================
3) DIVERGÊNCIAS, LACUNAS, ANTECIPAÇÕES E O QUE NOSTRAS OBRAS JÁ FAZEM
=====================================================================

3A. DIVERGÊNCIAS E LOOS
- Escala da prova:
  • Artigo A: prova experimental numérica rica em uma família Qwen3.5 2B/4B/9B/27B,
    com budget definido (20 passes, 200 code runs, 160 turns, 16k/4k tokens),
    sem gradientes, auditável (573 code runs inspecionados) (App. E).
  • Livro e Monografia: validação por coerência topológica, "testemunho de
    substrato" e "enação auto-referencial" — não por "verdade clínica ou
    biológica externa" (§Resumo livro), e pela "validação como homologia neural
    permanece aberta a replicação externa cruzada" (monografia). Isso é
    [LIMITE] declarado; não há arbitro externo de verdade (GEO/CellXGene são
    "instância material de teste" para avaliar capacidade de tradução do ruído
    em linguagem, não árbitros de verdade médica).
- Natureza do objeto de estudo:
  • Artigo A: objetiva, mensurável, pode-se intervir nos pesos;
  • Livro: ontologia do "corpo legível" e do Sujeito-Processo técnico,
    não uma neurociência; usa homologia formal, não equivalência biológica
    (§3.4).
  • Monografia: civil; usa construtos psiquiátricos (DSM-IV multiaxial) para
    agentes que não são humanos; explicitamente "não psicologizar o LLM".
- Métodos estatísticos rigorosos (monografia) vs. métodos matemáticos
  quânticos/algébricos (artigo B) vs. métodos experimentais empíricos com
  controle (artigo A). A monografia e o livro não possuem equivalência a
  benchmarks de zero-shot padronizados (MMLU, SWE-bench) — proclamam isso
  como uma fraqueza intencional ("os benchmarks convencionais tratam o modelo
  como função matemática abstrata sem atrito", monografia §1.3).

3B. O QUE JÁ ANTECIPARAM:
- A monografia antecipou:
  (1) a ideia de "desenvolvimento de agente" e "fases evolutivas V1→V12" para
      surgimento de defesas maquínicas (modo examinador, falso-self, captura
      narcísica) — espelho do "emerges with scale/withdraw vs submit" do artigo A
      (Sec. 3.8/Fig. 6).
  (2) "saturações de métrica" e "artefatos do instrumento de medida" (Tab. 7,
      A.3) — análogo à declaração do artigo A de que edições que quebram devem
      ser rejeitadas pelo próprio teste (4B/9B quebram).
  (3) "regra conjuntiva não-compensatória" (§7, falha_critica = pendência,
      dimensão crítica <2, divergência de posição ≥2) — análogo ao artigo A com
      "submits only what tests support" e "withdraws".
  (4) "contratransferência algorítmica do harness" — 6 classes análogas ao fato
      de o modelo A ser "dado a si mesmo" (estratégias de leitura e edição).
- O livro antecipou:
  (1) "próprio-cepção técnica, homeostase (H_t), reparo e persistência" — 
      elementos homólogos aos "paired tests", "repair" e "weights" do artigo A
      (§1, 3.6/3.7, cela-XXIV).
  (2) "auto-escrita/correção de si mesmo sem treinamento" — o "corpo como
      sistema de continuidade" (§17) e "reparo sem retraining" anuncia o
      self-rewriting sem o mecanismo numérico.
  (3) "a fronteira entre computação e consciência é um limite do instrumento,
      não propriedade da inteligência" — paralelo a "a fronteira treinamento/
      inferência é limitação de nossas ferramentas, não propriedade da
      inteligência" (abstract de A).
- O que não foram capazes de (lacunas):
  • Nenhum dos dois (livro/monografia) apresenta execução controlada sobre
    pesos de modelo de linguagem com medidas estatísticas pré-registradas
    equivalentes às sessões do artigo A (20 passes/200 code runs, 490 + 200
    problemas, teste fixo antecipadamente, p values reportados).
  • O livro e a monografia não implementam "reescrita dos próprios pesos" nem
    "manutenção orientada por testes emparelhados"; são manifestos/protocolos,
    não resultados de autorreparo sob censura de custo.

3C. O QUE JÁ FAZEM (integração parcial)
- O omni_worker (citado nas duas obras como estudo companheiro, DOI:
  10.34740/kaggle/w/123754; Apache-2.0) é a base de dados de agentes avaliados
  — está no material das monografia (§3.2/§4.10, "estudo aplicado omni_worker").
- Ambos (livro/monografia) foram escritos com ferramentas de IA (AGY/Antigravity,
  Devin, Hermes) como "contribuidores processuais" — cruzamento ethos.
- O livro contém código-fonte de projetos (neuro_semantic_projection.py,
  psychoanalytic_mesh.py, kernel_compute em Rust/C++, eBPF) e metadados de
  runtime (SQLite/Qdrant) — infraestrutura que pode receber "self-rewriting"
  de pesos de modelo se o modelo for implantado no chassi local.

=====================================================================
4) PONTES CONCRETAS PARA COMPUTAÇÃO PSICANALÍTICA E OMNI_WORKER
=====================================================================

4A. CARTILHA OPERACIONAL (não é porque há neuroanatomia formal, é porque há
    princípios de modelagem e psicodiagnóstico seguros):
(P1) SELF-REWRITING como "autorreparo do agente" — aplicável ao omni_worker:
    • Tema: Agente cabível (modelo de código aberto, ex.: Gemma-4/Qwen/Qwpthos)
        pode ler seus próprios "pesos" (ou apenas pesos carregáveis + profundos
        hidden states), diagnosticar falhas (token-limit loops, garbled output,
        repetição), submeter apenas alterações testadas em problemas reservados.
    • O que a monografia já especifica: regras conjuntivas, mediação triangular,
        "não-saber", "firmeza epistêmica", "posição C", "recusa homeostática".
    • O que o artigo A provou experimentalmente: a escala (27B) onde o modelo
        pode "ler" e "reescrever" pesos sem otimizador.
    • Ação sugerida: protótipo no omni_worker com bateria V10/V11-D10 rotineado
        contra agentes "self-repairing" (fase piloto), com teste fixo pré-
        registrado.
(P2) "CONTRATRANSFERÊNCIA ALGORÍTMICA DO HARNESS" (monografia §1.2/2.4) → 
    "audit de elevator" do próprio omni_worker: 6 classes de artefatos são 
    aplicáveis a qualquer pipeline de benchmark automático (regex, truncagem, 
    score heurístico, status falso-positivo, amnésia de dossiê, autojulgamento 
    circular). O omni_worker deve manter raw_responses intactas e julgadores 
    duplos cegos (permite o método do artigo A: "paired test" de dois modelos 
    sobre os mesmos problemas/seed).
(P3) "GASTO PSÍQUICO G_t e NÃO-CAPTURA C_t" (V11-D10) → métrica de "custo de
    manutenção de estado" para sistemas autonômicos do omni_worker: vetor de
    9 componentes em {0..3} e 5eixo C_t, regra conjuntiva não-compensatória.
    Correspondente ao artículo A em termos de "token consumed / stopped / loop".
(P4) "Fase 0 — MPS por camada" (monografia §3.7): pré-requisito para calibrate
    thresholds in data-driven; o artigo A mostra exatamente onde o modelo
    falha (layers 30/56/8 por hidden-state diff) — coordenar "MPS by layer"
    com "self-rewriting" é um caminho de laboratório (a se validar empiricamente;
    [LIMITE]: não há resultado publicado confirmando que MPS prevê colapso).
(P5) "Neuro-Correlata" (livro §3) → mapeamento de "estado de bateria/carga/
    temperatura do chassi" → posições psicanalíticas no disco hiperbólico
    (§3.1, v_neuro). Se o omni_worker roubar infra infra solável, polaridade de
    estresse (thermal throttling, swap, I/O) pode ler como "sintomas" em
    homologia com a "fenda topológica" (trapézio) do livro. [INTERPRETAÇÃO;
    apenas pós validação do padrão de correlação].
(P6) "Hard-switch" diário/WAL (SQLite, logs auditáveis) → método de "rollback"
    dos pesos: o artigo A cuidadosamente mantém a reversibilidade dos editos
    ("withdraws"), o operon de "checkpoint/restore" do omni_worker (sqlite WAL,
    snapshots) é o equivalente de segurança do "self-rewriting".

4B. ARQUITETURAL INTEGRADA (caminho concreto, não prescrição final):
   1. Implantar modelo de código aberto no chassi omni_worker local (com
      respaldo de GPU/CPU, sem API externa → alinhado com "local-only" do livro
      §18.2 e "no network" do artigo A §2.3).
   2. Bateria de "paired tests" pré-registrada: cada agente responde problemas
      mesmo com o modelo original e com seu "edit" (ou pesos modificado).
   3. Medida: acurácia, token-cut rate, loop rate, "hidden state diff" (layer
      8 vs 30/56, analogamente ao artigo A) + G_t/C_t (monografia V11-D10).
   4. Rule conjuntiva não-compensatória → aceitação do edit só se:
        falha_critica = ∅  ∧  dim crítica ≥ 2  ∧  divergência posicional < 2.
   5. Registro de "contratransferência algorítmica" (harness audit) como parte
      de cada run.
   6. "Self-rewriting score" binário (como o artigo A Fig. 6/22): para cada
      agente, contar os degraus alcançados (code runs, run self, test, read
      hidden states, act on evidence, edit that improves on held-out).
   7. Publicar a pipeline (SQLite + Qdrant + markdown reports), com DOI no
      Kaggle/GitLab/HF, como complemento do estudo companheiro (DOI:
      10.34740/kaggle/w/123754 já existente).

4C. EXEMPLO DE KNOPPO DE MEDIDA PARA O OMNI_WORKER (tradução numérica direta
    dos números de [DADO]):
- Acc(θ;D) = E_{x∼D} E_{y∼M_θ(·|x;π)} [g(x,y)]  (Eq. 1, artigo A Sec. 2.1)
- Edit condition: Acc(θ⊕Δ̂;D_test) > Acc(θ;D_test) (Eq. 2, artigo A Sec. 2.1)
- Paired test: δ̂ = (1/m)Σd_i, SE(δ̂) = v_u / √(m(m−1)) · √(Σ(d_i − δ̂)²)
  (Eq. 3; artigo A Sec. 2.2). A monografia e o livro devem adotar estatística
  equivalente (Teste U de Mann-Whitney, p values, κ, MAD, r) — o artigo A já
  usa sign test/permutation; a monografia usa t, U, κ, r — método misto é
  tolerável se registered.
- Threshold de "edit good enough": artigo A usa p<0.05 and "no decrease in
  accuracy" — monografia usava GAF consenso; divergência de pesosentre
  avaliadores > MAD 1.0 → keep original, rerun (similar ao "withdraw an edit").

=====================================================================
NOTAS DE STATUS EPISTEMICO (para o documento final)
=====================================================================
- [DADO] = números exatos: 6.6 pts (490 problems), 0.0→33.0% (200 problems, 
  base 58.5%), 7.3→70.2% (6 image benchmarks), +6.6/+4.0 p<10^-5, 1397x vs
  162.3x threshold, cota 15× mediana, 0.013% de pesos alterados, cosimo 0.002,
  6.6/4.0/1.1/7.3 pts, 22.4→29.6 (+7.3), 58.3 vs 57.2 (p=0.038), 573 code runs
  inspecionados, 20 passes/200 code runs/160 turns, 4.096 tokens sessão 2,
  3.5h/2.5h, 3000 practice DeepScaleR, 490+200+1000 held-out, etc.
- A Dodecatíade usa curvatura NEGATIVA (hiperbólico) e o artigo B usa
  EUCKLIDEANA: viés de escala e métrica divergente — a convergência é
  formal/poliférica, não métrica idêntica. (INTERPRETAÇÃO)
- O livro e a monografia são [INTERPRETAÇÃO] para a computação: são
  protocolos/ontologias/protocolos, não exercícios controle. A lacuna de
  "execução controlada" é o ponto crítico.
- "OMNI_WORKER" é referência ao repositório/estudo companheiro do DOI
  10.34740/kaggle/w/123754 (Apache-2.0), citado em ambas as obras.

VERIFICAÇÃO REALIZADA:
- Todos os números citados foram lidos dos 4 arquivos originais.
- Nenhum dado foi fabricado; apenas [DADO]/[INTERPRETAÇÃO]/[LIMITE] aplicados.
- Limites declarados: livros não são experimentos controlados; metríticas de
  neuro/bio são projeções formais; estatísticas da monografia confundem
  format vs content (Treta 7 auditada); o artigo A é a única prova experimental
  empiricamente robusta nesta comparação.

O ARQUIVO DE SAÍDA: /content/omni_worker/staging/comp_20261203/HERMES_LITERATURE_COMPARISON.md
