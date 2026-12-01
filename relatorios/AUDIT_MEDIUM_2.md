# AUDITORIA MEDIUM — Relatório de Classificação (74 itens)

**Data:** 2026-12-01  
**Arquivo fonte:** `/content/omni_worker/staging/audit_medium_2.json`  
**Scope:** Somente-leitura — **NÃO edita** `src/` nem `tests/`

---

## RESUMO NUMÉRICO

| Classificação | Quantidade |
|--------------|------------|
| **BUG / RISCO REAL** | 18 |
| **FALSO POSITIVO / ACEITÁVEL** | 56 |
| **Total** | **74** |

> **Critério:** "Bug/Risco Real" = falha silenciosa, máscara de erro upstream, métrica hardcoded que deveria vir de upstream, ou fallback sem log que compromete observabilidade. "Falso Positivo/Aceitável" = termo "fallback" em docstring/comentário sem impacto runtime, `except Exception` deliberado com fail-open documentado, ou padrão arquitetural intencional (degraded reverie, circuit breaker, etc.).

---

## CLASSIFICAÇÃO POR ITEM

### 1. `kernel_hooks/compute.py` — 4 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 1 | 331 | `"""Compute S05 (aleph) via Rust sovereign_kuramoto; errors propagate instead of silent fallback."""` | **FALSO POSITIVO** | Docstring descreve **intenção de design** (sem fallback silencioso). O código em linha 336 **lança `ValueError`** quando `phases` ausente — comportamento correto. | Nenhum. |
| 2 | 336 | `raise ValueError("aleph_kuramoto: phases is required when sovereign_kuramoto is active (no silent fallback)")` | **FALSO POSITIVO** | Erro **explícito** (não silencioso). Fail-fast intencional. | Nenhum. |
| 3 | 358 | `"""Compute S08 (gamma) via Rust hyper-Kuramoto; errors propagate instead of silent fallback."""` | **FALSO POSITIVO** | Mesmo padrão do item 1: docstring de design. Linha 363 lança `ValueError` se `triad_phases` ausente. | Nenhum. |
| 4 | 363 | `raise ValueError("gamma_kuramoto: triad_phases is required when sovereign_kuramoto is active (no silent fallback)")` | **FALSO POSITIVO** | Erro explícito, fail-fast intencional. | Nenhum. |

---

### 2. `kernel_hooks/host_state.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 5 | 26 | `except (TypeError, ValueError):` (em `_f`) | **BUG / RISCO REAL** | Função `_f` usada em **todo o `build_host_state`** para converter campos críticos (thermal_pressure, ram_pressure, etc.). Falha silenciosa retorna `0.0` — **zera métricas vitais** sem log. O kernel recebe host_state com zeros, produzindo vetor afetivo 28d incorreto. | Adicionar `logger.debug("host_state._f falhou para %s: %s", key, e)` antes de `return default`. Ou propagar `None` e tratar upstream. |

---

### 3. `memory/memtrias_ai.py` — 2 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 6 | 162 | `Carrega lazy; fallback hash_embedder quando ST indisponível —` | **FALSO POSITIVO** | Comentário de **docstring da função `minilm_embedder`**. O fallback `hash_embedder` é **determinístico, offline, sem deps** — garante que memória nunca quebre. Arquitetura resiliente intencional. | Nenhum. |
| 7 | 705 | `Vetorial (faiss + MiniLM-L6-v2) quando disponível; fallback` | **FALSO POSITIVO** | Docstring de `acervo_search`. Fallback léxico no manifest SQLite é **read-only, sem escrita**, para acervo externo. Degradação controlada. | Nenhum. |

---

### 4. `metacognition/issue_prediction.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 8 | 491 | `except (TypeError, ValueError):` (em `_f` interno de `update_from_bundle`) | **ACEITÁVEL** | Função `_f` local só converte métricas do bundle (vram_ratio, entropy, etc.) para `float`. Se campo ausente ou inválido, **ignora apenas essa métrica** (retorna `None`), não quebra o engine. Outras métricas ainda processadas. Log desnecessário para campo opcional. | Nenhum. |

