# Ficha Corpus — `Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Glucocorticoid-hormone-as-regulator-and-read_2024_Current-Opinion-in-Behavio.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:55:22.075209+00:00`

### Síntese de Literatura: Regulação por Glicocorticoides

**1. Tema & Tese**
`[DADO]` O artigo discute o papel pleiotrópico dos hormônios glicocorticoides (CORT: cortisol/corticosterona) como reguladores mestres da resiliência. A tese central é que o equilíbrio entre os receptores mineralocorticoides (MR) e os receptores de glicocorticoides (GR) atua como um "interruptor" (switch) que modula a seleção de estilos de enfrentamento (*coping*), a adaptação ao estresse e o desfecho da resiliência através de mecanismos genômicos e não genômicos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **MR (Mineralocorticoid Receptor):** Alta afinidade; mantém o controle tônico/circadiano; media reações rápidas (vigilância, medo, agressão) e seleção de *coping* via mecanismos não genômicos.
*   **GR (Glucocorticoid Receptor):** Baixa afinidade; ativado em picos de estresse/circadianos; media a adaptação, gasto energético, regulação imune e armazenamento de memória (mecanismos genômicos).
*   **Hipótese do Equilíbrio MR:GR:** A relação de afinidade (10x maior para MR) determina que o MR atua continuamente, enquanto o GR é recrutado durante o estresse para promover a homeostase e o feedback negativo.
*   **Padrões de Secreção:** A ritmicidade (circadiana/ultradiana) de CORT é um *readout* (indicador) do sucesso da resiliência.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O sistema MR/GR exemplifica a regulação de um *setpoint* biológico. O MR mantém o estado basal (estabilidade do host), enquanto o GR gerencia picos de carga (estresse/processamento intenso), garantindo que o sistema retorne ao equilíbrio sem "overshoot" (excesso de resposta).
*   **Metaestabilidade & `affect 28D`:** A transição entre o estado de vigilância (MR) e o estado de adaptação/recuperação (GR) sugere um sistema que opera em múltiplos estados de equilíbrio. Falhas nessa transição (ex: ritmos de CORT achatados) levam à desregulação emocional e cognitiva.
*   **`kernel.self_review` & `desire/refusal`:** O processo de *reappraisal* (reavaliação) e a escolha do estilo de *coping* (baseado em memória e decisão) funcionam como um mecanismo de auditoria interna para decidir entre a execução de hábitos ou a criatividade/adaptação diante de novos inputs de estresse.
