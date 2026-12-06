# Ficha Corpus — `SHAP-LIME-Enhanced-MCDA-Framework-for-Supply-Chain-Risk_2026_Procedia-Comput.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-43-01.117/SHAP-LIME-Enhanced-MCDA-Framework-for-Supply-Chain-Risk_2026_Procedia-Comput.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:53:26.200394+00:00`

### Síntese de Literatura: Framework SHAP-LIME-MCDA

**1. Tema & Tese**
`[DADO]` O artigo propõe um framework integrado para gestão de riscos em cadeias de suprimentos, unindo Machine Learning (ML) para predição, Inteligência Artificial Explicável (XAI) para transparência e Análise de Decisão Multicritério (MCDA) para priorização. A tese central é que a integração de modelos preditivos opacos (como Random Forest) com técnicas explicativas (SHAP/LIME) e métodos de ranking (TOPSIS) supera as limitações de métodos tradicionais baseados apenas em julgamento subjetivo de especialistas, aumentando a confiança e a robustez das decisões sob incerteza.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Modelagem Preditiva:** Random Forest Classifier (utilizado para estimar a probabilidade de risco de fornecedores).
*   **XAI (Explainable AI):** 
    *   **SHAP (SHapley Additive exPlanations):** Decomposição de valores para entender a contribuição de cada característica no modelo.
    *   **LIME (Local Interpretable Model-agnostic Explanations):** Explicações locais para diagnósticos de cenários.
*   **MCDA (Multi-Criteria Decision Analysis):** Método **TOPSIS** para o ranking de fornecedores baseado em scores compostos.
*   **Métricas de Performance:** Acurácia de 92.4% no modelo de classificação.
*   **Análise de Sensibilidade:** Perturbações de peso de $\pm10\%$ a $\pm30\%$ para testar a estabilidade dos rankings.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
O framework conecta-se ao `omni_worker` através da **metaestabilidade** do sistema:
*   **`kernel.self_review`:** O uso de SHAP/LIME atua como um mecanismo de auto-revisão do modelo, transformando a "caixa-preta" (decisão bruta) em um log interpretável, permitindo que o sistema audite seus próprios critérios de risco.
*   **Homeostase (host != gpu_state):** A análise de sensibilidade busca manter a estabilidade (homeostase) do ranking de decisão mesmo quando os inputs (pesos/variáveis) sofrem flutuações, evitando que o "estado do sistema" colapse diante de ruídos externos.
*   **`desire/refusal`:** O framework quantifica o "desejo" (priorização de fornecedores ideais) vs. o "refusal" (identificação de riscos/falhas), transformando incertezas operacionais em vetores de decisão claros.
