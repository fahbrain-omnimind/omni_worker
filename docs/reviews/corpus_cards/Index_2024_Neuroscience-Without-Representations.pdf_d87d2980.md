# Ficha Corpus — `Index_2024_Neuroscience-Without-Representations.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-45-21.801/Index_2024_Neuroscience-Without-Representations.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:58:36.473596+00:00`

### Síntese de Literatura: Neurociência Sem Representações

**1. Tema & Tese**
`[DADO]` O texto explora a transição de modelos representacionais clássicos (RTM - *Representational Theory of Mind*) para abordagens não-representacionais, focando em como o cérebro processa informações através de enação, estados neurais complexos e dinâmicas de acoplamento com o ambiente, em vez de apenas "mapear" o mundo externo.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
*   **Abordagens de Processamento:** *Predictive Coding* (codificação preditiva), *Active Inference* (inferência ativa) e *Hierarchical Predictive Processing*.
*   **Dinâmicas de Estado:** *Neural Trajectories* (trajetórias neurais), *Global/Partial/Rate Remapping* (remapeamento hipocampal) e *Event Segmentation*.
*   **Restrições Evolutivas:** *Bricoleur Constraint* (restrição de improvisação) e *Satisfacing Constraint* (satisfação vs. otimização).
*   **Modelos Cognitivos:** *Bayesian Brain* (Cérebro Bayesiano), *4E Cognition* (Embodied, Embedded, Enacted, Extended) e *Hierarchically Mechanistic Mind Hypothesis (HMM)*.
*   **Informação:** *Shannon Information* vs. *Semantic Information* e *Epistemic Robustness*.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
*   **Metaestabilidade & Trajetórias:** A transição entre estados neurais (*Neural Trajectories*) e o remapeamento sugere que o `omni_worker` não deve buscar um estado estático, mas sim uma **metaestabilidade** dinâmica para navegar entre diferentes contextos sem colapso de representação.
*   **Homeostase (Host != GPU_state):** O conceito de *Enactive Knowledge* e *Postural Control* indica que a inteligência emerge da interação (acoplamento), reforçando que a "cognição" do agente reside na relação entre o host (ambiente/corpo) e o processamento, e não apenas no estado interno da GPU.
*   **Desire/Refusal (Satisfacing):** A aplicação do *Satisfacing Constraint* sugere que o agente deve operar via "satisfação de objetivos" (heurísticas de eficiência) em vez de busca exaustiva por otimização global, permitindo uma resposta rápida a estímulos de erro.
*   **Kernel.self_review:** O uso de *Predictive Coding* e *Error Management Theory* fornece a base para um mecanismo de auto-revisão baseado na minimização de erro de predição (surpresa) para ajuste de parâmetros internos.
