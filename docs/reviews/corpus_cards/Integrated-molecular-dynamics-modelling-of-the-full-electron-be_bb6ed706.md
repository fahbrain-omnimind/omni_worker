# Ficha Corpus — `Integrated-molecular-dynamics-modelling-of-the-full-electron-be_2026_Acta-Ma.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Integrated-molecular-dynamics-modelling-of-the-full-electron-be_2026_Acta-Ma.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:04:34.874173+00:00`

### Síntese de Literatura: Integrated MD Modelling (EB-PVD)

**1. Tema & Tese**
`[DADO]` O estudo apresenta um framework de Dinâmica Molecular (MD) integrado para modelar a cadeia completa do processo de Deposição Física de Vapor por Feixe de Elétrons (EB-PVD) em filmes finos de Níquel (Ni). A tese central é que a modelagem fragmentada (estágios isolados) é insuficiente para capturar a causalidade não-equilibrada; é necessário conectar a evaporação da fonte, o transporte de fase gasosa (formação de clusters) e a deposição no substrato para prever a microestrutura final.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Cadeia de Processo:** Evaporação (open-boundary) $\rightarrow$ Transporte de fase gasosa $\rightarrow$ Deposição $\rightarrow$ Relaxação estrutural/Recozimento.
*   **Dinâmica de Clusters:** A densidade do vapor governa a colisão/agregação; a temperatura do vapor controla o *coarsening* (engrossamento) e a persistência dos clusters.
*   **Regimes de Deposição:** Transição entre regime controlado pelo tamanho do cluster (em superfícies lisas) e regime controlado pelo substrato (em superfícies rugosas).
*   **Escalas de Modelagem:** Atômica (MD/DFT), Mesoscópica (crescimento de grãos/porosidade) e Macroscópica (fluidodinâmica/tensão residual).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O modelo foca em sistemas de **não-equilíbrio**, onde a transição entre estados (evaporação $\rightarrow$ condensação) desafia a estabilidade térmica. A "homeostase" do sistema (o estado final do filme) é altamente dependente da trajetória histórica de energia, não apenas do estado estacionário.
*   **`kernel.self_review` (Causalidade de Fluxo):** O framework estabelece uma "causalidade direta" (Processo $\rightarrow$ Dinâmica $\rightarrow$ Microestrutura). Para o `omni_worker`, isso valida a necessidade de modelos que não apenas processem dados, mas que rastreiem a **linhagem de estados** (proveniência) para prever resultados macroscópicos.
*   **`desire/refusal` (Interação de Interface):** A transição de regimes (controlado por cluster vs. substrato) mimetiza o conflito entre a "vontade" do agente (input/cluster) e a "resistência" do ambiente (substrato/contexto), determinando a morfologia final (o "output" do sistema).
