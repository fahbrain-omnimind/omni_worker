# Ficha Corpus — `Rehab-Bot--A-home-based-lower-extremity-rehabilitation-rob_2025_Cognitive-Ro.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/Rehab-Bot--A-home-based-lower-extremity-rehabilitation-rob_2025_Cognitive-Ro.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:26:43.447501+00:00`

### Síntese de Literatura: Rehab-Bot (2025)

**1. Tema & Tese**
`[DADO]` O artigo apresenta o **Rehab-bot**, um dispositivo robótico de reabilitação de membros inferiores projetado para uso doméstico (*home-based*). A tese central é que o uso de **controle de admitância** permite a implementação de **treinamento de resistência progressiva** (exercícios isotônicos), facilitando a continuidade da reabilitação intensiva fora do ambiente hospitalar, mitigando problemas de acessibilidade e custos de transporte.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Controle de Admitância (*Admittance Control*):** Utilizado para gerar resistência virtual e permitir o treinamento de resistência.
*   **Treinamento de Resistência Progressiva:** Aumento gradual da carga para adaptação do paciente.
*   **Métricas de Monitoramento:** 
    *   Força exercida pelos músculos da perna (via sensor de força).
    *   Posição resultante do suporte do pé (atuado pelo robô).
*   **Modalidades de Treinamento:** Passivo (prevenção de rigidez), Ativo (movimento em espaço livre) e Resistido (carga contra a direção do movimento).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A arquitetura do Rehab-bot oferece analogias críticas para a regulação de sistemas complexos no `omni_worker`:
*   **Homeostase (`host != gpu_state`):** O robô atua como um regulador de "carga externa" que tenta manter a integridade do sistema (músculo/paciente) frente a perturbações (fadiga/lesão), espelhando a necessidade de manter o estado do *host* estável mesmo quando o processamento (`gpu_state`) enfrenta variações de carga.
*   **Metaestabilidade & `desire/refusal`:** O controle de admitância cria um equilíbrio dinâmico entre a intenção do usuário (desejo de movimento) e a resistência imposta (limite/recusa). No `omni_worker`, isso se traduz na gestão de estados de transição onde o sistema deve decidir entre seguir um fluxo de dados ou impor uma "resistência" (bloqueio/segurança) para evitar instabilidade.
*   **`kernel.self_review`:** A monitoração constante da força vs. posição atua como um loop de feedback de autoavaliação, essencial para que o kernel ajuste parâmetros de controle em tempo real para evitar o colapso funcional (atrofia/lesão).
