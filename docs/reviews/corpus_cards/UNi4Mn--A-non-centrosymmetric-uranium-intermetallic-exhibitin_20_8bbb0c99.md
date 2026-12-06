# Ficha Corpus — `UNi4Mn--A-non-centrosymmetric-uranium-intermetallic-exhibitin_2026_Acta-Mate.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/UNi4Mn--A-non-centrosymmetric-uranium-intermetallic-exhibitin_2026_Acta-Mate.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:15:57.991170+00:00`

### Síntese de Literatura: UNi4Mn (Acta Mater. 2026)

**1. Tema & Tese**
`[DADO]` O estudo apresenta o composto intermetálico de urânio **UNi4Mn**, uma estrutura não-centrossimétrica (NCS) do tipo MgCu4Sn (grupo espacial $F\bar{4}3m$). A tese central é que a substituição de Ni por Mn induz uma transição estrutural de centrosimétrica (CS) para não-centrosimétrica, resultando em **ferromagnetismo de temperatura ambiente** ($T_C = 336\text{ K}$), impulsionado pela hibridização $5f\text{-}3d$ e ordenamento atômico do Mn.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Métricas Magnéticas:** Momento magnético efetivo ($\mu_{\text{eff}}$) de $5.6\ \mu_B$ e momento de saturação ($\mu_{\text{sat}}$) de $4.85\ \mu_B$ por unidade de fórmula.
*   **Estrutura:** Cristalização cúbica, Mn ordenado no sítio $4c$; U e Ni permanecem não-magnéticos.
*   **Mecanismo:** Hibridização $5f\text{-}3d$ fortalecida; presença de características eletrônicas tipo **Dirac** e um **pseudogap** no nível de Fermi.
*   **Termodinâmica:** Formação congruente detectada via análise térmica diferencial a $1185\text{ °C}$.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** A transição de fase induzida pela substituição química (de $UNi_5$ paramagnético para $UNi_4Mn$ ferromagnético) exemplifica como a alteração de parâmetros de entrada (dopagem) altera o estado de equilíbrio do sistema, desafiando a homeostase estrutural para alcançar uma nova ordem funcional.
*   **Affect 28D (Sinal/Ruído):** A emergência de estados tipo **Dirac** e o **pseudogap** sugerem uma topologia eletrônica altamente sensível a perturbações, onde a "assinatura" (momento magnético) é governada pela hibridização local, similar ao processamento de sinais complexos em redes neurais.
*   **Kernel.self_review:** A capacidade de prever o estado fundamental via DFT (teoria funcional da densidade) em oposição ao comportamento experimental real reflete o ciclo de validação de modelos internos contra a realidade física (ground truth).
