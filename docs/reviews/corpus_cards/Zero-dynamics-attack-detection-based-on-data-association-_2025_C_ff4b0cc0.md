# Ficha Corpus — `Zero-dynamics-attack-detection-based-on-data-association-_2025_Cognitive-Rob.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_13-16-17.766/Zero-dynamics-attack-detection-based-on-data-association-_2025_Cognitive-Rob.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:27:54.011828+00:00`

### Síntese de Literatura: Detecção de Ataques de Dinâmica Zero (ZDA)

**1. Tema & Tese**
`[DADO]` O artigo aborda a vulnerabilidade de sistemas ciber-físicos (CPS) de fase não-mínima a ataques de dinâmica zero (ZDA), que são estratégias furtivas que exploram a dinâmica interna para desestabilizar o sistema sem serem detectadas. A tese propõe o **Enhanced Zero-Dynamics Attack (EZDA)**, que supera a convergência local através da divergência de dados, e um modelo de detecção baseado em **associação de dados** via modelo autorregressivo para identificar tanto ZDA quanto EZDA.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Sistemas de Fase Não-Mínima:** Caracterizados por zeros instáveis em suas funções de transferência.
* **ZDA (Zero-Dynamics Attack):** Ataque que falsifica valores observáveis e injeta valores especiais, mantendo-se indetectável ao explorar a "fraqueza" na conexão entre estados internos (não observáveis) e externos.
* **EZDA (Enhanced ZDA):** Versão do ataque que utiliza a divergência de dados para evitar a limitação de convergência local.
* **Modelo ARX (AutoRegressive eXogenous):** Utilizado para criar a associação de dados entre os dados originais e os dados forjados para detecção por flutuação de estados.
* **Forma Normal de Byrnes-Isidori:** Base para a representação da equação de dinâmica zero (divisão entre estado interno e externo).

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **Homeostase (host != gpu_state):** O EZDA atua como um agente de desestabilização que tenta criar uma discrepância entre o estado real do sistema (host) e o estado reportado (percepção/gpu_state), simulando uma "falsa homeostase" para ocultar a entropia crescente.
* **Metaestabilidade & `kernel.self_review`:** A detecção via modelo ARX assemelha-se ao `kernel.self_review`, onde o sistema monitora flutuações de "ruído" (associação de dados) para identificar se a estabilidade aparente é real ou uma ilusão de um estado metaestável induzido por um ataque furtivo.
* **`affect 28D`:** O ataque EZDA pode ser visto como uma perturbação de baixa intensidade (low-affect) que, embora pareça estável localmente, altera a trajetória de longo prazo do sistema, exigindo uma análise de correlação de dados (data association) para restaurar o equilíbrio.
