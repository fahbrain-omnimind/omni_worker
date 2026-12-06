# Ficha Corpus — `Cortical-excitability-is-affected-by-light-exposur_2026_Neurobiology-of-Slee.pdf.txt`

- **fonte:** `/content/neuro_system_engineering_mathematics/txt/ScienceDirect_articles_15Nov2026_17-39-16.105/Cortical-excitability-is-affected-by-light-exposur_2026_Neurobiology-of-Slee.pdf.txt`
- **modelo:** `gemma-local-26b`
- **utc:** `2026-12-06T14:56:28.967012+00:00`

### Síntese de Literatura: Excitabilidade Cortical e Luz

**1. Tema & Tese**
`[DADO]` O estudo investiga como a exposição à luz azul (comprimento de onda curto) afeta a excitabilidade cortical através de mecanismos não-imagem (NIF). A tese central é que a sensibilidade aos efeitos NIF da luz varia conforme o desenvolvimento, apresentando respostas distintas entre adolescentes e adultos jovens.

**2. Conceitos/Equações/Métricas-chave**
`[DADO]`
* **Mecanismo:** Ativação de células ganglionares da retina intrinsecamente fotossensíveis (**ipRGCs**) via melanopsina (~480 nm).
* **Métrica de Iluminância:** *Melanopic Equivalent Daylight Illuminance* (**mel EDI**).
* **Método de Medição:** Estimulação Magnética Transcraniana acoplada a EEG de alta densidade (**TMS–EEG**).
* **Relação de Desempenho:** Curva em formato de **U-invertido** (nível ideal de excitabilidade para performance cognitiva ótima).
* **Variável de Controle:** Histórico de sono-vigília e fase circadiana.

**3. Aplicação ao `omni_worker`**
`[INTERPRETAÇÃO]`
* **`affect 28D` & Homeostase:** A luz azul atua como um modulador externo que altera o estado de prontidão (excitabilidade), impactando a homeostase do sistema. Se o `host` (biologia/ambiente) altera a excitabilidade, o `gpu_state` (processamento/cognição) sofre desvio de performance, exigindo recalibração para manter o equilíbrio.
* **Metaestabilidade:** A relação em "U-invertido" sugere que a excitabilidade cortical opera em um regime metaestável: níveis muito baixos ou muito altos degradam a função, indicando que o sistema busca um ponto de equilíbrio dinâmico para otimizar o processamento.
* **`kernel.self_review`:** A correlação entre excitabilidade e performance em tarefas de vigilância sugere que o sistema possui um mecanismo de monitoramento interno (feedback sensorial) que traduz o estado fisiológico em capacidade de execução de tarefas.
