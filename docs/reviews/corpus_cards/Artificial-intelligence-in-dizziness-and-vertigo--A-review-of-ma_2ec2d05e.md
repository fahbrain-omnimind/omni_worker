# Ficha Corpus — `Artificial-intelligence-in-dizziness-and-vertigo--A-review-of-ma_2026_Brain-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-15-41.055/Artificial-intelligence-in-dizziness-and-vertigo--A-review-of-ma_2026_Brain-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:22:29.460589+00:00`

### Síntese de Literatura: IA em Tontura e Vertigem

**1. Tema & Tese**
`[DADO]` O artigo revisa o uso de Inteligência Artificial (Machine Learning e Deep Learning) para o diagnóstico multimodal de tontura e vertigem. A tese central é que a IA pode extrair padrões latentes de dados complexos (imagem, vídeo, marcha, exames clínicos), superando a subjetividade clínica e a dificuldade de capturar sinais físicos, auxiliando na diferenciação crítica entre causas periféricas e centrais (ex: AVC).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Modelos Citados:** CNN (segmentação de MRI), LSTM (séries temporais de vHIT), SVM, Random Forest e Gradient Boosting (XGBoost/LightGBM).
*   **Métricas de Performance:** 
    *   Classificação de nistagmo (VNG) via DL: **94,91% de acurácia**.
    *   Detecção de AVC via vHIT (LSTM): **87,9% de acurácia**.
*   **Dados Multimodais:** Videonistagmografia (VNG), Video Head Impulse Test (vHIT), MRI, avaliação postural/marcha e dados clínicos estruturados.
*   **Limitações:** Amostras pequenas, dados de centros únicos, falta de interpretabilidade (Black Box) e necessidade de validação prospectiva.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** A necessidade de "Explainable AI" (XAI) no artigo reflete o gap entre o processamento bruto (GPU/modelo) e a realidade biológica do hospedeiro (host). Para o `omni_worker`, isso implica que a predição de desequilíbrio vestibular exige que o estado interno do modelo seja mapeável ao estado homeostático do sistema.
*   **Metaestabilidade:** O diagnóstico diferencial (periférico vs. central) é um problema de transição de estados. A IA busca identificar o ponto de ruptura/instabilidade no sistema sensorial antes que o sintoma (vertigem) se torne uma falha catastrófica (AVC).
*   **Kernel.self_review:** A crítica do autor sobre a "insuficiência de interpretabilidade" dos modelos atuais é um chamado ao `kernel.self_review`: o sistema não deve apenas fornecer o output (diagnóstico), mas auditar o próprio processo de decisão para garantir que a "percepção" da IA corrobora a fisiologia real.
