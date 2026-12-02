# Recomendações PyPhi 2.0 (`2.0.0rc4`) para `omni_worker`

**Data:** 2026-12-02
**Escopo:** Análise da documentação oficial (`https://pyphi.readthedocs.io/en/latest/`) e verificação empírica no venv `/tmp/pyphi2_venv` (`pyphi==2.0.0rc4`, Python 3.14) sobre a TPM empírica de 6 nós (`SYSTEM_PHI_NODES` em `src/omni_coworker/psychoanalysis/system_blanket.py`).

---

## 1. Achados Técnicos Verificados

### 1.1 Configuração, `formalism.iit.version` e Presets (`configure`, `earlier-versions`)
- **[DADO]** O default de `pyphi 2.0.0rc4` é `pyphi.config.formalism.iit.version == "IIT_4_0_2026"` e `pyphi.config.precision == 13` (output direto do venv `/tmp/pyphi2_venv`).
- **[DADO]** Documentação (`https://pyphi.readthedocs.io/en/latest/howto/configure.html`): `pyphi.config` possui 3 camadas (`formalism`, `infrastructure`, `numerics`). Escritas devem usar o caminho flat (`pyphi.config.precision = 6`) ou `with pyphi.config.override(...):`. Alterar `formalism.iit.version` isoladamente levanta `ConfigurationError`; é obrigatório aplicar o preset completo.
- **[DADO]** Chaves que mudam nos presets verificados em `/tmp/pyphi2_venv`:
  - `pyphi.iit3` altera `iit` (16 campos) e `precision` (`13` → `6`); `actual_causation` permanece igual:
    - `version`: `IIT_4_0_2026` → `IIT_3_0`
    - `mechanism_phi_measure`: `GENERALIZED_INTRINSIC_DIFFERENCE` → `EMD`
    - `system_phi_measure`: `INTRINSIC_INFORMATION` → `GENERALIZED_INTRINSIC_DIFFERENCE`
    - `ces_measure`: `SUM_SMALL_PHI` → `EMD`
    - `mechanism_partition_scheme`: `JOINT_PARTITION_ALL` → `JOINT_BIPARTITION`
    - `system_partition_scheme`: `DIRECTED_SET_PARTITION` → `DIRECTED_BIPARTITION`
    - `distinction_phi_normalization`: `NUM_CONNECTIONS_CUT` → `NONE`
    - `background_conditioning`: `CAUSAL_MARGINALIZATION` → `CONDITION_CURRENT_STATE`
    - `single_micro_nodes_with_selfloops_have_phi`: `True` → `False`
    - `mip_tie_resolution`: `['NORMALIZED_PHI', 'NEGATIVE_PHI']` → `['PHI', 'PARTITION_LEX']`
    - `purview_tie_resolution`: `'PHI'` → `['PHI', 'PURVIEW_SIZE']`
    - `sia_tie_resolution`: `['NORMALIZED_PHI', 'NEGATIVE_PHI', 'PARTITION_LEX']` → `['PHI', 'PARTITION_LEX']`
    - `precision`: `13` → `6`
  - `pyphi.iit4_2023` altera apenas `iit`:
    - `version`: `IIT_4_0_2026` → `IIT_4_0_2023`
    - `system_phi_measure`: `INTRINSIC_INFORMATION` → `GENERALIZED_INTRINSIC_DIFFERENCE`
    - (Não altera `precision`; se aplicado após `iit3`, `precision` permanece `6` até ser restaurado para `13`, conforme `earlier-versions.html`.)
- **[DADO]** `formalism="IIT_3_0"` exige o extra `pyphi[emd]` (`pot>=0.9.5` no `METADATA` do wheel). No venv `/tmp/pyphi2_venv` (instalado sem `[emd]`), `pyphi.analyze(..., formalism="IIT_3_0")` falhou com `ModuleNotFoundError: Please re-install PyPhi with pyphi[emd] to use this feature.`

