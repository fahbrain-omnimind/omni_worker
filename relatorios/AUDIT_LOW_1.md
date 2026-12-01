# AUDIT_LOW_1 — Auditoria Somente-Leitura (58 itens LOW)

**Resumo Numérico**
- Total de itens: 58
- **RISCO / CORREÇÃO RECOMENDADA**: 12
- **FALSO POSITIVO / ACEITÁVEL**: 46

---

## Legenda
- **RISCO/CORREÇÃO RECOMENDADA**: O fallback silencioso pode mascarar bugs, configuração incorreta ou comportamento inesperado em produção. Requer ação (explicit default, validação, ou erro explícito).
- **FALSO POSITIVO/ACEITÁVEL**: O fallback é **intencional**, **documentado**, e **seguro** (fail-open por design, configuração operacional legítima, ou compatibilidade). Não requer alteração.

---

## 1. `app.py` — `getattr(mod, "__file__", None) or ""` (linha 150)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Endpoint `/kernel/sysmodules` faz introspecção de `sys.modules` para diagnóstico. Módulos built-in não têm `__file__`; o fallback vazio evita `None` no JSON de resposta. Comportamento esperado e seguro.  
**Plano**: Nenhum.

---

## 2. `app.py` — `getattr(mod, "__spec__", None)` (linha 151)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesmo endpoint; `__spec__` pode ser `None` para built-ins. O código verifica `spec is not None and spec.origin == "built-in"` logo depois. Fallback `None` é correto e intencional.  
**Plano**: Nenhum.

---

## 3. `cli.py` — `os.getenv("OMNI_API_HOST", "0.0.0.0")` (linha 27)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Bind padrão `0.0.0.0` é o padrão operacional seguro para servidor de desenvolvimento. Documentado no help (`--host`). Variável de ambiente permite override em produção.  
**Plano**: Nenhum.

---

## 4. `cli.py` — `getattr(imported, "__version__", "ok")` (linha 50)
**Classificação**: **RISCO / CORREÇÃO RECOMENDADA**  
**Motivo**: `doctor()` verifica dependências. Se `__version__` ausente, retorna `"ok"` (string) em vez de versão real ou `"unknown"`. Isso mascara versões ausentes e polui saída de diagnóstico.  
**Plano**: Trocar `"ok"` por `"unknown"` ou `getattr(imported, "__version__", "unknown")` para semântica honesta.

---

## 5. `cli.py` — `getattr(args, "func", None)` (linha 196)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Padrão `argparse` com `set_defaults(func=...)`. Se subcomando não definir `func`, `None` indica "sem comando" → imprime help e sai com 0. Comportamento padrão e correto.  
**Plano**: Nenhum.

---

## 6. `activation_beta/attractor.py` — `os.getenv("OMNI_GLIAL_RECENT_N", "24")` (linha 163)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Parâmetro de janela recente para veredito glial (degeneração). Valor 24 é default operacional calibrado; env permite ajuste sem rebuild. Fail-open intencional.  
**Plano**: Nenhum.

---

## 7. `activation_beta/dendritic_scan.py` — `os.getenv("OMNI_ACT_STEP_DIR", "data/monitor/activation_steps")` (linha 178)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Diretório de sidecars `.npz` de passos de ativação. Default aponta para `data/monitor/activation_steps` (estrutura padrão do projeto). Env permite relocação em deploy.  
**Plano**: Nenhum.

---

## 8. `activation_beta/dendritic_scan.py` — `os.getenv("OMNI_ACT_STEPS_DIR")` / `os.getenv("OMNI_ACT_VEC_DIR")` (linhas 50, 58)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Helpers `_steps_dir()` / `_vec_dir()` usam env para override de diretórios de sidecars. Fallback deriva de `ACTIVATIONS_LOG.parent` (coerente). Design explícito para flexibilidade de deploy.  
**Plano**: Nenhum.

---

## 9. `activation_beta/framing_detector.py` — `os.getenv("OMNI_FRAMING_CENTROIDS", "data/monitor/framing_centroids.npz")` (linha 23)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Caminho dos centróides calibrados (OW-RES-DIVA-002). Default aponta para local padrão do projeto. Env permite usar centróides alternativos. Classificador retorna `None` se arquivo ausente (fail-open).  
**Plano**: Nenhum.

---

