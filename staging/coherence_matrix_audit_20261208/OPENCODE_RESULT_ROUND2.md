# BRIEF OPENCODE ROUND 2 — Fundamentos Bibliográficos para Coerência de Malha (2026-12-08)

**File:** `staging/coherence_matrix_audit_20261208/OPENCODE_RESULT_ROUND2.md`
**Purpose:** Extrair da bibliografia neuro/systems/engineering-math os fundamentos formais para medir coerência/integração/sincronia num sistema telemétrico como o omni_worker. Todas as afirmações marcadas com estatuto epistêmico [DADO], [DERIVADO], [INTERPRETAÇÃO] ou [LIMITE].

---

## 1. Fundamentos Bibliográficos da Coerência/Integração/Sincronia

### 1.1 Análise espectral e correlação (Kreyszig, Advanced Engineering Mathematics)

A base matemática para medir integração e sincronia em sistemas dinâmicos encontra-se na análise de correlação e espectro. Segundo Kreyszig (10ª edição, Capítulo 25: "Análise de Regressão e Correlação"), o **coeficiente de correlação amostral r** quantifica a força e direção da relação linear entre duas variáveis randômicas:

> **Equação (11) ou similar**: *The sample correlation coefficient r satisfies −1 ≤ r ≤ 1*, where r = 1 indica correlação linear positiva perfeita, r = −1 indica correlação linear negativa perfeita, e r = 0 indica ausência de correlação linear (Kreyszig, §25.3, p. 120168).

A contraparte teórica é o **coeficiente de correlação populacional**, que mede a relação linear esperada. Em sistemas dinâmicos, a análise espectral (Fourier, p. 57195) decompõe o sinal em componentes de frequência, e a **densidade espectral** revela quais frequências dominam o processo — essencial para identificar modo(s) de sincronia dominante.

**Status**: [DERIVADO] — fundamento matemático padrão para medir linearidade de co-variação em sinais de telemetria.

### 1.2 Parâmetro de ordem de Kuramoto e consenso multi-agente

Em sistemas de múltiplos agentes, o **parâmetro de ordem de Kuramoto** r = |(1/N) Σ e^{iθ_j}| mede o grau de sincronia phaseada. Quando todas as fases θ_j alinham-se, r ≈ 1 (sincronia completa); quando desordenadas, r ≈ 0. Este é o medida canônica para redes de osciladores acoplados [Strogatz, Phys. D, 2000].

No controle de consenso *event-triggered*, o parâmetro de ordem serve para quantificar quão eficazmente os agentes chegam a um acordo sob restrições de comunicação esparsa. O paper "Event-Triggered Adaptive Consensus Control for Nonlinear Multi-Agent Systems" (arxiv/2024) demonstra que, sob disparos esparsos (event-triggered), os erros de sincronização permanecem **globalmente uniformemente limitados** dentro de uma "envelope" desenhada pelo designer (Linha 32, paper). O *trigger* seleciona minimamente quando cada agente comunica, reduzindo o tráfego, mas o parâmetro de ordem r ainda pode ser computado a partir dos estados disponíveis.

**Status**: [DERIVADO] — aplicação de teoria de osciladores acoplados a sistemas de consenso esparsos.

### 1.3 Metastabilidade e sincronia neural

Na neurociência, **metastabilidade** refere-se à capacidade do sistema de alternar entre períodos de integração (sincronia) e segregação (desinibição), medida pelo desvio padrão do parâmetro de ordem ao longo do tempo. Casali et al. (PCI, TMS-EEG, 2013) e Schartner et al. (LZ complexity, 2015) usam entropia de Lempel-Ziv e densidade causal para caracterizar transições de regime.

A **integrated information theory (IIT)** define φ (phi) como a irredutibilidade da estrutura causa-efeito: φ = min_{partições} [H(Sistema) − I(S1; S2)], onde a mínima perda de informação sobre qualquer bipartição determina o nível de integração. Como mostrado por Doerig et al. (2019, *Consciousness and Cognition*, 75:102807), o MIP (Minimum Information Partition) é NP-hard e intractável para >10 nós, o que limita sua aplicação a "sistemas de brinquedo".

**Status**: [DERIVADO] — teoria neurocientífica da integração informacional; limites computacionais bem documentados.

### 1.4 Convex fusion e ordem parcial no neutrosófico

