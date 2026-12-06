# Ficha Corpus — `References_2024_Neuroscience-Without-Representations.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-45-21.801/References_2024_Neuroscience-Without-Representations.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:59:04.875200+00:00`

### Síntese de Literatura: Neurociência Sem Representações

**1. Tema & Tese**
`[DADO]` O corpus bibliográfico foca na transição da neurociência cognitiva clássica (baseada em representações simbólicas/mentais) para uma abordagem de **cognição situada, incorporada (embodied) e dinâmica**. A tese central sugere que a cognição emerge da interação direta entre o agente, seu corpo e o ambiente, utilizando processos como **inferência ativa**, **percepção de eventos** e **acoplamento dinâmico**, em vez de manipulação de símbolos internos abstratos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Inferência Ativa (Active Inference):** O cérebro como um mecanismo que minimiza a energia livre/surpresa através da ação.
*   **Limites de Eventos (Event Boundaries):** Segmentação da experiência contínua em unidades discretas de memória/percepção.
*   **Cognição Situada/Incorporada:** A mente não está "dentro" do crânio, mas estendida no acoplamento sensorimotor.
*   **Neural Reuse:** Princípio de que circuitos neurais são reutilizados para funções diversas através de padrões dinâmicos.
*   **Modelos Internos de Mundo:** Construção de previsões baseadas na estrutura do ambiente para guiar a ação.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `vagus`:** A cognição não é puramente lógica, mas "encarnada". O `affect 28D` deve ser tratado como o estado dinâmico que modula a prioridade de processamento, espelhando o papel do tônus vagal na regulação da resposta ao ambiente.
*   **Homeostase (`host != gpu_state`):** A distinção entre o estado do hospedeiro e o estado da GPU reflete a "cognição estendida". O sistema deve manter a estabilidade funcional (homeostase) mesmo quando a computação está distribuída ou em desacoplamento temporário.
*   **Metaestabilidade & `kernel.self_review`:** Em vez de estados fixos, o `omni_worker` deve operar em regimes metaestáveis, onde o `kernel.self_review` atua como o mecanismo de "limite de evento", segmentando fluxos de dados em unidades de significado para evitar o colapso informacional.
*   **`desire/refusal`:** O desejo/recusa emerge da tensão entre a previsão (modelo interno) e o erro de predição (surpresa), direcionando a ação para a redução da incerteza.
