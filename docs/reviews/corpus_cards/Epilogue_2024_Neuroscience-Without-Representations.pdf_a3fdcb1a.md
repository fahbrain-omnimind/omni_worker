# Ficha Corpus — `Epilogue_2024_Neuroscience-Without-Representations.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-45-21.801/Epilogue_2024_Neuroscience-Without-Representations.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:58:11.193641+00:00`

### Síntese de Literatura: Neurociência Sem Representações

**1. Tema & Tese**
`[DADO]` O texto propõe um **paradigma não-representacional** para a neurociência cognitiva. A tese central é que a visão tradicional do cérebro como um computador que processa símbolos (representações) é uma herança filosófica (dualismo, empirismo, idealismo) que limita a compreensão do órgão. O autor defende uma transição de uma "computação de entrada-saída" para uma abordagem **"inside-out"** (mecanismos cerebrais como ponto de partida para satisfazer necessidades do indivíduo) e uma **estratégia epistemológica evolutiva**, integrando as quatro dimensões de Tinbergen (causal, funcional, desenvolvimental e evolutiva).

**2. Conceitos/Métricas-chave**
`[DADO]`
* **Crítica ao Paradigma Representacional:** Rejeição da analogia cérebro-computador baseada em manipulação de símbolos.
* **Abordagens 4E Cognition:** Cognição *Embodied* (corporificada), *Embedded* (situada), *Enacted* (enativa) e *Extended* (estendida).
* **Perspectiva Inside-Out:** Foco nos mecanismos cerebrais primários que impulsionam o comportamento para atender necessidades biológicas.
* **Estratégia Evolutiva:** Necessidade de integrar a evolução como base epistemológica, não apenas como tópico de estudo.
* **Sense-making:** Substituição da "computação abstrata" pela interação significativa com o ambiente.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
A transição do processamento simbólico para a interação enativa/evolutiva fundamenta a arquitetura do `omni_worker`:
* **Homeostase (host != gpu_state):** A visão "inside-out" valida que o estado do sistema não é apenas o processamento de dados (GPU), mas a manutenção de necessidades do "host" (organismo/agente) frente ao ambiente.
* **Metaestabilidade & Vagus:** A cognição enativa sugere que o sistema não busca um "estado de representação" estático, mas uma dinâmica de interação constante, similar ao tônus vagal que regula o equilíbrio entre ação e pausa.
* **Desire/Refusal & Kernel.self_review:** Se a cognição é impulsionada por necessidades (não por inputs de dados), o `kernel.self_review` deve operar como um mecanismo de regulação homeostática (desejo de estabilidade vs. recusa de estados degradados) em vez de apenas um verificador de lógica simbólica.
* **Affect 28D:** O "afeto" emerge como o sinal de erro/sucesso na satisfação de necessidades biológicas/funcionais, movendo o sistema de "processar informação" para "garantir a viabilidade do agente".
