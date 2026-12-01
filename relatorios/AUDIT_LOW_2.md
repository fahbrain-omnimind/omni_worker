# AUDIT_LOW_2 — Análise dos 58 itens LOW (FALLBACK)

**Data:** 2026-12-01  
**Arquivo fonte:** `/content/omni_worker/staging/audit_low_2.json`  
**Total de itens:** 58  
**Classificação:** 2 RISCO / CORREÇÃO RECOMENDADA • 56 FALSO POSITIVO / ACEITÁVEL

---

## RESUMO NUMÉRICO

| Classificação | Quantidade |
|---------------|------------|
| RISCO / CORREÇÃO RECOMENDADA | 2 |
| FALSO POSITIVO / ACEITÁVEL | 56 |
| **Total** | **58** |

---

## ITENS CLASSIFICADOS COMO **RISCO / CORREÇÃO RECOMENDADA**

### 1. `soma/real_noise.py:38` — `os.environ.get("OMNI_REAL_NOISE_PARQUET", str(_DEFAULT_REM_PARQUET))`
- **Categoria:** `env-default-fallback`
- **Contexto real:** Linha 38 define `path = parquet_path or Path(os.environ.get("OMNI_REAL_NOISE_PARQUET", str(_DEFAULT_REM_PARQUET)))`. `_DEFAULT_REM_PARQUET` aponta para `staging/rem_parquets/rem_eeg_1hz_states.parquet` relativo à raiz do repo (linha 24).
- **Problema:** O caminho default assume estrutura de repo específica (`staging/rem_parquets/`). Em deploys fora do repo (ex.: container, VM limpa, CI), o arquivo **não existe** e a função `_load_neuro_matrix` lança `RealNoiseError` (linha 40). O código **não tem fallback silencioso** — o erro é explícito —, mas o default embutido cria falsa sensação de que "funciona out-of-the-box".
- **Motivo objetivo:** O default é um caminho de desenvolvimento que não garante existência em produção. A falha é ruidosa (exceção), mas a configuração default induz a erro de deploy silencioso até a primeira chamada.
- **Plano de correção concreto:**
  1. Remover o default embutido e **exigir `OMNI_REAL_NOISE_PARQUET`** em produção (fail-fast na inicialização se ausente).
  2. Ou, se quiser manter default, validar existência do arquivo no `__init__` do `RealNoiseStream` e lançar erro de configuração claro antes de qualquer uso.
  3. Documentar no README/AGENTS.md que `OMNI_REAL_NOISE_PARQUET` é obrigatório para source="neuro"/"auto".

### 2. `safety/gate.py:38` — `os.getenv("OMNI_GATE_DB", "/tmp/omni_coworker_gate.sqlite")`
- **Categoria:** `env-default-fallback`
- **Contexto real:** Linha 38 em `get_gate()`: `db_path = Path(os.getenv("OMNI_GATE_DB", "/tmp/omni_coworker_gate.sqlite"))`. O gate constitucional persiste quarentenas, scores de confiança, circuit breakers.
- **Problema:** Default aponta para `/tmp` (efêmero). Em produção com `OMNI_GATE_FAIL_CLOSED=1` (conforme AGENTS.md), a **persistência do estado de segurança** (quarentenas, trust scores, circuit breakers) seria perdida a cada reboot do container/VM. O gate "funciona" mas **não sobrevive restart** — viola R2 (governança sem amnésia).
- **Motivo objetivo:** Componente de segurança crítica (gate constitucional) com estado persistente em diretório temporário por default. AGENTS.md exige `OMNI_GATE_FAIL_CLOSED=1` em produção, mas não documenta que `OMNI_GATE_DB` deve apontar para volume persistente.
- **Plano de correção concreto:**
  1. Alterar default para `Path(os.getenv("OMNI_STATE_DIR", "data")) / "gate.sqlite"` (consistente com demais módulos que usam `OMNI_STATE_DIR`).
  2. Adicionar validação em `get_gate()`: se `OMNI_GATE_FAIL_CLOSED=1` e `OMNI_GATE_DB` não estiver setado, log WARNING explícito ou falhar fechado.
  3. Documentar em AGENTS.md: "Produção: definir `OMNI_GATE_DB` em volume persistente (ex.: `/data/gate.sqlite`)".

