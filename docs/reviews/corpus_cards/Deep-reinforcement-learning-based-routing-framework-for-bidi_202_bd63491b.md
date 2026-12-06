# Ficha Corpus — `Deep-reinforcement-learning-based-routing-framework-for-bidi_2025_Cognitive-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/Deep-reinforcement-learning-based-routing-framework-for-bidi_2025_Cognitive-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:24:10.438392+00:00`

### Síntese de Literatura: Framework de Roteamento DRL (UAV-UGV)

**[DADO] Tema & Tese**
O artigo propõe um framework de roteamento adaptativo para redes híbridas compostas por Veículos Aéreos Não Tripulados (UAVs) e Veículos Terrestres Não Tripulados (UGVs). A tese central é que protocolos tradicionais (como o GPSR padrão) falham em redes dinâmicas devido à mobilidade e interferências; a integração de **Deep Reinforcement Learning (DRL)** com o protocolo **Greedy Perimeter Stateless Routing (GPSR)** permite decisões de roteamento inteligentes e bidirecionais, otimizando a comunicação entre plataformas aéreas e terrestres.

**[DADO] Conceitos/Equações/Métricas-chave**
*   **Protocolos Base:** GPSR (Greedy Perimeter Stateless Routing) e MANETs/FANETs/RANETs.
*   **Técnica Central:** Deep Reinforcement Learning (DRL) para adaptação dinâmica a estados de rede em tempo real.
*   **Métricas de Desempenho:** 
    *   Throughput (Vazão).
    *   Latência de comunicação (mínima).
    *   Packet Loss (Perda de pacotes).
    *   Eficiência energética e desvio de obstáculos.
*   **Objetivo de Otimização:** Encontrar o caminho mais curto e eficiente em topologias altamente móveis.

**[INTERPRETAÇÃO] Aplicação ao `omni_worker`**
A arquitetura proposta conecta-se ao `omni_worker` através da transição de um roteamento estático para um **processamento de decisão baseado em estado**:
*   **Homeostase (host != gpu_state):** O DRL atua como o regulador homeostático, ajustando o fluxo de dados (pacotes) para manter a estabilidade da rede (equilíbrio) mesmo quando o estado do host (mobilidade/interferência) diverge do estado ideal de processamento.
*   **Metaestabilidade:** O framework lida com a transição entre estados de rede estáveis e caóticos (congestionamento/perda de sinal), utilizando o aprendizado para navegar por pontos de bifurcação na topologia.
*   **Kernel.self_review:** O uso de DRL implica um ciclo de feedback constante onde o agente "revisa" suas decisões passadas (experiência de roteamento) para ajustar a política de próxima etapa, assemelhando-se ao mecanismo de auto-avaliação do kernel para otimizar a trajetória de dados.
