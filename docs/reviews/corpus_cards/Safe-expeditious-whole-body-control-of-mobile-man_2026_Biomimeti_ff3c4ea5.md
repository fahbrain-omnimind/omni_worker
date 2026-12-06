# Ficha Corpus — `Safe-expeditious-whole-body-control-of-mobile-man_2026_Biomimetic-Intelligen.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-14-46.577/Safe-expeditious-whole-body-control-of-mobile-man_2026_Biomimetic-Intelligen.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:21:49.038034+00:00`

### Síntese de Literatura: SEWB Control (2026)

**1. Tema & Tese**
`[DADO]` O artigo propõe o controle **Safe Expeditious Whole-Body (SEWB)** para manipuladores móveis (MM) em ambientes dinâmicos. A tese central é que a integração de **Control Barrier Functions (CBF)** com a técnica de **Adaptive Cyclic Inequality (ACI)** supera as limitações de métodos tradicionais, como o Problema de Pseudo-Equilíbrio (PEP) e a incapacidade de lidar com obstáculos de alta velocidade (ex: objetos arremessados).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **ACI (Adaptive Cyclic Inequality):** Método que incorpora a velocidade do obstáculo e o controle nominal do robô para definir restrições de segurança direcionais.
*   **CBF-QP (Control Barrier Functions via Quadratic Programming):** Framework de otimização para garantir segurança via desigualdades lineares.
*   **SEWB (Safe Expeditious Whole-Body):** Controlador reativo para evitar colisões externas (obstáculos) e internas (auto-colisão) em sistemas de alta dimensão.
*   **PEP (Pseudo-Equilibrium Problem):** Fenômeno de estagnação indesejado em métodos CBF convencionais.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O SEWB atua como um mecanismo de regulação de "saúde" do sistema, onde a ACI permite que o robô mantenha sua trajetória de tarefa (estado desejado) enquanto desvia de perturbações externas (obstáculos), tratando a colisão como uma violação de homeostase física.
*   **Metaestabilidade & Vagus:** A capacidade de evitar o PEP (Pseudo-Equilíbrio) é análoga à prevenção de estados de "paralisia" ou estados de baixa energia/estagnação, permitindo que o sistema mantenha o fluxo de movimento (agilidade) mesmo sob pressão de restrições.
*   **Desire/Refusal:** O controlador opera no conflito entre o *desejo* (seguir a trajetória nominal/tarefa) e a *recusa* (restrição de segurança da CBF), onde a ACI atua como o mediador que impede que a "recusa" resulte em um estado de repouso indesejado (PEP).
