# AUDIT BIBLIO HERMES — Mineração: matemática da engenharia + acervo vetorizado p/ Markov blanket do OmniWorker

## Missão

Segunda frente bibliográfica (paralela à do KILO): minerar o acervo de
matemática da engenharia e o acervo vetorizado do OmniWorker por
literatura aplicável a medir informação integrada de uma arquitetura de
software via Markov blanket / matrizes / IIT. Relatório com citações
verificáveis.

## Fontes (TODAS locais)

1. `/content/drive/MyDrive/neuro_system_enginnering_mathematics/` —
   ~47 arquivos. Prioridade: `Innovative_Uses_of_Matrices` (txt/pdf ao
   lado), `advanced-engineering-mathematics_by-erwin-kreyszig`, PDFs de
   artigos (1-s2.0-*, 25_Model_free_adaptive_control.pdf,
   Acoplamentoefaticomodelo_Cunha_2021.pdf — este último é diretamente
   sobre modelo de Free Energy!). Extraia texto com `pdftotext` se
   disponível, ou leia os .txt existentes.
2. `/content/acervo_vetorizado/acervo_manifest.sqlite` e
   `acervo_hypergraph.sqlite` — consulte schemas (`sqlite3 ... .tables`,
   `.schema`) e busque documentos por termos: markov, blanket, free
   energy, FEP, integrated information, IIT, phi, Φ, causal, entropy,
   transfer entropy, coarse-graining, network, graph, matrix.
3. `/content/acervo_vetorizado/acervo_docs_report.json` — relatório do
   acervo; leia para entender cobertura.
4. Datasets HuggingFace (só se acessíveis localmente): procure em
   `/content/omni_worker/data/hf_gemma4/` e
   `~/.cache/huggingface/` por `omnimind-neuro-nano-01-12-parquets` e
   `neuro-system-engineering-mathematics`. Se não estiverem baixados,
   NÃO tente baixar — registre como "não localizado localmente".

## Perguntas de pesquisa

1. MODELO DE FREE ENERGY: o que os textos dizem sobre Markov blankets
   como partição internal/sensory/active e sobre estimar dinâmicas de
   sistemas a partir de observação?
2. MATRIZES/GRAFOS: decomposições de arquiteturas em grafos causais;
   como escolher elementos (nós) que preservam informação integrada;
   limites de IIT em grafos esparsos.
3. TRANSFER ENTROPY / CAUSALIDADE: métodos para inferir estrutura causal
   de telemetria temporal (ex.: ciclos de ~60s de um daemon) —
   aplicável a construir o TPM do blanket a partir de
   `data/integration_loop.sqlite`.
4. ENGENHARIA: textos de "neuro-system engineering mathematics" que
   conectem matemática de redes/matrizes a sistemas de software ou
   arquiteturas computacionais.

## Método

- sqlite3 para os manifestos; grep/sed para os txts; `pdftotext` se
  houver (verifique `which pdftotext`).
- Para cada achado: `arquivo:trecho` + relevância. Classifique
  [DADO]/[INTERPRETAÇÃO]. NÃO invente citações.
- Se um PDF for grande, foque nos sumários/introduções/conclusões.

## Entregável

`staging/audit_markov_blanket_20261202/HERMES_BIBLIO.md`:
- Fontes consultadas (o que existia de fato, o que faltou)
- Achados numerados com citações
- Síntese: recomendações para o blanket medir a arquitetura real
- Lacunas honestas

Regras: somente leitura; escreva apenas o relatório. Sem edições em
`src/`/`tests/`.
