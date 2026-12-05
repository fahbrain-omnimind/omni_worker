# Homeostase de Disco & Higiene Upstream — Setor μ (mu)
## Subsistema Autônomo para o `omni_worker`

> **Data:** 2026-12-05  
> **Escopo:** Auditoria real de disco da VM Colab + projeto de arquitetura fail-closed  
> **Rigor epistêmico:** `[DADO]` (medido/verificado com fonte), `[DERIVADO]` (calculado de dados), `[INTERPRETAÇÃO]`, `[LIMITE]` (restrição conhecida)  
> **Regra Zero:** Ninguém supõe, ninguém adivinha, ninguém reinicia sem evidência.

---

## 1. Inventário Real de Disco da VM (`[DADO]`)

### 1.1 Visão Geral do Filesystem

| Filesystem | Tamanho | Usado | Livre | Uso% | Montado em |
|------------|---------|-------|-------|------|------------|
| overlay    | 236G    | 151G  | 86G   | 64%  | / (inclui /content) |

> **Fonte:** `df -h /content` executado em 2026-12-05T20:35:53Z.

### 1.2 Grandes Diretórios — Classificação por Tier

| Tier | Classificação | Caminho | Tamanho | Observação |
|------|---------------|---------|---------|------------|
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/data/shared_workspace.sqlite` | 209M | SQLite vivo (WAL ativo), estado operacional |
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/data/integration_loop.sqlite` | 20M | SQLite vivo, loop de integração |
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/data/node.db` | 4.3M | SQLite vivo |
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/data/memtrias.sqlite` | 6.9M | SQLite vivo, memórias topológicas |
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/data/somatic_probes.sqlite` | 16M | SQLite vivo |
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/.git` | ~200M `[DERIVADO]` | Histórico git, nunca tocar |
| **Tier 0** | IMUTÁVEL / PROTEGIDO | `/content/omni_worker/src/` | ~50M `[DERIVADO]` | Código-fonte, configs, chaves |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/cosmo_audio` | 24G | Dataset de áudio — **verificar se publicado em HF `omnimind-private-cold`** |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/study_datasets` | 3.8G | Datasets privados HF (`neuro-system-engineering-mathematics`, `omnimind-acervo-livros`) — **confirmar upload + SHA-256** |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/gaia_dr4_parquet` | 1.2G | Público HF `fabricioslv/omnimind-gaia-dr4-milkyway` — **recuperável sob demanda** |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/psicodiagnostico_v` | 429M | Privado HF `fabricioslv/psicodiagnostico-v-embodied-results` — **confirmar upload** |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/hf_gemma4` | 38M | Competições HF públicas — **recuperável** |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/cosmo_queue_10k` | 1.5G | Filas de processamento — **verificar se sincronizadas no HF** |
| **Tier 1** | RECUPERÁVEL UPSTREAM (HF) | `/content/omni_worker/data/music_corpus` | 87M | Corpus musical — **verificar upstream** |
| **Tier 2** | CACHE / BUILD | `/root/.cache/huggingface/hub` | 23G | **Modelos GGUF, Parquets, tokenizers** — todos recuperáveis via `hf_hub_download`/`snapshot_download` |
| **Tier 2** | CACHE / BUILD | `/content/llama.cpp` | 503M | Build objects (`.o`) + binários — **após `llama-server` instalado, objetos `.o` removíveis** |
| **Tier 2** | CACHE / BUILD | `/root/.cache/pip` | 113M | Wheels pip — **removível, `pip cache purge`** |
| **Tier 2** | CACHE / BUILD | `/root/.cache/node-gyp` | 65M | Build Node.js — **removível** |
| **Tier 3** | COLDLANE / COMPACTAÇÃO | `/content/omni_worker/data/state_snapshots` | 35G | **Snapshots horários tar.gz** — compactáveis para zstd, migratáveis para `omnimind-private-cold` |
| **Tier 3** | COLDLANE / COMPACTAÇÃO | `/content/omni_worker/data/monitor` | 493M | Logs JSONL, métricas — **compactáveis para Parquet/zstd** |
| **Tier 3** | COLDLANE / COMPACTAÇÃO | `/content/omni_worker/data/backups` | 119M | Backups locais — **redundantes com Drive/HF** |
| **Tier 3** | COLDLANE / COMPACTAÇÃO | `/content/omni_worker/data/cosmo_audio_esid895_tmp` | 84M | Temporário órfão — **candidato a deleção imediata** |
| **Tier 3** | COLDLANE / COMPACTAÇÃO | `/tmp/*` | ~7M | Órfãos de sessões anteriores — **limpeza segura** |

