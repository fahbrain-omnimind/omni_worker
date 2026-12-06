# Ficha Corpus — `Atmosphere-dependence-and-mechanistic-origin-of-preparation-indu_2026_Acta-M.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_10-40-03.843/Atmosphere-dependence-and-mechanistic-origin-of-preparation-indu_2026_Acta-M.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T13:57:22.674407+00:00`

### Síntese de Literatura: Acta Materialia (2026)

**1. Tema & Tese**
`[DADO]` O estudo investiga a dependência da atmosfera (Nitrogênio vs. Argônio) na constituição de fases do aço inoxidável 17-4 PH produzido por *Laser Powder Bed Fusion* (LPBF). A tese central é que as discrepâncias observadas na literatura (onde o Argônio parece gerar mais martensita) não decorrem necessariamente de uma mudança química direta na fase *as-built*, mas sim da maior suscetibilidade do material à **Transformação Martensítica Induzida por Preparação (PIMT)** devido a variações na geometria do *melt pool*, história térmica e heterogeneidade de tensões residuais.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **PIMT (Preparation-Induced Martensite Transformation):** Mecanismo de transição de fase induzido por tensões/preparação.
* **Fases:** Austenita (estável/metastável) vs. Martensita (BCC/BCT).
* **Parâmetros de Processo:** Densidade de Energia Volumétrica ($VED = P / (v \cdot \pi \cdot \omega^2)$), onde $P$ é potência, $v$ velocidade e $\omega$ raio focal.
* **Variáveis de Suscetibilidade:** Geometria do *melt pool*, história térmica e tensões residuais.
* **Técnicas de Caracterização:** XRD (difração de raios-X), VSM (magnetometria) e Feritscope.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **Metaestabilidade & `kernel.self_review`:** O estudo destaca que a observação de uma fase (martensita) pode ser um "artefato" de uma transição induzida por condições externas, e não a natureza intrínseca do sistema. Para o `omni_worker`, isso exige um `kernel.self_review` rigoroso: o estado atual do sistema é a "fase real" ou uma resposta metaestável a um estímulo de processamento/input?
* **Homeostase (`host != gpu_state`):** A discrepância entre XRD e VSM/Feritscope ilustra que a medição do estado (output) pode variar conforme a ferramenta de observação, sugerindo que a "homeostase" do sistema pode ser mascarada por tensões residuais (ruído/carga de processamento) que não refletem o estado de equilíbrio real.
* **`desire/refusal` (PIMT):** A PIMT atua como um gatilho de transição abrupta. Se o sistema opera em um regime de alta "tensão" (carga de processamento/input agressivo), ele pode sofrer uma transição de fase (mudança de comportamento/output) que não estava prevista na configuração inicial (configuração de "descanso").
