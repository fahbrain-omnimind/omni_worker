# Ficha Corpus — `Quad-wing-FWMAV-with-thrust-vector-yaw-s_2026_Biomimetic-Intelligence-and-Ro.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-14-46.577/Quad-wing-FWMAV-with-thrust-vector-yaw-s_2026_Biomimetic-Intelligence-and-Ro.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:21:35.902448+00:00`

### Síntese de Literatura: Quad-wing FWMAV (2026)

**1. Tema & Tese**
`[DADO]` O artigo apresenta um novo design de Micro Veículo Aéreo de Asas Batentes (FWMAV) de quatro asas que utiliza um mecanismo de manivela dupla espacial para realizar o controle de guinada (*yaw*) via vetorização de empuxo nas asas traseiras. A tese central é que a integração de controle de empuxo ativo (em vez de superfícies de arrasto) e um sistema de "sombra digital" (*digital shadow*) permite maior agilidade, manutenção de altitude em curvas e autonomia em ambientes sem GPS, superando as ineficiências energéticas de modelos tradicionais.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Mecanismo:** *Spatial dual-crank rocker mechanism* (transmissão de manivela dupla).
*   **Estratégia de Controle:** *Active thrust-vector-based yaw steering* (vetorização de empuxo nas asas traseiras).
*   **Arquitetura de Dados:** *Digital shadow system* para telemetria em tempo real e feedback autônomo.
*   **Modelos de Teste:** `QF-Base` (base), `QF-L` (endurance/autonomia) e `QF-DS` (digital shadow).
*   **Métrica de Desempenho:** Autonomia de voo de até **16 min 13 s** com carga útil (*payload*).
*   **Estabilidade:** Configuração de asa diedra para estabilidade aerodinâmica.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Homeostase (host != gpu_state):** O sistema de *digital shadow* atua como um mecanismo de monitoramento de estado que permite ao agente (veículo) manter a estabilidade operacional mesmo quando o ambiente (host/GPS-denied) é incerto, tentando reduzir o desvio entre o estado físico e o modelo de controle.
*   **Metaestabilidade:** A transição entre modos de voo (hover vs. forward flight) e a compensação de guinada via empuxo sugerem um sistema que opera em pontos de equilíbrio dinâmicos, evitando a instabilidade inerente de modelos *tailless* (sem cauda).
*   **Kernel.self_review:** A integração de sensores para feedback autônomo e o uso de um modelo digital para validar a trajetória em tempo real assemelham-se a um processo de auto-monitoramento de integridade de estado para garantir a execução de tarefas em ambientes complexos.