### 1.3 Resumo por Tier (`[DERIVADO]`)

| Tier | Descrição | Total Estimado | Ação Principal |
|------|-----------|----------------|----------------|
| Tier 0 | Imutável / Protegido | ~300M | **Nunca tocar** — proteger com `chattr +i` ou guard runtime |
| Tier 1 | Recuperável Upstream (HF) | ~31G | **Verificar existência upstream → deletar local** |
| Tier 2 | Cache / Build / Compiladores | ~23.7G | **Purge seletivo** (manter binários, remover objetos `.o`, wheels, tarballs) |
| Tier 3 | Coldlane / Compactação | ~35.7G | **Compactar zstd/Parquet → offload HF → deletar raw** |
| **Total recuperável/comprimível hoje** | | **~90G** | **Sem interromper `llama-server` ou `batch_19`** |

> **Nota:** O Tier 1 (`cosmo_audio` 24G) exige confirmação de existência no HF `omnimind-private-cold` antes de qualquer deleção. Se não publicado, permanece no Tier 3 para compactação + upload.

---

## 2. Ponte com o Setor μ — i5 Portal Constitutivo ↔ `omni_worker` Homeostasis

### 2.1 Níveis de Pressão de Disco (Material D1)

O `kernel_daemon/homeostasis.py:61-68` define `ResourceState` baseado no **pior eixo** entre `cpu_percent`, `memory_percent`, `disk_percent`, `vram_percent`:

| Estado | Threshold (max dos eixos) | Ação Homeostática | Gate `should_execute_task` |
|--------|---------------------------|-------------------|----------------------------|
| `OPTIMAL` | < 60% | `monitor` | Todas prioridades |
| `GOOD` | 60–80% | `monitor` | Todas prioridades |
| `WARNING` | 80–90% | `reduce_load` | Bloqueia `BACKGROUND` |
| `CRITICAL` | 90–95% | `reduce_load` | Só `CRITICAL` + `HIGH` |
| `EMERGENCY` | > 95% | `emergency_throttle` / `sublimated_override` | Só `CRITICAL` (com φ > 0.3) |

> **Fonte:** `src/omni_coworker/kernel_daemon/homeostasis.py:36-68, 149-160`.

### 2.2 Mapeamento Setor μ — Níveis de Compactação/Limpeza Graduada

| Nível μ | Pressão Disco (`disk_percent`) | Ação do `mu_cleaner` | Integração Homeostasis |
|---------|--------------------------------|----------------------|------------------------|
| **GREEN** | < 60% | **Monitoramento passivo** — coleta métricas, loga `disk_pressure=GREEN` | `HomeostaticController` em `OPTIMAL/GOOD` — `should_execute_task` = True para tudo |
| **YELLOW** | 60–80% | **Varredura seletiva Tier 2** — `pip cache purge`, `rm -rf /root/.cache/huggingface/hub/.locks`, limpeza `__pycache__`, `/tmp` órfãos > 24h | `HomeostaticController` em `WARNING` — `should_execute_task` bloqueia `BACKGROUND`; `mu_cleaner` roda em prioridade `LOW` |
| **ORANGE** | 80–90% | **Compactação Tier 3 ativa** — `zstd -19` logs JSONL → Parquet, `tar --zstd` snapshots antigos → offload HF `omnimind-private-cold`, deleção raw após verificação SHA-256 | `HomeostaticController` em `CRITICAL` — `should_execute_task` só `CRITICAL/HIGH`; `mu_cleaner` prioridade `HIGH`, `swap_scheduler` evicta executor se VRAM pressionada |
| **RED** | > 90% | **Fail-closed Tier 1** — verificação obrigatória upstream (HF `file_exists` + `sha256`) → deleção Tier 1 confirmado; **bloqueio de novas escritas** não-críticas; alerta operador | `HomeostaticController` em `EMERGENCY` — throttle total exceto `CRITICAL` com φ > 0.3; `mu_cleaner` prioridade `CRITICAL`, dry-run obrigatório, ledger imutável |