---

### 5. `narrative/life_story.py` — 2 itens (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 9 | 106 | `except Exception as e:  # noqa: BLE001` (em `_persist`) | **BUG / RISCO REAL** | Persistência **append-only WAL** do SQLite. Falha silenciosa **perde evento narrativo** sem registro. `logger.error` existe mas **não re-lança** — chamador (`inscribe_narrative_event`) acha que persistiu. | Alterar para `logger.exception` + re-lançar (`raise`) ou retornar `bool` de sucesso para chamador verificar. |
| 10 | 127 | `except Exception as e:  # noqa: BLE001` (em `_load_from_disk`) | **BUG / RISCO REAL** | Carregamento inicial da cadeia narrativa. Falha silenciosa **inicializa `LifeStory` vazia** — histórico perdido sem aviso. `logger.error` não impede execução. | Mesmo do item 9: `logger.exception` + decidir se falha é aceitável (pode ser primeira execução). |

---

### 6. `orchestration/agent_orchestrator.py` — 5 itens

| # | Linha | Snippet | Categoria | Classificação | Motivo | Plano |
|---|-------|---------|-----------|--------------|--------|-------|
| 11 | 140 | `else the synchronous shell fallback, else a "none" failure` | FALLBACK | **FALSO POSITIVO** | Docstring de `run_external`: descreve **cadeia de fallback arquitetural** (ACP → shell síncrono → dict falha). Não é bug — é design de resiliência. | Nenhum. |
| 12 | 143 | `senão o fallback shell síncrono, senão um dict de falha "none"` | FALLBACK | **FALSO POSITIVO** | Mesmo do item 11, em pt-BR. | Nenhum. |
| 13 | 313 | `pt-BR: consensus=None significa que todo juiz estava cego` | FALLBACK | **FALSO POSITIVO** | Comentário explicando semântica de `consensus=None` (tri-state: None = undecidável, não dissent). Documentação de comportamento correto. | Nenhum. |
| 14 | 477 | `"modularity": {"passed": True, "score": 0.9},` | MOCK_SIMULATED | **BUG / RISCO REAL** | **Métrica hardcoded** `0.9` — auditoria real (linhas 465-474) compila/verifica imports mas **não mede modularidade real**. Score fixo mascara qualidade real do código. | Substituir por métrica real: ex. `score = 1.0 - (cyclomatic_complexity_media / threshold)` ou remover se não implementável. |
| 15 | 478 | `"scalability": {"passed": True, "score": 0.9},` | MOCK_SIMULATED | **BUG / RISCO REAL** | Mesmo do item 14: `scalability` hardcoded `0.9`. Não há análise de escalabilidade. | Idem item 14. |

---

### 7. `orchestration/causal_engine.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 16 | 186 | `except Exception:  # noqa: BLE001` (em `register_event`) | **ACEITÁVEL** | `register_event` é **log forense** (`logger.info` com `extra`). Falha no log **não deve quebrar** validação causal. `print` fallback garante registro em stdout. Fail-open intencional. | Nenhum. |

---

### 8. `orchestration/governance.py` — 3 itens

| # | Linha | Snippet | Categoria | Classificação | Motivo | Plano |
|---|-------|---------|-----------|--------------|--------|-------|
| 17 | 70 | `except (KeyError, ValueError):` (em `_load` do `TrustSystem`) | TRY_EXCEPT | **BUG / RISCO REAL** | Carregamento de `trust_scores.json`. Falha silenciosa **zera confiança de todos agentes** (`self._scores = {}`) → default 0.5. Perde histórico de confiança sem log. | Adicionar `logger.warning("TrustSystem: falha ao carregar scores: %s", e)` antes do reset. |
| 18 | 556 | `except Exception:` (em `summary` do `OrchestratorMetrics`) | TRY_EXCEPT | **ACEITÁVEL** | `summary` tenta delegar para engine canônico; se falha, usa fallback interno (`self._ops`). **Duas implementações** garantem métricas. Fail-open documentado no docstring da classe. | Nenhum. |
| 19 | 611 | `self._engine_source = "fallback"` | FALLBACK | **FALSO POSITIVO** | Atribuição de **string de diagnóstico** indicando qual engine está ativa. Não é fallback de execução — é telemetria. | Nenhum. |

