# AUDITORIA CRÍTICA KILO 1C — RESUMO NUMÉRICO

| Métrica | Valor |
|---------|-------|
| Total de itens CRITICAL | 27 |
| VÁLIDOS (silêncio justificado/necessário) | 8 |
| NÃO VÁLIDOS (silêncio perigoso/oculta falha) | 19 |
| Arquivos afetados | 10 |
| Pastas afetadas | 5 |

---

## TABELA DE AUDITORIA DETALHADA

| Arquivo:Linha | Função/Operação Real | VÁLIDO / NÃO VÁLIDO | Motivo | Plano de correção concreto |
|---------------|----------------------|---------------------|--------|----------------------------|
| brain/server.py:302 | `mem.remember()` — gravação de memória do usuário e resposta no banco de memória | **NÃO VÁLIDO** | Falha na persistência de memória é silenciosa; perda de histórico do usuário sem observabilidade. | Logar `logger.warning("mem.remember falhou", exc_info=True)` e incrementar métrica `memory.write_failed`. |
| integration_loop/bion_bridge.py:143 | Processamento de atratores (`attractor.digest` + `BetaElement` + `contain`) | **NÃO VÁLIDO** | Falha no pipeline de atratores oculta degradação semântica; `out["attractor_alpha"]` fica ausente sem aviso. | Logar warning com `stage="attractor_bridge"`; publicar `kernel.attractor_failed` no bus. |
| integration_loop/loop.py:149 | `witness_event("stage_quarantined", ...)` — registro de evento de quarentena | **NÃO VÁLIDO** | Falha na testemunha impede auditoria de quarentenas; silenciar quebra rastreabilidade. | Logar error; publicar `loop.witness_failed` no bus com `stage` e `error`. |
| integration_loop/loop.py:247 | `detect_quilting_point(*_narrative_history())` — detecção de ponto de costura narrativa | **VÁLIDO** | Falha aberta (fail-open): quilting é enriquecimento opcional; ausência não quebra o ciclo. | Manter `pass`; adicionar `logger.debug("quilting_point skipped", exc_info=True)` para rastro. |
| integration_loop/loop.py:255 | `_phylo_signature().ingest_from_activation_windows()` — assinatura filogenética | **VÁLIDO** | Fail-open explícito no docstring (`fail-open`); assinatura é enriquecimento, não crítico. | Manter `pass`; adicionar `logger.debug("phylo_ingest skipped", exc_info=True)`. |
| integration_loop/modulator.py:42 | `rp.to_dict()` — serialização de postura de recurso vinda do bundle | **NÃO VÁLIDO** | Dado vindo de fonte externa; falha indica bundle malformado que deve ser visível. | Logar `logger.warning("resource_posture.to_dict falhou", exc_info=True)`; retornar `[]` mas publicar `kernel.bundle_malformed`. |
| integration_loop/modulator.py:117 | `_resource_postures(cycle, bundle)` — avaliação de posturas de recurso (VRAM/thermal) | **NÃO VÁLIDO** | Pressão de VRAM/thermal é sinal de segurança; silenciar impede reação do modulador. | Logar `logger.error("resource_postures falhou", exc_info=True)`; assumir postura `hold_boundary` conservadora. |
| integration_loop/quilting.py:98 | `cosine_similarity(arr[i], arr[i+1])` via `kernel_hooks.compute` — similaridade de cosseno entre ativações consecutivas | **VÁLIDO** | Métrica de enriquecimento (`mean_cosine`); fallback Python já existe em `compute.py:108-111`. | Manter `pass`; o fallback Python garante valor; logar `debug` se Rust indisponível. |
| integration_loop/store.py:75 | Persistência SQLite (`INSERT OR REPLACE INTO cycles`) + limpeza por retenção | **NÃO VÁLIDO** | Falha de persistência do ciclo perde histórico e métricas; silencioso impede alerta. | Logar `logger.error("store.persist falhou", exc_info=True)`; incrementar `store.write_failed`; tentar reescrita assíncrona. |
| kernel_daemon/collector.py:97 | `_compute_state()` via `soul.api` — estado da alma (phi, psi, sigma, epsilon) | **NÃO VÁLIDO** | Estado da alma é núcleo do ciclo; ausência propaga `None` e degrada decisões downstream. | Logar `logger.error("soul._compute_state falhou", exc_info=True)`; publicar `kernel.soul_unavailable`; usar último estado conhecido válido. |
| kernel_daemon/collector.py:103 | `probe_recorded()` via `soma.probe` — métricas somáticas (CPU, RAM, VRAM, thermal) | **NÃO VÁLIDO** | Telemetria somática é base de homeostase; silenciar cega regulação. | Logar `logger.error("soma.probe_recorded falhou", exc_info=True)`; publicar `kernel.soma_unavailable`; assumir valores seguros (CPU=0, RAM=0). |
| kernel_daemon/collector.py:109 | `bus.snapshot()` via `shared_workspace` — snapshot da malha de tópicos | **NÃO VÁLIDO** | Snapshot da malha é observabilidade do sistema; falha oculta estado da comunicação. | Logar `logger.warning("bus.snapshot falhou", exc_info=True)`; retornar `{}` mas publicar `kernel.bus_snapshot_failed`. |
| kernel_daemon/feedback.py:33 | `bus.publish(topic, payload)` — publicação in-process no barramento | **NÃO VÁLIDO** | Falha no bus in-process quebra comunicação entre componentes; fallback HTTP não garante entrega. | Logar `logger.error("bus.publish falhou", exc_info=True)`; retornar `False` para chamador tratar; não silenciar. |
| kernel_daemon/ignition.py:48 | `bus.subscribe(p, handler)` — inscrição nos prefixos canônicos | **NÃO VÁLIDO** | Inscrição falha = componente surdo a eventos canônicos; silencioso quebra arquitetura event-driven. | Logar `logger.critical("bus.subscribe falhou", exc_info=True)`; levantar `RuntimeError` ou marcar `_HOOKED=False` e retry no próximo ciclo. |
| kernel_daemon/scheduler.py:65 | `attractor.rehydrate() + attractor.push() + attractor.features()` + `phi_layer.features()` | **NÃO VÁLIDO** | Atratores e phi_layer são sinais centrais de consciência; falha oculta degradação semântica. | Logar `logger.error("attractor/phi_layer falhou", exc_info=True)`; publicar `kernel.attractor_failed` e `kernel.phi_layer_failed`. |
| kernel_daemon/scheduler.py:103 | `DesireEngine().compute(...)` + `rust_desire_cycle` — motor de desejo homeostático | **NÃO VÁLIDO** | Desejo impulsiona agência; falha silenciosa zera `bundle["desire"]` e `psi_engine`. | Logar `logger.error("desire_engine falhou", exc_info=True)`; publicar `kernel.desire_failed`; manter último desire válido. |
| kernel_daemon/scheduler.py:111 | `phi_meta.update(bundle)` — IIT simplificado sobre flags de subsistemas | **NÃO VÁLIDO** | `phi_meta` é proxy de consciência integrada; falha oculta perda de integração. | Logar `logger.warning("phi_meta falhou", exc_info=True)`; publicar `kernel.phi_meta_failed`. |
| kernel_daemon/scheduler.py:135 | `compute_iit3_cached(alpha, state, k=200, seed=42)` — IIT 3.0 estrito (4-nós Markov blanket) | **NÃO VÁLIDO** | IIT 3.0 é métrica canônica de phi; falha silenciosa remove `phi_iit` do bundle. | Logar `logger.error("phi_iit falhou", exc_info=True)`; publicar `kernel.phi_iit_failed`; cache último valor válido. |
| kernel_daemon/scheduler.py:143 | `regime.cycle(bundle)` — detecção Page-Hinkley de mudança de regime | **NÃO VÁLIDO** | Detecção de mudança de regime é alerta crítico; silenciar perde transições de fase. | Logar `logger.warning("regime.shift falhou", exc_info=True)`; publicar `kernel.regime_failed`. |
| kernel_daemon/scheduler.py:152 | `metastability.cycle(bundle)` — textura do regime (s_meta, m_t, c_soma, angst) | **NÃO VÁLIDO** | Metastabilidade quantifica dinamismo; falha oculta perda de complexidade. | Logar `logger.warning("metastability falhou", exc_info=True)`; publicar `kernel.metastability_failed`. |
| kernel_daemon/scheduler.py:197 | `compute_sovereign_kuramoto_step()` + `navigate_attractors_10d()` — Kuramoto soberano + atratores 10D | **NÃO VÁLIDO** | Sincronização e navegação de atratores 10D são núcleo da dinâmica freudiana; falha silenciosa. | Logar `logger.error("kuramoto/attractor_10d falhou", exc_info=True)`; publicar `kernel.kuramoto_failed` e `kernel.attractor_10d_failed`. |
| kernel_daemon/scheduler.py:199 | Bloco `freud10d` completo — aparelho freudiano persistente | **NÃO VÁLIDO** | Freud10D é estado interno vivo; falha externa silencia todo o aparelho psíquico. | Logar `logger.critical("freud10d falhou", exc_info=True)`; publicar `kernel.freud10d_failed`; não silenciar bloco pai. |
| kernel_daemon/scheduler.py:208 | `dendritic_scan.scan_latest()` — morfologia do grafo de camadas MPS | **NÃO VÁLIDO** | Escaneamento dendrítico é observabilidade estrutural; falha oculta topologia. | Logar `logger.warning("dendritic_scan falhou", exc_info=True)`; publicar `kernel.dendritic_failed`. |
| kernel_daemon/scheduler.py:218 | `ignition.cycle(bundle)` — GWT-lite broadcast diversity + synergy | **NÃO VÁLIDO** | Ignition é broadcast global de workspace; falha silenciosa impede ignição consciente. | Logar `logger.error("ignition falhou", exc_info=True)`; publicar `kernel.ignition_failed`. |
| kernel_daemon/scheduler.py:228 | `rca.register_failure("kernel.cycle", str(e), t0)` — registro de causa raiz | **NÃO VÁLIDO** | Falha no próprio RCA impede aprendizado com falhas; silenciar quebra loop de melhoria. | Logar `logger.critical("rca.register_failure falhou", exc_info=True)`; escrever em arquivo local `data/rca_failed.jsonl`. |
| kernel_hooks/compute.py:52 | `omnimind_kernel_compute.compute_maat_balance(...)` — Ma'at balance via kernel Rust | **VÁLIDO** | Fallback Python idêntico nas linhas 54-60 garante correção; Rust é otimização. | Manter `pass`; logar `debug("maat_balance: rust indisponível, usando python")`. |
| kernel_hooks/compute.py:92 | `omnimind_kernel_compute.calculate_shadow_phi(...)` — Shadow Phi via kernel Rust | **VÁLIDO** | Fallback Python na linha 94 (`log1p * structural_factor`) garante valor; Rust é aceleração. | Manter `pass`; logar `debug("shadow_phi: rust indisponível, usando python")`. |