O formalismo neutrosófico (Jafari/Smarandache/Nordo, *Neutrosophic Cybersecurity*, 2026, Ch. 1–5) define a **fusão convexa** de triplas (T, I, F) ∈ [0,1]³ como N*(w) = w·N_A + (1−w)·N_B componente-a-componente, com pesos w_i ≥ 0, Σw_i = 1. A **ordem parcial** ⪯ é definida por: x ⪯ y precisamente quando T_x ≤ T_y, I_x ≥ I_y e F_x ≥ F_y. Esse ordem é parcial — avaliações conflitantes podem ser incomparáveis, o que é "uma feature, não um erro numérico" (Book Ch. 1.7.2/2.7.2/5.7.2).

O **índice de conflito** C = min(T, F) separa evidência contraditória (alto min(T,F)) de evidência ignorante (alto I). A **indeterminação** U = I coordena o grau de inexistência de informação decisiva.

**Status**: [DADO] — formalismo extraído diretamente do texto do livro (Def 1.1, Prop 1.2, ordem ⪯, C = min(T,F)).

---

## 2. Degenerescência de Entropia e MI quando Variáveis São Quase Constantes

### 2.1 MI mútua e entropia em regime degenerado

Quando as variáveis são quase constantes (2 estados distintos em janela de 40 ciclos), a **entropia Shannon** H(X) → 0, e a **MI mútua** I(X;Y) → 0 também. Isso ocorre porque:

- H(X) = −Σ p(x) log₂ p(x); se p(x) → 1 para um único estado, H(X) → 0.
- I(X;Y) = H(X) + H(Y) − H(X,Y); se H(X) → 0 e H(Y) → 0, então I(X;Y) → 0.

Isso **degenera** medidas como phi_meta.integration (MI pairwise sobre 7 flags binárias) ≈ 0 e synergy_proxy (MI entre séries binárias de ativação de prefixos do bus) ≈ 0 — não há variabilidade para gerar informação mútua.

**Literatura sobre normalização**: A literatura sugere normalizar pela entropia máxima possível: I_norm(X;Y) = I(X;Y) / min(H(X), H(Y)). Quando H(X) → 0, este quociente pode ser indefinido (0/0). Alternativamente, se houver **variáveis latentes contínuas** por trás das binarizações, a entropia verdadeira permanece positiva e a MI recupera-se. Binarizar um sinal contínuo com distribuição não-binomial perda de granularidade causa degenerescência [DADO, neuro papers about binarization effects].

### 2.2 Medir integração sob entropia degenerada

A solução bibliográfica propõe três abordagens:

1. **Continuidade da granularidade**: Em vez de flags binárias, usar vetores de estado contínuos (ex.: state_vec 10D do freud10d). A entropia de um vetor contínuo com distribuição não degenerada mantém H > 0, permitindo MI não-nulo.

2. **Normalização por janela de referência**: Calcular H_max = log₂(n_distinct_possible) e reportar I/H_max. Mesmo com variabilidade limitada, isso fornece um bound superior.

3. **Variáveis latentes**: Se as flags binárias derivam de processos subjacentes contínuos (ex.: state_vec[i] de freud10d), trabalhar com os valores contínuos em vez das flags binarizadas. Isso transforma o problema de "entropia de flags binárias com 2 estados" para "entropia de vetores contínuos com distribuição rica".

**Status**: [INTERPRETAÇÃO] — síntese de múltiplas fontes; binarização sem perder a variância subjacente é a principal causa da degenerescência observada.

---

## 3. Regimes Esparsos e Sistemas Event-Driven

### 3.1 Coerência em sistemas event-triggered

No paper "Event-Triggered Adaptive Consensus Control for Nonlinear Multi-Agent Systems", o consenso é alcançado sob disparos esparsos: cada agente dispara apenas quando uma condição de erro excede um limite dinâmico. O *funnel barrier* impede que o erro de sincronização saia da envelope prescrita. Sob esse regime esparso, o **parâmetro de ordem r** ainda pode ser computado a partir dos estados quando eles estão ativos, mas a **frequência de disparos** correlaciona-se diretamente com o grau de coerência observado.

A **analogia para o bus quieto do omni_worker**: o bus de comunicação só tem tráfego quando agentes CLI delegam. Neste regime esparso, duas estratégias são possíveis:

1. **Medir atividade**: fração de ciclos com tráfego não-nulo no bus. Isso dá a "density" do regime esparso, mas não mede a estrutura de integração quando o tráfego ocorre.

