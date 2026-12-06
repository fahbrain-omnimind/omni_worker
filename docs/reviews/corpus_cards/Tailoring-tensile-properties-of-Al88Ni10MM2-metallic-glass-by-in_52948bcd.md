# Ficha Corpus — `Tailoring-tensile-properties-of-Al88Ni10MM2-metallic-glass-by-in_2026_Acta-M.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Tailoring-tensile-properties-of-Al88Ni10MM2-metallic-glass-by-in_2026_Acta-M.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:06:07.622656+00:00`

### Síntese de Literatura: Acta Materialia (2026)

**1. Tema & Tese**
`[DADO]` O estudo investiga o controle da microestrutura do vidro metálico (MG) $Al_{88}Ni_{10}MM_2$ através da precipitação *in-situ* de nanocristais de FCC-Al. A tese central é que a taxa de resfriamento durante o *melt-spinning* pode ser usada para desacoplar os processos de nucleação e crescimento, permitindo o ajuste das propriedades de tração (resistência e ductilidade) sem necessidade de tratamentos térmicos pós-solidificação.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Taxas de Resfriamento:** $2.5 \times 10^6$ K/s a $4.0 \times 10^5$ K/s (ajustadas via velocidade da roda de 40 a 10 m/s).
*   **Densidade de Nucleação ($N$):** Aumento de $2.15 \times 10^{21}$ para $1.55 \times 10^{22}$ m⁻³.
*   **Tamanho de Nanocristal:** Mantido constante em $\sim 5\text{--}6$ nm devido à limitação por difusão (rejeição de solutos Ni e RE).
*   **Cinética:** Uso de *Flash Differential Scanning Calorimetry* (FDSC) para determinar o tempo de atraso de nucleação e construção de diagramas TTT (Tempo-Temperatura-Transformação) e CCT (Resfriamento Contínuo-Transformação).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O sistema demonstra como manipular o estado metaestável (vidro) para induzir uma fase ordenada (cristal) de forma controlada. A "homeostase" do material (equilíbrio entre resistência e ductilidade) é alcançada ao evitar o crescimento descontrolado, mantendo o `host` (matriz amorfa) com uma densidade de "agentes de reforço" (nanocristais) otimizada.
*   **Desire/Refusal (Nucleação vs. Crescimento):** Existe um conflito cinético: o "desejo" de nucleação é maximizado por taxas de resfriamento menores, enquanto o "refusal" (limitação) ao crescimento é imposto pela barreira de difusão de solutos. O controle desse conflito é o que permite o design microestrutural.
*   **Kernel.self_review:** O uso de FDSC e diagramas TTT/CCT atua como um mecanismo de monitoramento de estado interno, permitindo prever a transição de fase antes que a integridade estrutural (ductilidade) seja comprometida.
