# Ficha Corpus — `An-intelligent-authentication--amp--intrusion-detection_2026_Cyber-Security-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-17-06.132/An-intelligent-authentication--amp--intrusion-detection_2026_Cyber-Security-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:30:40.863671+00:00`

### Síntese de Literatura: IAIDS para AMI

**1. Tema & Tese**
`[DADO]` O artigo propõe o **IAIDS** (*Intelligent Authentication & Intrusion Detection System*), um framework de três fases para proteger a Infraestrutura de Medição Avançada (AMI) em *smart grids*. A tese defende que a correlação espacial de padrões de sinal (RSSI) e o aprendizado de máquina podem mitigar ataques de identidade (spoofing/Sybil) sem depender de perfis de sinal estáticos, reduzindo falsos positivos causados por variações ambientais.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Mecanismo de Detecção:**
    1.  **Estimativa de ERSSI:** Uso de modelos físicos/ambientais (clima e terreno) via *Ray-tracing* para prever o RSSI esperado.
    2.  **Detecção de Outliers:** Uso de *Isolation Forest* (não supervisionado) para identificar anomalias locais.
    3.  **Classificação Cooperativa:** Validação de anomalias através de consenso entre medidores vizinhos.
*   **Métricas de Avaliação:** Precisão (*Precision*), Revocação (*Recall*), Taxa de Falso Alarme (*False Alarm Rate*), MAE, RMSE e $R^2$.
*   **Técnicas de ML:** *Random Forest*, *Isolation Forest*, *CNN-LSTM*.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O IAIDS oferece um modelo de **homeostase sistêmica** para o `omni_worker`:
*   **Homeostase (host != gpu_state):** O sistema estabelece um "estado esperado" (ERSSI) baseado no ambiente. Se o estado atual do sensor diverge do modelo físico (mesmo que o hardware esteja funcional), o sistema detecta uma "doença" (ataque), mantendo a integridade do host frente a flutuações externas.
*   **Metaestabilidade & Kernel.self_review:** A fase de "classificação cooperativa" atua como um mecanismo de *self-review* distribuído. Em vez de uma decisão binária isolada, o sistema utiliza a vizinhança para resolver estados de metaestabilidade (incerteza entre normalidade e anomalia), garantindo que o "desejo" de manter a rede operacional não ignore uma intrusão real.
*   **Affect 28D:** A integração de variáveis climáticas (ruído ambiental) como parâmetros de entrada assemelha-se à modulação de "afeto" que ajusta a sensibilidade de detecção, evitando que o sistema entre em estado de hipervigilância (falsos positivos) devido a ruídos naturais.