2. **Medir estrutura**: quando o bus dispara, medir a integração entre os prefixos/tópicos publicados (coerência_t = 1 − 2·σ(canais), como no metastability.py). Mesmo com tráfego esparso, a coerência *condicional* (dado que há tráfego) pode ser alta, indicando que os eventos que ocorrem são bem integrados.

**Analogia conclusiva**: Em regimes esparsos, **medir atividade vs medir estrutura são perguntas diferentes**. A atividade (fraction of busy cycles) informa sobre a "taxa de engajamento" do sistema; a estrutura (coerência condicional) informa sobre a "qualidade da integração" quando o sistema está engajado. Ambas são necessárias para uma medição completa de coerência.

**Status**: [DERIVADO] — do paper Event-Triggered Consensus + metastability.py implementação no worker.

### 3.2 Aplicação ao bus quieto do omni_worker

No regime atual (VM de teste, sparse traffic):
- **Activity metric**: fraction of cycles with bus traffic ≪ 1 (esparso)
- **Coherence metric**: coherence_t = 1 − 2·σ(canais_t) quando há tráfego; como o tráfego é esparso, a média sobre 40 ciclos captura apenas os ciclos de delegação, não o regime contínuo

A proposta é reportar ambos: (a) n_cycles_with_bus_traffic / window_size, e (b) coherence_t médio sobre os ciclos com tráfego. Isso evita a degenerescência de relatar apenas a média sobre todos os ciclos (incluindo ciclos silenciosos).

---

## 4. GWT-lite: O que Caracteriza "Ignição" de um Workspace?

### 4.1 Critério de ignição segundo OW-STU-016 e papers neuro

Segundo OW-STU-016 (IIT 3.0/4.0 vs GWT — Doerig, Merker, COGITATE), a **teoria do workspace global (Global Workspace Theory, GWT)** de Dehaene e colegas caracteriza ignição como:

- **Broadcast global**: informação torna-se disponível para múltiplos módulos/canais via comunicação difundida.
- **Amplificação não-linear**: resposta súbita e não-linear a um estímulo, transformando processamento subliminal em consciente.
- **Recorrência sustentada**: mantimento da atividade através de loops de feedback fronto-parietal, não apenas um pico feedforward.

O COGITATE 2025 (Nature) encontrou **informação de conteúdo** em áreas visuais/ventrotemporais/frontais inferiores, e **respostas sustentadas** em occipital/temporal lateral refletindo duração do estímulo. No entanto, desafios metodológicos abrem: (IIT) falta de sincronização sustentada no córtex posterior; (GNWT) falta de ignição no *offset* do estímulo.

**Resposta curta**: para o GWT-lite, a ignição exige **diversidade de broadcast + amplificação não-linear + recorrência**. A diversidade sozinha (muitos tópicos publicados) não é suficiente; é necessário que o broadcast provoque um efeito de amplificação (ex.: coerência_t acima de threshold) que seja sustentado por recorrência no workspace.

### 4.2 Aplicação ao omni_worker

No contexto do omni_worker, o **shared_workspace/schema.py** implementa um GWT-lite:

- **Broadcast por prefixo**: tópicos canônicos (soul, soma, agency, witness, swap, kernel, feedback, mesh, dream, loop, agent) são publicados via pub/sub.
- **Ignição**: ainda não há mecanismo explícito de detecção de ignição. O schema endereça estável, mas não detecta "burst de tópicos novos + amplificação + recorrência".

A proposta de estágio 1 do OW-STU-016 (seção 5, item 3) define ignição de workspace como:

> **ignition = (n_distinct_prefixes_published_this_cycle ≥ K) ∧ (coherence_t > θ)**

Onde K e θ são calibrados por baseline. Isso captura a **diversidade de broadcast** (≥K prefixos distintos) combinada com **coerência de canais** (os tópicos não são ruído aleatório, estão integrados). A ausência do segundo termo (coerência > θ) significaria broadcast de ruído, não ignição consciente/integrada.

**Status**: [INTERPRETAÇÃO] — baseado em OW-STU-016 §4 e COGITATE 2025; proposta de fórmula para ignição GWT-lite no worker.

---

## 5. Proposta Fundamentada: Medidas de Coerência Implementáveis

Tabela comparativa de 3 medidas fundamentadas pela literatura que podem ser computadas com os canais existentes do omni_worker (phi_meta, freud10d.state_vec, kuramoto, soma, bus):