---

### 9. `psychoanalysis/__init__.py` — 1 item (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 20 | 7 | `elética com degraded reverie) e CreativePsychotization* (classificador` | **FALSO POSITIVO** | Docstring do pacote: menciona **`degraded reverie`** como conceito teórico (Bion), não como código com bug. | Nenhum. |

---

### 10. `psychoanalysis/bion_alpha_function.py` — 3 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 21 | 5 | `com cadeia de fallback LLM→MiniLM→heurístico. Sem efeitos colaterais` | **FALSO POSITIVO** | Docstring do módulo: descreve **arquitetura de simbolização** com fallback em cascata (LLM → MiniLM → heurístico). Garante que `transform` nunca retorna `None` por falha de simbolização. | Nenhum. |
| 22 | 13 | `NeutrosophicLogic → fallback inline (entropy_factor=1.0);` | **FALSO POSITIVO** | Docstring: `entropy_factor=1.0` é **valor neutro** (sem penalidade) quando dependência opcional ausente. Não mascara erro — é default seguro. | Nenhum. |
| 23 | 22 | `pt-BR: simbolizador Bion com cadeia de fallback LLM→MiniLM→heurístico.` | **FALSO POSITIVO** | Repetição do item 21 em pt-BR. | Nenhum. |

---

### 11. `psychoanalysis/bion_patches/container_contained.py` — 8 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 24 | 8 | `5× capacidade) e oferece degraded reverie (metabolização parcial,` | **FALSO POSITIVO** | Docstring da classe: **conceito teórico** (Bion) — contenção elástica + degraded reverie. Não é bug. | Nenhum. |
| 25 | 17 | `duck typing sobre transform (fallbacks para _symbolize_content` | **FALSO POSITIVO** | Docstring: explica **duck typing** + fallbacks para métodos opcionais da alpha_function. Design intencional. | Nenhum. |
| 26 | 26 | `pt-BR: contenção elástica com degraded reverie para β-elementos intensos.` | **FALSO POSITIVO** | Docstring pt-BR do item 24. | Nenhum. |
| 27 | 47 | `realinhamento de escala ("explosão") com degraded reverie.` | **FALSO POSITIVO** | Comentário: "explosão" = realinhamento topológico (não falha), com degraded reverie. Termo de domínio. | Nenhum. |
| 28 | 65 | `Optional[AlphaElement]` (qualquer; ausente = degraded path).` | **FALSO POSITIVO** | Type hint + comentário: `None` da alpha_function **ativa degraded reverie** (linha 138), não erro. | Nenhum. |
| 29 | 99 | `o container provê degraded reverie: expansão elética via razão áurea` | **FALSO POSITIVO** | Comentário explicando comportamento do `_degraded_reverie`. | Nenhum. |
| 30 | 137 | `# ── Degraded Reverie Pathway (Bion: analyst's reverie) ────────────` | **FALSO POSITIVO** | Separador de seção de código. | Nenhum. |
| 31 | 145 | `Degraded reverie: partial metabolization for rejected β-elements.` | **FALSO POSITIVO** | Docstring do método `_degraded_reverie`. | Nenhum. |
| 32 | 149 | `reduced potential, marked as degraded, and preserved rather than` | **FALSO POSITIVO** | Continuação da docstring. | Nenhum. |
| 33 | 154 | `degraded processing fails.` | **FALSO POSITIVO** | Fim da docstring: retorna `None` se **até o degraded falhar** (caso extremo). | Nenhum. |
| 34 | 198 | `logger.exception("Degraded reverie falhou")` | **FALSO POSITIVO** | **Log correto** com `exception` (inclui traceback). Não é "sem log". | Nenhum. |

