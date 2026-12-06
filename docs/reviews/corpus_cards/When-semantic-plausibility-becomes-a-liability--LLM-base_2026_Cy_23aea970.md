# Ficha Corpus — `When-semantic-plausibility-becomes-a-liability--LLM-base_2026_Cyber-Security.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-17-06.132/When-semantic-plausibility-becomes-a-liability--LLM-base_2026_Cyber-Security.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:32:45.038126+00:00`

### Síntese de Literatura: Adversarial Asymmetry in LLM Phishing

**1. Tema & Tese**
`[DADO]` O artigo aborda a vulnerabilidade de detectores baseados em LLMs contra ataques de *phishing* gerados por IA. A tese central é que a **plausibilidade semântica** (coerência textual/narrativa) torna-se uma **responsabilidade/vulnerabilidade** (*liability*), pois atacantes usam LLMs para criar superfícies de ataque altamente convincentes que enganam modelos que confiam excessivamente na fluência linguística, ignorando inconsistências técnicas subjacentes.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Assimetria Adversária:** Atacantes manipulam facilmente a semântica (baixo custo), mas enfrentam restrições para ocultar evidências de infraestrutura (alto custo).
*   **Mecanismo DEMO:** Integração de auditoria de evidências de rede com raciocínio semântico e âncoras de *Cyber Threat Intelligence* (CTI).
*   **Inconsistência Cross-layer:** Discrepância entre a camada de percepção (texto/visual) e a camada técnica (URL/DOM).
*   **Métricas de Desempenho:** F1-score de 95.97% e Recall de 99.05% em dataset real.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A pesquisa conecta-se ao `omni_worker` através da necessidade de **desacoplar a percepção da execução**:
*   **Homeostase (host != gpu_state):** O sistema deve validar se a "aparência" (output semântico/perceptual) é consistente com o "estado interno" (infraestrutura/kernel). Se a semântica é fluida mas o estado técnico é errático, há uma quebra de homeostase.
*   **Kernel.self_review:** O mecanismo DEMO atua como um processo de *self-review* que não aceita a "narrativa" (prompt/input) como verdade absoluta, exigindo auditoria de camadas profundas para evitar o viés de plausibilidade.
*   **Metaestabilidade:** O ataque busca induzir um estado de "falsa confiança" no agente; o `omni_worker` deve usar âncoras de conhecimento (CTI) para evitar o colapso em estados de decisão baseados apenas em coerência superficial.
