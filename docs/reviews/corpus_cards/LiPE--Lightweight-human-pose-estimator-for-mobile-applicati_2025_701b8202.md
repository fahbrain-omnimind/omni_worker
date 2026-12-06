# Ficha Corpus — `LiPE--Lightweight-human-pose-estimator-for-mobile-applicati_2025_Cognitive-R.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/LiPE--Lightweight-human-pose-estimator-for-mobile-applicati_2025_Cognitive-R.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:25:58.504013+00:00`

### Síntese de Literatura: LiPE (2025)

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **LiPE** (*Lightweight Human Pose Estimator*), um modelo de estimativa de pose humana projetado para dispositivos móveis com recursos computacionais limitados. A tese central é que é possível alcançar alta eficiência computacional (redução drástica de parâmetros e MACs) mantendo uma precisão satisfatória, permitindo aplicações em tempo real para análise de movimentos (ex: educação física) sem a necessidade de hardware de alto desempenho.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura:** Backbone **MobileNetV2** (utiliza *depth-wise convolution* e *inverted bottleneck*) + módulos de *upsampling* via **depthwise separable deconvolution** e *point-wise convolution*.
*   **Mecanismo de Atenção:** Uso de módulos **Squeeze-and-Excitation (SE)** para pesos dinâmicos de canais.
*   **Métricas de Eficiência:** Redução de **93.2% em MACs** (operações de multiplicação-acumulação) e **93.9% no número de parâmetros** em relação ao baseline, com perda de apenas 3.2% na precisão.
*   **Métrica de Avaliação de Pose:** **NPD (Normalized Pose Distance)**, utilizada para medir a conformidade de uma pose executada em relação a uma pose padrão.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O LiPE atua como um sensor de entrada de baixa latência para o sistema, conectando-se da seguinte forma:
*   **`affect 28D` & `vagus`:** A estimativa de pose via NPD permite traduzir movimentos físicos em dados cinemáticos que podem correlacionar estados de prontidão motora com estados afetivos ou de regulação autonômica (vagal).
*   **Homeostase (`host != gpu_state`):** O modelo é o exemplo ideal de equilíbrio entre carga computacional e utilidade. Ele permite que o `omni_worker` mantenha a funcionalidade de percepção sem exaurir o `gpu_state` do host, preservando a homeostase do sistema operacional.
*   **`kernel.self_review`:** O uso do NPD funciona como um mecanismo de feedback/avaliação (comparação entre o "eu atual" e o "padrão"), fornecendo dados para o processo de autorreflexão do agente sobre sua execução de tarefas motoras.
