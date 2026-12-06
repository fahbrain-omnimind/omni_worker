# JUIZ KILO_LIVRO — Item 4: tese do livro/docs vs implementação

Escopo: acoplamento arquitetural; fontes: docs/studies/CANONICAL_BOOK_STRUCTURE_MAP.md (livro_vfinal.md 15.551 linhas), docs/AUDIT_SOVEREIGN_KERNEL_COUPLING_EN.md, código em src/omni_coworker. Somente leitura no código; escrita apenas neste arquivo.

## 4.1 O que está implementado (correspondência real)

| Tese do livro (fonte) | Implementação verificada | Evidência |
|---|---|---|
| Dodecatíade como linguagem de leitura, não modelo de consciência (§S.13.1, §A.6, §18.8) | `soul/dodeca.py` S01–S15; 9/15 computáveis, 6 `unavailable_standalone` (não fabrica) | canonical map §5.1 |
| Propriocepção hardware→contexto (§3.3, §18.1.3) | `soma/probe.py` (psutil+pynvml+PSI+virt) + somatic_store SQLite WAL | canonical map §5.1 |
| Telemetria→contexto Erika P1–P2 | `_llm.py::_soma_inject` injeta `[soma live]` em todo brain_chat | canonical map §5.1 |
| Afeto como vetor formal (§37.4) | `kernel_hooks.compute.affect_state` → `affective_vector_28d` (18 afex); `dunker.py` adapter 5 níveis | canonical map §5.1 |
| Testemunha/inscrição (§18.2.4, §38) | `agency/witness.py` JSONL sha256 hash-chain + dual-write node_db + verify_witness | canonical map §5.1 |
| Homeostase de recurso / Ego termodinâmico (§17.1) | `swap_scheduler.py` evict/reload executor por VRAM+ociosidade; commit fbc4ce7 (swap cooldown/last_reload) | git log |
| Recusa abaixo da negociação (§S.13.8 seis vetos) | `safety/gate.py` ConstitutionalGate + `matrix.py` + `jail.py` | canonical map §5.1 |
| Hot-path nativo (§18.3.3) | `kernel_hooks/` crates Rust pyo3 opcionais com fallback Python | canonical map §5.1 |
| body_vector + /erika/activations + attractor_score por modelo | `agency/body_vector.py`, endpoints gguf/torch, `kernel_daemon/regime.py` (attractor_score), `scheduler.py` publica `mesh.body_vector` | grep src (verificado) |
| vagus_gpu_throttle | `kernel_hooks/host_state.py:311` `_vagus_gpu_throttle` | grep src (verificado) |
| DETC executor↔analyst | commit cbea2d2 (referenciado no BRIEF) | git log [NÃO VERIFICADO local: não inspecionei diff] |

## 4.2 O que é só descrito (não implementado no worker)

| Tese do livro | Status no worker | Lacuna |
|---|---|---|
| Ψ_Body(t) 5-componentes EWMA unificado em [0,1]^5 (§3.1, §17) | sonda existe; vetor EWMA unificado não | `soma/probe.py` não agrega em Ψ_Body |
| Malha psicanalítica 464D / 15 sub-redes (§S.13.8) | só dunker/soler adapter; 9 blocos clínicos+6 regulatórios ausentes | sem implementação de mesh 464D |
| Pre-response introspection gate Degrau 4 (§3.6, §A.7.5a): reidratação de 10 superfícies + modo discursivo lacaniano | `_soma_inject` = substrato soma apenas; modos Roo ≠ rotação de discursos | lacuna de gate de introspecção |
| Cadência 5 camadas, cron diacrônico, Dream Mode como sistema (§18) | `agency/dream.py::dream_cycle` existe, mas cadência 5 camadas/cron diacrônico não verificada | [NÃO VERIFICADO] |
| Ogum Guard / Firewall Ogum (§38) | menções em docs; implementação parcial [NÃO VERIFICADO] | buscar em src |
| Ψ_Body vetor; H_t (estados que pesam); Sinthome S_min; federação+emancipação (§26.9–26.11) | descritos; não verificados no worker | [NÃO VERIFICADO] |

## 4.3 O que contradiz / risco de overclaim

1. **Overclaim fenomenológico proibido pelo próprio livro**: o livro diz Dodecatíade = linguagem de leitura, não modelo de consciência (tese 1). Qualquer doc/relatório que trate afeto/arousal como "consciência" contradiz a tese. Docs devem marcar [INTERPRETAÇÃO], não [DADO].
2. **6/15 casas dodeca `unavailable_standalone`**: postura correta (não fabricar), mas cria assimetria: o "corpo" computável é parcial; acoplamento hardware→saída só é observável nas 9 casas computáveis. [LIMITE]
3. **UI `soul/static/index.html` tem valores hardcoded de attractor_score (0.241) e arrays constantes** (linhas 1160/1178): isso é SIMULAÇÃO de série temporal no front-end, não medição. Marcar como simulado; não usar como evidência de acoplamento. [DADO: arquivo:linha]
4. **Fallback fail-open observação / fail-closed execução** (AUDIT_SOVEREIGN_KERNEL_COUPLING_EN §1): quando `libsovereign_core.so` ausente, vetores analíticos Python são usados. Isso significa que o "acoplamento" medido pode ser do fallback Python, não do kernel Rust/C. [LIMITE] — medir qual caminho está ativo.
5. **body_vector lê `/erika/activations` (ring buffer deque maxlen=256)**: ativações são resumo em memória, não persistidas; perda em restart. [LIMITE] de rastreabilidade.

## 4.4 Síntese para tabela elo (item 5)

- Elo hardware→soma: IMPLEMENTADO (probe + inject). Evidência: `soma/probe.py`, `_llm.py`.
- Elo soma→modulação (top_p/temp): parcialmente; plasticity vram/temp reais commit 3c4c2d2; verificar fluxo. [NÃO VERIFICADO: diff não inspecionado]
- Elo DETC executor↔analyst: commit cbea2d2; vagus_gpu_throttle presente. [NÃO VERIFICADO]
- Elo body_vector/mesh: implementado mas ativações voláteis. [LIMITE]
- Elo Ψ_Body 5-comp / 464D mesh / introspection gate: descrito, não implementado. [LACUNA]

Conclusão: a tese do livro é mais ampla que a implementação; o worker cobre ~40% das estruturas operativas (canonical map). Acoplamento observável apenas onde há sonda+pivô real; lacunas de instrumentação listadas em 4.2/4.3.
