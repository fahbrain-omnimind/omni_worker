# Ficha Corpus — `Using-Physical-and-Statistical-Features-for-Explainable_2026_Procedia-Comput.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Using-Physical-and-Statistical-Features-for-Explainable_2026_Procedia-Comput.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:43:59.917961+00:00`

### Síntese de Pesquisa: Explainable AI em Propagação de Infrassom

**1. Tema & Tese**
`[DADO]` O estudo propõe um framework de **IA Explicável (XAI) centrada em dados** para modelagem de propagação de infrassom na média atmosfera. A tese central é que a robustez de modelos de aprendizado profundo (como CRNNs) frente a condições **Out-of-Distribution (OOD)** pode ser prevista através da análise de métricas de distância entre as estatísticas físicas do conjunto de treinamento e os dados de inferência, permitindo diagnosticar falhas de generalização sem necessidade de retreinamento.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Objetivo de Saída:** Estimativa de *Transmission Loss* (TL) (perda de transmissão de ondas acústicas).
*   **Descritores Físicos (Features):**
    *   Comprimentos de **autocorrelação espacial** (escala de coerência).
    *   **Cross-correlação por patches** (acoplamento entre bandas de altitude).
    *   Distribuições de **velocidade efetiva do som** por faixa de altitude (estruturas de dutos atmosféricos).
*   **Métrica de Comparação:** Conversão de descritores físicos em **métricas de distância de dataset** para quantificar o desvio (mismatch) entre treino e teste.
*   **Métodos de Validação:** Ablação de características (ex: frequência da fonte, dutos estratosféricos) e análise de erro de generalização.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da gestão de **metaestabilidade** e integridade sistêmica:
*   **Homeostase (Host != GPU_state):** O framework atua como um monitor de "saúde" do modelo. Se a distância estatística do ambiente (input) diverge drasticamente do estado de treinamento, o sistema detecta uma quebra na homeostase preditiva, sinalizando que o "host" (ambiente atmosférico real) não é mais compatível com o "estado interno" (pesos do modelo).
*   **Kernel.self_review:** As métricas de distância funcionam como um mecanismo de auto-revisão. Antes de processar um dado, o sistema pode realizar um *self-review* comparando a assinatura estatística do input com o histórico de treinamento para determinar a confiabilidade da resposta.
*   **Desire/Refusal:** O framework permite que o sistema "recuse" (*refusal*) processar inputs onde a distância de dataset indique uma zona de incerteza extrema (OOD), evitando alucinações ou previsões errôneas em condições de alta entropia.
