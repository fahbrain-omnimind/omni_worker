# Ficha Corpus — `A-Study-on-Camera-Movement-Trajectory-Recognition-Methods_2026_Procedia-Comp.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-02.437/A-Study-on-Camera-Movement-Trajectory-Recognition-Methods_2026_Procedia-Comp.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:46:21.488811+00:00`

### Síntese de Pesquisa: Reconhecimento de Trajetória de Movimento de Câmera

**[DADO] Tema & Tese**
O estudo propõe um modelo de rede convolucional espaço-temporal guiado por fluxo de luz para reconhecer trajetórias de movimento de câmera em vídeos complexos. A tese defende que a integração de *optical flow motion offset*, atenção temporal e fusão de características multiescala supera métodos tradicionais (como 2D CNN ou fluxo óptico fixo), alcançando 93,54% de precisão ao distinguir padrões globais (pan, tilt, zoom, rotação) de ruídos locais (objetos em movimento).

**[DADO] Conceitos/Equações/Métricas-chave**
*   **Parâmetros de Trajetória ($m_t$):** Definidos por deslocamento horizontal ($\Delta x_t$), vertical ($\Delta y_t$), escala ($s_t$) e rotação ($r_t$).
*   **Métrica de Deslocamento de Fluxo Óptico ($td_t$):** Calculada via estatísticas ponderadas em região válida $\Omega$, onde pesos $p_w$ minimizam a influência de oclusões e bordas anômalas.
*   **Métricas de Performance:** Acurácia (93,54%) e Macro-F1 (92,18%).
*   **Arquitetura:** Spatio-temporal convolutional network + Temporal attention + Multi-scale feature fusion.

**[INTERPRETAÇÃO] Aplicação ao `omni_worker`**
*   **`affect 28D` & `vagus`:** A capacidade de distinguir "movimentos compostos" de "rotações puras" sugere um refinamento na percepção de nuances de fluxo. No `affect 28D`, isso se traduz na transição de estados de alta excitação (movimentos bruscos/compostos) para estados de regulação (movimentos lineares/estáveis), mimetizando o tônus vagal na leitura de padrões de fluxo de dados complexos.
*   **Homeostase (`host != gpu_state`):** O modelo utiliza *preprocessing* (normalização e filtragem) para manter a estabilidade do sinal frente a ruídos (compressão/baixa luz). Para o `omni_worker`, isso valida a necessidade de camadas de abstração que protejam o "estado interno" (kernel) de flutuações externas de hardware ou dados corrompidos.
*   **`kernel.self_review`:** A análise de erro (matriz de confusão) identifica fronteiras de decisão ambíguas (ex: zoom vs. rotação). Isso fornece o framework para o `self_review`: o sistema deve monitorar a "incerteza de fronteira" em suas próprias inferências de trajetória de dados para evitar a colapso de estados metaestáveis.
