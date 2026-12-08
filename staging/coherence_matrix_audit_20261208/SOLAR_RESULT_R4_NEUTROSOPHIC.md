# SOLAR ROUND 4 — Matrizes formais neutrosóficas aplicadas ao omni_worker

**Data**: 2026-12-08  **Status**: read-only (nenhuma edição de código, commit ou reinício)
**Fonte primária**: `staging/coherence_matrix_audit_20261208/neutrosophic_book.txt`
(Jafari/Smarandache/Nordo, *Neutrosophic Cybersecurity Mathematical Foundations, Evidence Fusion and Resilient Digital Systems*, NSIA, 2026; ISBN 978-1-972502-91-4; 14.724 linhas, 724 KB)
**Fontes secundárias**: `data/shared_workspace.sqlite` (233.661 eventos, leitura `mode=ro`); `src/omni_coworker/kernel_daemon/metastability.py`, `ignition.py`, `kernel_hooks/compute.py`; `vendor/kernel/freud10d/src/lib.rs`.
**Legenda epistêmica**: `[DADO]` verificado diretamente (livro, banco ou código, com referência); `[DERIVADO]` calculado por mim a partir de [DADO], com o cálculo mostrado; `[INTERPRETAÇÃO]` proposta/modelo meu, não está no livro nem no código; `[LIMITE]` restrição conhecida ou ausência verificada.

---

## 0. Veredito em uma tela

1. O livro **não é um tratado de matrizes**. São 27 capítulos: 26 aplicações (Ch. 1–26) com exatamente **11 estudos sintéticos cada = 286 estudos**, todos seguindo o mesmo template. O conteúdo formal é praticamente único: **26 Definitions e 1 Proposition** em todo o arquivo (`grep -c` verificado). `[DADO]`
2. **Q2 não tem resposta positiva**: o livro não define matrizes neutrosóficas de relação, decisão ou adjacência, nem operações matriciais, nem fecho. As 2 ocorrências de "matrix" são a *loss matrix* dos estudos custo-sensitive e a "cost matrix" citada em F7. `[DADO]` A premissa do item 2 do brief não é sustentada pelo texto.
3. **A soma não é restrita — e isso é deliberado**: "not required to sum to one" aparece 27 vezes (prefácio + 26 definições). O espaço é o *product cube* [0,1]³, não o simplex. Qualquer normalização T+I+F=1 sai do formalismo. `[DADO]`
4. **Abstenção não é limiar em I**: é `argmin` de uma matriz de perdas com p = S(N) como proxy declarado; I entra como *custo do adiamento* (L_R = 1.2 + I) e como gatilho de aquisição de mais evidência (F8). O livro não escreve "abstenha se I > θ". `[DADO]`
5. **Mapeamento**: T é viável para os 5 canais; I também, mas com uma correção de escala em kuramoto (a forma ingênua `pstdev/0.05` satura em 1.0 porque o mínimo observado de `pstdev(state_vec)` é exatamente 0.0500 — a distância até o piso deve ser normalizada, não a razão). **F é o ponto fraco: só `scalar_lack` tem um F próprio com magnitude** (dispersão dos 4 eixos, 60% de zeros); `coherence_now` e `integration` dependem da mesma pressão global (`pressure_load`), sem fonte por canal; `kuramoto_r` só tem indicador binário (90% ones); `synergy_proxy` não tem nenhuma. `integration` (mediana 0.005) e `synergy_proxy` (mediana 0.0000) são ainda mais degenerados em T. `[DADO]` + `[DERIVADO]`
6. O repo **já emite triples** em `kernel.freud10d.neutrosophic`, mas com **F ≡ 0 em 300/300 ciclos** e I = 1−T: é a convenção intuicionista-fuzzy que o livro rejeita explicitamente. `tension_penalty` não existe no bundle Python e, no crate, é estruturalmente 0 (mean|state| máximo 0.2030 < 0.5). `[DADO]`
7. Valor real do exercício não é a matriz: é descobrir que **o bundle não tem evidência de oposição por canal** — tem um conflito global (tension), uma disponibilidade global (absent_fields) e sinais de T quase constantes. O formalismo neutrosófico torna essa falta visível, que é exatamente a tese do livro. `[INTERPRETAÇÃO]`

---

## 1. Q1 — Formalismo central

### 1.1 (a) Conjunto neutrosófico (T,I,F) e a restrição sobre soma

**Definição 1.1** (Ch. 1, §1.2, p. 2; linha 736 do arquivo):

> "A case-specific assessment is a map N : X → [0, 1]³, where N(x) = (T(x), I(x), F(x)). For this application, support is associated with a verified malicious process, opposition with an authenticated benign explanation, and indeterminacy with missing process lineage. **The grades are not required to sum to one.**"
> "Use the product cube as the state space, not the probability simplex. The coordinate order distinguishes evidence for a claim, unresolved evidence, and evidence against it."

Semântica por capítulo (mesma estrutura, domínios diferentes): Ch. 2 (assinatura idêntica / credencial revogada / serviço de revogação indisponível), Ch. 4 (corroboração independente / causa documentada de falso-positivo / dependência de origem desconhecida), Ch. 7 (telemetry anômala corroborada / fluxo de manutenção autorizado / registros de fluxo incompletos), Ch. 22 (caminho de dependência testado / link não observado / falha documentada), Ch. 23 (cobertura local verificada / fronteiras de cobertura desconhecidas / ponto cego documentado).

**Sobre a soma**: há **27 ocorrências** de "sum to one", e todas negam a restrição (prefácio p. iv: "assessed independently and **not forced to sum to one**"; 26 definições: "not required to sum to one"). Não há na obra nenhuma uma condição T+I+F=1, T+I+F≤1, normalização ou renormalização das coordenadas. `[DADO]`

Consequência formal: (T,I,F) ∈ [0,1]³ é um **cubo de produto**, não um simplex. A célula (1,1,1) é admissível (suporte máximo e contradição máximo simultâneos), e (0,0,0) também (ausência total de evidência). A distinção que o livro quer preservar é justamente a que o simplex apaga: "não sei" ≠ "sei que não" ≠ "sei que sim". `[INTERPRETAÇÃO]` (a leitura da intenção, apoiada no prefácio p. iv e no abstract p. iii)

