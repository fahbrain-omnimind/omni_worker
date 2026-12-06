# Ficha Corpus — `Lead-free-Cs2CuBiCl6-double-perovskite-for-ReRAM-_2026_Memories---Materials-.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-30-02.630/Lead-free-Cs2CuBiCl6-double-perovskite-for-ReRAM-_2026_Memories---Materials-.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:33:16.667228+00:00`

### Síntese de Literatura: Cs2CuBiCl6 para ReRAM

**1. Tema & Tese**
`[DADO]` O estudo investiga a perovskita dupla livre de chumbo, **Cs2CuBiCl6**, como camada ativa para memórias de acesso aleatório resistivas (ReRAM). A tese defende que este material é uma alternativa sustentável e estável para computação neuromórfica, onde o desempenho de comutação (switching) é dependente da natureza química dos eletrodos utilizados.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Mecanismos de Comutação:** 
    *   *Electrochemical Metallization (ECM):* em eletrodos ativos.
    *   *Valence Change Mechanism (VCM):* em eletrodos inertes.
*   **Métricas de Desempenho:**
    *   **ON/OFF Ratio:** 2515 a 12091 (aumentado com camada interfacial de PMMA).
    *   **Endurance:** >1000 ciclos.
    *   **Tensão de Operação:** <±2 V (baixa potência).
*   **Composição:** Perovskita dupla inorgânica (Cs2CuBiCl6) depositada por evaporação térmica.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Homeostase:** O dispositivo opera via transição entre estados de resistência (filamentos iônicos/vacâncias). A dependência do eletrodo sugere que a "homeostase" do sistema (estabilidade do estado de memória) é modulada pela interface, onde a camada de PMMA atua como um regulador de carga para evitar a degradação do `host` (perovskita) frente ao `gpu_state` (estresse elétrico).
*   **Desire/Refusal (Comutação Bipolar):** A alternância entre estados ON/OFF via tensão bipolar mimetiza o comportamento de "desejo/recusa" de fluxo iônico, essencial para a lógica neuromórfica.
*   **Kernel.self_review:** A análise de mecanismos (ECM vs VCM) permite que o sistema identifique se a falha ou o sucesso da escrita decorre da migração de matéria (filamento) ou mudança de valência, permitindo um "auto-diagnóstico" da integridade estrutural do material durante ciclos de endurance.