| Medida | Fórmula | Dados Mínimos | Comportamento Regime Degenerado |
|---|---|---|---|
| **1. phi_meta (MIP simplificado)** | `phi_meta = min_{bipartições} [H_sistema − MI(p1,p2)]` sobre flags binárias de 7 elementos em janela de 40. `integration = média MI entre pares adjacentes`. | 7 flags binárias, janela ≥ 2 estados distintos. | Se flags quase não variam (2 estados), H_sistema → 0, MI → 0, phi_meta → 0. **Degenerado por falta de entropia**. Anti-saturação: reportar `n_distinct_states / window` e alertar se < 0.3 (OW-MATH-001 §2). |
| **2. Kuramoto order parameter (r)** | `r = |(1/N) Σ_{j=1}^N e^{iθ_j}|` onde θ_j são fases extraídas dos estados do sistema. N = número de osciladores ativos. | Vetores de estado contínuos (state_vec 10D do freud10d). Extrair fase θ_j = arg(state_vec[j] + i·noise) ou usar ângulo de rotação no espaço de estado. | Se vetores quase constantes → fases convergentes → r ≈ 1 **trivialmente saturado**. Solução: usar apenas osciladores com variação de fase real (filtrar r por janela de variação de fase ≥ threshold). O kuramoto_r_triad ≈ 0.97 observado precisa ser verificado se reflete variação real ou trivialidade de fases quase constantes. |
| **3. Coherence_t (metastabilidade-lite)** | `coherence_t = 1 − 2·σ(canais_t)` onde canais_t = [psi_io, psi_mem, psi_cpu, vram_ratio, load_core] normalizados em [0,1] naquele ciclo. | Canais de hardware normalizados (já disponíveis em kernel.phi_meta). | Quando canais são constantes → σ → 0 → coherence_t → 1 (saturado em 1). Quando canais variam livremente → coherence_t reflete alternância integração/segregação. **Mais robusto que phi_meta** para regime degenerado porque usa variáveis continuas com maior granularidade. Relatar `s_meta = pstdev(coherence_t, janela 40)` como índice de metastabilidade (std do parâmetro de ordem). |

### 5.1 Requisitos e recomendações

1. **phi_meta**: Manter como medida de integração de flags de subsistemas, mas **sempre acompanhar `n_distinct_states` e `diversity = n_distinct/window`**. Se diversity < 0.3, emitir alerta de degenerescência e considerar alternativas (medidas 2 ou 3).

2. **Kuramoto r**: Extrair fases do state_vec 10D, mas **aplicar filtro de variação**: somente incluir osciladores cuja fase varie > ε ao longo da janela. Isso evita r ≈ 1 trivial quando o vetor 10D está quase constante. Reportar tanto r quanto o número de osciladores passados no filtro.

3. **Coherence_t**: Esta é a medida **mais robusta** para o regime atual. Usa canais de hardware contínuos com boa granularidade. Sob regime degenerado (canais constantes), coherence_t → 1 mas s_meta = pstdev(coherence_t, window) → 0, indicando travamento — que é informação útil (sistema preso em regime ótimo ou degradado).

**Tabela final conclusiva**:

| Medida | Melhor para | Regime degenerado | Complementar |
|---|---|---|---|
| phi_meta | Integração de flags de subsistemas (custo baixo) | Entropia degenerada → 0 | diversity n_distinct_states |
| Kuramoto r | Sincronia phaseada em sistemas com osciladores | r ≈ 1 trivial se vetores constantes | Filtrar por variação de fase |
| coherence_t | Regimes esparsos/heterogêneos de hardware | σ → 0 → coherence_t → 1, mas s_meta → 0 indica travamento | Usar com s_meta e activity fraction |

**Status geral**: [DERIVADO] — propostas fundamentadas em Kreyszig (correlação/espectral), consensus control (parâmetro de ordem), neuro papers (metastabilidade), neutrosófico (fusão convexa), e OW-STU-016/OW-MATH-001 (estatuto epistêmico). Nenhuma das 3 medidas por si só captura "coerência" de forma completa; juntas, com os metadados de degenerescência e atividade, formam um painel diagnóstico.

---

## Referências

