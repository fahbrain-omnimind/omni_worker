# Ficha Corpus — `Integrated-molecular-dynamics-modelling-of-the-full-electron-be_2026_Acta-Ma.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Integrated-molecular-dynamics-modelling-of-the-full-electron-be_2026_Acta-Ma.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:14:13.332865+00:00`

### Síntese de Literatura: Integrated MD Modelling (EB-PVD)

**1. Tema & Tese**
`[DADO]` O estudo apresenta um framework de Dinâmica Molecular (MD) integrado para modelar a cadeia completa de processos de Deposição Física de Vapor por Feixe de Elétrons (EB-PVD) em filmes finos de Níquel (Ni). A tese central é que modelos fragmentados falham em capturar a causalidade não-equilibrada; a integração direta da evaporação (fonte) $\rightarrow$ transporte de vapor $\rightarrow$ deposição (filme) é necessária para prever a microestrutura e o desempenho macroscópico.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Cadeia de Processo Não-Equilibrada:** Conexão entre parâmetros de processo $\rightarrow$ dinâmica atômica $\rightarrow$ microestrutura $\rightarrow$ propriedades macroscópicas.
* **Dinâmica de Clusters:** Formação de aglomerados no transporte de fase gasosa governada pela **densidade do vapor** (colisão/agregação) e **temperatura do vapor** (coarsening/persistência).
* **Regimes de Deposição:** Transição de regime controlado pelo tamanho do cluster (em superfícies lisas) para regime controlado pelo substrato (em superfícies rugosas).
* **Escalas de Modelagem:** Atômica (MD/DFT), Mesoscópica (crescimento de grãos/porosidade) e Macroscópica (fluidodinâmica/tensão residual).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **Homeostase (host != gpu_state):** O modelo demonstra que o estado final do sistema (filme) não é apenas uma soma de partes, mas depende da "história" de fluxo e energia (transporte de vapor), similar a como o `host` deve gerenciar estados que não são meramente reflexos da `gpu_state`.
* **Metaestabilidade:** A transição entre regimes de deposição e a formação de clusters em condições de não-equilíbrio exemplificam estados metaestáveis que determinam a estabilidade estrutural final.
* **Kernel.self_review:** A necessidade de um "loop fechado" de causalidade (da fonte ao produto final) espelha a necessidade de um `kernel.self_review` que valide se a trajetória de processamento (input) resultou na integridade estrutural esperada (output), evitando erros de transferência entre escalas.