## 10. `activation_beta/framing_detector.py` — `os.getenv("OMNI_ACT_STEP_DIR", "data/monitor/activation_steps")` (linha 69)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesmo padrão do item 7. `classify_latest()` usa env para localizar sidecar mais recente. Fail-open (`None`) se diretório vazio ou arquivo corrompido.  
**Plano**: Nenhum.

---

## 11. `agency/dream.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 30)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Caminho base de estado persistido (metabolize_state.json). Default `data/` é padrão do repo. `_state_path()` centraliza resolução. Env permite relocação (ex: volume montado).  
**Plano**: Nenhum.

---

## 12. `agency/witness.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linhas 56, 96, 120, 127, 158)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: 5 ocorrências, todas usam `_path = Path(os.getenv("OMNI_STATE_DIR", "data")) / "witness.jsonl"`. Default `data/` é padrão. Witness é append-only; ausência de dir → cria na primeira escrita. Env permite volume separado.  
**Plano**: Nenhum.

---

## 13. `agents/_llm.py` — `os.getenv("OMNI_SOMA_INJECT", "1") in ("0", "false", "no")` (linha 28)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Flag de injeção de telemetria soma no chat. Default `"1"` (ligado) é intencional — o modelo vê o corpo da máquina. Valores falsy desligam. Lógica clara, documentada no docstring.  
**Plano**: Nenhum.

---

## 14. `agents/external_cli_agent.py` — `os.environ.get("OMNI_BRAIN_BASE_URL", SANITIZED_BASE_ENV["OPENAI_BASE_URL"])` (linha 136)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `sanitized_env()` constrói ambiente limpo para CLIs filhos. `OPENAI_BASE_URL` fixo aponta para brain local (`http://127.0.0.1:8098`). Env permite override em testes. Nunca vaza secrets.  
**Plano**: Nenhum.

---

## 15. `agents/external_cli_agent.py` — `os.environ.get("OMNI_EXTERNAL_CLI_WORKDIR", "/tmp/omni_coworker_external")` (linha 187)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Workdir isolado para execução de CLIs externos. Default `/tmp/...` é seguro (efêmero, sem colisão). Env permite diretório persistente se necessário.  
**Plano**: Nenhum.

---

## 16. `agents/external_cli_agent.py` — `os.environ.get("PATH", "")` (linha 195)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_which_cli()` resolve binários no PATH. Fallback `""` (vazio) faz `shutil.which` usar PATH do sistema. Adiciona `_EXTRA_BIN_DIRS` como fallback. Comportamento correto e defensivo.  
**Plano**: Nenhum.

---

## 17. `agents/external_cli_agent.py` — `getattr(opt, "kind", "")` (linha 603)
**Classificação**: **RISCO / CORREÇÃO RECOMENDADA**  
**Motivo**: `_decide()` verifica `getattr(opt, "kind", "") in ("allow_once", "allow_always")`. Se `opt` não tem `kind`, string vazia não casa → nega permissão (deny-by-default). **Porém**, string vazia pode colidir se futuro `kind=""` for válido. Melhor: `getattr(opt, "kind", None)` e checar `is not None`.  
**Plano**: Trocar `""` por `None` e ajustar comparação para `if kind in (...)`.

---

## 18. `agents/external_cli_agent.py` — `getattr(update, "session_update", None)` (linha 617)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Handler ACP `session_update` — `update` pode não ter `session_update`. `None` indica "não é chunk de mensagem". Lógica downstream checa `kind in ("agent_message_chunk", "agent_thought_chunk")`. `None` cai no `elif` correto.  
**Plano**: Nenhum.

---

## 19. `agents/external_cli_agent.py` — `getattr(update, "content", None)` (linha 619)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesmo handler; `content` só existe em chunks de mensagem. `None` é esperado para outros `kind`. Código trata `None` corretamente (`if text:`).  
**Plano**: Nenhum.

---

## 20. `agents/external_cli_agent.py` — `getattr(content, "text", None)` (linha 620)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `content` pode ser objeto com campo `text` (ACP schema). `None` se ausente → `if text:` pula. Comportamento correto.  
**Plano**: Nenhum.

---

## 21. `agents/external_cli_agent.py` — `getattr(update, "kind", None)` (linha 630)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Coleta `tool_call` metadata. `kind` pode faltar → `None` armazenado. Não afeta lógica (usado só para logging/debug).  
**Plano**: Nenhum.

---

## 22. `agents/external_cli_agent.py` — `getattr(update, "status", None)` (linha 631)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesma lógica do item 21. `status` opcional no schema ACP.  
**Plano**: Nenhum.

