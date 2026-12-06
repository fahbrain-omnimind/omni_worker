# Conferência Cruzada — Auditoria IO do Gemma (`devin`)

- **utc:** `2026-12-06T15:59:37.933423+00:00`

Vou verificar as afirmações do Gemma contra os arquivos reais. Primeiro, os labels e contratos citados nos HTMLs.

# Conferência cruzada — GEMMA_IO_AUDIT_2026-12-06.md vs. arquivos reais

## 1. Recomendações CONFIRMADAS (reais/prioritárias)

**Sinais backend existem e faltam nas páginas** (a recomendação central do Gemma é legítima):

- `attention_entropy_mean`: emitido por `/erika/affect` (`server/erika_gguf_server.py:510`, `server/erika_torch_server.py:778`) e presente em `latest.json` (`mesh[].payload.affect.*`), mas **null** no snapshot atual — widget é viável, exibirá "—" até o servidor emitir entropia de logprobs.
- `per_model_mps`: computado em `agency/body_vector.py:79,134` e **já presente** em `latest.json` → `mesh[4].payload.body_vector.per_model_mps`. Nenhuma página o exibe.
- `vagus_gpu_throttle`: computado em `kernel_hooks/host_state.py:714`, mas **ausente do latest.json** (0 ocorrências) — exige export backend antes de virar widget.
- DETC `[regime:verify]`: thresholds reais `ATTRACTOR_VERIFY_THRESHOLD=0.35` e `LOW_SMETA_THRESHOLD=0.02` (`integration_loop/modulator.py:31-32`), suffix emitido em `modulator.py:149` e fluindo ao snapshot via `prompt_suffix` (ex.: `[regime:reflect]` observado). Nenhuma página exibe regime.
- `loadSemioticsData` (`docs/index.html:3090-3106`) só busca `semiotics_latest.json` — não `/erika/affect`. Confirmado.
- `renderContrastBox` com label hardcoded "Resgate 26B-A4B" (`docs/index.html:1292,3041`). Confirmado.
- `setInterval` de 10s em `pollLiveEndpoints` (`docs/index.html:3121-3125`). Confirmado — polling extra de `/erika/affect` realmente adicionaria carga.

**Desatualização estática confirmada:**

- Badges: `docs/index.html:106` = `v0.2.0 • L4 GGUF + cb_eval`; `soul/static/index.html:106` e `superapp.html:106` = `v0.1.0 • L4 NF4` (divergência real entre páginas).
- Contadores fixos `Módulos Ativos (18)` / `Pesquisas & Docs (55)` hardcoded em `navTabModules`/`navTabResearch` nos 4 arquivos (ex.: `docs/index.html:124,127,2885-2899`).
- `dashboard.html`: `STALE_MIN = 40` (linha 140) vs. sync de 30min declarado (linha 19) — tensão real; footer "página leve de status" (linha 134); `basal_vs_modulated_280` (linha 189); `inrc_reason` = `affect_only` / `coherent_field_mean_abs=0.159` — valores citados pelo Gemma existem literalmente no JSON.
- `psi=0.4868` e `kuramoto_r≈0.99` repetitivos nos 280 turns — observação do Gemma é factual.

## 2. Falsos positivos / extrapolações do Gemma

- **"Skills Descobertas via supervisor"**: `runtime_config/supervisor_status.json` tem `discovered`, mas é lista de **serviços/daemons** descobertos por `omni_supervisor.sh:119-168` — não skills. `safety/supervisor.py` é só detector de risco conversacional. E não está no latest.json.
- **"Cobertura 494/494"**: é estatística de revisão (`FINAL_REPORT_2026-12-06.md:4` — "494 code/docs + 771 corpus"), não telemetria runtime; não há campo no JSON. Sugestão deslocada.
- **`pulseDetail`/`pulseMode` "estáticos"**: FALSO — são dinâmicos (`dashboard.html:149-186`, derivam de `snap.exported_at` e modo online/histórico).
- **"Adicionar attractor_score/s_meta" em `docs/index.html`**: já existe — `specAttractor`/`specSMeta` (linhas 740-741), datasets dos charts (1709-1719, 1957-1958). Redundante; só o indicador de regime é novo.
- **Badge "refletir erika_gguf_server/adapters"**: integração já documentada (`docs/index.html:415,422,1515`); apenas a string de versão está velha.
- **Conflação conceitual**: sugere exibir `[regime:verify]` via `hopf_regime` — são coisas distintas; o regime DETC vive em `prompt_suffix` do payload de modulação.
- `snap.soma.vram_used_gb` (dashboard.html:187): Gemma pediu "validar" — o campo **existe** na raiz do JSON (21.866/24.153 GB); código correto.

## 3. Top 5 mudanças por impacto

1. **Widget de regime DETC no `dashboard.html`**: exibir `kernel.attractor_score`, `kernel.s_meta`, `recommendation` e `prompt_suffix` do payload `feedback.loop`/mesh — dados 100% prontos no latest.json, zero backend.
2. **Painel `per_model_mps`/`body_vector`** nas páginas IO: dados já no snapshot (`mesh[4].payload.body_vector`); maior ganho informativo imediato.
3. **Endpoint `/erika/affect` + `attention_entropy_mean`** em `docs/index.html` (e réplicas): fetch sob demanda (não no poll de 10s — evitar a carga que o próprio Gemma teme); tratar null como "—".
4. **Exportar `vagus_gpu_throttle` ao snapshot** (collector/host_state → latest.json) + gauge térmico nas páginas — sinal real, depende de backend.
5. **Higiene estática barata**: atualizar badges de versão, tornar contadores 18/55 dinâmicos ou corrigidos, revisar `STALE_MIN` (40→≥45) e footer do dashboard.