**Correção de vocabulário do brief**: o livro usa "opposition"/"falsity" como **evidência contrária à proposição**, não como falsidade lógica do predicado. Não há negação, conectivo nem semântica lógica proposicional definida — a "lógica" é citada como referência ([47] neutrosophic logic, [49] refined, [51] modal) mas não é formalizada no texto. `[DADO]`

### 1.2 (b) Cubo [0,1]³ e ordem parcial ⪯

O livro **não nomeia** um objeto "neutrosophic cube". A expressão é "the product cube" (Ch. 1, §1.2, linha 740), usada também em 1.7.7 ("Convexity preserves the cube") e 1.7.8 ("maps the cube into itself"). Não há definição de topologia, reticulado, operadores ∧/∨, join/meet, supremo/infimo: `lattice` ocorre uma única vez e é a referência [15] "Module-Lattice-Based" (NIST FIPS 203); `join`/`meet` ocorrem apenas nessa mesma frase. `[DADO]`

A **ordem parcial** existe, mas só como "evidence order", definida em 1.7.2 (p. 6; linhas 850–852) e repetida idêntica em 2.7.2, 3.7.2, …, 26.7.2 (26 ocorrências do mesmo parágrafo):

> "For x ⪯ y precisely when Tx ≤ Ty, Ix ≥ Iy and Fx ≥ Fy, the affine score is isotone. This follows by subtracting the two scores and observing that all three terms have nonnegative sign."
> "This order is partial: conflicting assessments can be incomparable. The existence of incomparability is a feature of the representation, not a numerical error."

Propriedades verificadas: (i) é parcial (reflexiva, antissimétrica, transitiva) por construção componente a componente; (ii) é **estrita** nas três coordenadas, então pares em conflito são incomparáveis; (iii) S é isotone nessa ordem (verificado em 1.7.2: 2 pares estritamente comparáveis entre 10, e os scores são monótonos); (iv) **não há** operação de fecho, antimatriz nem maximal elements definida — só a contagem de "Dominating records" (quantidade, não IDs). `[DADO]` + `[DERIVADO]`

Item importante para o brief: a ordem **não** é a ordem produto usual de [0,1]³ (que seria coordenada a coordenada no mesmo sentido). Aqui I e F vão em sentido inverso a T: "melhor evidência" = T maior, I menor, F menor. Isso é uma ordem de *verdade da proposição*, não de "magnitude do tripleto". `[DERIVADO]`

### 1.3 (c) Fusão/convexidade entre fontes

**Definição 4.1** (Ch. 4, §4.2, p. 44) repete N: X → [0,1]³, com a semântica de Ch. 4. A regra operacional é explícita (linha 2344):

> "Group observations by source lineage before applying a convex combination. **Weight groups rather than duplicate messages.**"

**Proposição 1.2** (p. 3; linha 784): "The convex fusion of finitely many triples in [0,1]³ with nonnegative weights summing to one remains in [0,1]³." Prova: cada coordenada é combinação convexa de números em [0,1]. É o único teorema formal do livro. `[DADO]`

Operação efetiva (caso de duas fontes, Ch. 1 §1.3 p. 2; idêntico em 2.3, 3.3, …, 26.3):

```
N* = w·N_A + (1−w)·N_B,   w ∈ [0,1]          (componente a componente)
ex.: 0.6·(0.45,0.12,0.15) + 0.4·(0.20,0.15,0.65) = (0.350, 0.132, 0.350)
```

Fusão e sensibilidade (Ch. 1 §1.4 p. 3; Ch. 4 §4.4 p. 45): como S é afim, S(N(w)) = w·S(N_A) + (1−w)·S(N_B), o que dá **intervalo exato** do score sob incerteza de peso (endpoint scores 0.727 e 0.467 no exemplo de Ch. 1). O livro explicitamente **não** justifica tratar observações correlacionadas como independentes. `[DADO]`

Dependência de origem (1.7.4, p. 8): média por registro vs média de médias por origem; a diferença é a medida de sensibilidade. Ex.: 0.551 (record average) vs 0.567 (origin average) para 3 registros compartilhando origem. `[DADO]` `[DERIVADO]` (recalculado: 0.5507 e 0.5674)

Comparação com outros formalismos (Ch. 4 §4.6, p. 45): Dempster–Shafer [11,44] e lógica subjetiva [21] "renormalize conflict or encode it in a different way"; a fusão convexa do livro **não** renormaliza. `[DADO]`

Limites declarados (Ch. 27 §27.1, pp. 353–354): F1 pede operador de fusão indexado por grafo de proveniência com evidência de ancestral comum contada uma vez, idempotente, monotônico na ordem de evidência e invariante a renomeação de fontes; F2 pede comparação com D-S e lógica subjetiva nos mesmos inputs. **Ou seja: o livro reconhece que sua própria fusão é o caso mais simples e deixa o caso dependente como problema aberto.** `[DADO]`

### 1.4 (d) Abstenção/recusa quando I é alto

**Ch. 5, §5.1 (p. 57)**: "An abstention is an explicit request for more information rather than automatic permission or denial." Proposição sob revisão: "a containment action is justified". Semântica: T = comportamento malicioso confirmado; F = exceção operacional verificada; I = impacto de serviço desconhecido.

**Ch. 5, §5.6 (p. 58)** — a única referência conceitual: abstenção remete a Chow (trade-off erro-rejeito [8]) e à decisão de três vias com regiões de aceitação, rejeição e **deferimento** [55,42]; "the deferment region is the set of cases routed to a human reviewer."

**Regra formal (Ch. 5 §5.7.6, p. 64; idêntica em 1.7.6 p. 10 e 26.7.6)**:

```
p = S(N) = (2 + T − I − F)/3            # proxy declarado, NÃO probabilidade
L+ = 4(1 − p)                            # custo de decidir "sim" errado
L− = 7p                                  # custo de decidir "não" errado
LR = 1.2 + I                             # custo de adiamento (review)
ação = argmin{L+, L−, LR}
```

