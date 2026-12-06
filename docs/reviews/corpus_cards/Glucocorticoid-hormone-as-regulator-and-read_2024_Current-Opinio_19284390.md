# Ficha Corpus — `Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:10:45.509453+00:00`

### Síntese de Literatura: Regulação por Glicocorticoides

**1. Tema & Tese**
`[DADO]` O artigo discute o papel pleiotrópico dos hormônios glicocorticoides (CORT: cortisol/corticosterona) como reguladores mestres da resiliência. A tese central é que a resiliência não é apenas um resultado, mas um processo dinâmico mediado pelo equilíbrio entre os receptores mineralocorticoides (MR) e os receptores de glicocorticoides (GR), que atuam de forma complementar através de mecanismos genômicos (lentos) e não genômicos (rápidos).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Hipótese do Equilíbrio MR:GR:** O MR possui afinidade 10 vezes maior que o GR; o MR mantém o controle tônico (circadiano/basal), enquanto o GR é ativado em picos de estresse ou ritmos circadianos.
*   **Mecanismos de Ação:** 
    *   *Nongenômicos (Rápidos):* Via membrana; MR focado em atenção, vigilância e seleção de estilos de enfrentamento (*coping*).
    *   *Genômicos (Lentos):* Via nuclear; GR focado em gasto energético, regulação imune, memória e feedback do eixo HPA.
*   **Padrões de Secreção:** A ritmicidade (circadiana/ultradiana) do CORT é um *readout* (indicador) da resiliência; ritmos achatados indicam falha na resiliência.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O CORT atua como o regulador que tenta restaurar a homeostase do sistema após um estressor. Se o "custo" de processamento (gasto energético/imune) não for equilibrado pelo feedback do GR, o sistema entra em desequilíbrio (estresse crônico).
*   **Affect 28D & Metaestabilidade:** A transição entre o estado de vigilância (MR/nongenômico) e o estado de adaptação/recuperação (GR/genômico) define a estabilidade do sistema. A falha nessa transição impede a metaestabilidade necessária para o retorno ao estado basal.
*   **Desire/Refusal (Coping Styles):** O MR seleciona o "estilo de enfrentamento" (decisão/memória), enquanto o GR decide a magnitude da resposta adaptativa. O "fracasso no coping" (incapacidade de prever resultados) correlaciona-se com a persistência de sinais de estresse, impedindo o encerramento do ciclo de processamento.
*   **Kernel.self_review:** O feedback do eixo HPA via GR funciona como um mecanismo de *self-review* do sistema, monitorando a intensidade da resposta para evitar o *overshoot* (excesso de resposta imune/emocional) que causaria neurodegeneração.