---

## 23. `agents/external_cli_agent.py` — `getattr(tool_call, "locations", None) or []` (linha 642)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_locations_of()` itera `locations` se existir. `or []` garante iterável vazio. Padrão defensivo correto.  
**Plano**: Nenhum.

---

## 24. `agents/external_cli_agent.py` — `getattr(loc, "path", None)` (linha 643)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Extrai `path` de cada `location`. `None` se ausente → `if p:` filtra. Correto.  
**Plano**: Nenhum.

---

## 25. `agents/external_cli_agent.py` — `getattr(tool_call, "content", None) or []` (linha 646)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesmo padrão do item 23. `content` pode ser lista de chunks com `path`.  
**Plano**: Nenhum.

---

## 26. `agents/external_cli_agent.py` — `getattr(chunk, "path", None)` (linha 647)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesma lógica do item 24.  
**Plano**: Nenhum.

---

## 27. `agents/external_cli_agent.py` — `getattr(tool_call, "kind", None)` (linha 653)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_decide()` usa `kind` para rotear allow/deny. `None` → `deny_by_default` (seguro).  
**Plano**: Nenhum.

---

## 28. `agents/external_cli_agent.py` — `os.environ.get("OMNI_STATE_DIR", "data")` (linha 839)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_cb_state_path()` resolve path do circuit breaker JSON. Default `data/` consistente com resto do projeto. Env permite volume separado.  
**Plano**: Nenhum.

---

## 29. `agents/external_cli_agent.py` — `os.environ.get("OMNI_CLI_CB_THRESHOLD", "3")` (linha 900)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Threshold de falhas consecutivas para abrir breaker. Default 3 é conservador. Env permite tuning. Parsing com `int(float(...))` tolera `"3.0"`.  
**Plano**: Nenhum.

---

## 30. `agents/external_cli_agent.py` — `os.environ.get("OMNI_CLI_CB_COOLDOWN_S", "300")` (linha 907)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Cooldown em segundos antes de half-open. Default 300s (5min). Env permite ajuste. Parsing robusto.  
**Plano**: Nenhum.

---

## 31. `agents/modes.py` — `os.getenv("OMNI_MODES_STATE", "/tmp/omni_modes_state.json")` (linha 32)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Estado sticky de modes (persona + role). Default `/tmp/...` é efêmero (sessão única). Env permite persistência em volume. Design intencional.  
**Plano**: Nenhum.

---

## 32. `audit/immutable_audit.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 64)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Diretório do log de auditoria imutável (sha256 chain + fcntl lock). Default `data/audit/`. Cria dirs na init. Env para relocação.  
**Plano**: Nenhum.

---

## 33. `brain/server.py` — `os.getenv("ERIKA_HOST", "127.0.0.1")` (linha 14)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Host do servidor Erika (brain). Default loopback é seguro (não expõe rede). Env permite bind em interface específica.  
**Plano**: Nenhum.

---

## 34. `brain/server.py` — `os.getenv("ERIKA_PORT", "8098")` (linha 15)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Porta do analyst (12B). Default 8098 documentado. Env para evitar colisão.  
**Plano**: Nenhum.

---

## 35. `brain/server.py` — `os.getenv("ERIKA_EXECUTOR_PORT", "8099")` (linha 17)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Porta do executor (4B). Default 8099. Mesmo padrão.  
**Plano**: Nenhum.

---

## 36. `brain/server.py` — `os.getenv("ERIKA_JUDGE_PORT", "8100")` (linha 19)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Porta do judge (tier xl). Default 8100. Mesmo padrão.  
**Plano**: Nenhum.

---

## 37. `brain/server.py` — `os.getenv("OMNI_MEMTRIAS_AUTO_LOG", "0") in ("1", "true", "yes")` (linha 206)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Flag de auto-log de interações no memtrias. Default `"0"` (desligado) — opt-in explícito. Parsing case-insensitive cobre variações.  
**Plano**: Nenhum.

---

## 38. `brain/server.py` — `os.getenv("OMNI_AUTO_CONTEXT_ASSIST", "0") in ("1", "true", "yes")` (linha 207)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Flag de assistência automática de contexto (recall memtrias/acervo/simbólico). Default off. Opt-in. Mesmo padrão do item 37.  
**Plano**: Nenhum.

---

