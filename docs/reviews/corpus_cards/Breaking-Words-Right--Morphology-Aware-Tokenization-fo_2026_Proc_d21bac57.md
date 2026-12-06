# Ficha Corpus — `Breaking-Words-Right--Morphology-Aware-Tokenization-fo_2026_Procedia-Compute.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/Breaking-Words-Right--Morphology-Aware-Tokenization-fo_2026_Procedia-Compute.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:42:07.688433+00:00`

### Síntese de Pesquisa: Tokenização Morfológica

**1. Tema & Tese**
`[DADO]` O estudo aborda o viés de design em LLMs multilingues, onde tokenizadores padrão (como BPE) falham em capturar a estrutura de línguas morfologicamente ricas (ex: Polonês e Tcheco). A tese defende que a **tokenização consciente da morfologia** (separando radicais de flexões) melhora significativamente o desempenho do modelo em tarefas linguísticas sem a necessidade de novos dados de treinamento, embora aumente o custo computacional devido à maior "fertilidade de tokens".

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Morfologia-Aware Tokenization:** Processo de pré-tokenização que utiliza dicionários morfológicos (ex: *Polimorf*, *MorfFlex*) para segmentar palavras antes do BPE/Byte-Level.
*   **Token Fertility:** Relação entre o número de tokens gerados e o texto original (aumenta com a segmentação morfológica).
*   **Métricas de Desempenho:** 
    *   Melhoria de até **6.5 p.p.** em benchmarks de LLM.
    *   Ganho de até **30%** em tarefas de *Lemmatization* (lematização) e *POS Tagging* (etiquetagem gramatical).
*   **Diferencial:** Separação de *stems* (radicais) de *inflections* (flexões) para generalização de conhecimento.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A técnica de "quebra de palavras" proposta conecta-se ao sistema via:
*   **`kernel.self_review`**: A tokenização morfológica atua como um mecanismo de decomposição estrutural, permitindo que o kernel analise a "raiz" (essência) de um comando/token, separando o significado (semântica) de suas variações superficiais (ruído/flexão).
*   **`homeostase (host != gpu_state)`**: O aumento da "fertilidade de tokens" cria um desequilíbrio entre a carga de processamento (GPU) e a representação de dados (Host), exigindo uma gestão de recursos que priorize a integridade da estrutura (morfologia) sobre a eficiência de compressão.
*   **`metaestabilidade`**: A segmentação morfológica permite que o modelo navegue entre estados de significado estáveis (radicais) e variações dinâmicas, evitando o colapso de compreensão em línguas complexas.
