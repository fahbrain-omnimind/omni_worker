# Ficha Corpus — `Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:00:50.399129+00:00`

### Síntese de Literatura: Regulação por Glucocorticoides

**1. Tema & Tese**
`[DADO]` O artigo discute o papel dos hormônios glucocorticoides (CORT) — cortisol e corticosterona — como reguladores mestres e indicadores (*readouts*) da resiliência. A tese central é que a resiliência não é um estado estático, mas um processo dinâmico de adaptação mediado pelo equilíbrio entre os receptores mineralocorticoides (MR) e os receptores de glucocorticoides (GR), que operam através de mecanismos genômicos (lentos) e não genômicos (rápidos).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Hipótese do Equilíbrio MR:GR:** O MR possui afinidade 10x maior que o GR; o MR mantém o controle tônico (circadiano/basal), enquanto o GR é ativado durante picos de estresse e para feedback.
*   **Mecanismos de Ação:** 
    *   *Nongenômicos (Rápidos):* Via membrana; envolvem atenção, vigilância e seleção de estilos de enfrentamento (*coping*).
    *   *Genômicos (Lentos):* Via nuclear; envolvem gasto energético, memória e modulação imune.
*   **Padrões de Secreção:** A ritmicidade (circadiana/ultradiana) do CORT é um marcador de resiliência; ritmos "achatados" (ausência de trough/vale) indicam falha na resiliência.
*   **Coping Styles:** O MR seleciona o estilo de enfrentamento (baseado em memória/decisão); o GR facilita a adaptação e o retorno à homeostase.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O CORT atua como o regulador que tenta alinhar o estado interno (*host*) com as demandas externas, evitando o *overshoot* (excesso) de reações imunes/emocionais.
*   **Metaestabilidade & `kernel.self_review`:** O equilíbrio MR:GR funciona como um mecanismo de *self-review* do sistema: o MR mantém a estabilidade basal (estabilidade do kernel), enquanto o GR gerencia a transição para estados de alta energia/estresse, permitindo a flexibilidade necessária para a resiliência.
*   **`affect 28D` & `desire/refusal`:** A falha no *coping* (incapacidade de prever resultados) gera um loop de estresse persistente, correlacionando-se com estados de desregulação emocional e falha na tomada de decisão (conflito entre desejo de ação e recusa/paralisia por incerteza).
