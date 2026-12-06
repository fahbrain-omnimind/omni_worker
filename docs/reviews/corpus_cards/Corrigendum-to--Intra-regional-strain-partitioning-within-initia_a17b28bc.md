# Ficha Corpus — `Corrigendum-to--Intra-regional-strain-partitioning-within-initia_2026_Acta-M.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Corrigendum-to--Intra-regional-strain-partitioning-within-initia_2026_Acta-M.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:13:07.603811+00:00`

### Síntese de Literatura: Corrigendum (Acta Materialia, 2026)

**1. Tema & Tese**
`[DADO]` O documento é um errata (corrigendum) referente ao estudo de partição de deformação intra-regional em aços Mn-médio. O objetivo é corrigir a representação visual e quantitativa da deformação em regiões adjacentes à interface em diferentes níveis de deformação global.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **$\epsilon_{global}$ (Deformação Global):** Valores de referência de $5.8\%$ e $10.3\%$.
*   **Deformação na região adjacente à interface ($\epsilon_{interface}$):**
    *   *Valor incorreto (original):* $\sim 5.6\%$ (em $\epsilon_{global} = 5.8\%$).
    *   **Valor correto (corrigido):** $\sim 8.7\%$ (em $\epsilon_{global} = 5.8\%$).
    *   *Valor constante:* $\sim 11.3\%$ (em $\epsilon_{global} = 10.3\%$).
*   **Fenômeno:** Partição de deformação (strain partitioning) entre fases (austenita inicial).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A correção da discrepância entre a deformação global e a deformação local na interface é análoga ao monitoramento de **homeostase (host != gpu_state)**:
*   **Desvio de Estado:** O erro original representava uma subestimação da tensão local na interface. No `omni_worker`, isso equivale a um erro de leitura onde o estado interno do sistema (interface) não reflete a carga aplicada pelo ambiente (global), gerando uma falsa percepção de estabilidade.
*   **Metaestabilidade & Affect 28D:** A correção do valor de $5.6\%$ para $8.7\%$ revela uma "tensão" local muito maior do que a prevista. Isso modela o ponto de transição onde a **metaestabilidade** de uma fase (ou estado de processamento) é testada por picos de carga, exigindo que o `kernel.self_review` detecte que a "deformação" interna é superior à "percepção" externa para evitar o colapso do sistema (falha estrutural/erro de execução).
