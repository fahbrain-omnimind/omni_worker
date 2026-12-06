# Ficha Corpus — `UNi4Mn--A-non-centrosymmetric-uranium-intermetallic-exhibitin_2026_Acta-Mate.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/UNi4Mn--A-non-centrosymmetric-uranium-intermetallic-exhibitin_2026_Acta-Mate.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:06:22.261526+00:00`

### Síntese de Literatura: UNi4Mn (Acta Mater. 2026)

**1. Tema & Tese**
`[DADO]` O estudo apresenta o composto intermetálico de urânio **UNi4Mn**, um material não-centrossimétrico que exibe ferromagnetismo à temperatura ambiente. A tese central é que a ordem química (substituição de Ni por Mn) e a hibridização 5f-3d intensificada são os mecanismos que estabilizam o estado ferromagnético, diferenciando-o de seus análogos paramagnéticos (como UNi5).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Estrutura:** Tipo MgCu4Sn (Pearson cF24, grupo espacial $F\text{-}\bar{4}3m$); não-centrossimétrica.
*   **Temperatura de Curie ($T_C$):** $336\text{ K}$ (estabilidade acima da temperatura ambiente).
*   **Momento Magnético:** $\mu_{\text{eff}} = 5.6\ \mu_B$ e $\mu_{\text{sat}} = 4.85\ \mu_B$ por unidade de fórmula (comportamento de Mn$^{2+}$ localizado).
*   **Mecanismo:** Hibridização 5f-3d; presença de um *pseudogap* no nível de Fermi e características eletrônicas do tipo Dirac.
*   **Comportamento:** Mn ordena ferromagneticamente; U e Ni permanecem não-magnéticos.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** A transição estrutural de sistemas centrosimétricos (CS) para não-centrosimétricos (NCS) via substituição química ilustra como a alteração de parâmetros de entrada (dopagem) altera o estado de equilíbrio do sistema, movendo-o de um estado paramagnético para um ordenamento magnético estável (homeostase magnética).
*   **Affect 28D (Complexidade de Estado):** A coexistência de elétrons $5f$ localizados e $3d$ itinerantes, gerando um *pseudogap*, mimetiza a necessidade de gerenciar estados de alta dimensionalidade onde a "vontade" do sistema (ordem magnética) emerge da interação entre componentes distintos.
*   **Kernel.self_review:** A capacidade de prever o estado fundamental via DFT (Teoria do Funcional da Densidade) em oposição ao comportamento experimental permite um ciclo de "auto-revisão" entre o modelo matemático e a realidade física do material.
