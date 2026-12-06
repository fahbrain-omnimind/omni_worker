# Ficha Corpus — `Decoding-hindlimb-movement-states-before-and-after-spinal-cord_2026_Brain-Ho.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-15-41.055/Decoding-hindlimb-movement-states-before-and-after-spinal-cord_2026_Brain-Ho.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:22:44.450250+00:00`

### Síntese de Literatura: Decoding Hindlimb Movement (Brain Horizons, 2026)

**1. Tema & Tese**
`[DADO]` O estudo investiga a decodificação de estados de movimento de membros posteriores em modelos de ratos com lesão na medula espinhal (SCI) utilizando Potenciais de Campo Local (LFP). A tese central é que os sinais de LFP, especialmente em baixas frequências, oferecem uma alternativa estável e eficaz para decodificar a locomoção (eventos de *foot-off*) quando os sinais de *spikes* (potenciais de ação) se degradam, demonstrando inclusive um aumento na performance de decodificação após a lesão devido à plasticidade cortical compensatória.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Sinal de Entrada:** Potenciais de Campo Local (LFP) em microeletrodos de 16 canais (foco em bandas de baixa frequência).
*   **Métricas de Performance:** F1-score (comparação pre/post-SCI).
*   **Modelos de Decodificação:** 
    *   LDA (Linear Discriminant Analysis)
    *   SVM (Support Vector Machine)
    *   FCNN (Fully Connected Neural Network).
*   **Resultados de Performance (Pós-SCI):** LDA (+37.1%), SVM (+1.8%), FCNN (+38.1%).
*   **Dinâmica Neural:** Concentração de potência de LFP de baixa frequência relacionada à fase do movimento; fraqueza de agrupamento em altas frequências.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O aumento do F1-score pós-lesão sugere que o sistema neural busca um novo estado de equilíbrio (homeostase) através de mecanismos compensatórios. A transição entre o estado "intacto" e "lesado" exemplifica a busca por uma nova configuração de parâmetros para manter a função (locomoção), operando em um regime de metaestabilidade onde a dinâmica cortical se reorganiza para contornar o bloqueio físico (SCI).
*   **`kernel.self_review` & `desire/refusal`:** A capacidade de decodificar o movimento mesmo com a degradação do sinal original (*spikes*) mimetiza um processo de `self_review`: o sistema identifica a falha na via primária e recalibra a extração de dados (via LFP) para manter o objetivo (*desire* de locomoção) apesar da obstrução do hardware/caminho (*refusal* do sinal de spike).
*   **`affect 28D`:** A transição de estados neurais (frequências de LFP) atua como um vetor de "afeto" funcional, onde a mudança na assinatura espectral sinaliza a mudança de estado do agente (de movimento fluido para movimento compensatório).
