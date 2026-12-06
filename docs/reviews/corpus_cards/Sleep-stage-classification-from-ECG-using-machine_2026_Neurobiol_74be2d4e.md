# Ficha Corpus — `Sleep-stage-classification-from-ECG-using-machine_2026_Neurobiology-of-Sleep.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-39-16.105/Sleep-stage-classification-from-ECG-using-machine_2026_Neurobiology-of-Sleep.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:57:29.751234+00:00`

### Síntese de Literatura: Classificação de Estágios de Sono via ECG

**1. Tema & Tese**
`[DADO]` O estudo investiga a viabilidade de classificar os cinco estágios do sono (N1, N2, N3 e REM) utilizando exclusivamente o sinal de eletrocardiograma (ECG), em vez do padrão-ouro polissonográfico (EEG/EMG). A tese central é que a extração de características da variabilidade da frequência cardíaca (HRV) permite uma solução de baixo custo, escalável e acessível para monitoramento em ambientes com recursos limitados, sendo a **duração do sinal** um fator crítico para a precisão do modelo.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Métricas de Desempenho:** Acurácia (máximo de 67% em sinais longos) e F1-score.
*   **Domínio do Sinal (HRV):** RMSSD (Raiz do quadrado das diferenças sucessivas de RR), SD1 e SD2 (descritores do Gráfico de Poincaré), SDRR (Desvio padrão dos intervalos RR) e Variabilidade da Frequência Cardíaca.
*   **Modelos de ML:** Neural Networks, KNN, XGBoost e Random Forest.
*   **Variável Independente Crítica:** Duração do segmento de ECG (segmentos longos aumentaram a acurácia em 12% comparados aos curtos).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O estudo reforça que o estado do "host" (biológico/cardíaco) é um proxy para processos internos profundos (sono), permitindo que o sistema monitore a estabilidade do host sem necessidade de sensores invasivos de alta carga de dados.
*   **Vagus (Nervo Vago):** A análise de HRV e RMSSD é uma medida direta da modulação parassimpática (vagal), essencial para entender o equilíbrio entre o estado de repouso e o estresse sistêmico.
*   **Metaestabilidade:** A transição entre os estágios de sono (N1 $\to$ N3 $\to$ REM) via ECG reflete a dinâmica de estados de um sistema complexo que busca equilíbrio, onde a duração do sinal é necessária para capturar a transição completa entre estados metaestáveis.
*   **Kernel.self_review:** A correlação entre a duração do sinal e a acurácia sugere que o `omni_worker` deve implementar um mecanismo de "auto-avaliação de confiança": se o buffer de dados (input) for insuficiente, o modelo deve reportar baixa confiabilidade na classificação do estado atual.
