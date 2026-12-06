# Ficha Corpus — `Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:51:35.295062+00:00`

### Síntese de Literatura: Regulação por Glicocorticoides

**1. Tema & Tese**
`[DADO]` O estudo aborda o papel dos hormônios glicocorticoides (CORT: cortisol/corticosterona) como reguladores mestres e indicadores (*readouts*) da resiliência. A tese central é que a resiliência não é um estado estático, mas um processo dinâmico de adaptação mediado pelo equilíbrio entre os receptores mineralocorticoides (MR) e os receptores de glicocorticoides (GR), que operam através de mecanismos genômicos (lentos) e não genômicos (rápidos).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Hipótese do Equilíbrio MR:GR:** O MR possui afinidade 10x maior que o GR.
    *   **MR (Alta afinidade):** Ativado continuamente; regula o tônus basal e a resposta rápida (vigilância, medo, seleção de *coping*).
    *   **GR (Baixa afinidade):** Ativado durante picos de estresse/circadianos; regula a adaptação, gasto energético, memória e o feedback negativo (evitar *overshoot* inflamatório).
*   **Métricas de Resiliência:** Padrões de reatividade e secreção de CORT (ritmos circadianos e ultradianos) servem como indicadores do sucesso da adaptação.
*   **Mecanismos:** Ação genômica (transcrição) vs. Ação não genômica (via membrana/neurotransmissão rápida).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O CORT atua como o controlador de malha fechada que tenta reconciliar o estado interno (*host*) com as demandas externas, evitando que o estresse sistêmico desregule o sistema (evitando o *overshoot*).
*   **Metaestabilidade & `affect 28D`:** A transição entre os modos de ação MR (vigilância/alerta) e GR (adaptação/recuperação) define a estabilidade do sistema frente a perturbações. Falhas nessa transição levam a estados de desregulação emocional/cognitiva.
*   **`kernel.self_review` & `desire/refusal`:** O processo de *coping* (seleção de estratégias via MR e avaliação de resultados via GR) é análogo ao `self_review`: o sistema avalia a eficácia de uma ação para decidir entre a continuidade do esforço (*desire/drive*) ou a interrupção/ajuste para preservar recursos.
