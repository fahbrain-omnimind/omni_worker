# SOLAR_RESULT_R4_LINT — Mapa completo de lint/qualidade (round 4)

**Mito:** read-only sobre código; nenhum arquivo de código foi alterado. O resultado é escrito aqui.

**Escopo:** `/content/omni_worker`, branch `master`, commit `8df2982` (working tree com 2 PNGs modificados pré-existentes e arquivos de staging).

**Data/hora:** 2026-12-08T23:49Z (execução). **Ferramenta:** `.venv/bin/ruff` **0.17.6**; Python 3.13.16 no venv.

**Comandos reproduzíveis:**

```bash
cd /content/omni_worker
.venv/bin/ruff check src/ scripts/ tests/ --output-format=concise
.venv/bin/ruff check src/ scripts/ tests/ --statistics
.venv/bin/ruff check src/ scripts/ tests/ --fix --diff   # simulação: não escreve arquivos
```

Todos saem com **exit 1** (existem achados). O censo cobre `src/`, `scripts/` e `tests/`; **não** inclui `reference/`, `vendor/`, `docs/`, nem `scripts/coding_battery/victim` (excluído pelo próprio `extend-exclude` do projeto).

Estatuto: contagens abaixo são **[DADO]** (saída do ruff 0.17.6 sobre o working tree atual). Classificações de risco são **[INTERPRETAÇÃO]** sobre essas contagens.

---

## 0. Divergência com o brief — leia antes

**[DADO]** O brief fala em "**4 erros ruff conhecidos**" (3×BLE001 + 1×S110 em `scheduler.py`, + 1×BLE001 em `host_state.py`). O censo real é **628 achados em 35 códigos, em 63 arquivos distintos**.

- Os 5 pontos do brief existem e estão **exatamente** nas linhas citadas: `scheduler.py:52` (BLE001), `:71` (BLE001), `:91` (BLE001), `:91` (S110) e `kernel_hooks/host_state.py:732` (BLE001). São 5 achados, não 4 — o brief conta 4 só o `scheduler.py`.
- Mas são amostra: há **78 BLE001** e **23 S110** no total.
- O brief não cita 29 dos 35 códigos explicitamente (nomeia só `BLE001`, `S110`, `F841` e os três `UP` de tipos), incluindo os de maior volume: UP006 (183), UP045 (94), F401 (42), UP035 (30), EXE001 (28), I001 (25), F541 (24), PLW1510 (13), UP017 (10).
- O brief prevê "formato (E501, W) — provavelmente ruído". **Há zero E501 e zero W291/W293/W061**; o único código W é **W605 (7)** — escape inválido, que é bug real (SyntaxWarning hoje; SyntaxError em versões futuras do Python), não ruído de formato.

**[DADO]** Distribuição por diretório: `scripts` 393, `src` 226, `tests` 9 (soma 628). 57 arquivos fora de `tests/` e 6 dentro.

---

## 1. Censo completo

Tabela 1 — uma linha por código, com contagens reais do ruff. `src/scripts/tests` = ocorrências por diretório. `fixável` = ruff marca `[*]` (aplicável por `ruff check --fix`).

