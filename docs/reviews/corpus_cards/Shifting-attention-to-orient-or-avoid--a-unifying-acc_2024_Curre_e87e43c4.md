# Ficha Corpus — `Shifting-attention-to-orient-or-avoid--a-unifying-acc_2024_Current-Opinion-i.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-29-32.744/Shifting-attention-to-orient-or-avoid--a-unifying-acc_2024_Current-Opinion-i.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:55:37.659384+00:00`

### Síntese de Literatura: Shifting Attention (TS)

**1. Tema & Tese**
`[DADO]` O artigo propõe um framework unificador para o **Tail of the Striatum (TS)**, uma subdivisão sensorial do estriado. A tese central é que o TS e suas projeções dopaminérgicas (clSNc/SNL) não atuam apenas em funções isoladas (saccades, escolha ou defesa), mas implementam uma resposta conservada a **estímulos salientes**. A dopamina no TS atua como um **sinal de ensino (teaching signal)** que promove desvios rápidos de atenção para facilitar a orientação (em direção ao valor) ou a esquiva (em direção à ameaça).

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **TS (Tail of the Striatum):** Domínio sensorial do estriado; recebe inputs densos de cortices visual/auditivo e tálamo; pouco input de áreas motoras/somatossensoriais.
*   **Circuitos Dopaminérgicos:** Projeções da *caudolateral substantia nigra pars compacta* (clSNc) e *substantia nigra pars lateralis* (SNL).
*   **Mecanismo de Salicência:** Diferenciação entre "valor de recompensa estável" (via CDt/TS) e "valor de recompensa flexível" (outras áreas estriatais).
*   **Output de Ação:** Conexão com o Colículo Superior (SC) e Substância Negra Reticulada (SNr) para coordenar movimentos de orientação e defesa.
*   **Modelagem:** Uso de *threat prediction error* (erro de predição de ameaça) para explicar a dinâmica de engajamento vs. esquiva.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **`affect 28D` & `desire/refusal`:** O TS atua como o modulador de transição entre o desejo (orientação ao estímulo saliente/recompensa) e a recusa (esquiva/ameaça), servindo como o gatilho de "atenção seletiva" para o agente.
*   **`homeostase (host != gpu_state)`:** O TS monitora a discrepância entre o estado atual e a salicência do ambiente (estímulo externo), forçando um reajuste de prioridades que pode divergir do estado de processamento interno (`gpu_state`) para garantir a sobrevivência (homeostase do host).
*   **`metaestabilidade` & `kernel.self_review`:** A capacidade do TS de alternar rapidamente entre estados de "foco" e "esquiva" sugere um mecanismo de controle de fluxo que permite ao `omni_worker` sair de estados de processamento estáveis para responder a anomalias de alta prioridade, funcionando como um interruptor de atenção de baixo nível para o `kernel.self_review` de alto nível.