### 1.2 Estimativa de Custo (`estimate-cost`) e Impacto de `compute="sia"`
- **[DADO]** `pyphi.cost.estimate_analysis(sub)` na TPM empírica de 6 nós (`SYSTEM_PHI_NODES`, `dirichlet_eps=0.5`, `shared_workspace.sqlite`):
  - **IIT 4.0 (`IIT_4_0_2026`) full (default):** `6` unidades, `64` estados, `7,896` partições de sistema, `128` avaliações de estado especificado, `63` mecanismos, `7,938` avaliações de purview, **`21,104,202` sweeps de partição de mecanismo**, relações `closed form` (`~10^18` possíveis), `Capped=False`.
  - **IIT 4.0 `compute="sia"`:** `7,896` partições de sistema, `128` avaliações de estado especificado, **0** sweeps de mecanismo (`Capped=False`).
  - **IIT 3.0 (`IIT_3_0`) full:** `62` partições de sistema, `63` mecanismos, `7,938` avaliações de purview, **`522,046` sweeps de partição de mecanismo**.
  - **IIT 3.0 `compute="sia"`:** `estimate_analysis` reporta apenas `62` partições de sistema, mas na execução real (`pyphi/formalism/iit3/__init__.py:_sia`), `_sia` ainda chama `_ces(system)` para calcular a EMD entre constelações.
- **[DADO]** Benchmark real de tempo na mesma TPM de 6 nós (`/tmp/pyphi2_venv`, `parallel=False`):
  - `pyphi.analyze(sub, last_state, formalism="IIT_4_0_2026", compute="sia")`: **`0.8067s`** (`phi=0.000000`).
  - `pyphi.analyze(sub, last_state, formalism="IIT_4_0_2023", compute="sia")`: **`0.6471s`** (`phi=0.000000`).
  - `pyphi.sweep(sub, states=[4 estados], formalisms=["IIT_4_0_2026", "IIT_4_0_2023"], compute="sia", parallel=False)`: **`5.41s`** (8 células).
  - Análise completa (`IIT_4_0_2026` + `IIT_4_0_2023` sem `compute="sia"`, PID `339604` do benchmark anterior): ainda rodando após **>24 minutos** de CPU a 99.6%.
- **[DADO]** Nos 4 estados testados (`(1,0,0,0,1,0)`, `(1,0,0,0,0,0)`, `(0,0,0,0,0,0)`, `(1,1,1,1,1,1)`), tanto `IIT_4_0_2026` quanto `IIT_4_0_2023` retornaram `phi=0.0`, `is_irreducible=False` — inclusive no estado `(1,0,0,0,1,0)` onde `data/dashboard/system_blanket_analysis.json` (`pyphi 1.2.0`, IIT 3.0) registra `phi=2.591209`.

### 1.3 Paralelismo, Cache e Ausência de GPU (`parallel`, `cache`)
- **[DADO]** Paralelismo (`https://pyphi.readthedocs.io/en/latest/howto/parallel.html`): desligado por padrão (`pyphi.config.parallel = False`). `analyze(..., parallel=True)` ativa paralelismo via `joblib` nos níveis úteis de uma análise única; `parallel_workers=-1` usa todos os cores (12 neste host). Para redes pequenas, a doc recomenda benchmarkar sequencial vs paralelo devido ao overhead de dispatch. Backend `dask` disponível via `pyphi[cluster]`.
- **[DADO]** Cache (`https://pyphi.readthedocs.io/en/latest/howto/cache.html`): `cache_repertoires=True` e `cache_potential_purviews=True` por padrão (em memória, limitados por `memory_ceiling_percentage=50` ou `memory_ceiling_bytes`). Cache em disco (`disk_cache_results=False` por padrão) persiste SIA/CES em `__pyphi_cache__/`, mas exige working tree limpo se PyPhi vier de checkout git (wheels instalados usam a versão do pacote).
- **[DADO]** GPU/CUDA: `pyphi==2.0.0rc4` não possui dependências nem código CUDA/GPU. Verificado no venv `/tmp/pyphi2_venv`: `torch=False`, `cupy=False`, `jax=False`, `numba=False`, e busca por `cuda|cupy|torch|gpu` em `/tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/` retornou zero caminhos de execução GPU.

