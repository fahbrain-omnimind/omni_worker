# Avaliação Técnica: PyPhi 2.0 (`2.0.0rc4`) / IIT 4.0 vs. Baseline IIT 3.0 (`PyPhi 1.2.0`)

**Data:** 2026-12-02  
**Brief:** [TASK_AGY_PYPHI2.md](file:///content/omni_worker/staging/opencode_fork_20261202/TASK_AGY_PYPHI2.md)  
**Escopo:** Somente leitura nos repositórios; ambiente isolado em `/tmp/pyphi2_venv`.

---

## 1. Veredito Executivo

- **Instalação e compatibilidade Python:** `[DADO]` `pyphi>=2.0.0rc4` **recusa Python 3.12** (`2.0.0rc1`–`2.0.0rc4` declaram `Requires-Python >=3.13`, o inverso do `1.2.0` que quebrava no `3.13`). No ambiente `/tmp/pyphi2_venv` (criado com `uv venv --python python3`, CPython `3.14.9`; `python3` do sistema é `3.13.16`), `pyphi==2.0.0rc4` instalou sem erros.
- **Importação e API:** `[DADO]` Importa normalmente (`PYPHI_WELCOME_OFF=1`). Os formalismos `IIT_4_0_2026` (padrão) e `IIT_4_0_2023` funcionam com as dependências padrão. O formalismo `IIT_3_0` falha sem o extra opcional `pyphi[emd]` (`ModuleNotFoundError: No module named 'ot'`).
- **GPU:** `[DADO]` **NÃO** há suporte a GPU/CUDA/CuPy/PyTorch/JAX. Todo o paralelismo é exclusivamente CPU (`local_process`, `local_thread`, `dask`).
- **Benchmark no TPM real (6 nós `system_blanket`):** `[DADO]`
  - `compute="sia"` (`φₛ`, sem varrer os 21,1M cortes de mecanismos): **`φₛ = 0,007834`** em **`20,134 s`** (`IIT_4_0_2026`, `last_state=(0,0,0,0,1,0)`), com o mesmo MIP da análise IIT 3.0 (`hw_cpu` → demais 5 nós). No estado do JSON histórico `(1,0,0,0,1,0)`, `φₛ = 0,000000` em `0,708 s` (*short-circuit*).
  - Análise completa (`phi` + `big_phi` + `ces`): estimada em `21.104.202` varreduras de partições de mecanismos (`~933 s` no hardware de referência de `pyphi.cost`); no nosso Xeon 12-core rodou **sequencialmente em 1 núcleo** porque `mechanisms = 63 < sequential_threshold = 64` e foi encerrada em **26,5 min** (dentro do teto de 30 min do brief) sem concluir.
- **Recomendação:** `[INTERPRETAÇÃO]` **Manter `PyPhi 1.2.0` (IIT 3.0) como baseline oficial do artigo**; não migrar o pipeline principal enquanto `2.0` estiver em *release candidate* e sem comparabilidade numérica direta. Opcionalmente, rodar `pyphi.analyze(..., compute="sia")` em paralelo (`~20 s` em 6 nós) ou análise completa em 4 nós (`~3,8 s`) como camada complementar rotulada explicitamente como `IIT 4.0`.

---

## 2. Instalação, Dependências e Requisito de Python

`[DADO]` Tentativa com `/usr/bin/python3.12` (`3.12.3`):
- `python3.12 -m venv` falhou por ausência de `python3.12-venv` (`ensurepip`).
- Via `uv venv --python python3.12 /tmp/pyphi2_venv --seed`, o `pip install "pyphi>=2.0.0rc4"` falhou com:
  `Ignored the following versions that require a different python version: 2.0.0rc1 Requires-Python >=3.13; ... 2.0.0rc4 Requires-Python >=3.13`.

`[DADO]` Instalação bem-sucedida em `/tmp/pyphi2_venv` (`CPython 3.14.9` via `uv`):
- Pacote instalado: `pyphi-2.0.0rc4` (`/tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/__init__.py`).
- Dependências instaladas: `cloudpickle-3.1.3`, `joblib-1.6.0`, `more-itertools-11.2.1`, `msgspec-0.23.0`, `numpy-2.5.5`, `pandas-3.1.2`, `psutil-7.2.2`, `python-dateutil-4.0.0`, `pyyaml-6.0.4`, `scipy-1.18.1`, `tqdm-4.70.1`, `tzdata-2026.6`.
- Restrição observada ao testar `formalism="IIT_3_0"` no `2.0.0rc4`: [`pyphi/measures/distribution.py:260-264`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/measures/distribution.py#L260-L264) exige `ot` (`POT`), requerendo instalação com `pyphi[emd]`.

---

## 3. Nova API, Configuração, Paralelismo e Estimador de Custo

### 3.1 Entrada principal: `Substrate` e `pyphi.analyze`
- **`pyphi.Substrate`**: substitui/generaliza `pyphi.Network` (`tpm=`, `cm=`, `node_labels=`, ou `marginals=`), armazenando a TPM como `FactoredTPM` ([`substrate.py`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/substrate.py)).
- **`pyphi.analyze(substrate, state, *, subset=None, formalism=None, compute=None, grains=None, parallel=None, progress=None)`** ([`analysis.py:232-352`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/analysis.py#L232-L352)):
  - `formalism`: `"IIT_4_0_2026"` (padrão), `"IIT_4_0_2023"`, ou `"IIT_3_0"`.
  - `compute`: `None` retorna `Analysis(system, sia, ces)`; `"sia"` calcula apenas o nível de sistema ($\varphi_s$); `"ces"` retorna a `CauseEffectStructure`; `"distinctions"` pula a busca de partições de sistema.
  - `Analysis.phi` ([`analysis.py:60-63`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/analysis.py#L60-L63)): retorna `float(self.sia.phi)` ($\varphi_s$ em IIT 4.0; $\Phi$ em IIT 3.0).
  - `Analysis.big_phi` ([`analysis.py:77-89`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/analysis.py#L77-L89)): retorna `float(self.ces.big_phi)` ($\Phi$ da estrutura em IIT 4.0; levanta `AttributeError` sob `IIT_3_0`).

### 3.2 Configuração (`pyphi.config`)
As chaves antigas de `1.2.0` (`SYSTEM_CUTS='3.0_STYLE'`, `MEASURE='EMD'`, `PARTITION_TYPE='BI'`) foram substituídas por `config.formalism.iit.*` ([`conf/formalism.py:53-180`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/conf/formalism.py#L53-L180), [`conf/presets.py:98-186`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/conf/presets.py#L98-L186)):
- `version`: `"IIT_4_0_2026"` (padrão — Mayner, Marshall & Tononi 2026, Eq. 23 com requisito de `ii(s)`), `"IIT_4_0_2023"` (Albantakis et al. 2023), ou `"IIT_3_0"` (Oizumi et al. 2014).
- `system_partition_scheme`: `"DIRECTED_SET_PARTITION"` (IIT 4.0) vs. `"DIRECTED_BIPARTITION"` (IIT 3.0).
- `mechanism_partition_scheme`: `"JOINT_PARTITION_ALL"` (IIT 4.0) vs. `"JOINT_BIPARTITION"` (IIT 3.0).
- `mechanism_phi_measure`: `"GENERALIZED_INTRINSIC_DIFFERENCE"` (IIT 4.0) vs. `"EMD"` (IIT 3.0).
- `system_phi_measure`: `"INTRINSIC_INFORMATION"` (`IIT_4_0_2026`) vs. `"GENERALIZED_INTRINSIC_DIFFERENCE"` (`IIT_4_0_2023`).
- `ces_measure`: `"SUM_SMALL_PHI"` (IIT 4.0) vs. `"EMD"` (IIT 3.0).
- `distinction_phi_normalization`: `"NUM_CONNECTIONS_CUT"` (IIT 4.0) vs. `"NONE"` (IIT 3.0).
- `background_conditioning`: `"CAUSAL_MARGINALIZATION"` (IIT 4.0, Eq. 4) vs. `"CONDITION_CURRENT_STATE"` (IIT 3.0 / PyPhi 1.x).
- `relation_computation`: `"ANALYTICAL"` (padrão, forma fechada sem enumerar relações) vs. `"CONCRETE"`.

### 3.3 Estimador de Custo e Paralelismo
- **`pyphi.estimate_analysis(substrate, state=None, *, subset=None, formalism=None, compute=None, limit=1000000, scope=None)`** ([`cost.py`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/cost.py)): conta sem calcular $\varphi$ o número exato de partições de sistema, mecanismos, avaliações de *purview* e varreduras de partição de mecanismos.
  - `AnalysisEstimate.distinction_units = 12 * purview_evaluations + mechanism_partition_sweeps` ([`cost.py:452-467`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/cost.py#L452-L467)).
  - `pyphi.cost.runtime_seconds(units)` usa `SECONDS_PER_UNIT = 4.4e-5` s/unidade ([`cost.py:65,150-158`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/cost.py#L65)).
- **Paralelismo CPU:** controlado por `config.infrastructure.parallel` e `parallel_distinction_evaluation` / `parallel_purview_evaluation` / `parallel_partition_evaluation` (`sequential_threshold` padrão = `64` para distinções e *purviews*, `8192` para partições de mecanismo). **Armadilha observada:** em 6 nós há `63` mecanismos (`< 64`), logo `parallel=True` **não paraleliza** o nível de distinções sem reduzir `sequential_threshold`.

---

## 4. Comparação Matemática: IIT 3.0 (`1.2.0`) vs. IIT 4.0 (`2.0.0rc4`)

| Aspecto | IIT 3.0 (`PyPhi 1.2.0` / `preset iit3`) | IIT 4.0 (`PyPhi 2.0.0rc4`, `IIT_4_0_2023` / `2026`) |
|---|---|---|
| **Medida de mecanismo ($\varphi_d$)** | `EMD` (Earth Mover's Distance) entre repertórios | `GENERALIZED_INTRINSIC_DIFFERENCE` (GID) no estado especificado |
| **Partições de mecanismo** | `JOINT_BIPARTITION` (apenas bipartições) | `JOINT_PARTITION_ALL` (todas as partições em $k \ge 2$ partes) |
| **Normalização de distinção** | `NONE` (valor bruto) | `NUM_CONNECTIONS_CUT` ($\varphi / \text{conexões cortadas}$) |
| **Partições de sistema** | `DIRECTED_BIPARTITION` ($62$ em 6 nós) | `DIRECTED_SET_PARTITION` ($7.896$ em 6 nós *all-to-all*) |
| **Irredutibilidade do sistema** | `sia.phi` = $\Phi$ = distância `EMD` entre `CES` inteira e cortada | `analysis.phi` = $\varphi_s = \min(\varphi_c, \varphi_e)$ (`2023`) ou $\min(\varphi_c, \varphi_e, ii(s))$ (`2026`, Eq. 23) |
| **Estrutura ($\Phi$-structure)** | `CES` (apenas conceitos/distinções, sem relações) | `CES` = distinções + relações (`ANALYTICAL` em forma fechada) |
| **$\Phi$ da estrutura (`big_phi`)** | Não existe como soma separada (é o próprio `sia.phi`) | `analysis.big_phi` = $\sum \varphi_d + \sum \varphi_r$ |
| **Background (subconjunto)** | `CONDITION_CURRENT_STATE` | `CAUSAL_MARGINALIZATION` (Eq. 4) |

**Análogos conceituais vs. numéricos:** `analysis.phi` ($\varphi_s$) cumpre o **papel conceitual** de `sia.phi` da IIT 3.0 para decidir se o sistema existe como todo irredutível (e selecionar complexos), enquanto `analysis.big_phi` ($\Phi$) mede a riqueza estrutural total (distinções + relações, podendo ser $>0$ mesmo se $\varphi_s = 0$ — [`analysis.py:44-48`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/analysis.py#L44-L48)). Matematicamente, nenhum dos dois é comparável na mesma escala numérica que o $\Phi$ de IIT 3.0.

---

## 5. Benchmark na TPM Real (`system_blanket`, 6 nós)

`[DADO]` TPM empírica extraída via `build_system_bitseqs` + `estimate_joint_tpm(..., dirichlet_eps=0.5)` + `state_by_node` + `connectivity_empirical` sobre [`data/shared_workspace.sqlite`](file:///content/omni_worker/data/shared_workspace.sqlite):
- Nós (`SYSTEM_PHI_NODES`, [`system_blanket.py:54-56`](file:///content/omni_worker/src/omni_coworker/psychoanalysis/system_blanket.py#L54-L56)): `['hw_cpu', 'hw_ram', 'hw_vram', 'hw_temp', 'sys_coherence', 'sys_pressure']`, `cm = ones(6, 6)`.
- Base atual (`2026-12-02`): `4.566` ciclos válidos, `4.565` transições, `coverage = 0.671875`, `last_state = (0, 0, 0, 0, 1, 0)`. (O JSON histórico [`system_blanket_analysis.json`](file:///content/omni_worker/data/dashboard/system_blanket_analysis.json) registrava `4.359` ciclos, `state = [1, 0, 0, 0, 1, 0]` e `Φ_IIT3 = 2.591209`.)

### 5.1 Estimativa de Custo (`pyphi.estimate_analysis`)

| Métrica | `IIT_3_0` | `IIT_4_0_2023` | `IIT_4_0_2026` | Fator (4.0 / 3.0) |
|---|---:|---:|---:|---:|
| Partições de sistema | `62` | `7.896` | `7.896` | **127,4×** |
| Mecanismos | `63` | `63` | `63` | 1,0× |
| Avaliações de *purview* | `7.938` | `7.938` | `7.938` | 1,0× |
| Varreduras de partição de mecanismos | `522.046` | `21.104.202` | `21.104.202` | **40,4×** |
| `distinction_units` | `617.302` | `21.199.458` | `21.199.458` | **34,3×** |
| Tempo estimado (`4.4e-5 s/u`) | `27,2 s` | `932,8 s` (~15,5 min) | `932,8 s` (~15,5 min) | **34,3×** |

### 5.2 Execuções Reais Medidas (Intel Xeon @ 2.20GHz, 12 vCPUs)

| Experimento | Formalismo | Estado | Tempo Real | Resultado |
|---|---|---|---:|---|
| Baseline histórico (`1.2.0`, 6 nós) | `IIT_3_0` | `(1,0,0,0,1,0)` | — | `Φ = 2,591209` (MIP: `hw_cpu` → outros 5) |
| `compute="sia"` (6 nós) | `IIT_4_0_2026` | `(0,0,0,0,1,0)` | **20,134 s** | **`φₛ = 0,007834`** (MIP: `hw_cpu` → outros 5) |
| `compute="sia"` (6 nós) | `IIT_4_0_2023` | `(0,0,0,0,1,0)` | **20,242 s** | **`φₛ = 0,007834`** (MIP: `hw_cpu` → outros 5) |
| `compute="sia"` (6 nós) | `IIT_4_0_2026` | `(1,0,0,0,1,0)` | **0,708 s** | **`φₛ = 0,000000`** (*short-circuit*) |
| Análise completa (6 nós, `parallel=True`) | `IIT_4_0_2026` | `(0,0,0,0,1,0)` | **> 1.590 s** (morto em 26,5 min) | Rodou em 1 núcleo (`63 < threshold=64`); `>26,5 min` sem concluir |
| Análise completa (subconjunto 4 nós `0..3`) | `IIT_4_0_2026` | `(0,0,0,0)` | **3,824 s** | `φₛ = 0,000860`, **`Φ (big_phi) = 357,617211`** (`15` dist., `rel = 355,319821`) |

**Comparabilidade:** `[DADO]/[INTERPRETAÇÃO]` A mudança de teoria **invalida comparação numérica direta** entre `Φ_IIT3 = 2,591209` e `φₛ = 0,007834` (ou `0,000000` em `(1,0,0,0,1,0)`, ou `big_phi = 357,62` em 4 nós). Contudo, estruturalmente, o **MIP de 6 nós coincidiu exatamente** entre IIT 3.0 e IIT 4.0 (isolando `hw_cpu` dos demais 5 nós).

---

## 6. Suporte a GPU

`[DADO]` **Não existe caminho GPU no PyPhi 2.0 (`2.0.0rc4`).**
- Busca por `gpu|cuda|cupy|torch|jax` em `/tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/` retornou zero referências a aceleração GPU (apenas um comentário em `conf/infrastructure.py`).
- Os backends em [`pyphi/parallel/backends/`](file:///tmp/pyphi2_venv/lib/python3.14/site-packages/pyphi/parallel/backends/) são exclusivamente `local_process.py`, `local_thread.py` e `dask.py`.

---

## 7. Implicações para o Artigo (§5.17) e Recomendação

1. **Validade da auditoria atual (§5.17):** `[DADO]` A afirmação em [`Computacao_Psicanalitica_v3.1.md` §5.17](file:///content/Computacao_Psicanalitica_v3.1.md#L634-L636) de que o pipeline usa `PyPhi v1.2.0` (`IIT 3.0`, e não `IIT 4.0`) permanece **estritamente correta e necessária**.
2. **Nota recomendada de trabalho futuro:** Justifica-se incluir em §5.17 (ou §7) uma nota objetiva:
   > *Trabalho futuro:* O `PyPhi 2.0` (`2.0.0rc4`, em *release candidate*) implementa IIT 4.0 (`IIT_4_0_2023` e `IIT_4_0_2026`), exigindo Python ≥ 3.13 e elevando o custo em redes densas de 6 nós (`40,4×` varreduras de partições de mecanismos e `127,4×` partições de sistema, ainda sem suporte a GPU). Sua adoção em paralelo permitirá reportar $\varphi_s$ e $\Phi$ (estrutura) sem invalidar a série histórica IIT 3.0.
3. **Recomendação operacional:** **Manter `PyPhi 1.2.0` (IIT 3.0)** até que `pyphi 2.0.0` atinja versão estável e o ambiente migre para Python ≥ 3.13. Se houver interesse imediato em $\varphi_s$ (IIT 4.0) para o artigo, usar `pyphi.analyze(..., compute="sia")` (`~20 s` em 6 nós) em venv separado, sem substituir os valores de `Φ_IIT3`.