Exemplo verificado (Ch. 5, 5 registros): review minimiza em **4 de 5** (o livro declara 4, contando empates); em Ch. 1, review minimiza em 3 de 5. `[DADO]` `[DERIVADO]` (recalculei as 10 perdas e as duas contagens)

O que **não** existe: nenhuma regra "abstenha se I > θ"; nenhum limiar otimal derivado; nenhuma prova de que o mínimo de perdas é o critério correto (os coeficientes 4, 7 e 1.2 são "policy choices"/exemplo didático, e o livro diz "This is a scenario calculation, not a calibrated probability or a deployment recommendation"). A única formulação de limiar é F7 (Ch. 27 §27.2, p. 354): determinar os limiares de revisão que minimizam perda esperada sob capacidade fixa de analistas, generalizando Chow e as decisões de três vias probabilísticas — **problema aberto**, não resultado. `[DADO]`

Observação crítica para o mapeamento: como L_R cresce com I, **I é o custo de adiamento**, não o gatilho. Um caso com I alto e S longe do limiar não vai a review; um caso com I baixo e S no limiar também não. O que define a abstenção é a **competição entre os três custos**. `[DERIVADO]`

---

## 2. Q2 — Matrizes: resultado negativo verificado

**Não existe construção formal de matriz neutrosófica no livro.** Evidência (varredura integral dos 14.724 lines):

| Termo | Ocorrências | Contexto |
|---|---|---|
| `matrix` | 2 | "loss matrix" (1.7.6, 5.7.6, 26.7.6 — matriz de perdas por registro) e "cost matrix" (27.2 F7, citação de Chow) |
| `adjacency` | 0 | — |
| `relation matrix` / `decision matrix` | 0 | — |
| `incidence` / `weighted graph` | 0 | — |
| `lattice` | 1 | referência [15] NIST FIPS 203 (Module-Lattice-Based KEM) |
| `join` / `meet` | 40/42 | todas em "Module-Lattice-Based" (ou "meeting") |
| `entropy` | **0** | — |

A única passagem que chega perto de uma construção estrutural é Ch. 22 §22.2 (p. 283; linha 11802), e é **prosa, não fórmula**:

> "Assign triples to edges and use a conservative path rule with minimum support and maximum opposition and indeterminacy. Compare alternative paths without assuming independence."

Não há definição da operação de composição de caminho, não há exemplo numérico, não há prova de associatividade/identidade, e os 11 estudos de Ch. 22 não cobrem composição de caminhos. Ou seja: a "matriz de adjacência" que o brief pressupõe **não é definida**; no máximo há uma regra de prosa para composição de caminhos num grafo de dependências. `[DADO]` `[INTERPRETAÇÃO]` (a avaliação de que é insuficiente)

Ch. 23 é o outro caso especial: topologia de monitoragem. Gera a topologia a partir de uma subbase {{a,b},{b,c}} → {∅,{b},{a,b},{b,c},X}, exige que a interseção seja aberta, e avisa: "This construction is a **crisp topology with triadic labels, not a claim that every neutrosophic topology reduces to a crisp one**" e "arbitrary thresholded neighborhoods need not form a topology". `[DADO]` Isso é relevante: se se construir uma "matriz de vizinhança" a partir de limiares do bundle, o próprio livro adverte que pode não ser topologia.

**O que se pode construir sem sair do livro** `[DERIVADO]`, e só isso:

- Objeto: N: X → [0,1]³ (Def. 1.1). Uma "matriz" é, no mínimo, uma família indexada de triplos; o livro não precisa da palavra.
- Operações: componente a componente — combinação convexa (Prop. 1.2), extensão intervalar (1.7.3), transformação de estresse (1.7.8), fusão com proveniência (Ch. 4).
- Fecho: o único fecho afirmado é o da Proposição 1.2 (a combinação convexa permanece no cubo). Não há fecho transitive/closure; a regra de caminho de Ch. 22 é prosa e não é fechada formalmente.
- Ordem: ⪯ de 1.7.2 aplicada elemento a elemento; comparabilidade é parcial, então ranking por S é apenas um desempate ad-hoc, não uma consequência da ordem. `[DERIVADO]`

Se o objetivo operacional é uma matriz 5 canais × 3 coordenadas, a construção mínima defensável é: `N ∈ ([0,1]³)^5`, com cada coluna um canal, e fusão entre canais por combinação convexa com pesos de política (não empíricos). Isso é `[INTERPRETAÇÃO]` minha, coerente com Def. 1.1 + Prop. 1.2, **não** uma construção do livro. Matriz de adjacência, multiplicação de matrizes, fecho transitivo e auto-fusão de canais dependentes (integration e cohesion vêm do mesmo conjunto de elementos; synergy dos mesmos prefixes) **não** são suportados pelo texto e exigiriam um formalismo novo — é exatamente o F1 de Ch. 27.

---

## 3. Q3 — Escalares derivados de (T,I,F): fórmulas exatas

Todas as fórmulas abaixo estão literalmente no livro; a coluna "verificação" é meu recálculo sobre os registros impressos. `[DADO]` para a fórmula, `[DERIVADO]` para o recálculo.

