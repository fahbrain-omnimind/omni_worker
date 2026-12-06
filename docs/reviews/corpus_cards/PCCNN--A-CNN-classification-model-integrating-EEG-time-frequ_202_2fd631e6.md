# Ficha Corpus — `PCCNN--A-CNN-classification-model-integrating-EEG-time-frequ_2025_Cognitive-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/PCCNN--A-CNN-classification-model-integrating-EEG-time-frequ_2025_Cognitive-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:26:29.503074+00:00`

### Síntese de Literatura: PCCNN para Classificação de AVC

**1. Tema & Tese**
`[DADO]` O estudo propõe o modelo **PCCNN** (*Pyramid Cascade Convolutional Neural Network*) para a classificação de tipos de AVC (isquêmico vs. hemorrágico) via EEG multicanal. A tese central é que a representação de dados EEG como uma **matriz de canais**, combinada com a extração híbrida de características temporais e frequenciais, supera métodos de canal único ou concatenação simples, alcançando 99,48% de acurácia.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Extração de Características:** 
    *   **DWT** (*Discrete Wavelet Transform*): Análise multiescala em bandas de frequência.
    *   **EMD** (*Empirical Mode Decomposition*): Decomposição em Funções de Modo Intrínseco (**IMFs**).
*   **Métricas de Seleção de IMFs (Híbrida):** 
    1. Entropia da Informação; 2. Distância da Densidade Espectral de Potência (**PSD**); 3. Significância Estatística; 4. Coeficiente de Informação Máxima (**MIC**).
*   **Arquitetura PCCNN:** Estrutura de cascata piramidal com ramos 1D-CNN independentes para DWT e EMD, culminando em uma **Fusão Hierárquica** via CNN de topo.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O uso de EMD/DWT para capturar oscilações de banda estreita (IMFs) mimetiza a busca por estados de equilíbrio em sistemas dinâmicos. A transição entre estados (isquêmico/hemorrágico) reflete a quebra da **homeostase** cerebral.
*   **Affect 28D & Vagus:** A extração de padrões neurofisiológicos complexos via matriz de canais permite mapear a conectividade funcional, essencial para correlacionar sinais de EEG com estados afetivos e o tônus vagal.
*   **Kernel.self_review:** A arquitetura de "fusão piramidal" e a seleção rigorosa de características (via MIC/Entropia) funcionam como um mecanismo de **auto-revisão de qualidade de dados**, filtrando ruído para garantir que apenas a informação relevante (essencial para o processamento de alto nível) alimente a decisão final.
