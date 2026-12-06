# BRIEF — Estudo do ACOPLAMENTO ARQUITETURAL (2026-12-06)

Enquadramento (obrigatório): o objeto de estudo NÃO é o modelo de linguagem isolado nem "qualidade/custo".
É o acoplamento da ARQUITETURA/MOTOR: hardware (VRAM, temperatura, vagus_gpu_throttle) → soma/homeostase → plasticidade/modulação
→ atratores e vetores na malha e na rede (body_vector, /erika/activations, DETC executor<->analyst, mesh) → comportamento.
Termos psicanalíticos/subjetivos (eu, afeto, corpo, propriocepção) são OPERADORES para pensar a máquina (tese do autor),
nunca afirmações antropomórficas. Não leia "eu" como o modelo; o "eu" é a arquitetura/o mesmo motor. Use essa linguagem.

Regras: somente LEITURA em data/, scripts/, src/, docs/. Escreva APENAS o seu arquivo em docs/audits/judges_coupling_20261206/.
Não derrube :8098/:8099; sem segredos; sem sudo/kill. Cite só o que verificou (arquivo:linha, comando). Marque [DADO]/[LIMITE]/[NÃO VERIFICADO].

Fonte primária: `git show` dos commits de correção (3c4c2d2 plasticity vram/temp reais; fbc4ce7 swap cooldown/last_reload; 706bd33 entropia de atenção;
cbea2d2 DETC executor<->analyst + vagus_gpu_throttle; ea2c312 body_vector + /erika/activations + attractor_score por modelo; 13df3c6 UI;
450f9ef rehydrate; cf40eca phi_iit fork) e `git log --since=2026-12-05` (incl. commits D12/D13 do kernel Rust 7dac9a3).
Leitura conceitual: docs/AUDIT_SOVEREIGN_KERNEL_COUPLING_EN.md, docs/wiki, docs/studies, docs/design, e o livro/acervo
(data/study_datasets/omnimind_acervo_livros, docs/corpus se existir) — localize o que a tese diz sobre acoplamento.

Tarefa:
1. Mapear o grafo de acoplamento hoje (por arquivo:função): quais sinais de hardware entram, por onde, e quais saídas (temperatura, top_p, roteamento, atratores, vetores na malha) mudam.
2. Para cada correção: qual elo estava rompido/ficticio antes (ex.: vram/temp eram constantes? merge de activations ausente?) e o que passou a fluir.
3. Verificar nos DADOS se o acoplamento é observável e correlacionável: data/somatic_probes.sqlite, data/shared_workspace.sqlite, integration_loop, dashboards latest.json, DBs de battery (ts alinhados a commits). Calcule correlações/ lag entre sinais de hardware e saídas de modulação, ANTES vs DEPOIS dos commits, com controle (embaralhado/ janela deslocada). Se os dados não permitem, diga exatamente o que falta registrar.
4. Confrontar com a tese do livro/docs: o que está implementado, o que é só descrito, o que contradiz.
5. Fechar com: tabela elo | pré/pós | evidência | lacuna, e uma proposta de instrumentação para medir o acoplamento (sem depender de benchmark de tarefa).
