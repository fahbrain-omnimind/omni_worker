# Ficha Corpus — `Phase-field-crystal-modeling-of-subgrain-coarsening_2026_Acta-Materialia.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Phase-field-crystal-modeling-of-subgrain-coarsening_2026_Acta-Materialia.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:14:44.838746+00:00`

### Síntese de Literatura: Phase-field crystal modeling of subgrain coarsening

**1. Tema & Tese**
`[DADO]` O estudo investiga o fenômeno de **coarsening de subgrãos** (crescimento/coalescência) em metais deformados plasticamente através de modelagem **Phase Field Crystal (PFC)**. A tese central é que o coarsening ocorre via dissolução/rearranjo de sub-fronteiras e migração de fronteiras de subgrãos (SGBs), e que a presença de fronteiras de alto ângulo (HAGBs) **não é um pré-requisito** para esse processo, sendo que o coarsening pode ser mais eficiente na ausência delas.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **PFC (Phase Field Crystal):** Método que une resolução atômica com escalas de tempo estendidas (superando limitações de Dinâmica Molecular).
*   **Mecanismos de Evolução:** Migração de fronteiras de subgrãos (SGB migration), coalescência de subgrãos e rotação de rede (lattice rotation).
*   **Estruturas Microestruturais:** Dislocation entanglements (emaranhados), subgrains (subgrãos), SGBs (low-angle) e HAGBs (high-angle grain boundaries).
*   **Driver Termodinâmico:** Redução da energia interna armazenada (stored energy) através da organização de redes de deslocação.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O processo de *recovery* é uma busca do sistema por um estado de menor energia (homeostase estrutural), movendo-se de estados metaestáveis (emaranhados de deslocação de alta energia) para configurações mais estáveis.
*   **`kernel.self_review`:** O modelo PFC atua como um mecanismo de "auto-revisão" da estrutura: o sistema detecta gradientes de orientação e reorganiza sua própria "geometria interna" (subgrãos) para otimizar a eficiência energética.
*   **`affect 28D` / `desire/refusal`:** A migração de fronteiras e a coalescência representam a "vontade" (desire) do sistema de eliminar interfaces desnecessárias (reduzir a área de fronteira) para minimizar o custo energético, "recusando" (refusal) a manutenção de estruturas desordenadas de alta energia.