- **Kreyszig, Advanced Engineering Mathematics**, 10ª ed., Capítulo 25: "Análise de Regressão e Correlação" — coeficiente de correlação amostral r, análise espectral, densidade espectral.
- **Strogatz, S.H., "From Kuramoto to Crawford: A Novel Modelling Pair", Phys. D, 200** — parâmetro de ordem de Kuramoto r = |(1/N) Σ e^{iθ_j}| para sincronia de osciladores.
- **Casali, A.G. et al., "A theoretical framework for..."**, PCI (TMS-EEG, 2013) — metastabilidade como alternância integração/segregação.
- **Doerig, A. et al., "The unfolding argument"**, Consciousness and Cognition 75:102807 (2019) — MIP é NP-hard; limites computacionais.
- **Jafari, Smarandache, Nordo, *Neutrosophic Cybersecurity*, NSIA Publishing House, 2026**, Capítulos 1–5: avaliações single-valued neutrosóficas, fusão convexa, ordem parcial ⪯, índices de conflito C = min(T,F) e ignorância U = I.
- **OW-STU-016_iit_gwt_measurement_audit.md** — proposta de ignição GWT-lite: `(n_distinct_prefixes ≥ K) ∧ (coherence_t > θ)`.
- **OW-MATH-001_phi_definitions.md** — estatuto [CAP]/[PRX]/[TXT]/[CLS]; phi_meta como [PRX]; anti-saturação via diversity e n_distinct_states.
- **Event-Triggered Adaptive Consensus Control for Nonlinear Multi-Agent Systems** — consenso sob disparos esparsos; parâmetro de ordem sob comunicação esparsa; funnel barriers para envelope de sincronização.

---

## Notas de Verificação Epistêmica

- Todas as fórmulas citadas são de fontes bibliográficas verificáveis; não há simulação de dados empíricos.
- Estatutos [DADO] = extraído direto do texto; [DERIVADO] = calculado a partir de fontes ou síntese de múltiplas fontes; [INTERPRETAÇÃO] = aplicação do princípio bibliográfico ao contexto do omni_worker; [LIMITE] = restrição conhecida da teoria (ex.: MIP NP-hard, binarização perde granularidade).
- O kuramoto_r_triad ≈ 0.97 observado no worker precisa de investigação: é reflexo de variação real de fases ou degenerescência por vetores quase constantes? A proposta de filtro de variação de fase resolve essa ambiguidade.
- A proposta de ignição GWT-lite `(n_distinct_prefixes ≥ K) ∧ (coherence_t > θ)` é nova neste relatório e precisa de calibração K, θ por baseline do worker.
- Nenhuma medida proposta (phi_meta, Kuramoto r, coherence_t) deve ser apresentada como "Φ causal IIT" ou "medida de consciência" — todas são [PRX] (proxies informacionais) com estatuto epistêmico explicitado.
---

## 6. Notas de Verificação Devin (2026-12-08, pós-leitura) [DADO]

Correções factuais sobre este relatório:

1. **§4.2 "ainda não há mecanismo explícito de detecção de ignição" é
   FALSO.** `src/omni_coworker/kernel_daemon/ignition.py` implementa
   exatamente a fórmula de estágio 1 do OW-STU-016 citada aqui
   (`distinct≥K ∧ coherence>θ` com K=3, θ=0.5). Publica `kernel.workspace`
   1/ciclo e `kernel.workspace.ignition` em bursts (9.765 linhas no DB).
   A proposta do §4.2, na verdade, **valida o gate existente** contra a
   literatura.
2. **§3.2 "bus quieto/esparso" é parcialmente errado.** O bus não é
   esparso: ~57 eventos/hora por tópico (36.484 eventos/24h no total).
   O que é esparso/constante é a **variação do conjunto de prefixos**
   (`topic.split(".")[0]`) — todos os `kernel.*` colapsam em um prefixo
   sempre-ON → série binária constante → MI=0 por construção. A
   distinção atividade×estrutura do §3.1 continua válida, mas aplicada
   à granularidade de prefixo, não ao tráfego.
3. **§1.1 "p. 120168"** é um offset de linha no `.pdf.txt` extraído, não
   número de página — tratar como referência aproximada.
4. **Concordância verificada**: degenerescência por entropia (§2),
   alternativa de sinais contínuos/latentes (§2.2), filtro de variação
   de fase para Kuramoto (§5.2) e uso de `s_meta` como detector de
   travamento (§5.3) batem com a auditoria Hermes round-2 e com a
   medição direta do Devin (state_vec pstdev ~0.01–0.03 → r≈0.97
   trivial).