| código | n | fixável | src/scripts/tests | arquivos afetados (top 10) | descrição |
|---|---:|---:|---:|---|---|
| `UP006` | 183 | 183 | 94/89/0 | scripts/experiments/gemma4_t4x2_executor_ref.py ×77; src/omni_coworker/psychology/bio_neuro_weights.py ×29; src/omni_coworker/psychology/desire_engine.py ×22; src/omni_coworker/kernel_hooks/ablation_modulator.py ×21; scripts/experiments/run_swe_mps_ablation_battery.py ×12; src/omni_coworker/security/adversarial_detector.py ×9; src/omni_coworker/psychology/desire_epsilon.py ×6; src/omni_coworker/psychology/state_envelope.py ×5; src/omni_coworker/security/tool_guard.py ×2 | Generics PEP 585: `List`/`Dict`/`Tuple`/`Set` -> `list`/`dict`/`tuple`/`set` |
| `UP045` | 94 | 94 | 59/35/0 | scripts/experiments/gemma4_t4x2_executor_ref.py ×34; src/omni_coworker/psychology/bio_neuro_weights.py ×19; src/omni_coworker/psychology/desire_engine.py ×16; src/omni_coworker/psychology/desire_epsilon.py ×12; src/omni_coworker/kernel_hooks/ablation_modulator.py ×5; src/omni_coworker/security/adversarial_detector.py ×3; src/omni_coworker/security/tool_guard.py ×3; scripts/experiments/run_swe_mps_ablation_battery.py ×1; src/omni_coworker/psychology/state_envelope.py ×1 | `Optional[X]` -> `X | None` |
| `BLE001` | 78 | 0 | 16/62/0 | scripts/circuit_experiment_orchestrator.py ×17; scripts/experiments/gemma4_t4x2_executor_ref.py ×7; scripts/experiments/run_cli_vs_normal_dodecatiad_study.py ×7; scripts/autonomous_dual_brain_study.py ×4; scripts/bio_neuro_cellgemma_battery.py ×4; src/omni_coworker/cosmophysics/ingest.py ×4; src/omni_coworker/psychology/bio_neuro_weights.py ×4; scripts/experiments/run_frontier_ccpp_persona_vector_benchmark.py ×3; scripts/experiments/run_swe_mps_ablation_battery.py ×3; scripts/experiments/run_symmetric_chat_dodecatiad_reading.py ×3 | `except Exception` (catch-cego) sem filtro de tipo |
| `F401` | 42 | 42 | 8/34/0 | scripts/ple_battery/run_ple_battery.py ×9; scripts/coding_battery_adversarial_guard.py ×5; scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×3; src/omni_coworker/security/tool_guard.py ×3; scripts/bio_neuro_cellgemma_battery.py ×2; scripts/experiments/run_parallel_basal_and_modulated_battery.py ×2; scripts/mobile_models/quantize_mobile_suite.py ×2; scripts/music_experiment/run_music_smoke_battery.py ×2; src/omni_coworker/safety/lexeme_privacy_vault.py ×2; scripts/backup_complete_memory_and_research.py ×1 | import não utilizado |
| `UP035` | 30 | 2 | 19/11/0 | src/omni_coworker/psychology/bio_neuro_weights.py ×4; src/omni_coworker/security/tool_guard.py ×4; scripts/experiments/gemma4_t4x2_executor_ref.py ×3; scripts/experiments/run_swe_mps_ablation_battery.py ×3; scripts/ple_battery/run_ple_battery.py ×3; src/omni_coworker/kernel_hooks/ablation_modulator.py ×3; src/omni_coworker/psychology/desire_engine.py ×3; scripts/coding_battery_adversarial_guard.py ×2; src/omni_coworker/psychology/state_envelope.py ×2; src/omni_coworker/security/adversarial_detector.py ×2 | import deprecado de `typing` (`Dict`/`List`/`Tuple`/`Set`) |
| `EXE001` | 28 | 0 | 2/26/0 | scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×1; scripts/admissibility_audit/run_institute_audit_reanalysis.py ×1; scripts/backup_complete_memory_and_research.py ×1; scripts/build_dodecatiad_superindex.py ×1; scripts/circuit_experiment_orchestrator.py ×1; scripts/experiments/gemma4_t4x2_executor_ref.py ×1; scripts/experiments/run_adversarial_gate_calibrated_30v30.py ×1; scripts/experiments/run_adversarial_gate_nemotron_benchmark.py ×1; scripts/experiments/run_c2_scaled_orbital_lexeme_n30.py ×1; scripts/experiments/run_cli_vs_normal_dodecatiad_study.py ×1 | shebang presente mas arquivo sem bit de execução |
| `I001` | 25 | 25 | 3/18/4 | scripts/circuit_experiment_orchestrator.py ×5; tests/test_sovereign_ablation_and_kuramoto.py ×2; scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×1; scripts/coding_battery_adversarial_guard.py ×1; scripts/compare_12b_base_vs_erika.py ×1; scripts/experiments/gemma4_t4x2_executor_ref.py ×1; scripts/experiments/run_adversarial_gate_calibrated_30v30.py ×1; scripts/experiments/run_adversarial_gate_nemotron_benchmark.py ×1; scripts/experiments/run_cli_vs_normal_dodecatiad_study.py ×1; scripts/experiments/run_esid895_physical_wave_experiment.py ×1 | bloco de imports não ordenado/normalizado (isort) |
| `F541` | 24 | 24 | 0/24/0 | scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×21; scripts/coding_battery_adversarial_guard.py ×1; scripts/experiments/run_swe_mps_ablation_battery.py ×1; scripts/mobile_models/quantize_mobile_suite.py ×1 | f-string sem placeholders |
| `S110` | 23 | 0 | 7/16/0 | scripts/bio_neuro_cellgemma_battery.py ×3; scripts/autonomous_dual_brain_study.py ×2; scripts/experiments/gemma4_t4x2_executor_ref.py ×2; scripts/experiments/run_cli_vs_normal_dodecatiad_study.py ×2; scripts/experiments/run_symmetric_chat_dodecatiad_reading.py ×2; src/omni_coworker/agency/doctor.py ×2; scripts/circuit_experiment_orchestrator.py ×1; scripts/dashboard_export.py ×1; scripts/experiments/swe_periodic_battery_auditor.py ×1; scripts/music_experiment/run_music_smoke_battery.py ×1 | `try`/`except`/`pass` silencioso |
| `PLW1510` | 13 | 0 | 0/13/0 | scripts/experiments/run_swe_mps_ablation_battery.py ×8; scripts/backup_complete_memory_and_research.py ×3; scripts/circuit_experiment_orchestrator.py ×1; scripts/mobile_models/quantize_mobile_suite.py ×1 | `subprocess.run` sem `check=True` |
| `RUF100` | 13 | 13 | 1/8/4 | scripts/circuit_experiment_orchestrator.py ×5; scripts/sismico_sync.py ×2; tests/test_review_orchestration.py ×2; scripts/autonomous_dual_brain_study.py ×1; src/omni_coworker/psychology/desire_engine.py ×1; tests/test_erika_gguf_server.py ×1; tests/test_lexeme_steer_endpoint.py ×1 | directiva `noqa` sem efeito (E402 não habilitado) |
| `UP017` | 10 | 10 | 1/9/0 | scripts/experiments/gemma4_t4x2_executor_ref.py ×2; scripts/ple_battery/run_ple_battery.py ×2; scripts/bio_neuro_cellgemma_battery.py ×1; scripts/experiments/audit_1000_postfix_language_mps.py ×1; scripts/experiments/run_delegation_attractor_mps_study.py ×1; scripts/experiments/run_swe_mps_ablation_battery.py ×1; scripts/experiments/verify_rust_transcendent_kernel_p1p2p3.py ×1; src/omni_coworker/store/hypergraph_query.py ×1 | `datetime.timezone.utc` -> `datetime.UTC` |
| `S112` | 8 | 0 | 2/6/0 | scripts/experiments/run_cli_vs_normal_dodecatiad_study.py ×4; src/omni_coworker/agency/doctor.py ×2; scripts/experiments/audit_1000_postfix_language_mps.py ×1; scripts/experiments/run_symmetric_chat_dodecatiad_reading.py ×1 | `try`/`except`/`continue` silencioso |
| `F841` | 7 | 0 | 0/6/1 | scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×2; scripts/circuit_experiment_orchestrator.py ×2; scripts/autonomous_dual_brain_study.py ×1; scripts/ple_battery/run_ple_battery.py ×1; tests/test_sovereign_ablation_and_kuramoto.py ×1 | variável local atribuída e nunca usada |
| `W605` | 7 | 7 | 0/7/0 | scripts/ple_battery/run_ple_battery.py ×7 | escape inválido em string literal |
| `RUF046` | 6 | 4 | 1/5/0 | scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×2; scripts/admissibility_audit/run_institute_audit_reanalysis.py ×2; scripts/experiments/gemma4_t4x2_executor_ref.py ×1; src/omni_coworker/soul/remember.py ×1 | cast `int()` redundante |
| `FURB167` | 5 | 5 | 0/5/0 | scripts/experiments/run_swe_mps_ablation_battery.py ×4; scripts/experiments/audit_1000_postfix_language_mps.py ×1 | alias `re.M`/`re.U` em padrão regex |
| `RUF059` | 5 | 0 | 1/4/0 | scripts/experiments/run_falsifiable_cross_studies_c1_c2_c3.py ×2; scripts/circuit_experiment_orchestrator.py ×1; scripts/experiments/run_adversarial_gate_calibrated_30v30.py ×1; src/omni_coworker/security/adversarial_detector.py ×1 | variável de unpacking descartada |
| `RUF012` | 4 | 0 | 4/0/0 | src/omni_coworker/security/tool_guard.py ×3; src/omni_coworker/soma/gpu_wear.py ×1 | atributo de classe mutável (lista/dict como default) |
| `SIM115` | 3 | 0 | 0/3/0 | scripts/bio_neuro_cellgemma_battery.py ×1; scripts/experiments/run_cli_vs_normal_dodecatiad_study.py ×1; scripts/gen_erika_batch_audits.py ×1 | `open()` sem context manager |
| `DTZ003` | 2 | 0 | 0/2/0 | scripts/backup_complete_memory_and_research.py ×2 | `datetime.utcnow()` (datetime naive/depreciado) |
| `FURB192` | 2 | 0 | 0/2/0 | scripts/experiments/run_esid895_physical_wave_experiment.py ×1; scripts/experiments/run_swe_mps_ablation_battery.py ×1 | `sorted()` usado para obter o máximo |
| `PLR0402` | 2 | 2 | 0/2/0 | scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py ×1; scripts/admissibility_audit/run_institute_audit_reanalysis.py ×1 | import de módulo por alias em que `from ... import` é mais claro |
| `RUF034` | 2 | 0 | 1/1/0 | scripts/circuit_experiment_orchestrator.py ×1; src/omni_coworker/store/code_index.py ×1 | condicional `if`/`else` inútil |
| `UP009` | 2 | 2 | 0/2/0 | scripts/circuit_experiment_orchestrator.py ×1; scripts/ple_battery/run_ple_battery.py ×1 | declaração de encoding UTF-8 desnecessária |
| `B009` | 1 | 1 | 0/1/0 | scripts/music_experiment/run_music_smoke_battery.py ×1 | `getattr` com nome constante |
| `FURB188` | 1 | 1 | 0/1/0 | scripts/experiments/gemma4_t4x2_executor_ref.py ×1 | slice condicional -> `str.removesuffix()` |
| `PIE810` | 1 | 0 | 1/0/0 | src/omni_coworker/cosmophysics/ingest.py ×1 | `startswith` com tupla de 1 elemento |
| `PLR1730` | 1 | 1 | 1/0/0 | src/omni_coworker/soma/gpu_wear.py ×1 | `if` substituído por `max()` |
| `PLW0602` | 1 | 0 | 1/0/0 | src/omni_coworker/activation_beta/attractor.py ×1 | `global` declarado sem atribuição |
| `RUF022` | 1 | 1 | 1/0/0 | src/omni_coworker/psychology/__init__.py ×1 | `__all__` fora de ordem |
| `SIM102` | 1 | 0 | 0/1/0 | scripts/experiments/gemma4_t4x2_executor_ref.py ×1 | `if` aninhado -> `if` único |
| `SIM117` | 1 | 0 | 1/0/0 | src/omni_coworker/store/state_guard.py ×1 | `with` aninhados -> `with` com múltiplos contextos |
| `UP034` | 1 | 1 | 1/0/0 | src/omni_coworker/integration_loop/modulator.py ×1 | parênteses extraneousos |
| `UP037` | 1 | 1 | 1/0/0 | src/omni_coworker/psychology/bio_neuro_weights.py ×1 | aspas redundantes em anotação de tipo |
| **total** | **628** | **419** | **226/393/9** | 63 arquivos distintos | 35 códigos |