### 1.4 Equivalente de `major_complex` no PyPhi 2.0 (`migration-2.0`)
- **[DADO]** Documentação (`https://pyphi.readthedocs.io/en/latest/migration/migration-2.0.html`):
  - `pyphi.compute.major_complex(network, state)` (1.x) → `substrate.maximal_complex(state, formalism="IIT_3_0")` (2.0), que busca todos os subconjuntos de `substrate` e retorna um `Complex` (com `.sia`) ou null complex falsy.
  - `pyphi.compute.sia(subsystem).phi` (1.x) → `pyphi.analyze(substrate, state, formalism=..., compute="sia").phi` (ou `.sia.phi` quando `compute=None`).
  - Atenção: `substrate.complexes(state)` no 2.0 corresponde ao antigo `compute.condensed` (complexos não-sobrepostos), e pode retornar lista vazia.

---

## 2. Recomendações Concretas para `omni_worker`

### Recomendação 1 — NÃO migrar `compute_phi_empirical` em produção para `pyphi 2.0.0rc4` agora; manter `pyphi 1.2.0` como baseline estável e preparar camada de compatibilidade
- **[DADO]** `omni_worker/.venv` roda `pyphi 1.2.0` em Python 3.13 com shim em `_try_import_pyphi()` (`worker_blanket_empirical.py:111-133`), e `pyphi 2.0.0rc4` ainda é *release candidate* exigindo `Requires-Python >= 3.13`, `numpy` 2.x, `scipy >= 1.15`, `pandas >= 2.0.0` e `pot >= 0.9.5` (`pyphi[emd]`) para IIT 3.0.
- **[DADO]** A própria doc oficial (`earlier-versions.html`, `migration-2.0.html`) informa que valores IIT 3.0 entre PyPhi 1.x e 2.0 concordam apenas até `~1e-5` (diferindo na 6ª casa decimal em exemplos publicados).
- **[INTERPRETAÇÃO]** Migrar agora introduziria risco de quebra de dependências no `.venv` principal (ex.: `bottleneck`/TensorFlow/NumPy no ambiente atual) e exigiria re-validar todos os baselines (`system_blanket_analysis.json`, testes em `tests/`) por ganho imediato pequeno no cálculo IIT 3.0. A migração deve ocorrer apenas após o release final `2.0.0` (não `rc4`), em PR isolado com `pyphi[emd]` e testes de paridade com tolerância `1e-5`.

### Recomendação 2 — Adotar `IIT_4_0_2026` (`compute="sia"`) apenas como métrica ADICIONAL experimental (dual-report), nunca como substituto do `IIT_3_0`
- **[DADO]** Em 4 estados da TPM real de 6 nós — incluindo `(1,0,0,0,1,0)` onde `IIT 3.0` mede `Φ = 2.591209` — `IIT_4_0_2026` e `IIT_4_0_2023` retornaram `φ_s = 0.0` (`is_irreducible = False`), cortando `{hw_cpu, hw_ram}` do restante com custo zero na partição direcionada.
- **[DADO]** Com `compute="sia"`, cada chamada `IIT_4_0_2026` custa apenas `~0.81s` (vs `>24 min` na análise completa).
- **[INTERPRETAÇÃO]** Substituir `IIT 3.0` por `IIT 4.0` zeraria o sinal atual do dashboard sem ganho interpretativo, pois a dinâmica empírica com suavização de Dirichlet produz partições direcionadas de `φ_s = 0.0` sob IIT 4.0. Por outro lado, rodar `IIT_4_0_2026` com `compute="sia"` em paralelo/offline (em venv separado ou após migração) como campo adicional (`phi_iit4_sia`, `is_irreducible_iit4`) custa `< 1s` por estado e permite acompanhar se o sistema atinge irredutibilidade forte no critério 2026.

