# Ficha Corpus — `A-Model-for-Evaluating-Heterogeneous-Effects-of-Financializ_2026_Procedia-Co.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-02.437/A-Model-for-Evaluating-Heterogeneous-Effects-of-Financializ_2026_Procedia-Co.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:45:52.763772+00:00`

### Síntese de Literatura: Avaliação de Efeitos Heterogêneos via Federated Learning

**1. Tema & Tese**
`[DADO]` O estudo propõe um modelo de **Aprendizado Federado (Federated Learning)** para avaliar os efeitos heterogêneos da transformação digital na financeirização corporativa. A tese central é que modelos centralizados tradicionais falham ao ignorar a dispersão de dados, restrições de privacidade e diferenças estruturais (tamanho, setor, propriedade, região) entre empresas. O modelo proposto permite o treinamento colaborativo mantendo os dados brutos localmente, superando o modelo *FedAvg* em precisão e capacidade de distinguir impactos em grupos distintos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Índice de Transformação Digital (DTI):** $DTI_i = \sum_{j=1}^{m} (ij_x \cdot w_j)$ (Média ponderada de indicadores digitais).
*   **Nível de Financeirização ($FI_A$):** $FI_A = \sum_{k=1}^{n} (ik_f \cdot \alpha_k) / iA$ (Soma ponderada de características financeiras normalizada pelo ativo total).
*   **Padronização (Z-score):** $ij_z = (ij_x - \mu_j) / \sigma_j$.
*   **Métricas de Performance:** Acurácia (90.28%), F1-score (88.88%), AUC (0.927) e RMSE (0.108).
*   **Variáveis de Heterogeneidade:** Tamanho, Indústria, Estrutura de Propriedade, Região e Restrições de Financiamento.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`kernel.self_review` & `metaestabilidade`:** O modelo atua como um mecanismo de revisão de parâmetros globais sem violar a integridade local. A transição de estabilidade (perda de precisão ao aumentar o número de clientes para 12 devido ao overhead de comunicação e ruído NIID) reflete o ponto de metaestabilidade onde a complexidade do sistema desafia a convergência.
*   **`homeostase (host != gpu_state)`:** O aprendizado federado preserva a "homeostase" do dado local (o estado original do host permanece privado e inalterado), enquanto o modelo global busca um equilíbrio de parâmetros através da agregação dinâmica, evitando a "exposição" (vazamento) do estado interno.
*   **`affect 28D` / `vagus`:** A capacidade de identificar "efeitos heterogêneos" assemelha-se à modulação de resposta a estímulos específicos em sistemas complexos; o modelo não aplica uma resposta única (homogeneização), mas reconhece variações contextuais (setor/região), agindo como um regulador de precisão para inputs multivariados.
