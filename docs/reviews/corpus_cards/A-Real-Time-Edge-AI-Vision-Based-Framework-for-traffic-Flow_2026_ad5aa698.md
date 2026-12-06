# Ficha Corpus — `A-Real-Time-Edge-AI-Vision-Based-Framework-for-traffic-Flow_2026_Procedia-Co.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-26.228/A-Real-Time-Edge-AI-Vision-Based-Framework-for-traffic-Flow_2026_Procedia-Co.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:46:35.267914+00:00`

### Síntese de Literatura: Framework Edge-AI para Fluxo de Tráfego

**1. Tema & Tese**
`[DADO]` O artigo propõe um framework modular de Edge-AI para estimativa de fluxo de tráfego em tempo real, focado em cidades inteligentes com recursos limitados. A tese central é que a **desacoplagem entre restrições geométricas e lógica de contagem** (através de filtragem geométrica e uma nova estratégia chamada "counter 5") permite alta precisão e robustez em dispositivos de baixo custo (Jetson Orin Nano), superando métodos tradicionais de sensores intrusivos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura Modular:** Detector (YOLOv11n) $\rightarrow$ Tracker (ByteTrack) $\rightarrow$ Counter (Lógica de contagem/filtragem geométrica).
*   **Métrica de Erro:** MAPE (Mean Absolute Percentage Error) de **8.0%**.
*   **Hardware de Borda:** Jetson Orin Nano (foco em eficiência computacional).
*   **Dataset de Validação:** I MAROC2 (cenários reais de tráfego misto).
*   **Componentes de Processamento:** Detecção de bounding boxes, classificação de classes, rastreamento de múltiplos objetos (MOT) e regiões de interesse (RoIs).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A estrutura do framework conecta-se ao `omni_worker` via:
*   **Homeostase (host != gpu_state):** O framework busca o equilíbrio entre a carga computacional no *edge* (Jetson) e a precisão do fluxo, evitando o colapso do sistema ao lidar com variações de *frame rate* (robustez à instabilidade do host).
*   **Metaestabilidade:** A "filtragem geométrica" atua como um mecanismo de estabilização para evitar que ruídos de detecção (instabilidade de estado) causem contagens erráticas, mantendo o sistema em um estado de fluxo estável.
*   **Kernel.self_review:** A avaliação de ~1200 configurações de fluxo funciona como um processo de auto-revisão iterativo, onde o sistema otimiza sua própria lógica de contagem para encontrar o ponto de máxima eficiência (MAPE mínimo).
*   **Desire/Refusal:** O "counter 5" representa a capacidade de "desejar" (focar) apenas nos objetos que cruzam a fronteira lógica, "recusando" (filtrando) detecções espúrias ou ruídos de fundo que não pertencem ao fluxo de interesse.
