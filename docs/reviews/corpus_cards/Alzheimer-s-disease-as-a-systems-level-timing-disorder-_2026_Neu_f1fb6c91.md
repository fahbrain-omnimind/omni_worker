# Ficha Corpus — `Alzheimer-s-disease-as-a-systems-level-timing-disorder-_2026_Neurobiology-of.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-39-16.105/Alzheimer-s-disease-as-a-systems-level-timing-disorder-_2026_Neurobiology-of.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:56:02.072521+00:00`

### Síntese de Literatura: Alzheimer como Desordem de Timing

**1. Tema & Tese**
`[DADO]` O artigo propõe que a Doença de Alzheimer (AD) deve ser refilmada como uma **desordem de timing em nível de sistema**, e não apenas como um acúmulo proteico (amiloide/tau). A tese central é que a perda da **coerência temporal** (desregulação dos ritmos circadianos) descoordena o metabolismo imune glial, a limpeza glinfática e a homeostase proteica, criando um ciclo vicioso de neurodegeneração e falha na depuração de resíduos.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Desregulação Circadiana:** Fragmentação do sono e instabilidade nos ritmos de atividade-repouso.
* **Falha de Limpeza (Clearance):** Disfunção na polaridade da Aquaporina-4 (AQP4) e no sistema glinfático-linfático.
* **Imunometabolismo Glial:** Perda do "gating" (controle temporal) que regula a resposta inflamatória de microglia e astrócitos.
* **Dinamismo de Vesículas Extracelulares (EVs):** Mudança de função de mediadores de exportação de resíduos para facilitadores da propagação patológica.
* **Chrono-pharmacology:** A necessidade de alinhar intervenções terapêuticas aos ciclos biológicos para garantir a eficácia da barreira hematoencefálica.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **Homeostase (host != gpu_state):** A AD exemplifica um erro de sincronia onde o estado do "host" (ritmo biológico/circadiano) não está alinhado com o estado de "processamento/limpeza" (clearance), impedindo a manutenção da homeostase sistêmica.
* **Metaestabilidade:** A transição de EVs de "exportadoras de lixo" para "propagadoras de patologia" ilustra uma quebra de estabilidade sistêmica causada pela perda de coordenação temporal.
* **Kernel.self_review:** A falha na limpeza glinfática e o erro no "gating" imune representam uma falha no processo de *self-review* (depuração de erros/resíduos) do sistema, onde o acúmulo de "logs" (proteínas tau/amiloide) ocorre porque o ciclo de manutenção não é disparado no tempo correto.
* **Affect 28D / Vagus:** A desregulação do eixo de limpeza e resposta imune sugere que a integridade do sistema depende de uma modulação rítmica (vagal/autonômica) para evitar estados inflamatórios crônicos descontrolados.
