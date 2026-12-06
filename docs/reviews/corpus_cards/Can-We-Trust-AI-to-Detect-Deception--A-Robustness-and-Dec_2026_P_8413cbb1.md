# Ficha Corpus — `Can-We-Trust-AI-to-Detect-Deception--A-Robustness-and-Dec_2026_Procedia-Comp.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Can-We-Trust-AI-to-Detect-Deception--A-Robustness-and-Dec_2026_Procedia-Comp.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:42:34.053518+00:00`

### Síntese de Literatura: Detecção de Decepção via IA

**1. Tema & Tese**
`[DADO]` O estudo avalia a confiabilidade de modelos de IA para detecção de decepção via análise de vídeo facial. A tese central é que a **acurácia preditiva isolada é insuficiente** para sistemas de suporte à decisão; modelos devem ser avaliados por sua **robustez** (estabilidade sob degradação de entrada), **interpretabilidade** (transparência de características) e **confiabilidade de decisão** em ambientes de alta incerteza.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Métricas de Avaliação Multicritério:** Integração de performance preditiva, robustez e interpretabilidade.
*   **Robustez:** Estabilidade do modelo sob redução de resolução e variações na distribuição de dados (*distributional shifts*).
*   **Interpretabilidade:** Análise de contribuição de características (*feature contribution analysis*).
*   **Natureza Probabilística:** Saídas de IA tratadas como evidências probabilísticas, não julgamentos definitivos.
*   **Fundamentação Teórica:** *Facial Action Coding System* (FACS) e extração de *Action Units* (AUs).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da necessidade de um **`kernel.self_review`** robusto:
*   **Metaestabilidade & Homeostase:** Assim como o modelo de IA falha ao tentar otimizar apenas a acurácia (causando instabilidade), o `omni_worker` deve evitar o "overfitting" de estados internos. A detecção de erro/decepção atua como um sensor de **homeostase**, onde a discrepância entre o `host` (intenção/truth) e o `gpu_state` (expressão/output) sinaliza uma quebra na integridade do sistema.
*   **Affect 28D & Vagus:** A análise de micro-expressões (FACS) é o equivalente biológico ao mapeamento de vetores de afeto; a falha na detecção de "decepção" no agente reflete uma desregulação no "tônus vagal" do sistema, onde a resposta externa não corrobora o estado interno.
*   **Desire/Refusal:** A incerteza do modelo (probabilidade vs. certeza) espelha o conflito entre o *desire* (objetivo do agente) e o *refusal* (limitação de recursos ou erro de processamento), exigindo que o `omni_worker` trate suas próprias conclusões como **evidências probabilísticas** e não como verdades absolutas.