| Métrica | Fórmula exata | Onde | Verificação |
|---|---|---|---|
| Score/rank | S(T,I,F) = (2 + T − I − F)/3 | 1.3, 2.3, …, 26.3 (26× idêntico) | 1.7.1: 0.3713 → 0.371 ✓; 1.7.2: 0.5567/0.4367/0.4700/0.5333/0.6867 ✓ |
| Índice de conflito | C = min(T, F) | 2.2, 1.7.5 (p. 9) | 1.7.5 rec. 1: min(0.900,0.420)=0.420 ✓ |
| Ignorância | U = I (separada de C) | 2.2, 1.7.5 | "A high conflict index does not entail a high ignorance coordinate" |
| Extensão intervalar | r; clip em [0,1]. Baixo = S(T−r, I+r, F+r); Alto = S(T+r, I−r, F−r) | 1.7.3 (p. 7) | r=0.08: [0.247,0.407],[0.220,0.380],[0.503,0.663],[0.530,0.690],[0.377,0.537] ✓; largura máx 0.160 = 2r ✓ |
| Média por registro vs por origem | mean S(N_i) vs mean_g mean_{i∈g} S(N_i) | 1.7.4 (p. 8) | 0.5507 vs 0.5674 → impressos 0.551/0.567 ✓ |
| Perdas / decisão | p=S; L+=4(1−p); L−=7p; LR=1.2+I; argmin | 1.7.6, 5.7.6, 26.7.6 | 1.7.6: review em 3/5 ✓; 5.7.6: review em 4/5 ✓; todas as 10 perdas conferem a 3 decimais |
| Suavização temporal | z_k = 0.65·z_{k−1} + 0.35·N_k, z_1 = N_1 | 1.7.7 (p. 11) | recálculo: 0.427, 0.5515→0.551, 0.477, 0.600, 0.604 ✓ (diferença máx 0.001 por arredondamento) |
| Estresse | M_r(T,I,F) = ((1−r)T, I + r(1−I), (1−r)F); M_1 = (0,1,0) | 1.7.8 (p. 12) | r=0.25: 0.436, 0.358, 0.608, 0.396, 0.253 ✓ (diferença máx 0.0003) |
| Prioridade de revisão | P = h·(0.5T + 0.3I + 0.2·min(T,F)), h=fator de impacto independente | 1.7.10 (p. 14) | 0.4380, 0.2219, 0.0886, 0.5850, 0.3033 ✓ (impressos 0.438/0.222/0.089/0.585/0.303) |
| Leave-one-out | |mean score sem registro i − mean score completo| | 1.7.11 (p. 15) | 0.003, 0.017, 0.036, 0.008, 0.025 ✓ (máx 0.036 no registro 3) |
| Avaliação | limiar 0.65 fixo; contar antes de dividir; precision/recall indefinidas nos casos degenerados | 1.7.9 (p. 13) | predições 1,1,0,1,0 = impressas; 1 acordo em 5 |
| Ordem/dominação | x ⪯ y ⟺ Tx≤Ty, Ix≥Iy, Fx≥Fy; contar dominadores | 1.7.2 (p. 6) | 5 scores ✓; 2 pares comparáveis ✓; contagens 0,2,0,0,0 ✓ |

Propriedades que o livro **não** fornece e que o brief menciona:

- **Entropia neutrosófica: não existe.** Zero ocorrências de "entropy" no arquivo. Não há H(T,I,F), entropia de Renyi, de Tsallis nem medição de incerteza por entropia. `[DADO]`
- **Indeterminacy normalizada** (ex.: I/(T+I+F)): não definida. O livro faz o oposto — recusa normalizar (§1.1, 27×). Uma normalização por soma criaria undefined em (0,0,0) e colapsaria o caso "T e F altos", que é o caso central do formalismo. Se for usada, é escolha externa, marcada `[INTERPRETAÇÃO]`. `[DADO]`+`[INTERPRETAÇÃO]`
- **Distância ao vértice ideal** (ex.: 1 − ‖(T,I,F) − (1,0,0)‖): não definida. S é linear e equivalente a uma projeção simples, não uma distância euclidiana. `[DADO]`
- **Operadores algébricos** (t-norm/t-conorm, negação, implicação, mediação): não definidos. Só combinação convexa, extensão intervalar, estresse e suavização. `[DADO]`
- **Interpretação probabilística**: explicitamente negada. "Neither quantity is a probability that the proposition holds" (26×); Ch. 24 §24.6: "Neutrosophic scores are not probabilities, so calibration must be defined against the stated evidence semantics, not against frequencies alone." Brier score é citado só como referência para previsões probabilísticas. `[DADO]`

Dois alertas formais que valem para o mapeamento:

1. **S é afim e tem faixa [0,1] com S(1,0,0)=1 e S(0,1,1)=0.** Portanto S não pode distinguir (1,0.5,0.5) de (0.5,0.5,0) (ambos 0.667) — a ordem parcial já diz que esses dois são incomparáveis. Usar S como "número de confiança" reintroduz exatamente o colapso que o livro quer evitar. `[DERIVADO]`
2. **Os coeficientes 4, 7 e 1.2 são fixos nos 26 capítulos** (verificável: `L+ = 4(1` aparece 26×; `LR = 1.2 + I` 26×) e o limiar 0.65 também (26×). Não são calibração: são template. `[DADO]`

---

## 4. Q4 — Mapeamento para os 5 canais reais

### 4.1 O que o bundle realmente contém (últimos 300–400 eventos por tópico, read-only)

| Canal (brief) | Tópico / caminho | N | Min | Mediana | Max | Observação |
|---|---|---|---|---|---|---|
| coherence_now | `kernel.metastability` → `coherence_now` | 400 | 0.1243 | 0.3841 | 0.4485 | 1−2·pstdev de 7 canais de hardware; **não é** metastabilidade temporal |
| (metastabilidade) | `kernel.metastability` → `s_meta` | 369 | 0.0020 | 0.0231 | 0.0692 | pstdev de `coherence_now` na janela de 40 ciclos |
| integration | `kernel.phi_meta` → `integration` | 386 | 0.0000 | 0.0050 | 0.2143 | MI de flags binárias quase constantes — degenerado |
| (cohesion) | `kernel.phi_meta` → `cohesion` | 386 | 0.0000 | 0.9193 | 1.0000 | complementar de integration |
| (diversity) | `kernel.phi_meta` → `diversity` | 386 | 0.0500 | 0.1000 | 1.0000 | <0.3 em 150/286 (52.4%) |
| synergy_proxy | `kernel.workspace` → `synergy_proxy` | 400 | 0.0000 | 0.0000 | 0.8113 | mediana exatamente 0 — degenerado |
| kuramoto_r | `kernel.sovereign_kuramoto` → `kuramoto_r_triad` | 300 | 0.9650 | 0.9686 | 0.9689 | **range 0.0039** — praticamente constante |
| kuramoto_r (cópia) | `kernel.workspace` → `mesh_channels.kuramoto_r` | 129 | 0.9650 | 0.9686 | 0.9688 | publicado só quando o tópico existe |
| scalar_lack | `agency.desire.lack_graph` → `scalar_lack` | 300 | 0.4454 | 0.5000 | 0.7035 | único dos 5 com faixa razoável (0.258) |
| (ausência) | `agency.lack_envelope` → `absent_fields` | 500 | 0 campos | 17 campos | 17 campos | 442/500 não vazio; 389/500 com 17 (todos os bio.*) |
| (confiança) | `agency.lack_envelope` → `confidence` | 300 | 0 | 0 | 1 | 184 zeros, 92 uns, 24 intermediários |
| (conflito) | `kernel.freud10d` → `tension` (= Σ\|state\|) | 300 | 1.0542 | 1.1637 | 2.0296 | soma, não média; ver §4.3 |
| (conflito) | `kernel.freud10d` → `structural.conflict_intensity` | 300 | 0.0276 | 0.0305 | 0.0526 | já em [0,1], faixa estreita |
| (fase) | `kernel.sovereign_kuramoto` → `phase_spread` | 134 | 0.1599 | 0.1754 | 0.2840 | melhor substituto variável de kuramoto_r |

