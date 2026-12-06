# BRIEF — História Real do Ecossistema, Issues & Hipergrafo Simbólico de `omni_worker` (2026-12-06)

Objetivo: construir a visão histórica e estrutural completa do próprio `omni_worker` (SEM misturar bancos do `i5` como o `gemelo`):
1. Ler os últimos **200 commits não-automáticos** (`git log --grep='^chore(pulse):' --invert-grep -n 200 --format='%h %ad %s' --date=short`), agrupando em fases/marcos reais de evolução (módulos criados, refatorações, bugs críticos corrigidos, experimentos validados).
2. Mapear TODAS as issues abertas e fechadas no GitHub (`gh issue list --state all --limit 100`) — relacionando cada issue ao commit que a resolveu e aos módulos impactados.
3. Ler o hipergrafo simbólico recém-gerado em `/content/omni_worker/data/symbolic_hypergraph.json` (módulos, classes, funções, imports internos, rotas FastAPI, tabelas SQLite, daemons/serviços em `scripts/`) e construir um **Mapa Navegável do Ecossistema** (serviços ↔ subpacotes ↔ classes ↔ rotas ↔ bancos ↔ documentos).

Regras: SOMENTE LEITURA em `src/`, `scripts/`, `docs/`, `data/symbolic_hypergraph.json`. Escreva APENAS o seu relatório em `docs/audits/judges_ecosystem_history_20261206/`. Não derrube `:8081/:8098/:8099`. Cite apenas fatos verificados (`[DADO]`).
