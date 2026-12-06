# Ficha Corpus — `Multi-armed-bandit-based-resource-allocation_2025_Memories---Materials--Devi.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-30-25.127/Multi-armed-bandit-based-resource-allocation_2025_Memories---Materials--Devi.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:33:59.831838+00:00`

### Síntese de Literatura: MAB em NMP

**1. Tema & Tese**
`[DADO]` O artigo aborda a alocação de recursos em arquiteturas de **Memory-Centric Networks (MCN)** utilizando **Near Memory Processing (NMP)** para mitigar o "memory wall". A tese defende que o uso de uma estratégia de **Multi-Armed Bandit (MAB)** para decidir o *task offloading* (CPU vs. NMP) e o *task allocation* (mapeamento de tarefas em núcleos NMP) otimiza o sistema de forma genérica, equilibrando exploração e exploração para minimizar o arrependimento (*regret*).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Algoritmo:** Política **Upper Confidence Bound (UCB)** para coleta de recompensas e otimização de *regret*.
*   **Problemas de Decisão:** 
    1. *Task Offloading*: Decidir se a execução ocorre na CPU ou no NMP.
    2. *Task Allocation*: Mapear tarefas para os núcleos NMP mais adequados.
*   **Métricas de Avaliação:** 
    *   Instruções por ciclo (IPC).
    *   Tempo de execução e latência de pacotes.
    *   *Cache misses* nos núcleos NMP.
    *   Consumo de energia total.
*   **Resultados:** Melhora de ~11% no desempenho e redução de ~12% no consumo de energia.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A lógica de MAB proposta conecta-se ao `omni_worker` através da gestão de **metaestabilidade** entre estados de processamento:
*   **Homeostase (host != gpu_state):** O MAB atua como o regulador que busca o equilíbrio entre o custo de mover dados (latência/energia) e o ganho de processamento, evitando que o sistema caia em estados de alta entropia (excesso de *cache misses* ou *power density*).
*   **Desire/Refusal:** O algoritmo UCB modela o "desejo" de explorar novas rotas de processamento (novos núcleos/estratégias) versus a "recusa" de gastar recursos em caminhos de alto *regret* (latência alta).
*   **Kernel.self_review:** A política UCB funciona como um mecanismo de auto-avaliação contínua, onde o sistema revisa o sucesso de alocações passadas para ajustar a probabilidade de futuras ações, essencial para a estabilidade do `affect 28D` em ambientes de computação heterogênea.
