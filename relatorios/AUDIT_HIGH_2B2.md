# Auditoria HIGH — 24 itens (somente-leitura)

**Resumo numérico**
- Total: 24
- BUG REAL: 0
- ACEITÁVEL: 24
- Por regra: unlogged-broad-except=10, fallback-return-in-except=9, silent-except=5

---

| Arquivo:Linha | Regra | Classificação | Motivo | Plano |
|---|---|---|---|---|
| src/omni_coworker/soma/probe.py:123 | unlogged-broad-except | ACEITÁVEL | Fallback gracioso em `_virt_probe()`: se leitura de `/proc/1/cgroup` falhar, usa `/.dockerenv` como alternativa. Telemetria opcional — não quebra fluxo principal. | Nenhum — padrão defensivo intencional para telemetria best-effort. |
| src/omni_coworker/soma/probe.py:176 | silent-except | ACEITÁVEL | `except OSError:` em `_psi_probe()` ignora arquivos `/proc/pressure/*` ausentes (kernel pode esconder). `continue` trata corretamente — exceção específica e esperada. | Nenhum — tratamento correto de recurso opcional do kernel. |
| src/omni_coworker/soma/probe.py:203 | fallback-return-in-except | ACEITÁVEL | `_disk_probe()` retorna `None` se `psutil` ou disco falhar. Função de telemetria opcional — falha não propaga, apenas omite bloco `disk`. | Nenhum — degradação graciosa documentada no docstring. |
| src/omni_coworker/soma/probe.py:221 | fallback-return-in-except | ACEITÁVEL | `_net_probe()` wrapper externo retorna `None` em qualquer erro. Telemetria de rede é opcional; falha não afeta sonda principal. | Nenhum — consistente com padrão do módulo. |
| src/omni_coworker/soma/probe.py:234 | silent-except | ACEITÁVEL | `except (psutil.NoSuchProcess, psutil.AccessDenied):` em `_proc_probe()` — exceções **específicas** esperadas ao iterar processos. `continue` pula processo inacessível. | Nenhum — boas práticas: except específico, não broad. |
| src/omni_coworker/soma/probe.py:242 | fallback-return-in-except | ACEITÁVEL | Wrapper externo de `_proc_probe()` retorna `None` se `psutil` falhar totalmente. Telemetria opcional. | Nenhum — padrão do módulo. |
| src/omni_coworker/soma/probe.py:285 | unlogged-broad-except | ACEITÁVEL | `_custom_probes()` isola falhas de sondas do usuário: `out[name] = {"error": str(e)[:120]}`. Erro vira dado, não crash. | Nenhum — isolamento de código de terceiros por design. |
| src/omni_coworker/soma/probe.py:357 | fallback-return-in-except | ACEITÁVEL | `soma_context_line()` retorna `None` se `probe()` falhar. Linha de contexto para LLM — opcional, não crítica. | Nenhum — degradação graciosa. |
| src/omni_coworker/soma/probe.py:375 | fallback-return-in-except | ACEITÁVEL | `probe_recorded()`: se persistência SQLite falhar, retorna sonda com `recorded=False`. Dado principal preservado. | Nenhum — persistência é secundária; contrato explícito no docstring. |
| src/omni_coworker/soma/probe.py:400 | unlogged-broad-except | ACEITÁVEL | `probe_with_brain()`: integração com brain server é opcional (`pass` silencia falha). Sonda base sempre retorna. | Nenhum — enhancement opcional. |
| src/omni_coworker/soma/somatic_store.py:148 | unlogged-broad-except | ACEITÁVEL | `recent()`: se `json.loads(extra_json)` falhar (dado corrompido), usa string bruta. Não quebra leitura histórica. | Nenhum — fallback seguro para dado já persistido. |
| src/omni_coworker/soul/api.py:35 | unlogged-broad-except | ACEITÁVEL | `_compute_state()`: se `soma.probe()` falhar, `soma={}`. Endpoint `/soul/state` continua respondendo com fallback de CPU/RAM. | Nenhum — API read-only deve ser resiliente. |
| src/omni_coworker/soul/api.py:45 | unlogged-broad-except | ACEITÁVEL | `_compute_state()`: se `derive_affect_from_brain()` falhar, `affect={}`. Fallback para heurística RAM/CPU/load. | Nenhum — degradação graciosa documentada no código. |
| src/omni_coworker/store/audit_adapter.py:27 | unlogged-broad-except | ACEITÁVEL | `audit_append()`: cadeia de fallback **por design** — canonical → witness → erro explícito. `canonical_err` propagado no retorno. | Nenhum — arquitetura de fallback intencional e auditável. |
| src/omni_coworker/store/audit_adapter.py:35 | fallback-return-in-except | ACEITÁVEL | Segundo nível do fallback (witness): se falhar, retorna `{"source": None, "appended": False, "reason": ..., "canonical_error": ...}`. Erro exposto ao chamador. | Nenhum — fallback chain completa com diagnóstico. |
| src/omni_coworker/store/audit_adapter.py:53 | fallback-return-in-except | ACEITÁVEL | `audit_verify()`: mesmo padrão — canonical → witness → erro estruturado. Falha não é silenciosa; retorna `valid: False`. | Nenhum — consistente com `audit_append`. |
| src/omni_coworker/store/code_index.py:94 | unlogged-broad-except | ACEITÁVEL | `_chunk_file()`: `ast.parse` falha → retorna `[]` (arquivo ignorado no index). Indexação best-effort; arquivo com sintaxe inválida não quebra build. | Nenhum — robustez de indexador. |
| src/omni_coworker/store/code_index.py:149 | unlogged-broad-except | ACEITÁVEL | `build_index()`: cache incremental corrompido → `cached_vecs.clear()` e rebuild completo. Cache é otimização opcional. | Nenhum — auto-recovery de cache. |
| src/omni_coworker/store/code_index.py:238 | unlogged-broad-except | ACEITÁVEL | `_load()`: falha ao ler índice faiss → fallback para `embeddings.npy` (numpy). Se ambos falham, retorna `False` (caller degrada para resultados vazios). | Nenhum — fallback em camadas documentado no docstring. |
| src/omni_coworker/store/code_index.py:440 | unlogged-broad-except | ACEITÁVEL | `search_hypergraph()`: JSON corrompido → `[]`. Busca simbólica opcional; falha não propaga. | Nenhum — degradação graciosa. |
| src/omni_coworker/store/evaporation.py:43 | unlogged-broad-except | ACEITÁVEL | `_to_epoch()`: parse de timestamp falha → `time.time()` (agora). Função pura de score de decaimento; default conservador evita divisão por zero. | Nenhum — default defensivo em função matemática. |
| src/omni_coworker/store/node_db.py:244 | unlogged-broad-except | ACEITÁVEL | `get_quarantine_records()`: `json.loads(evidence_json)` falha → `ev = {}`. Evidência corrompida não quebra listagem de quarentenas. | Nenhum — leitura resiliente de dado histórico. |
| src/omni_coworker/store/state_guard.py:128 | unlogged-broad-except | ACEITÁVEL | `snapshot()`: verifica se head da cadeia de snapshots é legível antes de podar. Se falhar, `head_ok=False` → **pausa poda** (segurança: nunca apaga última cópia válida). | Nenhum — fail-safe explícito no comentário. |
| src/omni_coworker/store/state_guard.py:173 | fallback-return-in-except | ACEITÁVEL | `restore()`: `manifest.json` ausente/inválido → retorna `{"restored": False, "reason": "manifest_missing", ...}`. Fail-closed com diagnóstico. | Nenhum — contrato fail-closed documentado. |
| src/omni_coworker/store/state_guard.py:206 | unlogged-broad-except | ACEITÁVEL | `restore()`: catch-all externo retorna `{"restored": False, "reason": str(e), ...}`. Qualquer erro inesperado vira resposta estruturada, não exception. | Nenhum — API robusta para operação crítica. |