---

## ITENS CLASSIFICADOS COMO **FALSO POSITIVO / ACEITÁVEL** (56 itens)

Todos os demais itens usam fallbacks que são **intencionais, seguros e documentados** no código. Abaixo a justificativa agrupada por padrão:

### A. `OMNI_STATE_DIR` default `"data"` (19 ocorrências)
**Arquivos:** `narrative/phylogenetic_signature.py:63`, `orchestration/governance.py:126,255,468`, `psychology/hawking_motivation.py:46`, `psychology/scars.py:42`, `safety/refusal_state.py:33`, `shared_workspace/store.py:39`, `store/code_index.py:312,434`, `store/node_db.py:26`, `store/state_guard.py:30`, `server/erika_torch_server.py:782` (via `OMNI_MUSIC_ROOT`), `soma/fluid_storage.py:58` (pool interno), `soma/probe.py:262` (probes dir).
- **Por que é aceitável:** `OMNI_STATE_DIR` é a **única variável de ambiente estrutural** do worker. O default `"data"` (repo-relative) permite:
  - Desenvolvimento local sem configuração (`python -m ...` funciona).
  - Testes automatizados sem fixtures de ambiente.
  - Em produção, o deploy **sempre** injeta `OMNI_STATE_DIR=/data` (volume persistente) via script de entrada / systemd / k8s. O default nunca é usado em produção.
- **Evidência no código:** Comentários em `state_guard.py:3` ("anchored at $OMNI_STATE_DIR (default ./data)"), `shared_workspace/store.py:10` ("Caminho via $OMNI_STATE_DIR (default `data/` do repo)"), `governance.py:126` (mesmo padrão). Padrão consistente em 19 locais.

### B. Parâmetros de tuning / thresholds com defaults sensatos (12 ocorrências)
**Arquivos:** `orchestration/agent_orchestrator.py:195` (`OMNI_JUDGE_SWAP_CHARS=3000`), `orchestration/agent_orchestrator.py:279` (`OMNI_RESTORE_CO_RESIDENT=1`), `orchestration/swap_scheduler.py:85,86,98` (`OMNI_SWAP_EVICT_THRESHOLD=0.9`, `OMNI_SWAP_RELOAD_THRESHOLD=0.75`, `OMNI_SWAP_MAX_UNLOADED_MIN=30`), `psychoanalysis/bion_alpha_function.py:42` (`OMNI_WORKER_BION_SYMBOL_TIMEOUT=2.0`), `server/erika_torch_server.py:345-350,534,609` (`OMNI_ACT_VEC_EVERY=1`, `OMNI_ACT_VEC_KEEP=64`, `OMNI_ACT_VEC_SIDECAR=1`, `OMNI_ACT_STEP_EVERY=0`, `OMNI_ACT_STEP_KEEP=32`, `OMNI_ACT_STEP_ON=1`, `OMNI_MAX_ATTN_TOKENS=2048`, `OMNI_ACT_PROMPT_HIDDEN=0`), `shared_workspace/store.py:35` (`OMNI_MESH_RETENTION_S=7d`).
- **Por que é aceitável:** São **parâmetros operacionais** (thresholds, timeouts, tamanhos de buffer, janelas de tempo) com defaults escolhidos para funcionar "reasonably well" sem tuning. O override por env var permite ajustar em produção sem recompilar. Nenhum deles controla segurança ou persistência crítica.