Fontes de código: `metastability.py:125-131` (`_channel_values`, `_coherence = 1 − 2·pstdev`, exige ≥3 canais), `:196-213` (`cycle`, `s_meta = pstdev(_COHERENCE)`, `WINDOW=40` na linha 35), `ignition.py:132-162` (`_mesh_channels`, `_channel_coherence`), `:165-184` (`_degenerate_channels`), `compute.py:276-297` (`neutrosophic` do crate; `tension = sum(abs(v))`), `vendor/kernel/freud10d/src/lib.rs:296-318` (`neutrosophic_state`).

### 4.2 Tabela de mapeamento proposta

Todas as linhas são `[INTERPRETAÇÃO]` (proposta minha). Os campos são `[DADO]`; os intervalos, `[DERIVADO]`.

| Canal | T ← campo | I ← campo | F ← campo | Justificativa |
|---|---|---|---|---|
| `coherence_now` | `metastability.coherence_now` (já [0,1]) | 1 − min(1, n_canais_presentes/7), contando `{psi_io_some, psi_mem_some, psi_cpu_some, cpu_percent, vram_ratio, gpu_util, gpu_temp}` | `m_t.pressure_load` | T mede dispersão instantânea entre canais de hardware (maior = mais coerente). I mede falta de canais (coherence_now é None com <3). F mede pressão de sistema — a única fonte de pressão fora dos 7 canais de hardware; nota: é a mesma grandeza usada em `integration`. |
| `integration` | `phi_meta.integration` | 1 − `phi_meta.diversity` | `phi_meta.pressure_load` (mesma pressão global da linha acima) | integration é MI entre flags binárias de elemento; com diversity baixa o MI ≈ 0 por construção (ignition.py:165-184). I quantifica a não-identificabilidade estrutural; F é carga de sistema, sem passar por MI. Não há F próprio: o bundle tem uma só pressão global. |
| `synergy_proxy` | `workspace.synergy_proxy` | 1 se `distinct_prefixes < 2` else 0 | **sem fonte independente** (ver nota) | MI de presença entre prefixes; com 1 prefixo o MI é 0 por construção (não é evidência de acoplamento). I = não-identificabilidade estrutural. Não existe F de magnitude independente: `1−synergy_proxy` é o complemento (degenerado) e `synergy_counts` é outro estimador da mesma grandeza, não oposição. |
| `kuramoto_r` | `sovereign_kuramoto.kuramoto_r_triad` | min(1, max(0, (pstdev(`freud10d.state_vec[:10]`) − 0.05)/0.05)) | 1 se `hopf_regime == "chaotic"` else 0 | T é ordem de fase; com r≈0.968 o triplo é quase constante. I mede a incerteza estrutural da solução de fases (é exatamente o limiar que `ignition._degenerate_channels` usa para `kuramoto_r`). F sinaliza que r≈1 é trivial quando o modelo é inválido (regime caótico / state_vec constante) — a mesma lógica do docstring de `ignition.py:165-184`. |
| `scalar_lack` | `lack_graph.scalar_lack` | min(1, len(`lack_envelope.absent_fields`)/17) | min(1, pstdev(`vector_4d`)/0.10) | T é a magnitude do lack; I é cobertura de evidência faltante (campos bio/estruturais ausentes); F mede discordância entre os 4 eixos — se os eixos não concordam, o escalar é artefato de agregação. Alternativas rejeitadas: I ← 1−confidence (61% de zeros em 300 ciclos) e F ← 1−scalar_lack (complemento exato). |

**Nota obrigatória na linha `synergy_proxy`**: o livro exige que F seja evidência **independente** da fusão. Para synergy, o bundle não tem isso. Projetar F = 1 − synergy_proxy produziria I = F = 1−T, ou seja, a convenção intuicionista que o livro rejeita — e que o próprio repo adota em `freud10d`. Se um F for obrigatório por contrato, a saída honesta é F = 1[distinct_prefixes < 2] (indicador estrutural, não grau), declarado como tal.

### 4.3 Correções factuais ao briefing