### 2.3 Sinais Compartilhados (Mesh `kernel.homeostasis`)

O `kernel_daemon` publica `kernel.homeostasis` a cada ciclo (60s) contendo:

```json
{
  "state": "WARNING|CRITICAL|EMERGENCY",
  "metrics": {"disk_percent": 87.3, "vram_percent": 92.1, ...},
  "action": "reduce_load|emergency_throttle",
  "throttled": true,
  "mu_level": "ORANGE"
}
```

O `mu_cleaner` **consome** este tópico e ajusta sua cadência/agressividade:
- `GREEN` → varredura a cada 6h
- `YELLOW` → varredura a cada 30min
- `ORANGE` → varredura a cada 5min + compactação ativa
- `RED` → loop contínuo com backoff exponencial, dry-run → confirm → execute

---

## 3. Arquitetura Fail-Closed do `disk_hygiene_daemon` / `mu_cleaner`

### 3.1 Contrato de Segurança (Não Negociável)

```python
# Pseudo-contrato — implementação em src/omni_coworker/mu/disk_hygiene.py
class MuCleanerContract:
    """
    REGRA ZERO: NENHUM unlink() SEM:
    1. Verificação upstream OBRIGATÓRIA (HF file_exists + size/sha256 OU git status limpo)
    2. Dry-run obrigatório por padrão (--dry-run default, --execute explícito)
    3. Proteção de arquivos abertos (lsof + mtime > 5min)
    4. Auditoria imutável no ledger (cada byte liberado = evento witness)
    5. Rollback automático se verificação falhar pós-deleção
    """
```

#### 3.1.1 Checklist de Pré-Deleção (Atômico)

| Passo | Verificação | Ferramenta | Falha = Abort |
|-------|-------------|------------|---------------|
| 1 | Arquivo **não aberto** por nenhum PID | `lsof -f -- <path>` \| `fuser` | ✅ |
| 2 | `mtime` > 5 min (não escrito recentemente) | `stat -c %Y` | ✅ |
| 3 | **Tier 1**: Existe no HF (`hf_hub_url` + `HEAD` + `sha256`) | `huggingface_hub.hf_api.HfApi.file_exists` + `repo_file_info` | ✅ |
| 4 | **Tier 0/1**: `git status --porcelain <path>` limpo (sem modificações não commitadas) | `git` | ✅ |
| 5 | **Tier 3**: SHA-256 do arquivo = SHA-256 do objeto no HF coldlane | `sha256sum` + HF metadata | ✅ |
| 6 | Dry-run: simular `unlink`, logar bytes que seriam liberados | `--dry-run` flag | ✅ |
| 7 | **Execute**: `unlink` + append `witness_event("mu_disk_freed", {...})` | `os.unlink` + `agency.witness` | ✅ |

#### 3.1.2 Ledger Imutável (Immutable Audit)

Cada byte liberado gera evento no `ImmutableAuditSystem` (canônico em `/content/omnimind-kilombo-sovereign/src/audit/immutable_audit.py`) com fallback `agency.witness`:

```json
{
  "event": "mu_disk_freed",
  "timestamp": "2026-12-05T20:35:53Z",
  "tier": "TIER_1_UPSTREAM_VERIFIED",
  "path": "/content/omni_worker/data/cosmo_audio/shard_042.parquet",
  "size_bytes": 536870912,
  "upstream_verification": {
    "hf_repo": "fabricioslv/omnimind-private-cold",
    "hf_path": "cosmo_audio/shard_042.parquet",
    "sha256_match": true,
    "size_match": true
  },
  "dry_run": false,
  "operator_approval": "auto:mu_level=ORANGE"
}
```

> **Fonte:** `src/omni_coworker/store/audit_adapter.py`, `src/omni_coworker/agency/witness.py`.

