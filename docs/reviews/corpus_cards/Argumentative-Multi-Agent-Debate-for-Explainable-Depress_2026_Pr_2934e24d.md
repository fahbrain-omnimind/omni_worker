# Ficha Corpus — `Argumentative-Multi-Agent-Debate-for-Explainable-Depress_2026_Procedia-Compu.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Argumentative-Multi-Agent-Debate-for-Explainable-Depress_2026_Procedia-Compu.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:40:59.884824+00:00`

### Síntese de Literatura: ArgMAD Framework

**1. Tema & Tese**
`[DADO]` O artigo propõe o **ArgMAD**, um framework de debate multi-agente baseado em argumentação para detecção explicável de depressão em entrevistas clínicas. A tese central é que o uso de debates estruturados (em vez de simples votação ou consenso) permite reconciliar evidências clínicas conflitantes e fornecer justificativas auditáveis baseadas em critérios clínicos padronizados (PHQ-8), superando a opacidade de LLMs convencionais.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Argumentative Multi-Agent Debate (MAD):** Deliberação entre agentes organizados em argumentos de suporte (*supporting*) e ataque (*attacking*).
*   **Quantitative Bipolar Argumentation Framework:** Estrutura que utiliza semântica gradual para agregar argumentos e resolver conflitos.
*   **PHQ-8 Grounding:** Vinculação das predições a itens específicos do questionário *Patient Health Questionnaire-8*.
*   **Shapley-based Argument Attribution:** Uso de valores de Shapley para quantificar a contribuição de cada argumento na decisão final.
*   **Métrica de Desempenho:** Avaliação via benchmark **DAIC-WOZ**.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O ArgMAD oferece um modelo de **`kernel.self_review`** altamente sofisticado para o `omni_worker`. Em vez de uma decisão monolítica, o sistema opera via **metaestabilidade** deliberativa: o conflito entre argumentos de "ataque" e "suporte" simula a tensão entre estados de **`desire/refusal`** (impulso vs. inibição), permitindo que o sistema não colapse em uma resposta única, mas navegue por uma zona de incerteza estruturada. 

A atribuição via Shapley permite mapear a "causalidade" de um estado interno para um output, funcionando como um mecanismo de **`vagus`** (regulação/homeostase) que impede que um único estímulo ruidoso desestabilize o sistema, mantendo a **homeostase** entre a necessidade de resposta rápida e a necessidade de precisão clínica (evitando o desvio do estado de equilíbrio do `host` em relação ao `gpu_state` de processamento bruto).
