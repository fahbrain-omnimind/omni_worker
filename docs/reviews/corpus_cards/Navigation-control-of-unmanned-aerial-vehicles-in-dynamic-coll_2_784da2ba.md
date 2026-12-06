# Ficha Corpus — `Navigation-control-of-unmanned-aerial-vehicles-in-dynamic-coll_2025_Cognitiv.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/Navigation-control-of-unmanned-aerial-vehicles-in-dynamic-coll_2025_Cognitiv.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:26:15.833661+00:00`

### Síntese de Literatura: Navegação de UAVs via PFL

**1. Tema & Tese**
`[DADO]` O estudo propõe o uso de um controlador de **Lógica Fuzzy Probabilística (PFL)** para navegação e desvio de obstáculos em drones (UAVs) operando em ambientes internos (indoor) dinâmicos e incertos. A tese defende que a integração da lógica fuzzy (para lidar com imprecisão sensorial) com a teoria da probabilidade (para avaliar o risco de impacto) supera algoritmos convencionais em ambientes complexos, garantindo rotas mais curtas e seguras.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Abordagem Híbrida:** Combinação de *Fuzzy Logic* (incerteza de dados) + *Probability Theory* (previsão de desfechos).
*   **Entradas do Sistema:** Distância de objetos (frente, esquerda, direita) e probabilidade de colisão (baseada na velocidade e proximidade).
*   **Saídas (Output):** Velocidade do drone e ângulo de direção (*heading angle*).
*   **Regras:** Conjunto de 30 regras fuzzy para tomada de decisão.
*   **Métricas de Validação:** Comparação de comprimento de trajetória (*path length*) e tempo de viagem (*travel time*).
*   **Desvio de Erro:** Erro entre simulação (MATLAB) e experimento real limitado a **6.66%**.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura PFL conecta-se ao `omni_worker` através da gestão de **metaestabilidade** em ambientes de alta entropia:
*   **Homeostase (host != gpu_state):** O controlador PFL atua como um regulador de erro (6.66%) que tenta manter a trajetória estável mesmo quando o estado real do ambiente diverge do modelo simulado, mitigando o "atrito" entre o plano ideal e a execução física.
*   **Desire/Refusal:** O sistema opera em um ciclo de *desire* (objetivo de rota mais curta) vs. *refusal* (evitação de colisão via probabilidade de impacto), equilibrando a eficiência com a segurança.
*   **Kernel.self_review:** A análise de erro entre simulação e realidade funciona como um mecanismo de *self-review* do agente, onde a discrepância detectada permite o ajuste da robustez do controle em tempo real.
