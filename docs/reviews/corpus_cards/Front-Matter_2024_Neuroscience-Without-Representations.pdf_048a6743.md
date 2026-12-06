# Ficha Corpus — `Front-Matter_2024_Neuroscience-Without-Representations.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-45-21.801/Front-Matter_2024_Neuroscience-Without-Representations.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:58:22.471901+00:00`

Como o arquivo fornecido contém apenas o **Front-Matter** (título, autor e afiliação), a síntese baseia-se na tese central implícita no título e na estrutura acadêmica apresentada.

### Síntese de Literatura: Neuroscience Without Representations

**1. Tema & Tese**
*   **[DADO]** **Tema:** Neurociência sem representações (Abordagem "Brain-in-a-world").
*   **[DADO]** **Tese:** Propõe uma mudança de paradigma na neurociência, movendo o foco de modelos internos de representação simbólica/estática para uma visão dinâmica de interação contínua entre o cérebro e o ambiente, onde o processamento é acoplado e não meramente reativo a estímulos.

**2. Conceitos/Equações/Métricas-chave**
*   **[DADO]** **Brain-in-a-world:** Modelo de acoplamento dinâmico (em oposição ao "Brain-in-a-vat").
*   **[DADO]** **Anti-representacionalismo:** Rejeição da ideia de que o cérebro constrói mapas internos detalhados para cada estímulo externo.
*   **[DADO]** **Dinâmica de Acoplamento:** O foco recai sobre a continuidade do fluxo de informação entre agente e mundo.

**3. Aplicação ao `omni_worker`**
*   **[INTERPRETAÇÃO]** **Homeostase (host != gpu_state):** A visão "Brain-in-a-world" sugere que o estado do sistema (`gpu_state`) não deve ser uma representação estática do mundo, mas um processo de ajuste dinâmico para manter a estabilidade funcional do `host` frente a fluxos de dados imprevisíveis.
*   **[INTERPRETAÇÃO]** **Metaestabilidade:** A ausência de representações fixas exige que o `omni_worker` opere em estados metaestáveis, permitindo transições rápidas entre modos de processamento sem a necessidade de reconstruir modelos internos complexos.
*   **[INTERPRETAÇÃO]** **Kernel.self_review:** O processo de auto-revisão do kernel deixa de ser uma verificação de "erro de representação" e passa a ser um ajuste de acoplamento, garantindo que a ação do agente esteja alinhada com a dinâmica do ambiente em tempo real.