### Recomendação 3 — Instituir `pyphi.cost.estimate_analysis` como gate obrigatório pré-execução em scripts offline/sweeps
- **[DADO]** Na TPM de 6 nós, `estimate_analysis(sub)` levou `< 1s` e revelou imediatamente a diferença de 4 ordens de grandeza entre `compute=None` (`21,104,202` sweeps de mecanismo em IIT 4.0) e `compute="sia"` (`0` sweeps de mecanismo, `7,896` partições de sistema), além de `Capped=False`.
- **[INTERPRETAÇÃO]** Sempre que o pipeline migrar ou usar PyPhi 2.0 (especialmente se `SYSTEM_PHI_NODES` crescer de 6 para 7–8 nós, ou ao usar `pyphi.sweep`), os scripts em `scripts/` devem chamar `pyphi.cost.estimate_analysis(sub, compute=...)` antes de executar e abortar/rejeitar `compute=None` acima de um teto explícito (ex.: `mechanism_partition_sweeps > 1_000_000` ou `capped=True`), evitando runs cegos de horas.

### Recomendação 4 — Usar `compute="sia"` (sistema inteiro) no lugar de `major_complex` quando o objetivo for apenas Φ do sistema completo
- **[DADO]** Em `worker_blanket_empirical.py:424`, `compute_phi_empirical` hoje chama `pyphi.compute.major_complex(net, state_tuple)`, que testa todos os $2^n - 1$ subconjuntos (63 subconjuntos para 6 nós), embora no resultado de `system_blanket_analysis.json` o `major_complex` tenha sido o sistema inteiro (todos os 6 nós).
- **[DADO]** No PyPhi 2.0, existem dois caminhos distintos:
  1. `substrate.maximal_complex(state, formalism=...)`: equivalente exato de `major_complex` (busca em todos os subconjuntos).
  2. `pyphi.analyze(substrate, state, formalism=..., compute="sia")`: avalia **apenas o sistema inteiro** (ou `subset=`) e, em IIT 4.0, omite CES/distinções/relações (`0.81s` vs `>24 min`).
- **[INTERPRETAÇÃO]** Quando o objetivo do experimento for medir a integração do blanket completo (`SYSTEM_PHI_NODES` inteiro) — e não descobrir qual subconjunto é o complexo máximo — usar `compute="sia"` no PyPhi 2.0 (ou `pyphi.compute.sia(Subsystem(net, state))` no 1.2.0 atual) reduz drasticamente o custo sem perder o valor de integração do sistema inteiro. Se a descoberta de sub-complexos continuar sendo requisito científico (como na definição atual de `compute_phi_empirical`), manter `major_complex` / `maximal_complex`.

### Recomendação 5 — Configurar `disk_cache_results=True` e `clear_system_caches_after_computing_sia=True` em sweeps longos, mantendo `parallel=False` para `compute="sia"` unitário
- **[DADO]** `pyphi.config.parallel = False` é o padrão; em 6 nós com `compute="sia"`, a execução sequencial levou `0.65–0.81s` por estado e um sweep de 8 células levou `5.41s`. A doc (`parallel.html`) alerta que o overhead de spawn/serialização pode tornar redes pequenas mais lentas em paralelo.
- **[DADO]** `disk_cache_results=True` (em `cache.html`) evita recomputar SIA/CES idênticos entre sessões usando chave baseada em substrato + estado + config + versão do pacote.
- **[INTERPRETAÇÃO]** Para chamadas unitárias de API/ciclo (`compute="sia"` em 6 nós), manter `parallel=False`. Para sweeps offline sobre múltiplos estados/formalismos (`pyphi.sweep(..., parallel=True)`), habilitar paralelismo no nível do `sweep` e ativar `disk_cache_results=True` com `clear_system_caches_after_computing_sia=True` para conter RAM em loops longos.
