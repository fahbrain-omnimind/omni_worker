# BRIEF — Estudo & Design de Acoplamento de Desgaste Físico (Arrhenius / Fadiga Térmica / Rainflow) na GPU (2026-12-06)

Objetivo: sair do gate saturado baseado só em uso estático de VRAM (`vram_ratio >= 0.90` → `vagus_gpu_throttle = 1.0`) para um gate baseado em **taxa de desgaste físico e mudança macro/temporal** (Arrhenius, fadiga térmica rainflow/Coffin-Manson, histerese térmica, vacâncias/materiais calibrados do `omnimind-kilombo-sovereign` e datasets físicos no HF).

Regras obrigatórias:
- Somente LEITURA em `/content/omnimind-kilombo-sovereign/`, `/content/Doxihewu-OmniMind-Kernel/`, `/content/omni_worker/src/`, `/content/omni_worker/data/`.
- Escreva APENAS o seu arquivo em `/content/omni_worker/docs/audits/judges_wear_arrhenius_20261206/`.
- Não derrube `:8098`, `:8099`, `:8081` nem o benchmark `cosmo_postfix_500`. Sem sudo/kill, sem imprimir segredos.
- Cite `arquivo:linha`, fórmulas exatas, constantes calibradas e comandos verificados. Marque `[DADO]` / `[DERIVADO]` / `[LIMITE]`.

Fontes primárias já localizadas:
- `/content/omnimind-kilombo-sovereign/omnimind-native/crates/omnimind-kernel-core/src/thermal.rs`
- `/content/omnimind-kilombo-sovereign/omnimind-native/crates/omnimind-kernel-core/src/multilattice.rs`
- `/content/omnimind-kilombo-sovereign/src/continuity/hysteresis_operator.py`
- `/content/omnimind-kilombo-sovereign/tests/analysis/test_arrhenius_wear_calibration.py`
- `/content/omnimind-kilombo-sovereign/tests/consciousness/test_thermal_rainflow_fatigue.py`
- `/content/omnimind-kilombo-sovereign/tests/consciousness/test_somatic_vacancy_integration.py`
- `/content/omnimind-kilombo-sovereign/revisao/E04_beta_wear_exponente_20261014.md`
- `/content/omni_worker/data/somatic_probes.sqlite` (`probes` com `gpu_temp_c`, `power_w`, `util_percent`, `vram_used_gb`)
- `/content/omni_worker/src/omni_coworker/kernel_daemon/{homeostasis.py,scheduler.py}`, `kernel_hooks/host_state.py`, `integration_loop/modulator.py`, `psychoanalysis/plasticity_resource.py`.
