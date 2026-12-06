# Ficha Corpus — `Human-robot-collaborative-navigation--An-interactive-i_2026_Biomimetic-Intel.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-14-46.577/Human-robot-collaborative-navigation--An-interactive-i_2026_Biomimetic-Intel.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:20:36.290427+00:00`

### Síntese de Literatura: Framework de Entropia para Navegação Colaborativa

**1. Tema & Tese**
`[DADO]` O artigo propõe um framework de navegação colaborativa para robôs sociais móveis que operam em ambientes dinâmicos com grupos de pedestres. A tese central é que a integração de robôs em grupos humanos deve minimizar a **Entropia de Informação Interativa (IIE)** para evitar a desestruturação de formações sociais (F-formations) e garantir uma interação fluida, sem invadir o espaço de comunicação do grupo.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **DBSCAN:** Algoritmo de agrupamento para identificar grupos de pedestres via coordenadas e parâmetros cinemáticos.
*   **F-formation (O-space):** Conceito sociospacial onde indivíduos mantêm uma configuração (circular, L, etc.) para facilitar a comunicação.
*   **Entropia de Informação Interativa (IIE):** Métrica baseada na teoria de Shannon para quantificar a desordem/incerteza estrutural de um grupo.
*   **Minimização de IIE:** Estratégia de decisão para selecionar o "ponto de interação" ideal, onde a presença do robô causa o menor impacto disruptivo na coesão do grupo.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A lógica de minimização de entropia do artigo conecta-se ao `omni_worker` da seguinte forma:
*   **Homeostase (host != gpu_state):** A IIE atua como um regulador de homeostase social; o robô busca um ponto de equilíbrio onde sua presença não desestabiliza o "estado de ordem" (low entropy) do sistema host.
*   **Metaestabilidade:** O framework identifica estados de transição entre grupos coesos (estáveis) e dispersos (desordenados), permitindo que o robô navegue nos limiares de mudança estrutural sem colapsar a organização social.
*   **Desire/Refusal:** O "desejo" de integração do robô é mediado pela métrica de entropia; se a inserção em um ponto $x$ aumenta drasticamente a entropia, o sistema deve "recusar" aquela trajetória para preservar a integridade do ambiente.
*   **Kernel.self_review:** O processo de avaliar múltiplos "pontos de interação" candidatos antes da execução assemelha-se a um ciclo de auto-revisão de trajetória para otimizar a conformidade social.
