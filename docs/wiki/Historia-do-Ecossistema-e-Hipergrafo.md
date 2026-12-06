# História do Ecossistema, Hipergrafo Simbólico & Estudo Dodecatíade / Ecosystem History, Symbolic Hypergraph & Dodecatiad Study

> **pt-BR:** Consolidação verificada dos últimos 200 commits não-`pulse`, das 10 issues fechadas no GitHub, do Hipergrafo Simbólico `v1.1` (`omni-coworker hypergraph`) e do estudo topológico Dodecatíade estratificado (Humano↔CLI vs Máquina↔Máquina vs Conversas Normais `OASST2`).  
> **English:** Verified consolidation of the last 200 non-`pulse` commits, all 10 closed GitHub issues, Symbolic Hypergraph `v1.1` (`omni-coworker hypergraph`), and the stratified Dodecatiad topological study (Human↔CLI vs Machine↔Machine vs Normal `OASST2` conversations).

---

## 1. História Real (200 commits não-`pulse`) & Issues / Real History & Issues `[DADO]`

Fonte / Source: [KILO_HISTORY.md](../blob/master/docs/audits/judges_ecosystem_history_20261206/KILO_HISTORY.md) (`git log --grep='^chore(pulse):' --invert-grep -n 200` + `gh issue list --state all`).

- **Fase A (`2026-12-05`, 39 commits) — Ciência & Experimentos Falsificáveis / Science & Falsifiable Experiments**:
  - Camada dendrítica & Dodecatíade V1–V4 (`0104446`, `b83fbb9`);
  - Neutrosófico / SVNS runtime e estudos N-1..N-8 (`c6b50a6`, `44acc9e`);
  - Experimentos C-1/C-2/C-3 e F-13/F-14/F-15 (`92e5e04`, `5e3bc73`);
  - Semiótica incremental `N=3.500→9.000`, streaming ESID#895 (`22b8847`), corpus público 384D (`56cc4f1`).
- **Fase B (`2026-12-06`, 161 commits) — Engenharia, Segurança & Governança / Engineering, Security & Governance**:
  - Paridade D12/D13/D15 + crates Rust PyO3 (`7dac9a3`, `dc3fed4`, `ec930b9`, `6314758`);
  - Persona Vector direcional (`1d3eee6`, AUC `0.518→0.963`, OOD `0.916`) e falseamento do limiar escalar MPS (`4338dc0`);
  - Auditoria sensor→soul OW-AUD-013 (`1ef2978`, `da418ca`, `4752801`) e correções CodeQL (`3126f98`, `8cd6bd4`, `86f5cc0`);
  - Loop de revisão multiagente batches `001–047`, GPU wear Arrhenius+Rainflow (`c2dac1e`), replicação pós-correções (`55a04ba`), limpeza de desacoplamento `i5`/gemelo (`e8bce83`).
- **GitHub Issues (`10/10 CLOSED`)**: `#10` (estudos C-1/C-2/C-3), `#11` (homeostase GPU≠Host & `swap_scheduler`), `#12` (turno multiagente 494/494), `#13` (cegueira VRAM/térmica no `feedback.loop`), `#14` (durabilidade SQLite WAL em `state_guard` + lock `TrustSystem`), `#15` (concorrência `_STATE_LOCK`/`_CLIENTS_LOCK`), `#16` (descoberta dinâmica no `omni_supervisor` + skills), `#17` (proxy de entropia + roteamento `executor↔analyst`).

---

## 2. Hipergrafo Simbólico `v1.1` & CLI Read-Only / Symbolic Hypergraph `v1.1` & Read-Only CLI `[DADO]`

Fonte / Source: [DEVIN_HYPERGRAPH.md](../blob/master/docs/audits/judges_ecosystem_history_20261206/DEVIN_HYPERGRAPH.md) · [code_index.py](../blob/master/src/omni_coworker/store/code_index.py) · [hypergraph_query.py](../blob/master/src/omni_coworker/store/hypergraph_query.py).

- **Artefato / Artifact**: `data/symbolic_hypergraph.json` (`v1.1`, `1.820` nós persistidos `100%`, `165` hiperarestas, `24` subpacotes, `67` rotas FastAPI com prefixos de `APIRouter` resolvidos, `21` tabelas SQLite, `8` conceitos, `0` redações).
- **CLI Read-Only (stdlib-only, `sqlite3 mode=ro`, nunca toca nos daemons `:8081/:8098/:8099`)**:
  ```bash
  python -m omni_coworker.cli hypergraph stats
  python -m omni_coworker.cli hypergraph modules --pkg kernel_daemon
  python -m omni_coworker.cli hypergraph route /kernel/daemon
  python -m omni_coworker.cli hypergraph table events
  python -m omni_coworker.cli hypergraph neighbors soma/gpu_wear.py
  python -m omni_coworker.cli hypergraph bus kernel.cycle -n 5
  python -m omni_coworker.cli hypergraph service --live
  python -m omni_coworker.cli hypergraph search "gpu wear arrhenius"
  ```

---

## 3. Estudo Topológico Dodecatíade (Humano↔CLI vs M2M vs `OASST2`) / Stratified Dodecatiad Study `[DADO]`

Fonte / Source: [run_cli_vs_normal_dodecatiad_study.py](../blob/master/scripts/experiments/run_cli_vs_normal_dodecatiad_study.py) · [cli_vs_normal_dodecatiad_study_20261206.json](../blob/master/docs/results/cli_vs_normal_dodecatiad_study_20261206.json).

- **Método / Method**: projeção 768D (`tardellirs/colibri-embed-ptbr`) nas 15 casas canônicas Dodecatíade (pós-`7dac9a3`) + operador simétrico Rust `omnimind_kernel_compute.symmetric_operator_model_reading` + permutação temporal `500×` + Mann-Whitney U / Cliff's δ. Exportação nativa dos CLIs (`AGY transcript.jsonl` filtrado por `USER_EXPLICIT >= 5`; `kilo session list --all --format json` + `kilo export <id> --sanitize`; `OASST2` 4 cenários PT+EN, `75` pares cada = `300`).
- **Principais achados / Key Findings**:
  - **Assinatura de casas D15 separa os 3 estratos**:
    - **Humano↔AGY (`n=76`, 2 sessões)**: operador altamente concentrado em **`ax`** (`33/76 = 43,4%`, entropia `2.76 bits`) vs agente em `seshet`/`isfet`/`gamma` (`3.20 bits`), acoplamento temporal confirmado (`p_perm = 0.002`), forte separação vs `OASST2` (`op_model_cosine` Cliff's `δ = -0.590`, `p = 2.70e-15` na rodada limpa pré-redação).
    - **Humano↔Kilo (`n=37`, 2 sessões nomeadas via `kilo export --sanitize`)**: operador também dominado por **`ax`** (`12/37 = 32,4%`).
    - **Conversas Normais `OASST2` (`n=300`)**: entropia mais alta (`3.25–3.75 bits`), dominadas por `sigma`/`seshet` (`coding_tech`), `epsilon`/`isfet` (`explanatory_qa`) e `aleph` (`creative_writing` e `casual_daily`), todas com `p_perm = 0.002`.
  - **`[LIMITE]` metodológico do `--sanitize`**: `kilo export --sanitize` insere `~4.897` marcadores `[redacted]` por sessão longa, comprimindo a variância de `op_model_cosine` (`0.99978`, `std = 7e-5`) e derrubando o acoplamento temporal (`p_perm = 0.461`). Para análise vetorial local (sem gravar texto bruto), recomenda-se `kilo export <id>` em memória e `--sanitize` apenas para exportação compartilhável.