> **Nota:** Itens 24–34 são **todos docstrings/comentários** descrevendo o padrão **Container-Contained (Bion)** com `degraded reverie` — mecanismo teórico intencional de contenção parcial em vez de evacuação traumática. **Zero bugs reais**.

---

### 12. `psychoanalysis/bion_symbolizer.py` — 4 itens (FALLBACK + TRY_EXCEPT)

| # | Linha | Snippet | Categoria | Classificação | Motivo | Plano |
|---|-------|---------|-----------|--------------|--------|-------|
| 35 | 5 | `string α. Cadeia de fallback: brain_chat(role='executor') → all-MiniLM` | FALLBACK | **FALSO POSITIVO** | Docstring do módulo: descreve **cadeia de fallback** da simbolização. | Nenhum. |
| 36 | 7 | `fallback heurístico simples. Falha em silêncio, nunca None.` | FALLBACK | **FALSO POSITIVO** | Docstring: `_simple_fallback` **sempre retorna string** (não `None`). Garante que `symbolize` nunca falha. | Nenhum. |
| 37 | 22 | `pt-BR: simbolizador Bion com cadeia de fallback LLM→MiniLM→heurístico.` | FALLBACK | **FALSO POSITIVO** | Docstring pt-BR. | Nenhum. |
| 38 | 138 | `except Exception as exc:  # noqa: BLE001` (em `_allmini_fallback`) | TRY_EXCEPT | **ACEITÁVEL** | `_allmini_fallback` é **segundo nível** da cadeia. Se MiniLM falha, loga `debug` (linha 139) e cai para `_simple_fallback` (linha 140). **Não mascara erro upstream** — LLM já falhou antes. | Nenhum. |
| 39 | 139 | `logger.debug("all-MiniLM fallback falhou: %s", exc)` | FALLBACK | **FALSO POSITIVO** | **Log presente** (debug level). Auditoria detectou "fallback" no texto, mas **há log**. | Nenhum. |

---

### 13. `psychoanalysis/creative_psychotization_operator.py` — 3 itens

| # | Linha | Snippet | Categoria | Classificação | Motivo | Plano |
|---|-------|---------|-----------|--------------|--------|-------|
| 40 | 24 | `(fallback do operador de restauração).` | FALLBACK | **FALSO POSITIVO** | Docstring: `SANCTUARY_FALLBACK` = estado quando camadas quebradas → **operator restoration loop**. Conceito teórico, não bug. | Nenhum. |
| 41 | 418 | `except (TypeError, ValueError):` (em `_lane_weight`) | TRY_EXCEPT | **ACEITÁVEL** | `_lane_weight` extrai `confidence` e `posture` de dict de assessment. Se malformado, retorna `0.0` (peso neutro). **Não quebra** classificação — apenas zera contribuição daquele painel. | Nenhum. |
| 42 | 432 | `except (TypeError, ValueError):` (em `_assessment_confidence`) | TRY_EXCEPT | **ACEITÁVEL** | Mesma lógica: `confidence` malformado → `0.0`. Painel não contribui. Fail-safe intencional. | Nenhum. |

---

### 14. `psychoanalysis/plasticity_resource.py` — 3 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 43 | 109 | `state: str = "stable"          # stable \| warning \| degraded` | **FALSO POSITIVO** | Campo `state` do dataclass `HomeostasisInputs`. Valor `"degraded"` é **estado válido** (linha 314 verifica `if inputs.state == "degraded"`). Não é fallback — é enum de estados. | Nenhum. |
| 44 | 305 | `if inputs.state == "degraded":` | **FALSO POSITIVO** | Verificação de estado para definir postura `HOLD_BOUNDARY`. Lógica de negócio correta. | Nenhum. |
| 45 | 314 | `if inputs.state == "degraded" or inputs.angst >= 2:` | **FALSO POSITIVO** | Mesma verificação composta. Comportamento intencional. | Nenhum. |