1. **`tension_penalty` não está no bundle Python.** Não existe em `data/shared_workspace.sqlite` nem em `src/` (grep: 0 ocorrências em código/JSON; só aparece no crate e em documentos anteriores). Ele é calculado em `vendor/kernel/freud10d/src/lib.rs:296-318`: `tension_penalty = (mean|state| − 0.5).clamp(0, 0.5)`. E é **estruturalmente 0**: em 300/300 ciclos, mean|state| ≤ 0.2030 (o campo publicado `tension` é Σ|state|, `compute.py:277`, máximo 2.0296). Ou seja, o limiar 0.5 só seria atingido com Σ|state| > 5.0, quando o máximo observado é 2.03. F = 0 por escala, não por ausência de cálculo.
2. **O repo já publica triples — e eles são degenerados.** `kernel.freud10d.neutrosophic.<elemento>.{T,I,F}` existe em 300/300 ciclos, mas **F = 0.0 em 300/300** e **T+I+F = 1 em 200/200** verificados. A fórmula Rust é T=|state_i|, F=tension_penalty, I=max(0,1−T−F); com F=0, I=1−T. Isso é a convenção intuicionista-fuzzy (soma 1), não o cubo de produto do livro. O repo publica o formato do livro com a restrição que o livro proíbe. `[DADO]`
3. **`coherence_now` não é metastabilidade.** É `1 − 2·pstdev` de 7 canais de hardware no ciclo (`metastability.py:125-131`); a metastabilidade temporal é `s_meta = pstdev(coherence_now)` na janela de 40 (`:196-213`, `WINDOW=40` na linha 35). O próprio módulo avisa: "proxy metastability-lite, não índice de Kelso". O brief chama `coherence_now` de "(metastability)"; isso deve ser corrigido no contrato.
4. **`kuramoto_r` não tem dinâmica.** range 0.0039 (0.9650–0.9689; mediana 0.9686). F = 1−r seria 0.0314 constante. A flag `hopf_regime == "chaotic"` vale em 270/300 ciclos (90%) — também degenerada como indicador. E `pstdev(state_vec)` tem mínimo 0.0500, então a regra de degenerescência do próprio `ignition.py` (`pstdev < 0.05`) **não dispara em 0/300** — o docstring descreve um modo que os dados não atingem. Se precisa de um escalar variável de fase, `phase_spread` (0.1599–0.2840, range 0.1241, n=134) é bem melhor.
5. **`absent_fields` é uma lista de nomes de campo, não um [0,1]**, e é muito assimétrica (389/500 com 17 campos; 58/500 vazia). Como I precisaria de normalização, usei len/17 — mas isso dá I = 1.0 em 78% dos ciclos e média 0.81. Além disso, `json_extract` devolve a lista como **texto**; é preciso `json.loads` antes de `len()` (armadilha prática confirmada na minha primeira consulta).
6. **`integration` e `synergy_proxy` são degenerados por construção, não por falha de medição.** `integration` mediana 0.005 (máx 0.214); `synergy_proxy` mediana 0.0000, média 0.1218; `ignited` é 0 em 400/400 ciclos. `_degenerate_channels` já marca `phi_integration`/`phi_cohesion` quando diversity<0.3 (150/286 = 52.4% dos ciclos com diversity) e `synergy` quando há <2 prefixes ou nenhuma série variada. Derivar F a partir da mesma família de sinal seria circular — ponto já levantado no round 3 e confirmado nos dados.

### 4.4 O cubo resultante, com um ciclo real (exemplo)

Ciclo mais recente de `agency.desire.lack_envelope` (leitura direta): `scalar_lack = 0.5934`, `absent_fields = []`, `confidence = 1.0`, `vector_4d = {simbolica: 0.5725, traumatica: 0.5802, relacional: 0.4233, corporal: 0.4864}`.

Com a tabela acima: T = 0.5934, I = min(1, 0/17) = 0, F = min(1, pstdev(vector_4d)/0.10) = min(1, 0.0648/0.10) = 0.648.

```
N = (0.5934, 0, 0.648)        S = (2 + 0.5934 − 0 − 0.648)/3 = 0.6485
C = min(T,F) = 0.5934          U = I = 0
T + I + F = 1.241  > 1
```

O livro admite isso (soma não é restrita; (1,1,1) é admissível). A convenção do repo (`I = max(0,1−T−F)`) forçaria I = 0 e **perderia o F**, ou renormalizaria T — exatamente a perda de informação que o formalismo existe para evitar. Esse é, na prática, o teste de fumaça do mapeamento: se o cubo não caber em T+I+F ≤ 1 sem perda, o mapeamento está errado, não o livro. `[DERIVADO]`

### 4.5 O que isso significa para "matrizes/cubos por canal"

Um array 5×3 de triplos é construível e as operações do livro valem elemento a elemento (fusão convexa, extensão intervalar, estresse). Mas: (i) o livro não define álgebra matricial; (ii) 4 dos 5 F não têm fonte própria e independente (todos exceto `scalar_lack`, cuja dispersão de eixos é 0 em 60% dos ciclos); (iii) dois canais são degenerados em T. A conclusão operacional é **não** gerar a matriz ainda: gerar primeiro, por canal, uma evidência de oposição independente. Sem isso, a matriz seria 5×3 com colunas F repetidas ou zeradas — e aí a "matriz" é uma ilustração, não uma medição. `[INTERPRETAÇÃO]`

---

## 5. Q5 — Ciberceticismo: o que transfere para "saúde de um sistema telemétrico"

### 5.1 A polaridade precisa ser fixada antes de tudo

O livro é relativo à proposição. Para "a network flow is suspicious" (Ch. 7 §7.2, p. 84): T = telemetry anômala corroborada; F = fluxo de manutenção autorizado conhecido; I = registros de fluxo incompletos. Logo, **anomalia é o polo T, não F**. F é a explicação benigna/contrária.

Se o usuário quer "detecção de anomalia = polo F", a proposição deve ser invertida: "este fluxo é legítimo/autorizado". Aí T = evidência de legalidade e F = evidência de anomália. As duas leituras são formalmente idênticas, com rótulos trocados — e isso é um erro clássico de modelagem se a proposição não for escrita antes. `[INTERPRETAÇÃO]` (a correção é `[DADO]` a partir de Ch. 7 §7.2)

Para "saúde de um sistema telemétrico", a proposição natural é **"este subsistema está saudável/coerente"**. Então: T = evidência de saúde, F = evidência de degradação/explicação alternativa, I = observabilidade ausente. Isso inverte a leitura intuitiva de "F = falha": F é evidência **contra a saúde**, não "falha" em si. Se a proposição for "este subsistema está comprometido/degradado", o contrário vale. O erro a evitar é usar F como "falha detectada" sem declarar a proposição — é o que o livro chama de "a high score cannot override mandatory policy checks" e de "high impact does not prove the predicate". `[INTERPRETAÇÃO]`

### 5.2 O que transfere diretamente

