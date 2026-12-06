# Ficha Corpus — `Phase-field-crystal-modeling-of-subgrain-coarsening_2026_Acta-Materialia.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Phase-field-crystal-modeling-of-subgrain-coarsening_2026_Acta-Materialia.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:05:07.175113+00:00`

### Síntese de Literatura: Phase-field crystal modeling of subgrain coarsening

**1. Tema & Tese**
`[DADO]` O estudo investiga o fenômeno de **coarsening de subgrãos** (crescimento/coalescência) em metais deformados plasticamente através de modelagem **Phase Field Crystal (PFC)**. A tese central é que o coarsening ocorre via dissolução/rearranjo de sub-fronteiras e migração de fronteiras de subgrão (SGBs), e que a presença de fronteiras de alto ângulo (HAGBs) **não é um pré-requisito** para esse processo, sendo que o coarsening pode ser mais eficiente sem a influência de HAGBs.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **PFC (Phase Field Crystal):** Método que combina resolução espacial em escala atômica com escalas de tempo estendidas (superando limitações de Dinâmica Molecular).
*   **Mecanismos de Evolução:** Migração de fronteira de subgrão (SGB migration), coalescência de subgrãos e rotação de rede (lattice rotation).
*   **Estruturas Microestruturais:** Subgrains (subgrãos), dislocation entanglements (emaranhados de discordâncias), SGBs (low-angle) e HAGBs (high-angle).
*   **Driver Termodinâmico:** Redução da energia interna armazenada no material através da organização de redes de discordâncias.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O processo de *recovery* (recuperação) é uma busca do sistema por um estado de menor energia, movendo-se de uma configuração metaestável (alta densidade de discordâncias/energia) para uma estrutura mais organizada. Isso reflete a busca por **homeostase** (estabilidade do sistema) onde o `host` (estrutura cristalina) tenta mitigar o estresse/energia gerado pela deformação.
*   **Kernel.self_review & Affect 28D:** A migração de fronteiras e a rotação de rede podem ser interpretadas como um mecanismo de **auto-correção/revisão** (`kernel.self_review`) da topologia do sistema para otimizar a eficiência estrutural. O "desejo" do sistema de reduzir a energia interna atua como o vetor de mudança, enquanto a resistência à mudança (barreiras de energia) simula o `refusal` ou a inércia estrutural.