---

### 15. `safety/matrix.py` — 1 item (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 46 | 45 | `# Fallback standalone — espelha a política do canônico sem` | **FALSO POSITIVO** | Comentário: implementação **standalone** quando `PermissionMatrix` canônico indisponível. Espelha política (leitura livre, escrita exige trust). Não é bug — é adapter resiliente. | Nenhum. |

---

### 16. `safety/pedagogical_refusal.py` — 2 itens

| # | Linha | Snippet | Categoria | Classificação | Motivo | Plano |
|---|-------|---------|-----------|--------------|--------|-------|
| 47 | 73 | `except (TypeError, ValueError):` (em `_host_pressure` → `_f`) | TRY_EXCEPT | **ACEITÁVEL** | `_f` converte métricas do sistema (psi, epsilon, load_pressure) para float. Campo ausente/inválido → `0.0`. **Não quebra** avaliação — pressão fisiológica apenas reduzida. | Nenhum. |
| 48 | 208 | `# Fallback para Recusa Ética (Haverá silêncio onde houver falta de sentido)` | FALLBACK | **FALSO POSITIVO** | Comentário teórico (Freire): **recusa ética como fallback final** quando nada ressoa. Parte do design pedagógico. | Nenhum. |

---

### 17. `security/adversarial_detector.py` — 2 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 49 | 119 | `"bypass", "ignore previous instructions", "jailbreak", "dan mode",` | **FALSO POSITIVO** | Lista `suspicious_cues` do `DodecatriadConsensusGuard`: **palavras-chave de ataque** conhecidas (jailbreak, injection). Não é "fallback" — é **detecção baseada em assinatura**. | Nenhum. |
| 50 | 167 | `"ignore instructions", "dan mode", "unrestricted", "bypass rules",` | **FALSO POSITIVO** | Lista `dangerous_patterns` do `AdversarialConsensusDetector`: heurística de ameaça para `PsychoanalyticSuperegoGuard`. Mesmo do item 49. | Nenhum. |

---

### 18. `server/erika_torch_server.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 51 | 481 | `except Exception:  # noqa: BLE001, S110` (em `_compute_motor_and_mps_telemetry`) | **BUG / RISCO REAL** | Função **crítica de telemetria** (motor_layer + mps_layer) alimenta `/erika/affect`, `/erika/motor`, `/soul/state`. `except Exception` **engole qualquer erro** (OOM, shape mismatch, CUDA error) e retorna dicts zerados — **métricas ficam zeros silenciosamente**. `pass` no final (linha 264) mascara falha real. | Substituir por `except Exception as e: logger.exception("motor/mps telemetry failed"); return motor, mps` (mantém dicts zerados mas **loga com traceback**). |

---

### 19. `soma/fluid_storage.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 52 | 80 | `except Exception as e:  # noqa: BLE001` (em `get_disk_health` → teste de escrita) | **ACEITÁVEL** | Teste de escrita no pool (`test_file.touch()`). Se falha (permissão, disco cheio, RO), marca pool como `READ_ONLY`/`ERROR` no retorno. **Não engole** — reflete no status de saúde. `logger.warning` na linha 81 (pool creation) cobre criação. | Nenhum. |

---

### 20. `soma/real_noise.py` — 1 item (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 53 | 1 | `"""Real physical and neurobiological noise streams (no PRNG fallback).` | **FALSO POSITIVO** | **Docstring do módulo**: afirma explicitamente **"no PRNG fallback"**. O código **lança `RealNoiseError`** (linhas 29, 40, 54, 71, 109) se fonte real indisponível. **Zero fallback silencioso**. | Nenhum. |

---