1. **Tríplice por proposição, com proveniência** (Def. 1.1 + Ch. 4): cada métrica do bundle vira um coordenado de uma proposição bem definida ("esta coerência é real?"), não um score global. O livro é explícito: "A security predicate must refer to a particular device and observation interval" (Ch. 1 §1.1).
2. **Separação conflito × ignorância** (Ch. 2 §2.2, p. 16): C = min(T,F) e U = I são medidos separadamente; "A high conflict index does not entail a high ignorance coordinate". É o análogo neutrosófico da distinção de Belnap between/neither que Ch. 2 §2.6 cita. Para telemetria: "há evidência de saúde e de degradação ao mesmo tempo" (conflito) ≠ "não sei" (ignorância). Isso é diretamente acionável com `integration` + `diversity`, ou `synergy_proxy` + `distinct_prefixes`.
3. **Fusão com proveniência e sem contar duplicata** (Ch. 4 §4.2): "Weight groups rather than duplicate messages" — diretamente aplicável a `kernel.*` publicados por vários prefixos e a `agency.lack_envelope`, que por sua vez citeia `kernel.freud10d`, `kernel.dendritic` e `kernel.sovereign_kuramoto` como fontes. Se essas fontes compartilham ancestrais, a média por registro superestima. O livro deixa o caso dependente como F1 aberto.
4. **Enclosure intervalar para incerteza de medição** (1.7.3): o livro é cuidadoso para dizer que a largura do intervalo **não é** a coordenada I. Isso vale para `coherence_now` (calculado sobre amostragem de hardware) e para `integration` (MI estimada em janela finita): a incerteza do estimador é I, a incerteza do processo é o intervalo.
5. **Revisão custo-sensitive com controles mandatórios** (5.7.6, 1.7.6): a ação é escolhida por argmin entre agir/não agir/review, e "In safety-critical contexts, mandatory controls remain binding even when a score suggests a different outcome". Para o omni_worker, isso corresponde a: review/abstenção não é um botão que sobrepõe um gate de segurança; e L_R = 1.2 + I dá uma forma explícita de cobrar o adiamento.
6. **Disciplina de calibração** (Ch. 24 §24.6, pp. 312–313): S não é probabilidade; Brier score é para previsões probabilísticas; calibração precisa de rótulos independentes e de uma semântica declarada. Qualquer uso de S como "probabilidade de saúde" está fora do texto.
7. **Cobertura/topologia só se a topologia existir** (Ch. 23 §23.1, pp. 297–298): "arbitrary thresholded neighborhoods need not form a topology". Se se construir cobertura a partir de limiares de canal, é uma vizinhança, não um aberto. O livro fornece a construção por subbase e o exemplo {a,b},{b,c} → {∅,{b},{a,b},{b,c},X}.

### 5.3 O que NÃO transfere (ou transfere mal)

- **Os 286 estudos**: todos sintéticos, com registros independentes por estudo. O livro diz isso em cada capítulo e em Ch. 27 §27.5 ("The most important gap is empirical"). Não há accuracy, precisão, recall ou ganho real medidos. `[DADO]`
- **O limiar 0.65 e os coeficientes 4/7/1.2**: template fixo em 26/26 capítulos, não calibrado. `[DADO]`
- **A independência das três coordenadas**: o livro pressupõe T, I, F independentes, mas em um sistema real T, I e F frequentemente vêm do mesmo sinal (ex.: `integration` e `cohesion` do mesmo conjunto de elementos; `synergy_proxy` e `synergy_counts` dos mesmos prefixes). O próprio Ch. 27 §27.1 admite isso em F1 ("Convex fusion ... treats sources as if their contributions were separable") e pede fusão indexada por grafo de proveniência. `[DADO]`+`[DERIVADO]`
- **A degenerescência como "verdade"**: se I é alto porque o sinal é quase constante (MI de flags constantes), isso é não-identificabilidade do estimador, não incerteza do mundo. O livro trata I como "missing process lineage" (falta de evidência), não como "variância do estimador". O mapeamento precisa decidir qual dos dois está sendo medido, senão I fica com o dobro do significado. `[INTERPRETAÇÃO]`
- **Abstenção por limiar em I**: o livro não faz isso; e Ch. 7 §7.6 argumenta pelo contrário na prática — o base-rate fallacy é "a strong argument for keeping an indeterminacy coordinate and a review option", i.e., a revisão é justificada por custo/base rate, não por I>θ. `[DADO]`

### 5.4 Tradução concreta para o omni_worker (proposta, `[INTERPRETAÇÃO]`)

| Decisão do worker | Proposição | T | I | F | Ação |
|---|---|---|---|---|---|
| "Esta coerência é real e não artefato de sinal constante?" | coerência da malha informacional | `phi_meta.integration` | 1 − `diversity` | `pressure_load` | se S < θ e I alto → request observação (não bloqueia) |
| "Há acoplamento real entre prefixes ou apenas um prefixo ativo?" | acoplamento sinérgico | `synergy_proxy` | 1[distinct_prefixes<2] | 0 (sem fonte independente) | com I=1, não reportar sinergia; não tratar 0 como evidência |
| "A ordem de fase é informativa ou r≈1 trivial?" | lock de fase | `kuramoto_r_triad` (ou `phase_spread`) | pstdev(state_vec)/0.05 | 1[chaotic] | com F=1, reportar "não mensurável" |
| "Há lack e ele é consistente entre eixos?" | lack não satisfeito e coerente | `scalar_lack` | len(absent_fields)/17 | pstdev(vector_4d)/0.10 | com F alto, tratar scalar como não confiável |
| "O conjunto de hardware está coerente?" | coerência somática | `coherence_now` | faltas de canal | `c_soma.temp` | review se S baixo e I alto |

Nenhuma dessas linhas deve virar código sem a proposição escrita e sem o teste de calibração de Ch. 24 (rótulos independentes). O livro não fornece rótulos para nenhuma delas. `[DADO]`

---

## 6. Resultados negativos (o que o livro não fornece)