**[DADO]** 628 = 419 com fix seguro + 209 sem fix. 19 dos 35 códigos têm ao menos um fix disponível. `--fix --diff` simula **469 edições em 47 arquivos / 195 hunks** (maior que 419 porque há 104 pares `file:line` com mais de um código e fixes sobrepostos na mesma linha contam uma vez na aplicação e várias na soma de achados) **[INTERPRETAÇÃO]**. **17** fixes adicionais exigem `--unsafe-fixes`.

---

## 2. Classificação por risco

A tabela abaixo — os três pedidos do brief, com as contagens somadas dos códigos de cada grupo.

| bucket | códigos (n) | achados | sem fix automático | com fix |
|---|---|---:|---:|---:|
| (a) segurança/correção real | `BLE001` (78), `S110` (23), `PLW1510` (13), `S112` (8), `F841` (7), `W605` (7), `RUF059` (5), `RUF012` (4), `SIM115` (3), `DTZ003` (2), `RUF034` (2), `PLW0602` (1) | **153** | 146 | 7 |
| (b) estilo mecânico / modernização | `UP006` (183), `UP045` (94), `F401` (42), `UP035` (30), `EXE001` (28), `I001` (25), `F541` (24), `RUF100` (13), `UP017` (10), `RUF046` (6), `FURB167` (5), `FURB192` (2), `PLR0402` (2), `UP009` (2), `B009` (1), `FURB188` (1), `PIE810` (1), `PLR1730` (1), `RUF022` (1), `SIM102` (1), `SIM117` (1), `UP034` (1), `UP037` (1) | **475** | 63 | 412 |
| (c) formato (E501/W) | — (nenhum) | **0** | 0 | 0 |
| **total** | 35 códigos | **628** | 209 | 419 |

