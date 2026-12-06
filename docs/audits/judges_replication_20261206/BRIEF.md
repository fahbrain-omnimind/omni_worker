# BRIEF — Auditoria de replicação pós-correções (2026-12-06)

Regras (obrigatórias):
- Somente LEITURA em data/, scripts/, src/, docs/results/. Escreva APENAS o seu arquivo em docs/audits/judges_replication_20261206/.
- Nunca imprima chaves/segredos. Não derrube os servidores :8098/:8099. Não use sudo/kill.
- Cite só números que você verificou com um comando (registre o comando). Marque [DADO]/[LIMITE]/[NÃO VERIFICADO].
- Se travar >5 min num passo, registre o bloqueio e siga para o próximo.

Contexto: desde 2026-12-05 foram aplicadas correções reais (git log --since=2026-12-05): vram/temp reais em plasticity_resource, cooldown/last_reload no swap_scheduler, locks (_STATE_LOCK, _CLIENTS_LOCK, TrustSystem), rehydrate de estado no scheduler/doctor, correção fork() do PyPhi (phi_iit.py), vagus_gpu_throttle, merge /erika/activations.

Tarefa: para cada experimento/bateria (DBs em scripts/*/*.sqlite e data/*.sqlite; JSONs em docs/results/*2026120[3-6]*):
1. Dizer se foi gerado ANTES ou DEPOIS das correções (compare timestamps/commits) e se a correção pode ter afetado o resultado.
2. Apontar o que precisa ser reexecutado (ex.: basal_vs_modulated_280turns_20261203 está em 272/280; refactor_battery em 1 run) e o que é replicável sem GPU.
3. Cruzar estatísticas entre estudos (ex.: basal_vs_modulated 20261105 vs 20261203; cosmo N=10000; neutrosophic N1–N8) e dizer se a replicação sustenta ou refuta cada conclusão.
4. Fechar com tabela: experimento | pré/pós-correção | veredito de replicação | ação.
