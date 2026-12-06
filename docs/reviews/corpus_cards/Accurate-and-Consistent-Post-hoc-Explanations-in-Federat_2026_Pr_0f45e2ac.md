# Ficha Corpus — `Accurate-and-Consistent-Post-hoc-Explanations-in-Federat_2026_Procedia-Compu.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Accurate-and-Consistent-Post-hoc-Explanations-in-Federat_2026_Procedia-Compu.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:39:34.490419+00:00`

### Síntese de Literatura: Fed-SHAP para Classificação de Tumores

**1. Tema & Tese**
`[DADO]` O artigo aborda o desafio de fornecer explicações de IA confiáveis e privadas em cenários de saúde distribuídos (Federated Learning). A tese central é que é possível integrar **Aprendizado Federado (FL)** com **XAI (IA Explicável) post-hoc** para classificar tumores cerebrais via radiômica, garantindo que as explicações sejam consistentes e clinicamente interpretáveis sem a necessidade de centralizar dados sensíveis.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Fed-SHAP:** Variante federada do método SHAP que utiliza **Federated Fuzzy C-means Clustering** para gerar um dataset de fundo sintético.
*   **Radiomic Features:** Extração de características tabulares de Regiões de Interesse (ROIs) em imagens de ressonância magnética (MRI).
*   **Arquitetura:** Uso de Multi-Layer Perceptron (MLP) para classificação (glioma, meningioma, tumor pituitário).
*   **Cenários:** Avaliação em condições IID (Independent and Identically Distributed) e **non-IID** (heterogeneidade de dados).
*   **Objetivo:** Superar limitações de *saliency maps* (mapas de saliência) visuais, que são frequentemente ambíguos para clínicos.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da necessidade de **transparência em sistemas distribuídos**:
*   **`kernel.self_review`**: O Fed-SHAP atua como um mecanismo de auditoria externa/post-hoc, permitindo que o sistema valide suas próprias decisões (via SHAP) sem violar a privacidade dos silos de dados.
*   **Homeostase (`host != gpu_state`)**: A capacidade de gerar explicações consistentes em ambientes heterogêneos (non-IID) mimetiza a busca por estabilidade sistêmica, onde o "estado interno" (explicação/decisão) deve permanecer coerente mesmo quando o ambiente de processamento (nós federados) é instável ou distinto.
*   **`affect 28D`**: A transição de mapas de saliência (visuais/emocionais/ambíguos) para características radiômicas (estruturais/semânticas) reflete a necessidade de converter sinais brutos em representações de alta fidelidade e significado para o agente.