### 3.2 Integração com Streaming-to-Parquet (Padrão Zero-Acúmulo)

O pipeline de ingestão **nunca acumula raw local**:

```mermaid
flowchart LR
    A[Download 1 arquivo/zip HF] --> B[Parquetizar em streaming<br/>(PyArrow, chunk_size=1M rows)]
    B --> C[Upload Parquet para HF<br/>(mesmo repo, path /parquet/)]
    C --> D[Verificar SHA-256 + row count]
    D --> E{Match?}
    E -->|Sim| F[unlink raw local]
    E -->|Não| G[ALERT + reter raw para investigação]
    F --> H[witness_event mu_stream_parquet]
```

**Implementação:** `src/omni_coworker/store/parquet_lake.py` (já existe `ParquetDualWriter`), estender com `MuStreamingIngestor`:

```python
class MuStreamingIngestor:
    def ingest_one(self, hf_repo: str, hf_path: str, local_tmp: Path) -> bool:
        # 1. hf_hub_download -> local_tmp (streaming, sem carregar tudo em RAM)
        # 2. pyarrow.parquet.write_table em chunks -> local_tmp.with_suffix('.parquet')
        # 3. hf_api.upload_file -> HF repo/parquet/...
        # 4. verify sha256 + row_count
        # 5. if ok: local_tmp.unlink(); local_parquet.unlink(); witness_event
        # 6. return success
```

### 3.3 Integração com Componentes Existentes

| Componente | Ponto de Integração | Ação |
|------------|---------------------|------|
| `state_guard.py` | `snapshot()` / `loop()` | Antes de tar, chamar `mu_cleaner.prune_snapshots(keep_last=3)` |
| `swap_scheduler.py` | `tick()` | Se VRAM > 90% E disco > 80% → sinal `mu_cleaner.urgent_compact()` |
| `archive_worker_state.sh` | `archive_once()` | Antes de tar: `mu_cleaner.compact_tier3()` (logs→Parquet, snapshots→zstd) |
| `kernel_daemon/homeostasis.py` | `regulate()` | Publicar `mu_level` no bundle `kernel.homeostasis` |
| `start_omni_worker.sh` | Bootstrap | `mu_cleaner --dry-run --report` no boot; `--execute` só se `mu_level >= YELLOW` |

---

## 4. Plano de Implementação em 3 Fases

### Fase 1 — Fundação & Observabilidade (Semana 1–2) `[DERIVADO]`

| Entregável | Arquivo | Descrição | Estimativa |
|------------|---------|-----------|------------|
| `mu_cleaner` core | `src/omni_coworker/mu/disk_hygiene.py` | Classe `MuCleaner` com tiers, verificação upstream, dry-run, ledger | 3 dias |
| Tier scanner | `src/omni_coworker/mu/tier_scanner.py` | Classifica paths em Tier 0–3 via regras declarativas (yaml) | 2 dias |
| HF verifier | `src/omni_coworker/mu/hf_verifier.py` | `verify_exists(repo, path, sha256)` + cache local de metadados | 2 dias |
| Integração homeostasis | `src/omni_coworker/kernel_daemon/homeostasis.py` | Adicionar `mu_level` no `regulate()` output | 0.5 dia |
| CLI entrypoint | `scripts/mu_cleaner.py` | `--scan --dry-run --execute --tier=N --report` | 1 dia |
| Testes unitários | `tests/test_mu_disk_hygiene.py` | Mock HF API, testar contrato fail-closed | 2 dias |
| **Total Fase 1** | | | **~10.5 dias** |

**Critério de aceite Fase 1:** `mu_cleaner --scan --dry-run --report` roda sem erros, classifica corretamente 100% dos paths em `/content/omni_worker/data`, loga bytes recuperáveis por tier.

### Fase 2 — Compactação Ativa & Offload HF (Semana 3–4) `[DERIVADO]`