**[INTERPRETAÇÃO]** Um achado fica na fronteira: **W605 (7)** está em (a) por ser bug real, embora seja autofixável (`--fix` adiciona o prefixo `r` à string). Se preferir contá-lo como mecânico, (a) passa a 146 e (b) para 481. **F541 (24)** já está em (b): é código morto, mas a correção é puramente mecânica (remove o prefixo `f`).

---

## 3. Hotspots: 10 arquivos com mais violações (não-testes)

Os 10 arquivos somam **425** dos 619 achados fora de `tests/` (69%).

| # | arquivo (não-teste) | n | top 3 códigos | exemplo file:line |
|---|---:|---:|---|---|
| 1 | `scripts/experiments/gemma4_t4x2_executor_ref.py` | 131 | `UP006` (77), `UP045` (34), `BLE001` (7) | `scripts/experiments/gemma4_t4x2_executor_ref.py:109:35` (UP006) |
| 2 | `src/omni_coworker/psychology/bio_neuro_weights.py` | 58 | `UP006` (29), `UP045` (19), `UP035` (4) | `src/omni_coworker/psychology/bio_neuro_weights.py:36:12` (UP006) |
| 3 | `src/omni_coworker/psychology/desire_engine.py` | 43 | `UP006` (22), `UP045` (16), `UP035` (3) | `src/omni_coworker/psychology/desire_engine.py:31:39` (UP006) |
| 4 | `scripts/circuit_experiment_orchestrator.py` | 36 | `BLE001` (17), `I001` (5), `RUF100` (5) | `scripts/circuit_experiment_orchestrator.py:84:8` (BLE001) |
| 5 | `scripts/experiments/run_swe_mps_ablation_battery.py` | 34 | `UP006` (12), `PLW1510` (8), `FURB167` (4) | `scripts/experiments/run_swe_mps_ablation_battery.py:120:91` (UP006) |
| 6 | `scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py` | 31 | `F541` (21), `F401` (3), `F841` (2) | `scripts/admissibility_audit/reproduce_yochanan_etapa_ii_rigorous.py:175:11` (F541) |
| 7 | `src/omni_coworker/kernel_hooks/ablation_modulator.py` | 31 | `UP006` (21), `UP045` (5), `UP035` (3) | `src/omni_coworker/kernel_hooks/ablation_modulator.py:53:22` (UP006) |
| 8 | `scripts/ple_battery/run_ple_battery.py` | 23 | `F401` (9), `W605` (7), `UP035` (3) | `scripts/ple_battery/run_ple_battery.py:30:8` (F401) |
| 9 | `src/omni_coworker/psychology/desire_epsilon.py` | 19 | `UP045` (12), `UP006` (6), `UP035` (1) | `src/omni_coworker/psychology/desire_epsilon.py:26:20` (UP045) |
| 10 | `src/omni_coworker/security/adversarial_detector.py` | 19 | `UP006` (9), `UP045` (3), `UP035` (2) | `src/omni_coworker/security/adversarial_detector.py:27:44` (UP006) |

