# AUDIT BIBLIO KILO — Mineração bibliográfica: Markov blanket / FEP / IIT para medir arquiteturas inteiras

## Missão

Minerar as bibliografias locais do OmniWorker à procura de literatura que
fundamente (ou critique) usar um Markov blanket como medida de informação
integrada de uma ARQUITETURA DE SOFTWARE inteira (não de uma mente/paciente).
Entregar um relatório com referências concretas (arquivo + trecho) e
extração de métodos aplicáveis.

## Fontes (TODAS locais — não use a web)

1. `/content/neuron_2018_corpus.jsonl` — 959 artigos do Neuron 2018
   (JSONL: campos `text`, metadados). Minerar com python/jq.
2. `/content/omni_worker/staging/neuro_nano_01_12_txt/` — 394 artigos em
   .txt (neurociência computacional, IIT, FEP, controle) +
   `manifest_all.json` (índice). Inclui teses e revisões.
3. `/content/acervo_vetorizado/` — acervo vetorizado:
   `acervo_manifest.sqlite` e `acervo_hypergraph.sqlite` são consultáveis
   via sqlite3 (tabelas de documentos/arestas); `acervo_index.faiss` é o
   índice vetorial (só use se souber operá-lo; o sqlite basta).
4. `/content/drive/MyDrive/neuro_system_enginnering_mathematics/` —
   47 arquivos (PDFs; alguns já têm .txt ao lado). Relevante:
   `Innovative_Uses_of_Matrices` e obras de matemática da engenharia.

## Perguntas de pesquisa

1. MARKOV BLANKET / FEP: o que a literatura diz sobre (a) particionar um
   sistema em internal/sensory/active blanket para medir informação
   integrada; (b) estimar TPM/transições a partir de dados observados
   (vs. assumir dinâmica conhecida); (c) limites de escala (nós, estados)
   para IIT/PyPhi.
2. IIT/Φ: práticas de coarse-graining de arquiteturas grandes em poucos
   elementos causais; quando Φ de um substrato abstrato deixa de medir o
   sistema real; critiques de "consciousness claims" por analogia.
3. APRENDIZADO/ADAPTAÇÃO: métodos de calibração online de parâmetros de
   modelos dinâmicos (MLE, Bayesian, EM) sobre telemetria — aplicável a
   substituir constantes de simulação por estimativas de dados reais.
4. NÓS DE ARQUITETURA: a literatura neurocognitiva sugere decomposições
   canônicas de "subsistemas" para análise de informação integrada
   (ex.: sensory/memory/executive/monitor)? Liste candidatos com
   referência.

## Método

- Use python3/sqlite3/grep nos arquivos. Comece pelo `manifest_all.json`
  e pelo jsonl para filtrar artigos relevantes (busque: "markov
  blanket", "free energy", "integrated information", "phi", "pyphi",
  "coarse-graining", "causal density", "effective connectivity",
  "telemetry", "calibration").
- Para cada achado: cite `arquivo:linha_ou_trecho` + 1-2 frases do que o
  texto sustenta. NÃO invente referências — só cite o que leu.
- Classifique cada extração: [DADO] (verificado no texto) /
  [INTERPRETAÇÃO] (sua leitura).

## Entregável

`staging/audit_markov_blanket_20261202/KILO_BIBLIO.md`:
- Tabela de fontes consultadas (arquivo, nº de docs, método de filtro)
- Achados numerados: citação + relevância para o OmniWorker
- Síntese: 5-10 recomendações concretas para o blanket medir a
  arquitetura real (nós, TPM de dados, calibração)
- Lista do que NÃO foi encontrado (honesto)

Regras: somente leitura dos dados; escreva apenas o relatório. Sem
edições em `src/`/`tests/`.