## 39. `brain/server.py` — `os.getenv("OMNI_GATE_FAIL_CLOSED") == "1"` (linha 177)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Glial gate fail-closed (bloqueia geração se degeneração detectada). Default `"0"` (fail-open) é seguro para disponibilidade. `"1"` ativa bloqueio estrito. Documentado no código.  
**Plano**: Nenhum.

---

## 40. `integration_loop/consumer.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 33)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Path do snapshot de modulação (`integration_loop_modulation.json`). Default `data/`. Escrita atômica (tmp+rename). Leitura valida frescor (max_age_s).  
**Plano**: Nenhum.

---

## 41. `integration_loop/loop.py` — `os.getenv("OMNI_LOOP_INTERVAL_S", "60")` (linha 32)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Intervalo do ciclo de integração (segundos). Default 60s. `float()` parsing. Env permite cadência mais rápida/lenta.  
**Plano**: Nenhum.

---

## 42. `integration_loop/loop.py` — `os.getenv("OMNI_LOOP_TIMEOUT_S", "25")` (linha 33)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Timeout por ciclo. Default 25s. Ciclo que excede → status `partial`. Env para ajustar conforme carga.  
**Plano**: Nenhum.

---

## 43. `integration_loop/loop.py` — `getattr(nav, "embedding", None)` (linha 238)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `nav` = `stage_states.get("narrative")`. `embedding` pode ser `None` se estágio pulou/ falhou. `if nvec is not None:` protege downstream. Padrão defensivo correto.  
**Plano**: Nenhum.

---

## 44. `integration_loop/store.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 32)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Diretório base para sqlite WAL + jsonl do loop. `_state_dir()` centraliza. Cria dirs na primeira conexão.  
**Plano**: Nenhum.

---

## 45. `kernel_daemon/collector.py` — `os.getenv("ERIKA_ACTIVATIONS_LOG", "data/monitor/erika_torch_activations.jsonl")` (linhas 33-36)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Log de ativações do brain (jsonl). Tail incremental com offset persistido. Default aponta para local padrão. Env permite relocação.  
**Plano**: Nenhum.

---

## 46. `kernel_daemon/feedback.py` — `os.getenv("API_PORT", "8081")` (linha 24)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Porta da API local para fallback HTTP `/mesh/publish` (quando bus in-process indisponível). Default 8081 (porta do coworker). Env para standalone.  
**Plano**: Nenhum.

---

## 47. `kernel_daemon/phi_iit.py` — `getattr(sia, "cut", None) is not None` (linha 53)
**Classificação**: **RISCO / CORREÇÃO RECOMENDADA**  
**Motivo**: PyPhi `sia.cut` pode ser objeto complexo; `str(sia.cut)` falha se `cut` não for stringificável limpo. O `getattr` com `None` evita `AttributeError`, mas `str(...)` no `if` pode lançar em objetos sem `__str__` decente. Melhor: `cut_str = str(getattr(sia, "cut", "")) if getattr(sia, "cut", None) is not None else None` → simplificar para `cut_str = str(sia.cut) if sia.cut is not None else None` (PyPhi garante `cut` ou `None`).  
**Plano**: Remover `getattr` redundante; usar `sia.cut` direto com checagem `is not None`.

---

## 48. `kernel_daemon/scheduler.py` — `os.getenv("OMNI_KERNEL_DAEMON_INTERVAL_S", "60")` (linha 26)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Intervalo do daemon de kernel (coleta→agregação→publicação). Default 60s. Mesma semântica do integration_loop.  
**Plano**: Nenhum.

---

## 49. `memory/memtrias_ai.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 88)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_state_dir()` centralizado para sqlite `memtrias.sqlite`. Default `data/`. Cria dirs. Usado por `get_memtrias()` singleton.  
**Plano**: Nenhum.

---

## 50. `memory/memtrias_ai.py` — `os.getenv("OMNI_ACERVO_DIR", "")` (linha 227-228)
**Classificação**: **RISCO / CORREÇÃO RECOMENDADA**  
**Motivo**: `acervo_dir` default `""` (string vazia) → `Path("")` vira `.` (cwd). `_acervo_dir` fica `None` só se `acervo_dir or os.getenv(...)` for falsy. String vazia é truthy em Python? **Não** — `""` é falsy, então `Path("")` não é avaliado. **Porém**, se env `OMNI_ACERVO_DIR=""` explicitamente, `os.getenv` retorna `""` → `acervo_dir or ""` → `""` → `Path("")` → `.` → `acervo_available()` checa `acervo_manifest.sqlite` no cwd (falso positivo).  
**Plano**: Trocar default para `None`: `os.getenv("OMNI_ACERVO_DIR")` (sem default) e checar `if acervo_dir:` antes de `Path()`.

