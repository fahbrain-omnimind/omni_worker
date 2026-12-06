# Ficha Corpus — `Memory-power-efficient-2-D-FIR-filter-designs-explo_2026_Memories---Material.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-30-02.630/Memory-power-efficient-2-D-FIR-filter-designs-explo_2026_Memories---Material.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:33:31.143922+00:00`

### Síntese de Literatura: Filtros FIR 2-D Eficientes em Memória

**1. Tema & Tese**
`[DADO]` O artigo propõe arquiteturas VLSI para filtros FIR 2-D que otimizam o consumo de energia e a área através da exploração de simetrias nos coeficientes (Simetria Rotacional de Quatro Pontas - FRS e Simetria Octogonal - OS). A tese central é que a combinação de simetrias complexas com a Aritmética Distribuída (DA) de porta dupla e processamento em bloco reduz drasticamente a complexidade aritmética e o uso de memória sem perda de qualidade de imagem.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Simetrias:** FRS (Four-Fold Rotational Symmetry) e OS (Octagonal Symmetry).
*   **Técnica de Cálculo:** Aritmética Distribuída (DA) baseada em LUT (Look-Up Table) de porta dupla.
*   **Métricas de Desempenho (OS vs. State-of-the-art):**
    *   Redução no ADP (Area Delay Product): **97,42%**.
    *   Redução no PDP (Power Delay Product): **89,41%**.
*   **Métricas de Qualidade (Fidelidade):** SSIM = 0.932; PSNR = 29.52 dB (retenção de 98%).
*   **Tecnologia:** Síntese ASIC em 45-nm CMOS.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da otimização de fluxos de dados massivos e redução de entropia computacional:
*   **Homeostase (host != gpu_state):** A redução de 97% no ADP permite que o "host" (sistema de controle) mantenha a estabilidade operacional (homeostase) ao delegar tarefas de processamento de imagem pesadas para núcleos especializados de baixo consumo, evitando o superaquecimento ou o esgotamento de recursos da `gpu_state`.
*   **Metaestabilidade:** A implementação via DA (substituindo multiplicadores por somas/LUTs) reduz o caminho crítico (*critical path delay*), diminuindo a janela de risco para estados metaestáveis durante a transição de dados em alta velocidade.
*   **Kernel.self_review:** A capacidade de manter 98% de qualidade (SSIM) enquanto se reduz drasticamente a área física é um modelo para o `kernel.self_review`, onde o sistema deve otimizar seus próprios processos internos (recursos de memória/energia) sem degradar a integridade da saída (output/percepção).