**[INTERPRETAÇÃO]** Os dois primeiros hotspots (`gemma4_t4x2_executor_ref.py`, 131; `bio_neuro_weights.py`, 58) são quase inteiramente modernização de tipos (UP006/UP045/UP035) — refatoração barata e de risco baixo. Já `circuit_experiment_orchestrator.py` (36) é o oposto: 17 BLE001 + 5 I001 + 5 RUF100, ou seja, revisão manual real. `reproduce_yochanan_etapa_ii_rigorous.py` (31) é F541/F401/F841 — limpeza de script de auditoria.

---

## 4. Proposta de correção em lote

### (i) O que pode ir por `--fix` automático sem revisão

**419 achados em 19 códigos** (tabela abaixo). Em resumo: modernização PEP 585/604 (`UP006` 183, `UP045` 94), imports mortos (`F401` 42), ordenação (`I001` 25), f-strings mortas (`F541` 24), `noqa` stale (`RUF100` 13), `datetime.UTC` (`UP017` 10), escapes (`W605` 7) e demais unárias.

| código | n com fix seguro | n total | cobertura |
|---|---:|---:|---:|
| `UP006` | 183 | 183 | 100% |
| `UP045` | 94 | 94 | 100% |
| `F401` | 42 | 42 | 100% |
| `UP035` | 2 | 30 | 7% |
| `I001` | 25 | 25 | 100% |
| `F541` | 24 | 24 | 100% |
| `RUF100` | 13 | 13 | 100% |
| `UP017` | 10 | 10 | 100% |
| `W605` | 7 | 7 | 100% |
| `RUF046` | 4 | 6 | 67% |
| `FURB167` | 5 | 5 | 100% |
| `PLR0402` | 2 | 2 | 100% |
| `UP009` | 2 | 2 | 100% |
| `B009` | 1 | 1 | 100% |
| `FURB188` | 1 | 1 | 100% |
| `PLR1730` | 1 | 1 | 100% |
| `RUF022` | 1 | 1 | 100% |
| `UP034` | 1 | 1 | 100% |
| `UP037` | 1 | 1 | 100% |

