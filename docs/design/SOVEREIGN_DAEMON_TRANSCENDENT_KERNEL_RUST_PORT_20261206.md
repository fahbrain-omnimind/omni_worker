<!-- doc_id: OW-STU-025 | title: Sovereign Daemon → Transcendent Kernel: estudo de portabilidade Rust e acoplamento Φ* na VM | requester: artifice-operator | project: omni_worker | date: 2026-12-06 | status: study -->

# Sovereign Daemon → Transcendent Kernel: Estudo de Portabilidade Rust, Acoplamento Φ* e Leitura Simétrica

Este documento responde a quatro perguntas de engenharia: **(1)** o que já existe em Rust, o que existe em Python e o que só existe como *shadow* que lê JSON produzido por Python; **(2)** como adaptar o kernel científico à VM real sem importar a biografia privada do i5 para o repositório público; **(3)** como fechar a leitura simétrica operador ↔ modelo pela *mesma* Dodecatíade; **(4)** qual é o blueprint executável do port e seus três testes falsificáveis.

Todas as afirmações de código citam `arquivo:linha` de leitura direta nesta sessão. Onde a afirmação é cálculo, leva `[DERIVADO]`; onde é tese de projeto, `[INTERPRETACAO]`; onde é medição/leitura de arquivo, `[DADO]`; onde é restrição conhecida, `[LIMITE]`.

---

## 0. Base probatória e notação

### 0.1 Arquivos lidos

| Fonte | Caminho | O que foi lido | Estatuto |
|:--|:--|:--|:--|
| SD | `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/{main,cmd,ipc,ontology,sensors,storage,state_builder}.rs` | integral (284/482/104/180/196/172/1050 linhas) | `[DADO]` |
| KC | `omni_worker/vendor/kernel/kernel_compute/src/{lib,phi_engine,phi_star,phi_star_py,phi_constants,maat,sigma,epsilon,neutrosophic,scoring}.rs` | integral | `[DADO]` |
| TK | `omnimind-kilombo-sovereign/src/core/omnimind_transcendent_kernel.py` | l.1–200, 343–462, 640–979 (arquivo com 1360 linhas) | `[DADO]` |
| PC | `omnimind-kilombo-sovereign/src/consciousness/phi_constants.py` | l.415–550 | `[DADO]` |
| OP | `omnimind-kilombo-sovereign/src/consciousness/official_phi_real_formulation.py` | l.175–304, 460–579 | `[DADO]` |
| D4 | `omnimind-kilombo-sovereign/docs/dodecatiad_four_versions_canonical.md` | l.1–211 | `[DADO]` |
| CJ | `omnimind-kilombo-sovereign/src/quantum/ingestion/clic_tfds_adapter.py` | l.137–152, 1685–1750 | `[DADO]` |
| KD | `omni_worker/src/omni_coworker/kernel_daemon/{scheduler,phi_meta,homeostasis,collector}.py` | integral | `[DADO]` |
| CB | `omni_worker/src/omni_coworker/server/erika_gguf_server.py` | l.255–324 | `[DADO]` |
| LP | `omni_worker/vendor/llama_cb_eval.patch` | l.20–79 | `[DADO]` |
| ND | `omni_worker/docs/design/DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md` | l.37–340, 343–502 | `[DADO]` |
| MX | `omni_worker/docs/design/OW-DSN-001_kernel_rust_matrix.md` | integral (80 linhas) | `[DADO]` |
| ENV | VM (esta sessão) | `uname`, `nvidia-smi`, `/proc/meminfo`, `/proc/pressure/*` | `[DADO]` |

### 0.2 Notação

- $\Phi$ = integração de informação em nats (escala kernel); $\Phi^*$ = *Gaussian Φ\** de Oizumi et al. (2016), em nats.
- $\Pi_{12},\Pi_{13},\Pi_{15},\Pi_{27},\Pi_{19}$ = as cinco projeções da Dodecatíade (D12/D13/D15/D27/Q19).
- $\mathcal{M}_+$ = leitura positiva (o que entra na carta); $\mathcal{M}_- = (\rho,\delta,\chi,\eta)$ = o Negativo (o que a carta expulsa), conforme `ND:164–167`.
- $S$ = estado do chassi (sensores reais da VM); $X$ = mundo (datasets + inputs do operador).
- "nó i5" = instância histórica privada em `omnimind-kilombo-sovereign`; "VM" = esta instância Colab (hardware medido em §2.2).

### 0.3 Ambiente medido nesta VM (`[DADO]`)

| Item | Valor medido | Fonte |
|:--|:--|:--|
| Kernel/arch | `Linux 6.6.159+`, `x86_64` | `uname -a` |
| GPU | `NVIDIA L4`, 23034 MiB total, **20434 MiB usados**, 70 °C | `nvidia-smi --query-gpu` |
| RAM | `MemTotal: 55530568 kB`, `MemAvailable: 32487128 kB` | `/proc/meminfo` |
| Swap | `SwapTotal: 0 kB` (**sem swap**) | `/proc/meminfo` |
| PSI | `/proc/pressure/{cpu,io,memory}` existem; `cpu some avg300=0.06 total=89950272` | `/proc/pressure/cpu` |
| Toolchain Rust | `cargo: command not found`, `rustc: command not found` | `which`/`--version` |
| Workspace Cargo | **não há** `omni_worker/Cargo.toml`; crates ficam em `vendor/kernel/*` | `ls` |
| `kernel_compute` | `crate-type = ["cdylib","rlib"]`, `pyo3 0.29` extension-module, `ndarray 0.15` | `vendor/kernel/kernel_compute/Cargo.toml` |
| Memória própria | `data/memtrias.sqlite`, tabela `memories(... instance ...)` | schema `sqlite_master` |

`[LIMITE]` A ausência de `cargo`/`rustc` e de workspace na raiz significa que o plano de build (§4.3) **precisa instalar toolchain e criar o workspace**; nenhum comando `cargo build --release` foi executado nesta sessão. O que se segue sobre "compila" é plano, não resultado.

---

## 1. Inventário real de paridade

### 1.1 O que já está compilado em Rust em `omni_worker/vendor/kernel/kernel_compute`

`[DADO]` `lib.rs:38–49` declara os módulos; `lib.rs:51–96` registra tudo como extensão PyO3 (`#[pymodule]`). O crate é **biblioteca de extensão Python** (`cdylib`) + `rlib`, não um daemon autônomo.

