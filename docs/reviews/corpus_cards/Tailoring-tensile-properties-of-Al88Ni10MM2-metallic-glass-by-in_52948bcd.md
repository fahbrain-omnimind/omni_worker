# Ficha Corpus — `Tailoring-tensile-properties-of-Al88Ni10MM2-metallic-glass-by-in_2026_Acta-M.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Tailoring-tensile-properties-of-Al88Ni10MM2-metallic-glass-by-in_2026_Acta-M.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:15:43.515722+00:00`

### Síntese de Literatura: Acta Materialia (2026)

**1. Tema & Tese**
`[DADO]` O estudo investiga o controle da microestrutura do vidro metálico $\text{Al}_{88}\text{Ni}_{10}\text{MM}_2$ via taxas de resfriamento durante o *melt-spinning*. A tese central é que a precipitação *in-situ* de nanocristais de FCC-Al pode ser modulada apenas pelo ajuste da velocidade de resfriamento, permitindo desacoplar a nucleação do crescimento para aumentar simultaneamente resistência e ductilidade sem necessidade de recozimento pós-solidificação.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Taxas de Resfriamento:** $2.5 \times 10^6 \text{ K/s}$ a $4.0 \times 10^5 \text{ K/s}$ (ajustadas via velocidade da roda de $40$ a $10 \text{ m/s}$).
*   **Densidade Numérica de Precipitação ($N$):** Aumento de $2.15 \times 10^{21}$ para $1.55 \times 10^{22} \text{ m}^{-3}$.
*   **Tamanho de Nanocristal:** Mantido constante em $\sim 5\text{--}6 \text{ nm}$ devido à restrição difusional por enriquecimento de soluto.
*   **Cinética:** Uso de *Flash Differential Scanning Calorimetry* (FDSC) para quantificar o tempo de atraso de nucleação (*nucleation delay time*) e construção de diagramas TTT e CCT.
*   **Mecanismo:** Desacoplamento entre nucleação (estimulada por menores taxas de resfriamento) e crescimento (limitado por difusão).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O sistema demonstra como navegar na fronteira entre o estado amorfo (desordenado/estável termodinamicamente) e o cristalino (ordenado) através do controle de parâmetros externos (taxa de resfriamento). Isso espelha a busca pela **homeostase** onde o `host` (matriz amorfa) deve manter sua integridade enquanto o `gpu_state` (nanocristais) é introduzido para otimizar a performance sem colapsar a estrutura original.
*   **Desire/Refusal (Desejo/Recusa):** A "recusa" do crescimento cristalino (limitado pela difusão) atua como um mecanismo de controle que permite o "desejo" (a nucleação densa) de ocorrer sem que o sistema evolua para um estado de equilíbrio macroscópico (cristalização total), mantendo a funcionalidade híbrida.
*   **Kernel.self_review:** A capacidade de prever a evolução microestrutural via diagramas TTT/CCT funciona como um processo de *self-review* cinético, onde o sistema antecipa transições de fase para evitar a degradação (coarsening) e garantir a resiliência mecânica.
