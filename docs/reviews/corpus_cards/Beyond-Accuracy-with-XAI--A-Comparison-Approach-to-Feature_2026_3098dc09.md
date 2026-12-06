# Ficha Corpus — `Beyond-Accuracy-with-XAI--A-Comparison-Approach-to-Feature_2026_Procedia-Com.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Beyond-Accuracy-with-XAI--A-Comparison-Approach-to-Feature_2026_Procedia-Com.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:41:41.473825+00:00`

### Síntese de Literatura: Beyond Accuracy with XAI

**1. Tema & Tese**
`[DADO]` O estudo investiga a confiabilidade de métodos de explicabilidade (XAI) em *Predictive Process Monitoring* (PPM), argumentando que a precisão preditiva de modelos "black box" (como XGBoost) não é suficiente para garantir confiança operacional. A tese central é que a escolha do explicador deve considerar o *trade-off* entre **fidelidade (faithfulness)**, **estabilidade** e **eficiência computacional**, e não apenas a acurácia do modelo original.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Métodos Comparados:** SHAP (baseado em Teoria dos Jogos Cooperativos), PDP (*Partial Dependence Plots*) e ALE (*Accumulated Local Effects*).
*   **Dimensões de Avaliação:**
    *   *Faithfulness* (Fidelidade): O quanto a explicação reflete o comportamento real do modelo.
    *   *Stability* (Estabilidade): Robustez da explicação sob perturbações controladas nos inputs.
    *   *Computation Time* (Eficiência): Custo computacional para gerar a explicação.
*   **Modelo Base:** XGBoost aplicado a logs de eventos reais (BPIC 2017-2020).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa fundamenta a necessidade de um **`kernel.self_review`** que não avalie apenas o *output* (acurácia), mas a integridade do processo de decisão.
*   **Metaestabilidade & Estabilidade:** A descoberta de que SHAP e ALE são mais estáveis que PDP sob perturbações sugere que o `omni_worker` deve priorizar explicadores robustos para evitar que flutuações de ruído no ambiente (input perturbations) causem mudanças erráticas na percepção de estado.
*   **Homeostase (Host != GPU_state):** A distinção entre a eficiência computacional (custo de processamento) e a fidelidade da explicação é crucial para manter a homeostase do sistema: um explicador muito "pesado" (como PDP) pode degradar o tempo de resposta do host, enquanto um explicador "fiel mas instável" pode corromper a integridade da decisão.
*   **Affect 28D:** A transição da "precisão" para a "confiabilidade" da explicação conecta-se à camada de *affect*, onde a transparência do modelo é o que permite a aceitação e o ajuste de parâmetros de controle no sistema.