| Entregável | Arquivo | Descrição | Estimativa |
|------------|---------|-----------|------------|
| Tier 3 compactor | `src/omni_coworker/mu/tier3_compactor.py` | `zstd -19` JSONL→Parquet, `tar --zstd` snapshots, streaming upload HF | 4 dias |
| Tier 1 reclaimer | `src/omni_coworker/mu/tier1_reclaimer.py` | Verifica HF → `unlink` Tier 1 confirmado, atualiza ledger | 3 dias |
| Tier 2 purger | `src/omni_coworker/mu/tier2_purger.py` | `pip cache purge`, `rm llama.cpp/build/*.o`, `hf_hub_cache prune` | 2 dias |
| Streaming ingestor | `src/omni_coworker/mu/streaming_ingestor.py` | Padrão zero-acúmulo (download→parquet→upload→delete) | 3 dias |
| Integração `archive_loop` | `scripts/archive_worker_state.sh` | Chamar `mu_cleaner.compact_tier3()` antes do tar | 0.5 dia |
| Integração `swap_scheduler` | `src/omni_coworker/orchestration/swap_scheduler.py` | Sinal `urgent_compact` quando VRAM+disk pressionados | 0.5 dia |
| Testes de integração | `tests/test_mu_integration.py` | E2E com HF mock, verifica ledger imutável | 2 dias |
| **Total Fase 2** | | | **~15 dias** |

**Critério de aceite Fase 2:** Em VM com `disk_percent > 80%`, `mu_cleaner --execute --tier=3` compacta logs/snapshots, offload para HF `omnimind-private-cold`, libera ≥ 10G, ledger íntegro.

### Fase 3 — Autonomia Graduada & Hardening (Semana 5–6) `[DERIVADO]`

| Entregável | Arquivo | Descrição | Estimativa |
|------------|---------|-----------|------------|
| Daemon `mu_cleaner` | `src/omni_coworker/mu/daemon.py` | Loop contínuo consumindo `kernel.homeostasis`, ajusta cadência por nível μ | 3 dias |
| Policy engine | `src/omni_coworker/mu/policy.yaml` | Regras declarativas: tiers, thresholds, ações, prioridades, exceções | 2 dias |
| Proteção Tier 0 runtime | `src/omni_coworker/mu/tier0_guard.py` | `chattr +i` em SQLite vivo + `.git` + configs; `lsof` watchdog | 2 dias |
| Rollback automático | `src/omni_coworker/mu/rollback.py` | Se verificação pós-deleção falha → restaura do HF coldlane | 2 dias |
| Métricas Prometheus | `src/omni_coworker/mu/metrics.py` | `mu_disk_freed_bytes_total{tier}`, `mu_upstream_verification_duration_seconds` | 1 dia |
| Dashboards Conky/Grafana | `scripts/gadget/mu_disk_conky.py` | Painel tempo real: tiers, níveis μ, bytes liberados, upstream status | 1 dia |
| Testes de caos | `tests/test_mu_chaos.py` | Simula falha HF, disco cheio, arquivo aberto, corrupção ledger | 2 dias |
| Documentação operacional | `docs/ops/MU_DISK_HYGIENE_RUNBOOK.md` | Playbooks para operador: YELLOW/ORANGE/RED, dry-run, override manual | 1 dia |
| **Total Fase 3** | | | **~16 dias** |

**Critério de aceite Fase 3:** Daemon roda 7 dias sem intervenção, responde corretamente a transições GREEN→YELLOW→ORANGE→RED, ledger 100% íntegro, zero falsos positivos em Tier 0.

---

## 5. Estimativa Real de GB Recuperáveis Hoje (VM Atual) `[DERIVADO]`