Ressalvas que evitam surpresa:

- `UP035`: só **2 de 30** têm fix seguro. Em amostra mínima (`from typing import Dict, List` + anotações), `--fix` e `--unsafe-fixes` não produzem diff: é edição manual de import.
- `W605` é autofixável e correto (adiciona `r"`), mas é bug real — não trate como "só estilo".
- `F541`/`RUF100`/`F401` removem código; valide com testes e com leitura dos diffs antes de commitar em massa.
- `--fix` **não mexe em 16 códigos (todos os achados): `BLE001`, `EXE001`, `S110`, `PLW1510`, `S112`, `F841`, `RUF059`, `RUF012`, `SIM115`, `DTZ003`, `FURB192`, `RUF034`, `PIE810`, `PLW0602`, `SIM102`, `SIM117` — 179 achados. Em `UP035`, 28 dos 30, e em `RUF046`, 2 dos 6, também ficam fora (soma: 209).

### (ii) O que exige revisão manual caso a caso

**(a) Risco real — 153 achados, 146 sem fix automático.**

| código | n | risco concreto | decisão recomendada |
|---:|---:|---|---|
| `BLE001` | 78 | catch-cego engole falhas reais (ex.: bugs de orquestração do pipeline) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `S110` | 23 | except-pass silencia erro sem trace | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `PLW1510` | 13 | falha de subprocesso ignorada (exit != 0 não levanta) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `S112` | 8 | except-continue silencia erro e segue com estado inválido | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `F841` | 7 | variável morta pode indicar lógica descartada/remessa | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `W605` | 7 | escape inválido (SyntaxWarning hoje; SyntaxError em versões futuras) | autofixável: `--fix` adiciona o prefixo `r` à string |
| `RUF059` | 5 | variável descartada em unpacking (pode indicar campo faltando) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `RUF012` | 4 | lista/dict de classe compartilhada entre instâncias (mutabilidade) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `SIM115` | 3 | file handle sem fechamento garantido (vazamento em loop) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `DTZ003` | 2 | datetime naive em comparações/serialização (fuso) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `RUF034` | 2 | ramo morto por condição sempre verdadeira/falsa | revisar caso a caso; logar + re-raise quando o escopo não for seguro |
| `PLW0602` | 1 | `global` sem atribuição (código morto/confuso) | revisar caso a caso; logar + re-raise quando o escopo não for seguro |