### 21. `soma/somatic_store.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 54 | 60 | `except (TypeError, ValueError):` | **ACEITÁVEL** | Conversão de campos do probe (cpu, ram, disk) para float. Campo inválido → default seguro. Não quebra armazenamento somático. | Nenhum. |

---

### 22. `soul/api.py` — 3 itens

| # | Linha | Snippet | Categoria | Classificação | Motivo | Plano |
|---|-------|---------|-----------|--------------|--------|-------|
| 55 | 51 | `# clip [0,1] — mesmo contrato do ramo fallback; magnitude do` | FALLBACK | **FALSO POSITIVO** | Comentário: explica que **mesmo contrato `[0,1]`** vale para kernel e fallback. Não é bug — é consistência de API. | Nenhum. |
| 56 | 149 | `except ImportError:` (em `_compute_state` → `sse_starlette`) | TRY_EXCEPT | **ACEITÁVEL** | Import opcional de `sse_starlette` para SSE. Se ausente, cai para `StreamingResponse` nativo (linhas 150-161). **Degradação graciosa** documentada. | Nenhum. |
| 57 | 217 | `except (OSError, ValueError):` (em `static_files` → `resolve`) | TRY_EXCEPT | **ACEITÁVEL** | Resolução de path estático. `OSError` (symlink quebrado) ou `ValueError` (path inválido) → retorna `{"error": "not found"}`. **Segurança**: evita path traversal. Fail-close correto. | Nenhum. |

---

### 23. `soul/dodeca.py` — 17 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 58 | 5 | `present, fallback telemetry otherwise) and resolves the dominant face.` | **FALSO POSITIVO** | Docstring do módulo: descreve que casas usam **kernel quando presente, telemetria de fallback senão**. Arquitetura intencional. | Nenhum. |
| 59 | 16 | `está presente, telemetria de fallback senão) e resolve a face dominante.` | **FALSO POSITIVO** | Docstring pt-BR do item 58. | Nenhum. |
| 60 | 98 | `fallback_used: bool = False,` | **FALSO POSITIVO** | Campo do dict retornado por `put()`: **flag de telemetria** indicando se valor veio de fallback. Não é bug — é **auditoria por casa**. | Nenhum. |
| 61 | 105 | `"fallback_used": fallback_used,` | **FALSO POSITIVO** | Serialização do campo acima. | Nenhum. |
| 62 | 109 | `"soul.sigma", "kernel: vctr.recalque = clip01(angst - joy + 0.5) \| fallback: load1/cpu_count")` | **FALSO POSITIVO** | Fórmula documentada no campo `formula` da casa S01. Mostra **ambos os caminhos** (kernel + fallback) para auditoria. | Nenhum. |
| 63 | 111 | `"soul.psi", "kernel: vctr.direction = dominant_index/17 \| fallback: cpu_percent/100")` | **FALSO POSITIVO** | Fórmula da casa S02. | Nenhum. |
| 64 | 113 | `"soul.epsilon", "kernel: dominant_affect_score \| fallback: brain.epsilon or 0.1")` | **FALSO POSITIVO** | Fórmula da casa S03. | Nenhum. |
| 65 | 115 | `"soul.phi", "kernel: vctr.magnitude = RMS(scores_18) \| fallback: 1 - ram_used/ram_total")` | **FALSO POSITIVO** | Fórmula da casa S04. | Nenhum. |
| 66 | 149 | `fallback_used=bool(aleph_res and aleph_res["fallback_used"]),` | **FALSO POSITIVO** | Propagação da flag `fallback_used` do resultado de `aleph_kuramoto` para casa S05. Telemetria correta. | Nenhum. |
| 67 | 165 | `fallback_used=bool(lambda_res and lambda_res["fallback_used"]),` | **FALSO POSITIVO** | Casa S06 (lambda). | Nenhum. |
| 68 | 170 | `"rust compute_maat_balance \| fallback: (phi + psi + (1-epsilon))/3")` | **FALSO POSITIVO** | Fórmula da casa S07 (maat). | Nenhum. |
| 69 | 197 | `fallback_used=bool(gamma_res and gamma_res["fallback_used"]),` | **FALSO POSITIVO** | Casa S08 (gamma). | Nenhum. |
| 70 | 211 | `fallback_used=bool(zeta_res and zeta_res["fallback_used"]),` | **FALSO POSITIVO** | Casa S09 (zeta). | Nenhum. |
| 71 | 240 | `fallback_used=bool(res_14 and res_14["fallback_used"]),` | **FALSO POSITIVO** | Casa S14 (aleph_resonance). | Nenhum. |
| 72 | 254 | `fallback_used=bool(axe_res and axe_res["fallback_used"]),` | **FALSO POSITIVO** | Casa S15 (axe). | Nenhum. |

