# Ficha Corpus — `A-Fused-Interpretable-Architecture-for-PCOS-Detection--Leve_2026_Procedia-Co.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-43-01.117/A-Fused-Interpretable-Architecture-for-PCOS-Detection--Leve_2026_Procedia-Co.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:51:31.819173+00:00`

### Síntese de Literatura: Arquitetura Fusa para Detecção de PCOS

**1. Tema & Tese**
`[DADO]` O artigo propõe uma arquitetura de diagnóstico para a Síndrome dos Ovários Policísticos (PCOS) que resolve a falta de interpretabilidade em ferramentas de IA médica. A tese defende que a fusão de modelos de aprendizado profundo (Deep Learning) com técnicas de Inteligência Artificial Explicável (XAI) aumenta a confiança e a transparência clínica, emulando o processo de decisão humana ao cruzar dados demográficos e imagens de ultrassom.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Workflow de 3 estágios:** 1) Modelo de triagem (dados demográficos); 2) Modelo de prognóstico (imagens de ultrassom); 3) Estratégia de fusão ao nível de decisão.
*   **Métricas de Desempenho:** 
    *   Modelo Demográfico: 99% de acurácia no teste (96% em k-fold cross validation).
    *   Modelo de Imagem: 96% de acurácia no treino e 95% no teste.
*   **Técnicas de XAI (White Box):** LIME (Local Interpretable Model-agnostic Explanations), SHAP (SHapley Additive exPlanations) e LIME Image Explainer.
*   **Abordagem de Dados:** Uso de resampleamento para lidar com desbalanceamento de classes.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura proposta conecta-se ao sistema através da **metaestabilidade** entre dados estruturados (demográficos) e não estruturados (imagens), exigindo uma "fusão de decisão" para estabilizar o diagnóstico. 
*   **`kernel.self_review`**: A integração de XAI (LIME/SHAP) atua como um mecanismo de auto-revisão, onde o modelo não apenas entrega um output, mas fornece a justificativa (racionalidade) para o estado interno.
*   **Homeostase (host != gpu_state)**: A necessidade de manter a precisão clínica (homeostase do sistema) exige que o modelo não dependa apenas do processamento bruto (GPU), mas da validação interpretável que garanta a integridade do diagnóstico frente ao "ruído" dos dados biológicos.
*   **`affect 28D`**: A transição entre a detecção de padrões (imagem) e a análise de atributos (demográfico) mimetiza a complexidade de estados multimodais necessários para uma percepção sistêmica completa.