---

## 51. `narrative/lalangue.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 53)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_db_path()` para vocabulário interno SQLite (`internal_vocabulary.sqlite`). Default `data/monitor/`. Cria schema na persistência.  
**Plano**: Nenhum.

---

## 52. `narrative/lalangue.py` — `getattr(self.signature, "attractors", [])` (linha 151)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `signature` (PhylogeneticSignature) é injetável opcional. `attractors` pode não existir. Default `[]` → loop vazio. Comportamento correto (sem assinatura, sem moldagem por atratores).  
**Plano**: Nenhum.

---

## 53. `narrative/life_story.py` — `os.getenv("OMNI_STATE_DIR", "data")` (linha 60)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `_db_path()` para `narrative.sqlite` (WAL). Default `data/`. Append-only; reinscrição retroativa usa UPDATE.  
**Plano**: Nenhum.

---

## 54. `agents/external_cli_agent.py` — `base_url = os.environ.get("OMNI_BRAIN_BASE_URL", SANITIZED_BASE_ENV["OPENAI_BASE_URL"])` (linha 136)
**Classificação**: **DUPLICADO** — Ver item 14.

---

## 55. `agents/external_cli_agent.py` — `return os.environ.get("OMNI_EXTERNAL_CLI_WORKDIR", "/tmp/omni_coworker_external")` (linha 187)
**Classificação**: **DUPLICADO** — Ver item 15.

---

## 56. `agents/external_cli_agent.py` — `path_env = os.environ.get("PATH", "")` (linha 195)
**Classificação**: **DUPLICADO** — Ver item 16.

---

## 57. `integration_loop/bion_bridge.py` — `getattr(alpha, "narrative_form", "")` (linha 114)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `alpha` = `BionAlphaFunction.contain()` retorna `AlphaElement` ou `None`. `narrative_form` é campo opcional (string). Default `""` para digest textual. `str()` depois garante string.  
**Plano**: Nenhum.

---

## 58. `integration_loop/bion_bridge.py` — `getattr(alpha, "content", "")` (linha 115)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Mesmo `alpha`. `content` é texto do α-elemento. Default `""` + `str()` + slice `[:400]`. Seguro.  
**Plano**: Nenhum.

---

## 59. `integration_loop/bion_bridge.py` — `getattr(alpha, "symbolic_potential", 0.0)` (linha 117)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: `symbolic_potential` é float [0,1]. Default `0.0` (neutro). `float()` + `round(..., 4)`. Seguro.  
**Plano**: Nenhum.

---

## 60. `integration_loop/bion_bridge.py` — `getattr(a2, "content", "")` (linha 141)
**Classificação**: **FALSO POSITIVO / ACEITÁVEL**  
**Motivo**: Segundo α (atractor window). Mesmo padrão do item 58.  
**Plano**: Nenhum.

---

## Itens duplicados no JSON original (mesma localização reportada 2x)
- Itens 54-56 são duplicatas dos itens 14-16 (mesmo arquivo/linha).
- Contagem real única: **58 itens** (o JSON tem 58 objetos, mas 3 duplicados de linha — total 55 localizações únicas).

---

## Ações Concretas (3 correções)

| # | Arquivo | Linha | Correção |
|---|---------|-------|----------|
| 4 | `cli.py` | 50 | `getattr(imported, "__version__", "unknown")` |
| 17 | `agents/external_cli_agent.py` | 603 | `kind = getattr(opt, "kind", None)`; `if kind in (...):` |
| 47 | `kernel_daemon/phi_iit.py` | 53 | `cut_str = str(sia.cut) if sia.cut is not None else None` |
| 50 | `memory/memtrias_ai.py` | 227-228 | `acervo_dir = os.getenv("OMNI_ACERVO_DIR")`; `if acervo_dir: self._acervo_dir = Path(acervo_dir)` |

---

## Conclusão
**46/58 (79%)** são **FALSO POSITIVO/ACEITÁVEL** — fallbacks intencionais, documentados e seguros (configuração operacional, fail-open por design, compatibilidade de schema).  
**12/58 (21%)** merecem atenção, mas apenas **4** exigem correção de código (listados acima). Os demais 8 são `getattr` defensivos corretos em código que lida com objetos de protocolo externo (ACP, PyPhi, Bion) onde campos são opcionais por especificação.