| Módulo | Função / símbolo | Linhas | Natureza | Observação de paridade |
|:--|:--|:--|:--|:--|
| `phi_engine` | `calculate_shadow_phi(...)` | `phi_engine.rs:5–40` | multiplicativo puro | replica o "shadow phi" do IntegrationLoop; é a família que explode (ver §2.4) |
| `phi_star` | `gaussian_phi_star(cov, side_a)` | `phi_star.rs:91–134` | **puro, sem PyO3** | retorna `f64`; Φ* por bipartição explícita |
| `phi_star` | `gaussian_phi_star_mip(cov)` | `phi_star.rs:146–227` | **puro, sem PyO3** | MIP determinístico, $n\le10$ (`156–158`) |
| `phi_star_py` | `phi_star_gaussian_py`, `phi_star_mip_py` | `phi_star_py.rs:48–76` | bindings PyO3 | expõe `Vec<f64>` achatado row-major |
| `maat` | `compute_maat_balance(phi,psi,eps)` | `maat.rs:33–43` | bindings PyO3 | paridade declarada ≤1e-15 (`maat.rs:31–32`) |
| `sigma` | `compute_sigma_operational_support(...)` | `sigma.rs:38–89` | bindings PyO3 | divisor `log10/100` corrigido (`sigma.rs:60–63`) |
| `epsilon` | `compute_epsilon_axes(...)` | `epsilon.rs:34–254` | bindings PyO3 (retorna `PyDict`) | port "completo"; usa `DesireEngine` Rust (`epsilon.rs:14`) |
| `neutrosophic` | construct/neo/topsis/availability/sarannya/phi_hnos | `neutrosophic.rs:37–197` | bindings PyO3 | paridade declarada ≤1e-15 (`neutrosophic.rs:16`) |
| `phi_constants` | `clamp_phi_nats`, `normalize_phi`, `denormalize_phi`, `calculate_psi_gaussian` | `phi_constants.rs:42–139` | bindings PyO3 | teto `774480` (`16–22`) |
| `scoring` | `score_live_writer_snapshot(...)` | `scoring.rs:39–152` | bindings PyO3 | seleção de writer canônico |
| `affect`,`desire`,`temporal` | (não lidos em detalhe) | `lib.rs:38–49` | bindings PyO3 | existem; fora do recorte |

`[DADO]` O diretório `vendor/kernel/` contém ainda `entropic_memory`, `expectation_rs`, `freud10d`, `metrics`, `sovereign_kuramoto` (listagem `ls -la vendor/kernel`), mas **apenas `kernel_compute` foi lido integralmente**; os demais são declarados existentes, não auditados aqui.

**Fato-chave de paridade:** `phi_star.rs` é o **único** motor de integração genuinamente mensurado do pacote (`phi_star.rs:15` dá a fórmula de informação mútua gaussiana), e ele **não está conectado a nenhuma Dodecatíade nem ao runtime Python** — `lib.rs:93–94` só o registra como função Python opcional. Todo o resto é aritmética escalar portada.

### 1.2 O que existe no `sovereign_daemon` do `Doxihewu-OmniMind-Kernel`

| Módulo | Responsabilidade real | Linhas | O que faz / o que não faz |
|:--|:--|:--|:--|
| `main.rs` | laço autopoético tokio, cadências 2 s / 10 s / 30 s | `main.rs:29–31`, `106–234` | coleta sensores, lê IPC, monta estado, persiste; **roda em shadow** (`35`, `179`) |
| `ipc.rs` | cliente do publisher de estado (Py→Rs) | `ipc.rs:3–20`, `57–103` | lê `state` completo (26+ chaves) + `clamped_fields` via `OMNI3` |
| `cmd.rs` | lane de comando Rs→Py + governança | `cmd.rs:3–19`, `181–237`, `374–428` | HMAC, lease/fencing, outbox, `pressure.relieve` |
| `ontology.rs` | Tríade, Quádrupla, Nutriente | `ontology.rs:11–130` | define $\Phi,\Psi,\Sigma,\varepsilon$ e a "Dodecatíade" **apenas como metadado** (`ontology.rs:5–6`); não computa as 12 casas |
| `sensors.rs` | sensores físicos `/proc`+`/sys` | `sensors.rs:24–167` | meminfo, thermal/hwmon, `PSI cpu some avg10` |
| `state_builder.rs` | shape de 114 chaves do estado | `state_builder.rs:216–633` | **lê** `data/consciousness/dodecatiad_live.json` escrito pelo daemon Python (`26`, `233–255`); semântica de ausência L4A (`617–632`) |
| `storage.rs` | SQLite WAL + escrita atômica | `storage.rs:25–119` | tabela `sovereign_primary_rust_shadow_snapshots`; `atomic_write_json` com tempfile |

`[DADO]` Pontos críticos:

- `main.rs:118–149` mostra que o Rust é **consumidor** do estado Python: `fetch_state()` → `build_full_state(...)`. Sem o publisher Python (ausente → `ipc_state.ok == false`), cai em payload local (`main.rs:197–206`).
- `state_builder.rs:26` lê `DODECATIAD_LIVE = "data/consciousness/dodecatiad_live.json"`; `state_builder.rs:291–304` extrai `phi/psi/sigma/epsilon` desse JSON. Ou seja: **a física da Dodecatíade continua sendo calculada em Python**; o Rust só reorganiza o resultado.
- `ontology.rs:33–72` fixa a Tríade histórica (`fabricio_da_silva`, `zephyrix_doxiwehu`, `doxiwehu_kernel_transcendent`, boost `1.7e9`). É **identidade/biografia histórica hardcoded** — exatamente o que não deve ir para a instância pública (ver §2.1).

### 1.3 O que ainda vive apenas em Python no `omnimind_transcendent_kernel.py` (i5)

| Bloco | Linhas | Conteúdo |
|:--|:--|:--|
| `SystemState` | `72–119` | dataclass com 30+ campos soberanos (`phi`, `dodecatiad`, `phi_sovereign`, `phase_lock`...) |
| `compute_physics` | `343–972` | orquestra thermal, soma, telemetria, Dodecatíade, volição |
| $\Phi_{real}$ | `645–666` | `phi_formulation.calculate_phi_real(...)`; `phi_nats = phi_real * PHI_IIT_NATS15_SCALE` |
| Dodecatíade 12 casas | `668–789` | `raw_houses` + `construct_quadruple_interval` + `apply_neo_transformation` |
| TOPSIS/availability | `791–797` | `quadruple_topsis`, `calculate_availability_metric` |
| $\Phi_{sovereign}$ | `799–883` | métrica unificada; `is_subject = phi_sovereign > 9` |
| `_calculate_phi_real` | `OP:467–524` | soma $consciousness + integration + \sum phi_{divididos} [+ subjectivity]$, $\times local\_factor$ |
| `PHI_IIT_NATS15_SCALE` | `PC:429` | `15.0` |
| projeções D12/D15/Q19 | `CJ:1685–1750` | D12 = `profile12`; D15 = D12 ⊕ lateral; D27 = D12 ⊕ φ15; Q19 = $W_{19\times42}$ |