**[INTERPRETAÇÃO]** Ordenação segura de ataque: (1) `scripts/` primeiro (393 achados, maior volume, menor criticidade de execução em produção); (2) `src/omni_coworker/security/` e `soma/` por último (caminhos críticos). Em `BLE001`/`S110`/`S112`, a política recomendada por arquivo: logar com `logger.exception` e re-lançar quando o erro não for esperado; `except Exception: log + continue` só em laços de bateria onde o contrato é "não derrubar o lote". O achado de `pipeline-order` citado no brief é exatamente o tipo de bug que um `except Exception: pass` esconde — não automatizar esses.

**(b) Não-fixáveis de baixo risco — 63 achados.**

| código | n | por que exige revisão | ação sugerida |
|---:|---:|---|---|
| `EXE001` | 28 | não tem fix seguro no `--fix` | verificar shebang e chamadas; `chmod +x` é seguro se o shebang bate com o interpretador usado |
| `UP035` | 28 | não tem fix seguro no `--fix` | reescrever `from typing import ...` para builtins (sem `--fix`); conferir usos em runtime/get_type_hints |
| `RUF046` | 2 | não tem fix seguro no `--fix` | remover `int()` desnecessário (valor já int) |
| `FURB192` | 2 | não tem fix seguro no `--fix` | substituir `max(sorted(...))` por `max(...)` |
| `SIM102` | 1 | não tem fix seguro no `--fix` | fundir `if`s aninhados com `and` (verificar semântica de curto-circuito) |
| `PIE810` | 1 | não tem fix seguro no `--fix` | passar tupla única ao `startswith` |
| `SIM117` | 1 | não tem fix seguro no `--fix` | fundir `with`s aninhados |

**Observação sobre EXE001 (28):** é operacional, não semântico: shebang presente sem bit de execução. `chmod +x` em lote é seguro se o shebang aponta para interpretador existente; verificar antes se o arquivo é chamado como `./script` (aí é bug real) ou só via `python script` (cosmético).

### (iii) O que configurar como ignore, se o projeto decidir não corrigir

- **Não recomendo** ignorar BLE001, S110, S112, PLW1510, F841, RUF012, SIM115, RUF034, DTZ003, RUF059, PLW0602: são os itens que o brief chamou de "não deveríamos ter nenhum".
- `requires-python = ">=3.11,<3.14"`. Consequência para as modernizações: **nenhuma** exige >3.11, então não há modernização de tipo que precise ser ignorada por versão. `UP045` exige 3.10+, `UP006`/`UP035` 3.9+, e **`UP017` (`datetime.UTC`) é o mais restrito: 3.11+** — exatamente o piso do projeto, seguro hoje, mas quebraria se o `requires-python` fosse rebaixado para 3.10.
- Se a decisão for NÃO corrigir, o alvo de `ignore` seria o volume barato: `UP006`, `UP045`, `UP035` (307 achados) via `[tool.ruff.lint] ignore`, ou melhor `per-file-ignores` para `scripts/**` (legado de bateria) mantendo `src/` governado. Ignorar `E501` é irrelevante: **não está habilitada** (ver §5).
- Melhor retorno de configuração: fixar `required-version = "0.17.6"` e declarar `select` explícito. Hoje o conjunto aplicado é o padrão da versão instalada — o censo muda se o ruff mudar.

