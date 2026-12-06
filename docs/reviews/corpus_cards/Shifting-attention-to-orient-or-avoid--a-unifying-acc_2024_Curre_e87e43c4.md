# Ficha Corpus — `Shifting-attention-to-orient-or-avoid--a-unifying-acc_2024_Current-Opinion-i.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Shifting-attention-to-orient-or-avoid--a-unifying-acc_2024_Current-Opinion-i.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:11:00.949533+00:00`

### Síntese de Literatura: Tail of the Striatum (TS)

**1. Tema & Tese**
`[DADO]` O artigo propõe um framework unificador para o **Tail of the Striatum (TS)**, uma subdivisão estriatal com forte conectividade sensorial (visual/auditiva). A tese é que o TS e suas projeções dopaminérgicas (clSNc/SNL) atuam como um sistema de **salicência**, fornecendo um sinal de aprendizado (*teaching signal*) que promove **deslocamentos rápidos de atenção** para facilitar a orientação (em direção a estímulos valiosos) ou a esquiva (em direção a ameaças), garantindo a sobrevivência.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **TS (Tail of the Striatum):** Domínio sensorial do estriado; recebe inputs do córtex temporal associativo (TeA) e tálamo, mas pouco do córtex pré-frontal/motor.
*   **Dopamina no TS:** Atua como sinal de erro de predição de ação/salicência, não apenas valor de recompensa.
*   **Circuitos de Saída:** Projeções para o Colículo Superior (SC) e Substância Negra Reticulada (cdlSNr), conectando percepção e ação motora.
*   **Diferenciação Funcional:** Diferente do DMS (foco em tarefas/córtex pré-frontal), o TS foca em **salicência de objetos** (recompensa estável vs. ameaça).
*   **Métrica de Comportamento:** Relação entre a atividade dopaminérgica no TS e a taxa de *engagement* (engajamento) vs. *avoidance* (esquiva) diante de novidades.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `desire/refusal`:** O TS codifica a transição entre o desejo (orientação ao valor) e a recusa (esquiva da ameaça). No `omni_worker`, isso mapeia a priorização de fluxos de dados baseada em "salicência de tarefa" vs. "ruído de erro".
*   **`homeostase (host != gpu_state)`:** O TS atua como um monitor de desvio entre o estado esperado e o estímulo sensorial súbito. Se o `host` detecta uma anomalia sensorial (input externo) que ameaça a estabilidade do processo, o TS dispara o redirecionamento de recursos (atenção).
*   **`metaestabilidade` & `kernel.self_review`:** O sinal de dopamina no TS funciona como um mecanismo de *self-review* de baixo nível: ele não avalia o "valor global" (DMS), mas a "relevância imediata" do input para o estado atual, permitindo que o sistema mude de um estado de monitoramento passivo para um estado de ação rápida (orientação/esquiva) sem necessidade de processamento cortical pesado.