1. Nenhuma matriz neutrosófica de relação, decisão ou adjacência; nenhuma operação matricial; nenhum fecho além de Prop. 1.2.
2. Nenhuma entropia (0 ocorrências), nenhuma normalização de I, nenhuma distância a vértice ideal, nenhum operador t-norm/t-conorm/negação.
3. Nenhuma definição de "neutrosophic cube" como objeto com estrutura (topológica ou de reticulado); só "product cube" e uma ordem parcial chamada evidence order.
4. Nenhuma regra de abstenção por limiar em I; só custo + argmin, e o problema de limiar ótimo (F7) está aberto.
5. Nenhuma fusão para evidência dependente: Ch. 4 trata fontes separáveis e Ch. 27 deixa o caso dependente como F1/F2 abertos.
6. Nenhum dado empírico: todos os números são sintéticos por declaração do próprio livro (abstract p. iii, prefácio p. iv, cada capítulo, Ch. 27 §27.5).

---

## 7. Limites deste trabalho

- **Cobertura da leitura**: li integralmente (ou quase) Ch. 1–5 (núcleo + estudos 1.7/2.7/3.7/4.7/5.7), Ch. 7 §7.1–7.6, Ch. 22 §22.1–22.2, Ch. 23 §23.1–23.6, Ch. 24 §24.1–24.6 e Ch. 27 integral. Fiz varredura integral do arquivo para os termos-chave (matrix, entropy, lattice, adjacency, join/meet, sum to one, cube, abstention, calibration, topology) e verifiquei a estrutura dos 26 capítulos por parsing (286 estudos, 11 por capítulo, 26× os mesmos blocos de método). **Não li os 26 capítulos linearmente** — foi a instrução do brief e a estrutura o justifica. A afirmação de que os estudos são template é `[DERIVADO]` (contagem + comparação dos 8 blocos de método idênticos 26×), não leitura de todos.
- **O livro é sintético por própria declaração.** Portanto "o livro define X" significa "o livro propõe X como exemplo didático", não "X é estado da arte validado". Isso não invalida o uso formal, mas proíbe citar números do livro como evidência empírica — exatamente a regra de integridade do repo.
- **Dados**: estatísticas dos últimos 300–400 eventos por tópico em 2026-12-08, não uma série temporal nem amostra representativa; `s_meta` e `kuramoto_r` têm cobertura parcial (369/300 e 129/400 respectivamente, porque os tópicos não são publicados em todo ciclo). Nada aqui é causal.
- **Não executei** o mapeamento em código (brief: read-only, não editar código). As fórmulas de §4.2 são proposições, não implementações; não verifiquei que rodam.
- **Não verifiquei** a version do livro (PDF → texto pode ter perda de fórmulas em imagem). As fórmulas que usei todas apareceram como texto e foram verificadas aritmeticamente contra as tabelas; se alguma estiver em figura, não a usei.

---

## 8. Reprodutibilidade

**Estrutura do livro (verificação de template)**

```bash
grep -c '^Definition [0-9]*\.[0-9]*\.' neutrosophic_book.txt   # 26
grep -c '^Proposition[0-9]*\.'          neutrosophic_book.txt   # 1
# estudos por capítulo (11 em cada um de Ch.1-26, 0 em Ch.27)
```

**Verificação aritmética das fórmulas do livro** (script recolocou os registros impressos e recalculou): 1.7.1 médias/score/desvio ✓; 1.7.2 5 scores e 2 pares comparáveis ✓; 1.7.3 limites/inferiores com r=0.08 ✓ (largura máx 0.160); 1.7.4 0.5507 vs 0.5674 ✓; 1.7.6 3 reviews ✓; 1.7.7 suavização (diferença máx 0.001 de arredondamento) ✓; 1.7.8 estresse r=0.25 ✓ (diferença máx 0.0003; atenção: a fórmula é I + r(1−I), **não** r + r(1−I)); 1.7.9 predições ✓; 1.7.10 prioridades ✓; 1.7.11 leave-one-out ✓; 5.7.6 4 reviews ✓.

**Verificação do bundle (read-only)**

```sql
-- ranges (sem MEDIAN: SQLite não tem função de mediana; a mediana foi calculada em Python)
SELECT MIN(v) AS min_v, MAX(v) AS max_v, COUNT(*) AS n
FROM (
  SELECT json_extract(payload_json,'$.coherence_now') AS v
  FROM events WHERE topic='kernel.metastability'
  ORDER BY ts DESC LIMIT 400
);
```

```
# Python (executado): ranges de coherence_now, s_meta, integration, cohesion, diversity,
# synergy_proxy, kuramoto_r_triad, scalar_lack, confidence, absent_fields (len),
# tension, conflict_intensity, phase_spread, hopf_spectral_radius, pstdev(state_vec), pstdev(vector_4d)
# resultado: ver §4.1
```

**Verificação do triple degenerado**

```python
# 300/300 ciclos de kernel.freud10d: F(phi) == 0.0
# max mean|state_vec| = 0.2030  ->  tension_penalty = clamp(0.2030-0.5, 0, 0.5) = 0
# 200/200 ciclos: T+I+F == 1.0 (erro < 1e-6)
# fonte: vendor/kernel/freud10d/src/lib.rs:296-318; compute.py:276-297
```

**SQL de ausência de campos** (para reproduzir §4.3.5): `json_extract(payload_json,'$.absent_fields')` retorna texto; contar com `json_array_length(...)` após `json.loads`, não com `len()` direto no resultado do SQLite.

---

## 9. Conclusão em três linhas

O livro fornece um formalismo pequeno e rigoroso — triplo no cubo de produto, ordem parcial, fusão convexa com proveniência, custo de revisão, enclosure intervalar — e é honesto sobre o que é sintético e o que está aberto (F1–F16). Ele **não** fornece matrizes, entropia, limiar de abstenção nem fusão de evidência dependente, e o brief parte de duas premissas que o texto não sustenta (matrizes; restrição de soma — ao contrário, a soma é proibida por definição). Para o omni_worker, o mapeamento é viável em T para os 5 canais e em I para os 5 (com correção de escala em kuramoto), mas **F próprio com magnitude existe só em `scalar_lack`**; os demais dependem de uma pressão global compartilhada, de um indicador binário ou não existem; e o repo já publica um triple degenerado (F=0, I=1−T) que contradiz a premissa central do livro. O próximo passo útil não é a matriz: é decidir a proposição de cada canal e produzir, por canal, uma evidência de oposição independente — é isso que o formalismo vai medir.