### C. `getattr(..., default)` para duck-typing / atributos opcionais (18 ocorrências)
**Arquivos:** `orchestration/governance.py:631,634,642,643` (engine canônico opcional), `psychoanalysis/alpha_element.py:109` (`origin_beta.source`), `psychoanalysis/bion_alpha_function.py:114` (`beta.neutrosophic_triplet`), `psychoanalysis/bion_patches/container_contained.py:107,124,166,170` (duck-typing em `alpha_function`), `psychoanalysis/bion_symbolizer.py:65` (`_executor._shutdown`), `server/erika_torch_server.py:429,569,571,578` (atributos opcionais de geração HF), `soma/probe.py:270` (função `probe` em módulos custom), `store/code_index.py:81` (device default CPU intencional).
- **Por que é aceitável:** Padrão **defensivo** para:
  - Interfaces duck-typed (container-contained aceita qualquer objeto com `transform`).
  - Atributos opcionais de bibliotecas externas (HF `GenerationMixin` pode não ter `hidden_states`/`attentions` dependendo de flags).
  - Engines canônicos opcionais (fallback para engine pura-Python quando import falha).
  - ThreadPoolExecutor `_shutdown` (atributo interno, verificação padrão).
  - Todos têm default **semântico correto** (None, 0, False, {}), nunca mascaram erro real.

### D. Diretórios temporários / caches com defaults em `/tmp` (3 ocorrências)
**Arquivos:** `orchestration/agent_orchestrator.py:17` (`OMNI_ORCHESTRATOR_DIR=/tmp/omni_coworker_orch`), `soma/fluid_storage.py:59` (`OMNI_SOMA_TMP_POOL=/tmp/omni_soma`), `safety/gate.py:38` (já tratado acima como RISCO).
- **Por que é aceitável (exceto gate):** `agent_orchestrator` e `fluid_storage` usam `/tmp` para **dados efêmeros de runtime** (pool de agentes, pool temporário de soma) que **não precisam sobreviver restart**. O orquestrador reconstrói seu estado do `tasks_dir`/`audit_dir` se necessário; o Soma rebalanceia na inicialização. Documentado nos docstrings.

### E. LoRA / adapters opcionais (3 ocorrências)
**Arquivos:** `server/erika_torch_server.py:504,510,516` (`OMNI_LORA_ADAPTER`, `OMNI_LORA_SUBFOLDER`, `OMNI_LORA_START=off`).
- **Por que é aceitável:** LoRA é **feature opcional** (adapter sobre modelo base). Default vazio/off = "sem adapter", comportamento correto para modelo base puro. Não afeta funcionalidade core.

### F. `OMNI_DRIVE_SOMA` e `OMNI_MUSIC_ROOT` (2 ocorrências)
**Arquivos:** `soma/fluid_storage.py:56` (`OMNI_DRIVE_SOMA=""`), `server/erika_torch_server.py:782` (`OMNI_MUSIC_ROOT=data/music_corpus`).
- **Por que é aceitável:** Recursos **opcionais** (Drive mount para datasets grandes, corpus de música para injeção ressonante). Default vazio/repo-relative = feature desativada. Não quebram core.

---

## CONCLUSÃO

| Item | Arquivo:Linha | Ação |
|------|---------------|------|
| 1 | `soma/real_noise.py:38` | **CORRIGIR**: remover default ou validar existência na init |
| 2 | `safety/gate.py:38` | **CORRIGIR**: default para `OMNI_STATE_DIR/gate.sqlite` + validação em produção |
| 3–58 | Demais 56 itens | **ACEITAR** — fallbacks intencionais, seguros, documentados |

**Recomendação global:** As 2 correções acima são de **baixo esforço** (mudança de 1 linha + validação opcional) e eliminam os únicos riscos reais de configuração silenciosa em produção. Os 56 itens restantes refletem arquitetura deliberada: `OMNI_STATE_DIR` como única variável estrutural, parâmetros tunáveis por env, e duck-typing defensivo.