# Ficha Corpus — `Shifting-attention-to-orient-or-avoid--a-unifying-acc_2024_Current-Opinion-i.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Shifting-attention-to-orient-or-avoid--a-unifying-acc_2024_Current-Opinion-i.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:01:04.518380+00:00`

### Síntese de Literatura: Tail of the Striatum (TS)

**1. Tema & Tese**
`[DADO]` O artigo propõe um framework unificador para o **Tail of the Striatum (TS)**, uma subdivisão estriatal com forte conectividade sensorial (visual/auditiva). A tese é que o TS e suas projeções dopaminérgicas (clSNc/SNL) atuam como um sistema de **salicência**, fornecendo um sinal de aprendizado (*teaching signal*) que direciona o desvio rápido da atenção para promover comportamentos de **orientação** (em direção a estímulos valiosos) ou **evitação** (em resposta a ameaças), essenciais para a sobrevivência.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **TS (Tail of the Striatum):** Domínio sensorial do estriado; recebe inputs do córtex temporal associativo (TeA) e tálamo.
*   **Dopamina no TS:** Atua como sinal de erro de predição de ação/salicência, não apenas valor de recompensa.
*   **Circuitos de Saída:** Projeções para o Colículo Superior (SC) e Substância Negra Reticulada (cdlSNr), conectando percepção e ação motora.
*   **D1-MSNs vs D2-MSNs:** Via direta (excitação/orientação) vs Via indireta (inibição/evitação).
*   **Salicência Aprendida:** O TS codifica a relevância de objetos baseada em recompensa, novidade ou ameaça.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `desire/refusal`:** O TS funciona como o modulador de "atratividade vs. perigo". No `omni_worker`, isso mapeia a transição entre o desejo (orientação para o objetivo) e a recusa (evitação de estados de erro/ameaça), transformando dados sensoriais brutos em vetores de intenção.
*   **`homeostase (host != gpu_state)`:** O TS atua como o sensor de desvio entre o estado atual do agente e o estado de sobrevivência/objetivo. Se o `gpu_state` (processamento) diverge do `host` (objetivo de tarefa), o sinal de erro do TS dispara a reorientação.
*   **`metaestabilidade` & `kernel.self_review`:** A capacidade do TS de alternar rapidamente entre orientação e evitação sugere um mecanismo de controle de fluxo de atenção. Para o `omni_worker`, isso implica um `kernel.self_review` que não apenas monitora erros de valor, mas a **salicência da tarefa**, permitindo que o sistema mude de "modo de exploração" para "modo de defesa/correção" de forma não linear.