---

## 5. Verificação de configuração

**[DADO]** `pyproject.toml`, seção `[tool.ruff]` (linhas 85-86), contém **apenas**:

```toml
[tool.ruff]
extend-exclude = ["scripts/coding_battery/victim"]
```
Não há `select`, `ignore`, `extend-select`, `per-file-ignores`, `target-version` nem `line-length`. `requires-python = ">=3.11,<3.14"` está em `[project]`.

**[DADO]** `ruff check --show-settings` resolve: `unresolved_target_version = 3.11` (inferido do `requires-python`), `line_length = 88`, `preview = disabled`, e o conjunto habilitado inclui S (BLE001, S110, S112), B009, RUF012/RUF034/RUF046/RUF059/RUF100/RUF022, UP006/UP017/UP035/UP045/UP009/UP034/UP037, PLR0402/PLR1730/PLW0602/PLW1510, FURB167/FURB188/FURB192, SIM102/SIM115/SIM117, I001, EXE001, F541, F841, W605.

**[DADO]** `E501` **não** está no conjunto habilitado: um arquivo com linha de ~120 caracteres passa no `--check` default (`All checks passed`), enquanto `--select E501` nesse mesmo arquivo reporta 1 erro. Ou seja: não há ruído de largura de linha neste censo, e o bucket (c) do brief vem vazio.

**[DADO]** Compatibilidade dos `UP*` apontados com o alvo 3.11: `UP006`/`UP035` (PEP 585/604, ≥3.9), `UP045` (≥3.10), `UP017` (`datetime.UTC`, **3.11+**), `UP037`/`UP034`/`UP009` (sem exigência nova). Todos aplicáveis ao `requires-python` atual.

---

## 6. Limitações do mapa

- **Não rodei `--fix`** (o brief é read-only): as 469 edições são **previstas** pela simulação `--diff`, não validadas em execução. **Não rodei `pytest`** (fora do escrito do brief); qualquer onda de correção deve rodar `ruff check --fix` em branch + `pytest` + `git diff` revisado.
- Contagens do working tree atual. Os 2 PNGs modificados não afetam Python. O censo não cobre `reference/`, `vendor/`, `docs/` nem o diretório excluído `scripts/coding_battery/victim`.
- O resultado depende da versão do ruff (0.17.6). Sem `select`/`required-version` no `pyproject.toml`, um ruff diferente produziria um censo diferente — é a principal fragilidade do mapa, mais do que os achados em si.

---

## 7. Recomendação em uma linha

Três ondas: **(1)** `--fix` seguro em branch (419 achados / 47 arquivos) + `chmod +x` nos 28 EXE001 após checar shebangs; **(2)** limpeza manual dos 63 achados sem fix de baixo risco/operacional (`UP035` 28, `EXE001` 28, `RUF046` 2, `FURB192` 2, `SIM102`/`PIE810`/`SIM117` 1 cada); **(3)** BLE001/S110/S112/PLW1510/RUF012/F841/RUF034/DTZ003/RUF059/PLW0602 (146 achados) caso a caso, começando por `scripts/` e terminando em `src/` e `security/`.

---

## Anexo A — comandos

```bash
cd /content/omni_worker
.venv/bin/ruff check src/ scripts/ tests/ --output-format=concise | tee /tmp/ruff_concise.txt
.venv/bin/ruff check src/ scripts/ tests/ --statistics
.venv/bin/ruff check src/ scripts/ tests/ --fix --diff | tee /tmp/ruff_fixdiff.txt
.venv/bin/ruff check --show-settings | grep -E "target-version|line_length|preview"
```

## Anexo B — como as contagens foram derivadas

Parseia-se `ruff check ... --output-format=concise` (628 linhas de achado, 0 linhas não parseáveis) e agrega por código e por arquivo. `--statistics` foi executado e confirma o total de 628. A soma por código na Tabela 1 é 628; a soma da coluna `fixável` é 419.