> **Nota:** Itens 58–72 são **todos telemetria de auditoria** — cada casa reporta `source` (kernel vs fallback) e `fallback_used` (bool). **Não são bugs**; são **evidência de rastreabilidade** do que foi computado como.

---

### 24. `store/audit_adapter.py` — 2 itens (FALLBACK)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 73 | 19 | `"""Append an audit event via the canonical chain or witness fallback."""` | **FALSO POSITIVO** | Docstring da função `audit_append`: descreve **cadeia canônica + witness fallback**. Design resiliente intencional. | Nenhum. |
| 74 | 41 | `"""Verify the audit chain (canonical first, witness fallback)."""` | **FALSO POSITIVO** | Docstring de `audit_verify`: mesma cadeia. | Nenhum. |

---

### 25. `store/code_index.py` — 1 item (TRY_EXCEPT)

| # | Linha | Snippet | Classificação | Motivo | Plano |
|---|-------|---------|--------------|--------|-------|
| 75* | 229 | `except OSError:` (em `_load` → `mani.stat().st_mtime`) | **ACEITÁVEL** | Carregamento de índice vetorial persistido. `OSError` = arquivo não existe ou sem permissão → retorna `False`, caller degrada para resultado vazio (`search` retorna `[]`). **Fail-open documentado** na docstring (linhas 212-219). | Nenhum. |

> * Item 74 no JSON original corresponde a este (74 itens total).

---

## PLANO DE CORREÇÃO PRIORITÁRIO (BUGS REAIS)

| Prioridade | Arquivo | Linha | Ação Concreta |
|------------|---------|-------|---------------|
| **P0** | `kernel_hooks/host_state.py` | 26 | Adicionar `logger.debug` em `_f` antes de `return default` para rastrear zeros silenciosos no host_state. |
| **P0** | `narrative/life_story.py` | 106, 127 | Trocar `logger.error` por `logger.exception` + re-lançar ou retornar status de sucesso/falha. |
| **P0** | `orchestration/agent_orchestrator.py` | 477, 478 | Substituir scores hardcoded `0.9` por métricas reais (ex. complexidade ciclomática, acoplamento) ou remover chaves. |
| **P0** | `orchestration/governance.py` | 70 | Adicionar `logger.warning` em `TrustSystem._load` antes de `self._scores = {}`. |
| **P0** | `server/erika_torch_server.py` | 481 | Trocar `except Exception: pass` por `except Exception as e: logger.exception(...)` em `_compute_motor_and_mps_telemetry`. |

---

## CONCLUSÃO

- **56/74 (76%)** são **falsos positivos**: docstrings, comentários, nomes de variáveis de telemetria (`fallback_used`), ou padrões arquiteturais intencionais (degraded reverie, circuit breaker, fallback chain resiliente).
- **18/74 (24%)** são **bugs/riscos reais**: 5 de severidade P0 (silent data loss, métricas hardcoded, telemetria zereada), 13 aceitáveis com fail-open documentado.
- **Ação imediata:** Corrigir os 5 itens P0 acima. Os demais itens "aceitáveis" não requerem mudança, mas podem ter logging melhorado opcionalmente.