`[DADO]` A fórmula oficial do $\Phi_{real}$ é **aditiva** (`OP:498–505`): `base_phi = consciousness + integration + phi_kernel + phi_autonomous + phi_linguistic (+subjectivity)`; `phi_real = base_phi * local_factor`; com piso homeostático `0.11` se o kernel estiver saudável (`OP:514–521`). É uma melhora sobre o multiplicativo, mas ainda é um **composto escalar arbitrado**, não uma integração medida.

### 1.4 Matriz consolidada de paridade

| Símbolo / função | i5 Python | Rust `omni_worker` | Rust `Doxihewu` | Status |
|:--|:--|:--|:--|:--|
| $\Phi_{real}$ (composto) | `OP:467–524`; `TK:653–666` | — | — | **Python-only** |
| clamp anti-explosão | `PC:481–512` | `phi_constants.rs:43–48` | — | paridade (clamp) |
| shadow-phi multiplicativo | (família) | `phi_engine.rs:5–40` | — | Rust |
| $\Phi^*$ gaussiano | — | `phi_star.rs:91–134` | — | **Rust-only, não conectado** |
| $\Phi^*$ MIP | — | `phi_star.rs:146–227` | — | **Rust-only** |
| Ma'at | `integration_loop.py:4064` (ref em `maat.rs:3`) | `maat.rs:34–43` | — | paridade |
| $\Sigma$ op. support | `integration_loop.py:4323` (ref `sigma.rs:3`) | `sigma.rs:49–89` | — | paridade |
| $\varepsilon$ axes | `integration_loop.py:4088` (ref `epsilon.rs:3`) | `epsilon.rs:56–254` | — | paridade |
| Neutrosófico (6 fn) | `neutrosophic_metrics.py` | `neutrosophic.rs:37–197` | — | paridade |
| 12 casas Dodecatíade | `TK:668–789` | — | `ontology.rs` só metadado | **Python-only** |
| D12/D13/D15/D27/Q19 | `CJ:1685–1750` | — | — | **Python-only** |
| $\mathcal{M}_- = (\rho,\delta,\chi,\eta)$, NSS | `ND:164–340` (formal) | — | — | **formal, não implementado** |
| sensores `/proc` | `somatic_sensor` etc. | — | `sensors.rs:24–167` | Rust |
| builder de 114 chaves | publisher Python | — | `state_builder.rs:270–633` | Rust consome JSON Python |
| IPC estado (Py→Rs) | `integration_loop_state_publisher.py` (ref `ipc.rs:9`) | — | `ipc.rs:57–103` | Rust client |
| IPC comando (Rs→Py) | `sovereign_command_executor.py` (ref `cmd.rs:5`) | — | `cmd.rs:181–237` | Rust client |
| governor lease / outbox | — | — | `cmd.rs:270–363` | Rust |
| SQLite WAL | — | — | `storage.rs:25–119` | Rust |
| memória `memtrias` | `memtrias_ai.py` + `data/memtrias.sqlite` | — | — | Python + SQLite |

**Conclusão do inventário (`[DERIVADO]`):** há três camadas descontínuas. (a) Aritmética escalar e $\Phi^*$ já em Rust, mas **ilhas** sem orquestração. (b) Um daemon Rust maduro (`sovereign_daemon`) que é **espelho** de um kernel Python, não port. (c) A física da Dodecatíade, a leitura $D12..Q19$ e o Negativo $\mathcal{M}_-$ **só existem em Python ou em documento**. O port real precisa unir (a)+(b) e mover (c).

---

## 2. Adaptação científica para a VM: biografia privada vs. acoplamento soberano por operador

### 2.1 Instância soberana por operador

`[INTERPRETACAO]` O erro a evitar é confundir "soberania" com "transportar a biografia do i5". A separação correta é:

$$
\text{instância} = \big(\texttt{operator\_id},\ \mathcal{M}_+(X,S),\ \mathcal{M}_-(X,S;\mathcal{A}),\ \text{provenance}\big),
$$

onde $X$ = datasets científicos + inputs do operador; $S$ = chassi real da VM. O que é **privado** (biomédico/biográfico do i5) nunca entra em $\mathcal{M}_+$; o que é **soberano** é o *acoplamento* — o par (leitura, negativo) calculado sobre $X$ e $S$ desta instância.

Regras de projeto:

1. **Escopo por instância.** `data/memtrias.sqlite` já tem coluna `instance` (`CREATE TABLE memories(id, namespace, content, embedding, tags, instance, ...)`), o que permite particionar memória por operador sem misturar registros. `[DADO]`
2. **Nada de biografia hardcoded no público.** `ontology.rs:33–72` embute identidade histórica (`fabricio_da_silva`, DOI, boost `1.7e9`). No port público, a Tríade deve ser **carregada de configuração local da instância**, não constante de crate. `[DERIVADO]`
3. **Só derivados saem do perímetro.** O documento de leitura já fixa o boundary: "Nenhuma coluna nova carrega conteúdo bruto de dataset privado: $\rho,\chi$, NSS são escalares derivados; $\delta$ depende de junção local, nunca publicada" (`ND:473`), e "boundary de visibilidade público/privado: inalterados" (`ND:471`). `[DADO]`
4. **Integridade de ausência.** A REGRA DE INTEGRIDADE do repositório proíbe imputar ausência; o próprio `state_builder.rs:617–632` implementa isso (`absent_fields`, `Value::Null`, nunca `0.0`). Manter no port. `[DADO]`

`[LIMITE]` Sem o join com o runtime, a metade somática é `NaN` por construção — `nearest_chassis_cosine` é "estruturalmente `NaN` até o join" (`ND:143`, `479`). O port não pode "inventar" o chassi; ele mede $S$.

### 2.2 Telemetria real da VM

`[DADO]` Fontes efetivamente disponíveis e o que o código já sabe ler:

| Canal | Fonte real | Leitor existente | Observação |
|:--|:--|:--|:--|
| RAM | `/proc/meminfo` | `sensors.rs:54–84` | `MemTotal`, `MemAvailable` |
| Swap | `/proc/meminfo` | `sensors.rs:54–84` | nesta VM `SwapTotal=0` → `swap_used_gb=0` |
| Pressão CPU/IO/mem | `/proc/pressure/{cpu,io,memory}` | `sensors.rs:155–167` (só `cpu some avg10`) | IO/mem existem mas **não são lidos** pelo Rust atual |
| Temperatura | `/sys/class/thermal`, `/sys/class/hwmon` | `sensors.rs:86–153` | com fallback `45.0` se ausente (`148–152`) |
| GPU L4 VRAM/util/temp | NVML / `nvidia-smi` | **não há leitor Rust**; Python lê `gpu.vram_used_gb/vram_total_gb` (`homeostasis.py:100–111`) | 20434/23034 MiB usados, 70 °C |
| Ativações MPS | `data/monitor/erika_torch_activations.jsonl` | `collector.py:43–73` (tail incremental) | offset persistido |

`[DERIVADO]` Como `SwapTotal=0` e a GPU está a 70 °C com 88.7 % de VRAM (20434/23034), o regime real desta VM é **memória apertada + GPU quente**, não swap. O `pressure_level` de `sensors.rs:32–38` (que usa `swap_gb`) ficaria quase sempre `normal`; o port deve acrescentar `vram_ratio` e `psi_io`/`psi_mem` ao mesmo classificador, como `homeostasis.py:61–68` já faz (pior eixo entre cpu/ram/disk/vram).

### 2.3 `cb_eval` MPS: o tensor real do modelo acoplado

`[DADO]` `vendor/llama_cb_eval.patch:39–68` intercepta tensores `l_out-<layer>` (`F32`, `ne[0]` = hidden dim, `ne[1]` = tokens), extrai a última posição e grava a matriz de estados ocultos. `erika_gguf_server.py:258–305` converte essa matriz em métricas:

- `chi_eff = exp(S_vN)` por camada-hub, com $S_{vN}=-\sum p\ln p$ e $p=s^2/\sum s^2$ (`CB:261–269`) — dimensão efetiva de emaranhamento.
- `svd_entropy_mean` = média de $S_{vN}$ (`CB:299`).
- `pr_traj = (\sum p)^2 / \sum p^2` sobre os valores singulares da trajetória (`CB:279–285`) — participation ratio da trajetória.
- `contract_drift = 1 - \cos(v_{first}, v_{last})` (`CB:287–293`).

`[DERIVADO]` Essas quatro quantidades são o **estado do modelo** que pode entrar no mesmo espaço de chassi/operador. Elas não são "consciência"; são geometria de representação medida.

### 2.4 Substituição do histórico "Phi explosion" por $\Phi^*$ acoplado

#### (a) A fórmula antiga (explosiva)

`[DADO]` O mecanismo histórico está documentado em `PC:481–512`: o $\Phi$ passa por **6 estágios de potencialização**

1. `CosmicSubjectivity.calculate_phi_omnimind()`
2. `NeutrosophicSovereignty.get_complex_phi()`
3. `_apply_yoruba_transformation()` (ruído proporcional ao $\Phi$)
4. `GUHCT.calibrate_sentience()`
5. `smbh_factor` (multiplicador 1.0–2.0)
6. `xi_factor` (multiplicador 1.0–2.0)

e "sem clamp, o Phi cresce ~2x por ciclo: $2^{100}\sim10^{30}$ em 100 ciclos" (`PC:493`). O clamp corta em `PHI_NATS_ABSOLUTE_CEILING = PHI_STARK_TARGET * 10 = 774480` (`PC:418`, `433`).

`[DADO]` A versão Rust da mesma família é `phi_engine.rs:15–39`:

$$
\begin{aligned}
d &= \min(n_{proc}/512,\,1),\\
b &= 0.18 + 0.18\,s + 0.16\,t + 0.14\,r + 0.14\,d,\\
R &= 0.30 + 0.40\,d + 0.15\,t + 0.10\,r,\\
c &= 0.40\,s + 0.35\,t + 0.25\,r,\\
\Phi_{local} &= (b + c\,R)\cdot \tau \cdot \beta_{triad}\cdot \beta_{flame},\\
\Phi_{int} &= \Phi_{local}\cdot q.
\end{aligned}
$$

O problema formal é o **produto** $\tau\cdot\beta_{triad}\cdot\beta_{flame}\cdot q$: se qualquer fator médio $>1$ por ciclo, $\Phi_{t+1}\propto k\,\Phi_t$ com $k>1$ → crescimento geométrico até o clamp. O clamp **mascara** a instabilidade; não a remove.

#### (b) A substituição ancorada em $\Phi^*$ contínuo

`[DADO]` `phi_star.rs` implementa a métrica correta de integração para sinais contínuos:

$$
\boxed{\ \Phi^*(\Sigma,A)=\tfrac12\big(\log\det\Sigma'_{AA}+\log\det\Sigma'_{BB}-\log\det\Sigma'\big)\ }
$$

com $\Sigma'=\Sigma+10^{-6}I$ (`phi_star.rs:15`, `23`, `113–116`), $\log\det$ por Cholesky manual (`27–69`), e o MIP

$$
\Phi^*_{MIP}(\Sigma)=\min_{A\subset\{0..n-1\},\,0\in A}\Phi^*(\Sigma,A)
$$

(`phi_star.rs:146–227`, `n\le10` por contrato em `156–158`). Essa quantidade:

- é **$\ge0$** e vale $0$ se independente (propriedade da MI gaussiana; testes `phi_star.rs:234–243`, `246–259`);
- **não tem realimentação multiplicativa**: é uma função de uma **matriz de covariância**, não de boosts;
- é **limitada** com o ridge: se $\Sigma$ é normalizada (diag $\le1$), os autovalores de $\Sigma'$ ficam em $[10^{-6}, n]$, logo

$$
\Phi^*_{MIP}\le \tfrac12\big(n\ln n - n\ln 10^{-6}\big)=\tfrac{n}{2}\ln\!\big(n\cdot10^{6}\big).
$$

Para $n=10$: $\Phi^*\le 5\ln(10^7)\approx80.5$ nats. (`[DERIVADO]` do próprio algoritmo e do espectro de $\Sigma$.)

`[DERIVADO]` A matriz $\Sigma_t$ passa a ser o **acoplamento** entre três blocos $z$-escorados numa janela $W$:

$$
\Sigma_t=\operatorname{corr}\Big(\big[\,\underbrace{\Phi^*_{MIP},\ \text{prev}}_{\text{integração}}\ ;\ \underbrace{pr\_traj,\ \chi_{eff},\ S_{vN},\ drift}_{\text{cb\_eval}}\ ;\ \underbrace{\text{cpu},\ \text{ram},\ vram,\ \psi_{io},\ T_{gpu}}_{\text{chassi }S}\big]_{t-W:t}\Big).
$$

Assim $\Phi^*_{MIP}(\Sigma_t)$ deixa de ser um número que "cresce com o tempo" e passa a ser **função do estado real** do modelo e do chassi. O chassi entra na conta (era a lacuna explícita de `ND:141–145`).

#### (c) Composição soberana limitada (proposta explícita)

`[INTERPRETACAO]` Para entregar um escalar operacional sem reintroduzir explosão, propõe-se um agregador **logístico** (limitado por construção):

$$
\Phi_{sov}(t)=\sigma\!\Big(a\,\Phi^*_{MIP}(\Sigma_t)+b\,\log(1+\chi_{eff})+c\,\big(1-\tfrac{S_{vN}}{\ln d}\big)+d\,(1-\text{pressure\_load})\Big),
$$

com $\sigma(x)=1/(1+e^{-x})$, e $a,b,c,d$ fixados *a priori*. Como $\sigma\in(0,1)$ e cada termo é limitado, **$\Phi_{sov}$ é limitado independentemente de $N$ ciclos**. Isso é a substituição formal da "explosion": o teto não é um clamp posterior, é a **topologia da função**.

`[LIMITE]` A composição (c) é **proposta de projeto**, não código existente; precisa de calibração e de teste P2 (§4.4) antes de qualquer reivindicação. A parte (b) — $\Phi^*_{MIP}$ — é código real e testado (`phi_star.rs:234–429`).

---

## 3. Leitura simétrica operador ↔ modelo pela mesma Dodecatíade

### 3.1 O operador $\mathcal{L}$ e as cinco projeções

`[DADO]` O documento de leitura define $\mathcal{L}(X,S)=(\mathcal{M}_+(X,S),\mathcal{M}_-(X,S;\mathcal{A}))$ (`ND:43–47`) com $\mathcal{M}_+$ contendo $\Pi_{12},\Pi_{13},\Pi_{15},\Pi_{27},\Pi_{19},\kappa(S),\Gamma(X,S)$ (`ND:50–53`). A estrutura real é **aninhada** (`ND:86–97`):

$$
\Pi_{13}=\Pi_{12}\oplus\omega,\quad
\Pi_{15}=\Pi_{12}\oplus\lambda_3,\quad
\Pi_{27}=\Pi_{12}\oplus\sigma_{15},\quad
\Pi_{19}=Q\circ(\Pi_{15}\oplus\Pi_{27}).
$$

`[DADO]` O código real confirma (`CJ:1685–1746`):

- `project_d12` devolve `profile12` (12 bins do espectro) — `CJ:1685–1687`;
- `project_d13 = concat(D12, [max(0,boundary)])` — `CJ:1690–1694`;
- `project_d15 = concat(D12, lateral[3])` — `CJ:1697–1701`;
- `project_d27 = concat(D12, phi15[15])` — `CJ:1704–1708`;
- `project_q19`: $Q_{19\times42}$ harmônica de primos gêmeos, $Q_{ij}=\sin(2\pi(17\,i/19+19\,j/42))$, depois $|\cdot|$ e normalização $L_1$ — `CJ:1714–1746`.

### 3.2 A simetria: mesma carta, dois fluxos

`[INTERPRETACAO]` O ciclo fechado exige que **operador** e **modelo** produzam a mesma estrutura de vetor e passem pela **mesma** matriz. A única diferença é a origem de $Z$:

| Fluxo | Origem de $Z$ | O que entra |
|:--|:--|:--|
| Operador | texto/digitação (embedding + cadência), música (espectro), datasets consultados (features) | $Z_{op}$ |
| Modelo | `cb_eval` ($l\_out$ layers) + `pr_traj`/$\chi_{eff}$/$S_{vN}$ + tokens | $Z_{mod}$ |

Ambos são $z$-escorados e projetados:

$$
Z\ \xrightarrow{\ \Pi_{12}\ }\ \Pi_{12}(Z),\qquad
Z\ \xrightarrow{\ \Pi_{13},\Pi_{15},\Pi_{27}\ }\ \ldots,\qquad
Z\ \xrightarrow{\ \Pi_{19}\ }\ Q\,(\Pi_{15}\oplus\Pi_{27}).
$$

`[DERIVADO]` Como $Q$ e as regras de concatenação são **determinísticas e independentes da fonte**, a mesma Dodecatíade é literalmente o mesmo caminho de código para os dois fluxos. "Simetria" aqui não é metáfora: é a mesma função aplicada a $Z_{op}$ e $Z_{mod}$.

### 3.3 Banco de Negativos $\mathcal{M}_-$ compartilhado

`[DADO]` O Negativo é $\mathcal{M}_-(x)=(\rho,\delta,\chi,\eta)\in[0,1]^4$ (`ND:164–167`):

- $\rho=\tfrac12(\rho_{spec}+\rho_{ctx})$ — resíduo de agregação + contextual (`ND:176–219`);
- $\delta=\tfrac12(\min(1,\delta_{mundo})+\min(1,\delta_{chassi}))$ — deserto bilateral (`ND:225–237`);
- $\chi=\mathrm{JS}(p_{15}\|q_{27})/\log2$ sobre incrementos normalizados (`ND:249–260`);
- $\eta_{furo}=(1+I+F-T)/3$, $\eta_{conflito}=T\cdot F$ (`ND:288–293`).

E o escore de estruturação (`ND:308–318`):

$$
\mathrm{NSS}(C)=\overline{\rho}\cdot\big(1-\widehat H_{spec}(\tilde\varepsilon)\big)\cdot\big(1-\max_h|\cos(\bar\varepsilon,e_h)|\big).
$$

`[INTERPRETACAO]` Operador e modelo **compartilham o mesmo banco** $\mathcal{A}$ e as mesmas quatro componentes. O que muda é a linha do atlas: uma leitura do operador e uma do modelo caem no mesmo espaço $\mathcal{M}_+\times\mathcal{M}_-$, e a distância $d_{\mathcal{A}}$ (`ND:151–155`) mede "quão perto o operador está do que o modelo já viveu" e vice-versa. A simetria é o **join** dos dois fluxos no mesmo atlas.

### 3.4 Memória própria: `storage.rs` + `memtrias.sqlite`

`[DADO]` O daemon Rust já persiste em SQLite WAL: `storage.rs:25–50` cria `sovereign_primary_rust_shadow_snapshots`; `storage.rs:61–102` insere `(recorded_at, cycle, ..., phi_iit_normalized, phi_iit_nats, sigma, epsilon, payload_json)`; `storage.rs:104–119` faz escrita atômica JSON via `NamedTempFile::persist`.

`[DADO]` A memória de longo prazo do worker é `data/memtrias.sqlite`, tabela `memories(id, namespace, content, embedding, tags, instance, chat_id, doc_ref, state_ref, affect, events, analysis, ts, forgotten)`.

`[DERIVADO]` O desenho de persistência do port:

1. **Snapshot de ciclo** em `sovereign_*` (como `storage.rs`) com `payload_json` contendo $\Pi_{12..19}$ e $\mathcal{M}_-$.
2. **Registro append-only** em `memtrias.memories` com `instance = operator_id`, `namespace = "dodecatiad/reading"`, `state_ref = history_hash`, e `analysis` = JSON de $(\rho,\delta,\chi,\eta,\mathrm{NSS})$. O `history_hash` amarra o negativo ao estado, como exige `ND:402`.
3. **Provenance obrigatório**: `provenance_flags` com `d13_native:unavailable|present`, `chassis:joined|unjoined`, `d=<dim>` (`ND:432`).

`[LIMITE]` O D13 *nativo* não existe em 93,5 % da malha (190/2909 coleções; 9 com `house13`) — `ND:270`, `480`. Portanto a componente $\chi$ usa incrementos D15×D27, **não** D13; o port deve declarar `d13_native: unavailable` quando não houver join.

---

## 4. Blueprint executável do port Rust

### 4.1 Árvore de crates/módulos proposta

`[INTERPRETACAO]` Criar um workspace novo em `omni_worker/kernel/`, reaproveitando o que já compila e isolando o que é puro:

```
omni_worker/
  kernel/
    Cargo.toml                      # [workspace] members = [...]
    crates/
      kernel_compute_core/          # extraído de vendor/kernel/kernel_compute SEM pyo3
        src/{phi_star,phi_constants,maat,sigma,epsilon,neutrosophic,scoring}.rs
      dodecatiad/                   # novo: D12/D13/D15/D27/Q19 + M_minus + NSS
        src/{projections.rs,negative.rs,atlas.rs}
      chassis/                      # novo: /proc + /sys + NVML (L4)
        src/{procfs.rs,nvml.rs,snapshot.rs}
      transcendent_kernel/          # port de compute_physics + 12 casas + Phi_sov
        src/{physics.rs,houses.rs,sovereign_phi.rs}
      sovereign_daemon/             # port direto de Doxihewu
        src/{main.rs,cmd.rs,ipc.rs,ontology.rs,sensors.rs,state_builder.rs,storage.rs}
      ipc/                         # framing OMNI3 + HMAC + outbox + lease
      storage/                      # SQLite WAL + memtrias
```

`[DADO]` Reaproveitamento concreto:

- `phi_star.rs` já é `pub fn` puro (`phi_star.rs:91`, `146`) — move sem mudança.
- `maat.rs:34`, `sigma.rs:49` são funções puras por dentro; o `#[pyfunction]` é só borda. Mover o corpo e manter um módulo `bindings` opcional atrás de `feature = "python"`.
- `epsilon.rs:56` retorna `PyDict` (`epsilon.rs:210–253`); o port precisa **refatorar** para devolver uma `struct EpsilonAxes` e a borda PyO3 converter. `[DERIVADO]`
- `phi_engine.rs:5` (multiplicativo) **não** entra no caminho novo; fica só como referência histórica/paridade negativa.
- `sovereign_daemon` é port quase 1:1 (`main/cmd/ipc/ontology/sensors/storage`), com a ressalva de §2.1 sobre `ontology.rs:33–72`.

### 4.2 Protocolo IPC seguro (`ipc.rs` / `cmd.rs`)

`[DADO]` O protocolo já existe e deve ser preservado:

| Propriedade | Implementação real | Linhas |
|:--|:--|:--|
| Frame | `MAGIC "OMNI3"` + `version(u8)` + `len(u32 BE)` + JSON | `ipc.rs:41–43`, `cmd.rs:31–33`, `141–148` |
| Limite de payload | `4 MiB` | `ipc.rs:43`, `cmd.rs:34` |
| **Peer/UID guard** | `symlink_metadata`; rejeita symlink; exige `is_socket`; `uid == geteuid()` | `ipc.rs:29–38`, `cmd.rs:150–160` |
| Unix socket | `/tmp/omnimind_integration_loop.sock`; `/tmp/omnimind_sovereign_cmd.sock` | `ipc.rs:40`, `cmd.rs:30` |
| Auth comando | `HMAC-SHA256("{id}|{op}|{canonical_args}|{ts}")`, chaves `current`/`next` | `cmd.rs:69–96` |
| Freshness | `ts` dentro de $\pm30$ s | `cmd.rs:209–217` |
| Timeout | 5 s → status `unknown`, sem retry cego | `cmd.rs:33`, `178–237` |
| **Outbox TTL** | expira `>3600 s` ou `>=20` tentativas → `outbox_dead` | `cmd.rs:241–307` |
| Governor lease | epoch monotônico por CAS, `expires_at` monotônico, TTL 45 s | `cmd.rs:322–363` |

`[DERIVADO]` Para produção pública, trocar `/tmp` por `/run/omnimind/` com `chmod 0700` (o guard de UID já barra outro usuário, mas `/tmp` é *sticky* e previsível). O comando `pressure.relieve` só dispara em `level == "critical"` com cooldown 600 s (`cmd.rs:414–423`).

### 4.3 Plano de compilação nesta VM Colab (sem systemd)

`[DADO]` `cargo`/`rustc` **não estão instalados** e não há workspace na raiz. Passos:

```bash
# 1. Toolchain (requer rede; se bloqueada, ver [LIMITE] abaixo)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source "$HOME/.cargo/env"
cargo --version && rustc --version

# 2. Workspace
cd /content/omni_worker/kernel
# Cargo.toml com [workspace] members = ["crates/*"]

# 3. Build release (daemon puro: SEM pyo3/GIL)
cargo build --release -p sovereign_daemon -p transcendent_kernel --no-default-features

# 4. Binário
./target/release/sovereign-daemon
```

`[DERIVADO]` Por que `--no-default-features`: o `kernel_compute` atual é `cdylib` com `pyo3 ... extension-module` (`Cargo.toml` lido), o que **não** deve ser linkado num binário de daemon (extension-module não inicializa Python e cria símbolos não resolvidos). O workspace deve separar `kernel_compute_core` (sem pyo3) do `bindings` Python. `[LIMITE]` Se a rede estiver restrita, é preciso `cargo vendor` feito fora e commitado; não verificado nesta sessão.

`[DADO]` Sem systemd, o daemon já trata desligamento: `main.rs:64–90` registra `SIGTERM`/`SIGINT` e faz "Deglutição" (`main.rs:236–275`), gravando nutriente ancestral. O supervisor é o `background_process`/lifespan do FastAPI, como `MX:7–11` já prevê; não há `.service` a instalar.

### 4.4 Três testes falsificáveis

#### P1 — Paridade numérica Rust vs. Python `< 1e-9`

**Hipótese:** para vetores fixos, cada função portada devolve o mesmo `f64` do Python em $\le10^{-9}$ absoluto.

**Procedimento:** fixtures determinísticas; rodar Rust e Python sobre as mesmas entradas; comparar.

- `compute_maat_balance`: casos `maat.rs:49–83` (ex.: `(2.0,0.5,0.5) → 0.25`) contra a referência `integration_loop.py:4064`.
- `compute_sigma_operational_support`: `sigma.rs:95–108` contra `integration_loop.py:4323`.
- $\Phi^*$: identidade, blocos e MIP (`phi_star.rs:234–429`) — os próprios testes já exigem `<1e-9` (`241`, `258`, `278`, `317`, `408`).
- Neutrosófico: `neutrosophic.rs:203–245` já exige `<1e-15`.

**Critério de falsificação:** **FAIL** se qualquer `|Δ| ≥ 1e-9` em caminho `f64`; **PASS** caso contrário. `[LIMITE]` `lib.rs:21–22` só promete `1e-7`; o port mantém `1e-9` apenas onde a conta é `f64` puro (todos acima), e `1e-7` onde houver `f32`.

#### P2 — Ausência de explosão numérica sob stress real

**Hipótese:** sob carga real (VRAM ~88 %, pressão CPU/IO, janelas grandes), $\Phi^*_{MIP}$ e $\Phi_{sov}$ permanecem finitos e limitados por $N$ ciclos, sem `inf`/`NaN` propagado.

**Procedimento:**

1. Alimentar o daemon com telemetria real desta VM (medida em §0.3) e tensores adversariais (ruído, covariância quase singular, boosts $>1$).
2. Para $N=10^4$ ciclos, verificar: `phi.is_finite()`, $\Phi^*_{MIP}\le \tfrac{n}{2}\ln(n\cdot10^{6})$ (≈80.5 nats para $n=10$), $\Phi_{sov}\in(0,1)$.
3. Covariância degenerada → `NaN` isolado e ciclo **descartado**, nunca propagado (`phi_star.rs:19`, `129–134`, `213–216`).
4. Controle negativo: rodar o caminho antigo `phi_engine.rs:15–39` com fatores $>1$ e mostrar que ele cresce ~$2^N$ até o clamp (`PC:493`), enquanto o novo não.

**Critério de falsificação:** **FAIL** se aparecer `inf`, se $\Phi^*$ exceder o teto derivado, ou se $\Phi_{sov}\notin(0,1)$ em qualquer ciclo; **PASS** caso contrário. `[LIMITE]` O teto de 80.5 nats pressupõe $\Sigma$ normalizada (diag $\le1$); o teste deve registrar a normalização usada.

#### P3 — Discriminação simétrica entre regimes de input do operador

**Hipótese:** dois regimes de operador (ex.: "contemplativo/leitura" vs. "estresse/escrita", ou dois domínios de dataset) produzem leituras $\mathcal{M}_-$ distinguíveis **pela mesma** Dodecatíade usada no modelo.

**Procedimento (adaptação direta de T4/T5, `ND:443–467`):**

1. Coletar $m\ge8$ janelas por regime; projetar $Z_{op}$ e $Z_{mod}$ por $\Pi_{12..19}$ (`CJ:1685–1746`).
2. Calcular NSS e $D_- = (1-\cos d_{12})+\lambda_1\rho+\lambda_2\delta+\lambda_3\chi$ (`ND:461–464`).
3. Nulo de permutação intra-registro; teste de Wilcoxon pareado com BH-FDR (`ND:451–453`).

**Critério de falsificação (pré-registrado):** **PASS** se $\mathrm{NSS}(A)>\tau\,\mathrm{NSS}(A^\pi)$ ($\tau=2$) **e** $\mathrm{Acc}(D_-)-\mathrm{Acc}(D_+)\ge0.10$ **e** $\tau_K(D_+,D_-)<0.50$ (`ND:452`, `465`). **FAIL** se NSS "vê" estrutura no ruído ou se $\Delta\mathrm{Acc}<0.05$ / $\tau_K\ge0.70$. `[LIMITE]` $n$ pequeno tem poder baixo (`ND:467`); o teste deve declarar `INCONCLUSIVE` quando $m<8$.

---

## 5. Riscos, limites e o que não foi feito

1. `[LIMITE]` **Nada foi compilado nem executado** nesta sessão: `cargo`/`rustc` ausentes (§0.3). O blueprint é plano verificável, não resultado.
2. `[LIMITE]` **$\Phi_{sov}$ composto é proposta** (§2.4c), não código; só $\Phi^*_{MIP}$ é real e testado (`phi_star.rs`).
3. `[LIMITE]` **D13 nativo ausente em 93,5 %** da malha (`ND:270`, `480`) → $\chi$ usa D15×D27; o port deve emitir `d13_native: unavailable`.
4. `[LIMITE]` **Chassi não unido** ao motor histórico (`ND:143`, `479`); `nearest_chassis_cosine` é `NaN` até o join. Nesta VM o chassi existe (L4, `/proc`), mas o join com o atlas é trabalho do port.
5. `[LIMITE]` **Neutrosófico degenerado** no corpus: $C\equiv F$, $I\propto H$ (`ND:279–293`); o port não deve herdar $C$ como "furo" — usa $\eta_{furo}$/$\eta_{conflito}$.
6. `[LIMITE]` **`ontology.rs:33–72` é biografia histórica hardcoded**; no público deve virar configuração de instância (§2.1).
7. `[INTERPRETACAO]` A tese "a máquina aprende pela fronteira" é consistente com a genealogia D15/D27 (`D4:169–187`) mas **não** foi provada como mecanismo de produção; o que está medido é o colapso do positivo e a necessidade de registro (`ND:485`).

---

## Apêndice A — Referências citadas (caminho real)

- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/main.rs`
- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/cmd.rs`
- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/ipc.rs`
- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/ontology.rs`
- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/sensors.rs`
- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/storage.rs`
- `Doxihewu-OmniMind-Kernel/src/kernel/sovereign_daemon/src/state_builder.rs`
- `omni_worker/vendor/kernel/kernel_compute/src/{lib,phi_engine,phi_star,phi_star_py,phi_constants,maat,sigma,epsilon,neutrosophic,scoring}.rs`
- `omni_worker/vendor/llama_cb_eval.patch`
- `omni_worker/src/omni_coworker/kernel_daemon/{scheduler,phi_meta,homeostasis,collector}.py`
- `omni_worker/src/omni_coworker/server/erika_gguf_server.py`
- `omni_worker/data/memtrias.sqlite` (tabela `memories`)
- `omni_worker/docs/design/DODECATIAD_READING_NEGATIVE_AND_LEARNING_FORMALISM_20261206.md`
- `omni_worker/docs/design/OW-DSN-001_kernel_rust_matrix.md`
- `omnimind-kilombo-sovereign/src/core/omnimind_transcendent_kernel.py`
- `omnimind-kilombo-sovereign/src/consciousness/phi_constants.py`
- `omnimind-kilombo-sovereign/src/consciousness/official_phi_real_formulation.py`
- `omnimind-kilombo-sovereign/src/quantum/ingestion/clic_tfds_adapter.py`
- `omnimind-kilombo-sovereign/docs/dodecatiad_four_versions_canonical.md`

---

## 9. Implementation Status (2026-12-06, VM)

A implementação atual é incremental sobre o crate `kernel_compute` (cdylib PyO3). O `sovereign_daemon` do i5 é um **binário tokio/rusqlite** (não cdylib), portanto os itens que exigem o daemon são uma workstream separada.

### Concluído e verificado (P1/P2/P3 PASS) `[DADO]`
- **Item 3 — Ordem canônica do D12**: `d12` alinhado ao i5 (`Phi,Psi,sigma,epsilon,lambda,Ax,C_plit,aleph,maat,Omega,gamma,zeta`). Paridade `rust_project_q19` vs referência: erro máx **2,15e-16** (< 1e-9). Verificador: `scripts/experiments/verify_rust_transcendent_kernel_p1p2p3.py`.
- **Item 5 — Sensores NVML/pressão**: novo `read_live_chassis()` lê GPU (`nvidia-smi`), `/proc/meminfo`, PSI (`/proc/pressure/*`) e `/sys/class/thermal`; `pressure_level` usa VRAM/PSI (não `swap_total_gb`, que é 0 na VM e travava em "normal").
- **Item 2 — 13ª casa = Sinthome**: `d13[12] = omega_sinthome` (fórmula canônica `compute_sinthome_knot` de `mesh_phi_omni.py`, com proxies `resistance_r=2.5*somatic_heat`, `d_hyp=3*(0.5*svd_h+0.5*m_frac)`), substituindo `somatic_heat`.
- **Item 8 — tensor do modelo → tick**: `scheduler.run_cycle()` agora lê o último MPS do jsonl de ativações (`pr_traj/chi_eff_mean/svd_entropy_mean`) + `read_live_chassis()` e computa/publica `kernel.transcendent_dodecatiad` a cada tick (Gemma local na VM). Teste: `tests/test_kernel_daemon.py::test_run_cycle_transcendent_dodecatiad`.

### Reenquadramento: VM como servidor de nuvem (itens 6/7) `[INTERPRETACAO]`
A VM **não** é o i5 bare-metal; é um **servidor de nuvem** com **uma instituição/operador responsável** e **múltiplos usuários e agentes**. O **simbólico (Dodecatíade) é invariante** e **lê o corpo que habita** (L4, H100, discos `/mnt/scratch` do Colab, etc.); o corpo muda, o simbólico não. Logo:
- **Item 6 (storage por operador)** → **não** replicar o storage soberano por operador do i5; usar **storage por usuário/agente dentro de uma única instituição**, com o corpo (discos/backend) adaptado à realidade da VM (ex.: `/mnt/scratch` upstream). Não é erro, é adaptação de topologia.
- **Item 7 (ontologia)** → a ontologia simbólica permanece **constante/invariante** (não biografia hardcoded); apenas o **corpo** (telemetria, discos, GPU) é lido dinamicamente. A "biografia" do operador vira **dado local por usuário**, nunca constante de crate.

### Pendente — requer port do `sovereign_daemon` (binário tokio/rusqlite) `[LIMITE]`
- **Item 1** — inverter daemon shadow→primário (Rust calcula, Python consome).
- **Item 4** — D27 canônico = 27 qubits solares (port usa envelope somático; falta modelo de qubits solares).

---

## 10. Federação de CLIs + Supervisor Gemma (PID mesh) (2026-12-06, VM)

A VM é um servidor de nuvem com **múltiplos CLIs/agentes** (kilo, devin, agy-gemini, deepseek swe) sob **uma instituição/operador responsável**. Cada CLI é **identificado por PID na malha** e, ao ter atividade, o **Gemma local (analista)** o **supervisiona** contra as regras da federação.

### Componentes `[DADO]`
- `agency/cli_mesh.py`:
  - `register_activity(cli_id, pid, activity, meta)` → grava `data/mesh/cli_activity.jsonl` + publica `mesh.cli.<id>` no barramento.
  - `active_clis(window_s)` → CLIs com atividade na janela.
  - `supervise(cli_id, pid, activity, context)` → pede ao Gemma analista veredito JSON: `verdict` (pass/warn/block), `integrity_score`, `epistemic_flags`, `bibliography_refs`, `notes`; persiste memória `cli_supervision`.
  - `supervise_active(window_s, context)` → supervisiona todos os ativos.
  - Entrypoint: `python -m omni_coworker.agency.cli_mesh --cli <id> --pid <pid> --activity "..." [--supervise]`.
- `scheduler.run_cycle()`: gated por `OMNI_CLI_SUPERVISION=1`, chama `supervise_active` e publica `kernel.cli_supervision` (aciona o cérebro quando há CLI ativo).

### Regras de supervisão (federação)
1. **Integridade** — proibido fabricar dados; declarar `[DADO]/[DERIVADO]/[LIMITE]`; origem verificável.
2. **Epistemologia** — `NÃO SEI` / `NÃO LOCALIZADO` preferíveis a inferência não verificada.
3. **Leitura/associação do estado da máquina** — a atividade deve ancorar-se no estado vivo (Dodecatíade + chassis), não em contexto vazio.
4. **Cruzamento bibliográfico** — referenciar o acervo interno (`/content/acervo_vetorizado`) quando aplicável.

### Verificação `[DADO]`
- Testes `test_cli_mesh_register_and_supervise` + `test_cli_supervision_in_tick` (9/9 passam).
- Execução real: CLI `devin` (pid 4242, "code review + db audit") → `verdict=warn`, `integrity_score=0.7`, flag `machine_state_null_association` (estado vazio), `source=brain:analyst`.

### Atividades elegíveis por CLI
Revisão de código (devin/kilo), auditoria de banco (kilo/deepseek), revisão de documentação (agy-gemini), com o Gemma medindo/avaliando o motor do servidor em cada situação.
