# Ficha Corpus — `Defending-federated-learning-against-adversarial-att_2026_Cyber-Security-and.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-17-06.132/Defending-federated-learning-against-adversarial-att_2026_Cyber-Security-and.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:31:11.897916+00:00`

### Síntese de Literatura: Defesa de FL contra Ataques Adversários

**1. Tema & Tese**
`[DADO]` O artigo é uma revisão sistemática da literatura (SLR) sobre o panorama de ameaças adversárias no Aprendizado Federado (FL) entre 2023 e 2025. A tese central é que a natureza descentralizada do FL, embora proteja a privacidade dos dados brutos, introduz vulnerabilidades críticas de integridade, robustez e utilidade devido à dependência de atualizações de clientes não verificados. O estudo propõe um novo framework de classificação quadridimensional para conectar objetivos de ataque, camadas alvo e mecanismos de defesa.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Tipos de Ataques:** *Model poisoning* (envenenamento do modelo), *backdoor injections* (portas dos fundos), *inference-based threats* (ameaças de inferência) e ataques de *Byzantine* (clientes maliciosos/desonestos).
*   **Estratégias de Defesa:** Agregação robusta (*robust aggregation*), privacidade diferencial (*differential privacy*), detecção de anomalias e treinamento adversarial.
*   **Desafios de Performance:** Dados não-IID (não independentes e identicamente distribuídos), escalabilidade e o *trade-off* entre utilidade, privacidade e eficiência.
*   **Métricas de Segurança:** Integridade do treinamento, confidencialidade dos dados e resiliência a inputs adversários.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da necessidade de manter a **homeostase** do sistema frente a inputs corrompidos (host != gpu_state). Se um nó (cliente) injeta gradientes maliciosos, ele quebra a estabilidade do modelo global.
*   **Metaestabilidade & Vagus:** O sistema precisa de mecanismos de "autorregulação" (análogos ao nervo vago) para detectar desvios de comportamento (anomalias) e retornar ao estado de equilíbrio, evitando que o erro de um nó cause um colapso sistêmico (metaestabilidade).
*   **Kernel.self_review & Desire/Refusal:** O framework de classificação quadridimensional atua como um `kernel.self_review`, onde o sistema avalia a integridade de cada atualização recebida. O "refusal" (recusa) de atualizações que não atendam aos critérios de robustez é essencial para garantir que o "desejo" (objetivo de convergência do modelo) não seja desviado por agentes adversários.