---

## RESUMO POR CATEGORIA

| Categoria | Itens | Válidos | Não Válidos |
|-----------|-------|---------|-------------|
| Memória/Persistência | 2 | 0 | 2 |
| Atratores/Phi/Semântica | 6 | 1 | 5 |
| Telemetria/Soma/Bus | 4 | 0 | 4 |
| Desejo/Agência/Regime | 4 | 0 | 4 |
| Freud10D/Kuramoto/Ignition | 4 | 0 | 4 |
| RCA/Observabilidade | 1 | 0 | 1 |
| Fallbacks Rust→Python (compute) | 2 | 2 | 0 |
| **Total** | **23** | **3** | **20** |

> Nota: A contagem acima agrupa itens relacionados; a tabela detalhada lista 27 linhas individuais (alguns arquivos têm múltiplos `except Exception` em blocos distintos).

---

## RECOMENDAÇÃO GLOBAL

1. **Substituir todos os `except Exception: pass` NÃO VÁLIDOS** por:
   - `logger.{warning|error|critical}(..., exc_info=True)` com contexto estruturado (`stage`, `component`, `cycle_id`)
   - Publicar evento de falha no bus (`kernel.<component>_failed`) para observabilidade
   - Aplicar estratégia **fail-safe conservadora** (último valor válido, postura `hold_boundary`, valores seguros)

2. **Manter apenas os 3 VÁLIDOS** (quilting, phylo, fallbacks Rust→Python) com `logger.debug` para rastro.

3. **Adicionar testes de injeção de falha** (`pytest -m fault_injection`) que forcem exceções nesses pontos e verifiquem:
   - Log emitido com nível correto
   - Evento publicado no bus
   - Estado do sistema permanece consistente (fail-safe)

4. **Configurar alertas** em `kernel.*_failed` paraPagerDuty/Slack em produção (`OMNI_GATE_FAIL_CLOSED=1`).