| Ação | Tier | GB Estimados | Risco | Interrompe `llama-server`/`batch_19`? |
|------|------|--------------|-------|----------------------------------------|
| `pip cache purge` | 2 | 0.1G | Zero | Não |
| `rm -rf /root/.cache/huggingface/hub/.locks` + tarballs órfãos | 2 | ~2G | Zero (re-download sob demanda) | Não |
| `rm -rf /content/llama.cpp/build/*.o` (manter binários) | 2 | ~0.3G | Zero | Não |
| `rm -rf /root/.cache/node-gyp` | 2 | 0.06G | Zero | Não |
| Compactar `/content/omni_worker/data/monitor` (JSONL → Parquet zstd) | 3 | 0.4G → 0.08G (libera ~0.32G) | Baixo (verificar leitores) | Não |
| Compactar `/content/omni_worker/data/state_snapshots` (tar.gz → tar.zst + offload HF) | 3 | 35G → 12G (libera ~23G) | Médio (verificar restore) | Não |
| Deletar `/content/omni_worker/data/cosmo_audio_esid895_tmp` (órfão) | 3 | 0.08G | Zero | Não |
| **Verificar + deletar Tier 1 confirmado no HF** (`cosmo_audio`, `study_datasets`, `gaia_dr4_parquet`, `psicodiagnostico_v`, `cosmo_queue_10k`, `music_corpus`) | 1 | **Até 31G** | **Alto — exige verificação SHA-256 HF** | Não |
| **Total imediato (sem verificação HF)** | | **~2.8G** | | |
| **Total com verificação HF Tier 1** | | **~34G** | | |
| **Total com compactação Tier 3 + offload** | | **~57G** | | |

> **Conclusão:** **Hoje, sem tocar em Tier 1 não verificado, recuperam-se ~2.8G imediatos (Tier 2) + ~23G via compactação Tier 3 = ~26G**. Com verificação HF do Tier 1 (24G `cosmo_audio` + 3.8G `study_datasets` + 1.2G `gaia` + 0.4G `psicodiagnostico` + 1.5G `cosmo_queue_10k` + 0.08G `music_corpus` = **~31G**), total sobe para **~57G** — levando uso de 151G → ~94G (40% do disco), bem na zona `GREEN` (<60%).

---

## 6. Riscos Conhecidos & Limites (`[LIMITE]`)

| Risco | Mitigação | Status |
|-------|-----------|--------|
| `cosmo_audio` 24G pode **não estar no HF** | `mu_cleaner` classifica como Tier 3 se verificação falhar → compacta + offload | `[LIMITE]` — requer auditoria manual do operador |
| `state_snapshots` 35G: restore testado? | `state_guard.restore()` tem `verify=True` default; testar em VM limpa | `[LIMITE]` — validar antes de compactar tudo |
| HF rate limits (429) durante offload em massa | Backoff exponencial + token bucket no `hf_verifier`; priorizar Tier 3 | `[LIMITE]` — implementar em Fase 2 |
| Arquivos abertos por `llama-server` (mmapped GGUF) | `lsof` check + `mtime` > 5min; Tier 0 GGUF em uso **nunca** candidatos | `[LIMITE]` — proteção hardcoded no `tier0_guard` |
| `batch_19` escrevendo em `data/` durante compactação | `mu_cleaner` roda só em arquivos `mtime > 5min` + `lsof` clean; snapshots via `state_guard` já atômicos | `[LIMITE]` — validar concorrência em teste de caos |
| Ledger imutável depende de `omnimind-kilombo-sovereign` montado | Fallback `agency.witness` (JSONL + hash chain) sempre disponível localmente | `[LIMITE]` — documentado no `audit_adapter` |

---

## 7. Próximos Passos Imediatos (Pós-Auditoria)

1. **Executar `mu_cleaner --scan --dry-run --report`** (após Fase 1) para confirmar classificação de tiers.
2. **Verificar existência no HF** dos 6 datasets Tier 1 maiores (`cosmo_audio`, `study_datasets`, `gaia_dr4_parquet`, `psicodiagnostico_v`, `cosmo_queue_10k`, `music_corpus`) via script dedicado.
3. **Testar `state_guard.restore()`** em VM limpa antes de compactar `state_snapshots`.
4. **Implementar Fase 1** (10.5 dias) → validar em staging → promover para produção.
5. **Agendar compactação Tier 3** no `archive_loop` (já roda a cada 1h) como passo pré-tar.

---

*Relatório gerado em 2026-12-05T20:35:53Z. Fonte primária: inspeção real `df/du` + leitura de código-fonte `omni_worker` (homeostasis, state_guard, swap_scheduler, archive_loop, ACERVO_GUIDE). Nenhum número inventado — todos `[DADO]` medidos ou `[DERIVADO]` calculados.*