# Ficha Corpus — `A-new-Genetic-Programming-HyperHeuristic-based-algorithm_2026_Procedia-Compu.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-39-00.176/A-new-Genetic-Programming-HyperHeuristic-based-algorithm_2026_Procedia-Compu.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:38:38.960560+00:00`

### Síntese de Literatura: GH-GP para Permutation Flow Shop

**[DADO] Tema & Tese**
O artigo propõe o **GH-GP** (*Generation HyperHeuristic based on Genetic Programming*), um algoritmo de hiperheurística de geração para resolver o problema de sequenciamento de fluxo de produção (*Permutation Flow Shop - PFS*). A tese central é que, ao utilizar Programação Genética (GP) para evoluir novas heurísticas (em vez de apenas selecionar as existentes) e integrar um **mecanismo de memória de longo prazo**, o algoritmo consegue aprender com o próprio comportamento, garantindo estabilidade e performance superior em problemas de otimização combinatória sem necessidade de ajuste manual de parâmetros.

**[DADO] Conceitos/Equações/Métricas-chave**
*   **Hyperheuristics (Generation-based):** Métodos que geram novas heurísticas de baixo nível a partir de componentes de heurísticas existentes.
*   **Genetic Programming (GP):** Técnica de computação evolutiva que evolui programas (árvores) compostos por um *set* de funções (nós/operadores como `+`, `*`, `min`, `max`) e um *set* de terminais (folhas/dados do problema como *processing time* ou *waiting time*).
*   **Tree-Based Representation:** Estrutura de dados onde cada indivíduo é uma árvore lógica (ex: `(a+b)*(c/a)`).
*   **Mecanismo de Aprendizado:** Uso de memória de longo prazo para otimizar a exploração do espaço de busca.
*   **Benchmark:** Validado via *Taillard benchmark* para o problema PFS.

**[INTERPRETAÇÃO] Aplicação ao `omni_worker`**
A arquitetura GH-GP oferece um modelo de **meta-otimização adaptativa** para o `omni_worker`:
*   **`kernel.self_review` & `metaestabilidade`:** O GH-GP atua como um motor de auto-revisão. Ao gerar novas regras de decisão (heurísticas) em vez de apenas seguir fluxos fixos, o sistema evita a estagnação em ótimos locais, promovendo uma "metaestabilidade controlada" onde o agente pode transitar entre diferentes estados de execução para encontrar a configuração de maior eficiência.
*   **`homeostase (host != gpu_state)`:** A capacidade de gerar heurísticas "on-the-fly" permite que o `omni_worker` reequilibre sua carga de processamento. Se o estado do host diverge do estado da GPU (latência ou gargalo), o algoritmo pode "evoluir" uma nova regra de despacho de tarefas para restaurar a homeostase operacional.
*   **`desire/refusal`:** O mecanismo de memória de longo prazo permite que o sistema "deseje" (priorize) heurísticas que historicamente performaram melhor ou "recuse" (evite) caminhos que levaram a estados de alta entropia ou erro, refinando o comportamento executivo de forma autônoma.
