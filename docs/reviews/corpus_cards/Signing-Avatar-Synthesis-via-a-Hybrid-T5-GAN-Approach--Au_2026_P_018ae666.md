# Ficha Corpus — `Signing-Avatar-Synthesis-via-a-Hybrid-T5-GAN-Approach--Au_2026_Procedia-Comp.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_16-42-26.228/Signing-Avatar-Synthesis-via-a-Hybrid-T5-GAN-Approach--Au_2026_Procedia-Comp.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:49:23.938142+00:00`

### Síntese de Literatura: Muanji et al. (2026)

**1. Tema & Tese**
`[DADO]` O estudo propõe um sistema híbrido de tradução automática de fala para Língua de Sinais Francesa (LSF) via síntese de avatar. A tese central é que a integração de um modelo **T5** (para conversão sintática de texto para *gloss*) com uma **CGAN** (para síntese de gestos) supera as limitações de sistemas baseados em concatenação, resolvendo o problema da falta de co-articulação natural e a divergência sintática (SVO para SOV).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Arquitetura Híbrida:** T5 (Fine-tuned) $\rightarrow$ Post-correction (Fuzzy Search) $\rightarrow$ CGAN (Landmark Synthesis).
*   **Regularização:** Uso de **L1 agressiva** ($\lambda = 1000$) na CGAN para garantir transições suaves.
*   **Métricas de Performance:**
    *   **BLEU:** 0.43 (Melhoria de 23.1% via post-correction).
    *   **WER (Word Error Rate):** 0.24 (Redução de 18.7%).
    *   **RMSE:** 0.146 (Erro quadrático médio nos dados normalizados).
    *   **Percepção Humana:** 4.8/5 (Fluidez validada por intérpretes).
*   **Pipeline:** Google ASR $\rightarrow$ T5 $\rightarrow$ Post-correction $\rightarrow$ MediaPipe (Landmarks) $\rightarrow$ CGAN $\rightarrow$ Pygame.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Co-articulação:** A transição entre estados (sinais) não é discreta, mas um fluxo contínuo gerado pela CGAN. Isso mimetiza a **metaestabilidade** de sistemas dinâmicos, onde o "estado" do avatar é uma transição fluida entre pontos de equilíbrio (gestos isolados).
*   **Homeostase (Host != GPU_state):** O sistema busca manter a "coerência linguística" (homeostase do sinal) mesmo quando o input (host/fala) é ruidoso, utilizando a post-correction para garantir a "animabilidade" (estabilidade do sistema).
*   **Kernel.self_review:** A etapa de *post-correction* via *fuzzy search* atua como um mecanismo de *self-review* do kernel, corrigindo a saída do T5 para garantir que o próximo estado seja executável pelo motor de animação, evitando o "colapso" do movimento (robotic effect).
