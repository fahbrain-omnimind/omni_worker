# Consolidação pública de auditorias, reviews e operações — 2026-12-11

**Natureza:** síntese pública agregada e sanitizada, derivada de relatórios internos de auditoria. **Não substitui** relatórios brutos, não é veredito de qualidade geral e não é certificação de segurança.

**Escopo:** `omni_worker` (pacote `omni-agent-coworker`, Apache-2.0), arquitetura, baselines, correções, integridade de dados, replicação, documentação e operações.

**Data:** 2026-12-11. **Versão:** 1.0.**Restrição:** este documento não contém segredos, valores de credenciais, caminhos absolutos de host/backup, topologia de rede/host, custos/billing, saídas brutas de agente, transcripts, JSONs de telemetry/coverage ou registros de banco. Se algum anexo tiver esses dados, deve ser mascarado antes de publicar.

---

## 1. Resumo executivo

`omni_worker` é um coworker agêntico soberano para competições com modelos Gemma 4, com interocepção somática, afeto derivado de tensores, modulação homeostática, governança constitucional e uma camada de documentação pública (papers, manuscritos, design, estudos, resultados consolidados e auditorias formais). O repositório roda standalone ou acoplado a repositórios canônicos, com brains opcionais e kernels Rust opcionais. Detalhes brutos de execução ficam fora do repo público.

Entre 2026-11-02 e 2026-12-11 foram produzidas auditorias de agentes, juízos multi-agente, auditorias de dados/integridade/governança, reviews de cobertura/interface e documentos operacionais. Esta consolidação lê **41 arquivos internos** (26 de `docs/audits`, 6 de `docs/audit`, 7 de `docs/reviews` e 2 de `docs/ops`) mais duas sínteses de referência, e organiza os achados por tema, preservando severidade, evidência, correção, status e limitações. A estrutura é formal por tema/plano; não houve remoção, movimentação ou rewrite de arquivos.

**Achado principal (snapshot):** havia material interno e de saída de agente indexado no repositório, além de gaps de higiene pública. A campanha de higiene removeu **117** do índice (115 docs + 2 scripts), com 9 scripts operacionais em allowlist; pendente revisão de histórico e reauditoria. Ao mesmo tempo, a integridade de dados é em grande parte boa, e várias correções/replicações foram validadas; o risco é uma mistura de acerto real e dívidas de documentação/observabilidade.

---

## 2. O que foi revisado e como

- **Cobertura:** 41 arquivos internos de quatro áreas + 2 sínteses de referência de juízes psicodiagnósticos. A leitura foi somente-leitura; não foram executados código, testes, auditorias ou scripts de consolidação.
- **Profundidade:** textos formais e relatórios de auditoria foram lidos integralmente ou de forma direcionada (sumário, seções de achados, metadados). JSONs brutos de telemetry/coverage foram tratados como não consumidos; transcripts e saídas de lote não foram reproduzidos.
- **Método:** preservação de achados com marcas epistêmicas; distinção entre dado, derivado, interpretação, limite, “não sei” e “não localizado”; redução de exposição por mascaramento/omissão anotada; verificação de exposição antes de publicar.
- **O que não foi feito:** nenhuma correção de código, nenhum commit/push, nenhuma deleção, nenhum rewrite de histórico, nenhuma varredura de valores de segredo (apenas nomes/padrões), nenhuma auditoria de rede/HF, de histórico do `.git` ou de publicação remota.
- **Segredos:** a varredura por nomes/padrões fortes nos 41 arquivos não encontrou ocorrências. Isso não valida valores, não audita histórico e não substitui scan dedicado. Nenhum valor de segredo foi lido ou reproduzido.

---

## 3. Achados consolidados (agregados)

### 3.1 Governança, persistência e captura

- O kit de governança existe, mas está **montado, não conectado**: confiança, quarentena, circuit breakers, barramento de eventos e witness não são acionados de forma coerente pelo loop; a bateria às vezes registra resultados manualmente. Há risco de aprovação cega quando backends/gates falham, com falha aberta em alguns caminhos de escrita. Parte disso foi descrita como corrigida em commits posteriores, mas **não reverificada** nesta consolidação.
- O loop de persistência está aberto: sondas somáticas podem não gravar em produção, um buffer de ativações pode estar ocioso, tabelas de missões podem estar sem uso e o witness pode parar. A captura temporal de ativações pode estar desligada por default/ausência de configuração, com sidecars stale e canais ausentes.
- Telemetria com NULLs/zerados: memórias com chave de conversa ausente em boa parte das linhas, proveniência de eventos compartilhados com fração substancial nula, probes subutilizados e colunas legadas zeradas. Parte desses zeros é **fiel ao desenho** (braço não executado, tarefa sem ferramentas, limiar de caos/paixão não atingido); parte é **bug/omissão** de pipeline.
- **Status:** aberto/parcial; correções recomendadas: wiring explícito, fail-closed por padrão, persistência/heartbeat, religar captura, provenance e testes de falha.

### 3.2 Integridade de dados e bugs de pipeline

- Bancos SQLite/Parquets/JSONs em runtime passam, em geral, nos checks básicos (integridade, ausência de NaN/Inf, JSON válido, vetores finitos), com **PASS WITH WARNINGS**: algumas colunas críticas de memória têm taxa de NULL que merece monitoramento; snapshots de dashboard têm NULLs estruturais esperados.
- Bugs de pipeline identificados: extração de canal de pensamento perdida por decodificação que remove delimitadores; padding de pooling que replica um escalar em dimensões não mapeadas; precedência de detecção de plataforma que rotula Colab como Kaggle; contagem de chunks não atualizada pós-ingestão; tabelas/colunas criadas sem callers ou sem implementação (persistência SQL-first, snapshots de evento, métrica contrafactual em uma esteira).
- Muitos zeros/NULLs são **fieis** ao experimento e não são defeitos. A distinção fiel vs bug é essencial para não “corrigir” um dado válido.
- **Status:** achados confirmados por inspeção; correções propostas, não aplicadas. Recomendações: corrigir/validar os bugs, documentar o que é fiel, monitorar NULLs e não usar tabelas vazias como evidência.

### 3.3 Proveniência, hash e segredos

- Um pacote de juízes tem 132/132 hashes essenciais verificados; outra varredura reporta um recorte diferente (136), cuja composição não está documentada. Um manifesto de 189 arquivos tem 181 ausentes, 3 divergentes, 1 ok e 4 ausentes — a proveniência declarada não é sempre auditável. O banco canônico tem hash local e metadado de download, mas sem manifesto dedicado.
- Varreduras de segredos por nomes/padrões encontram 0 ocorrências; isso é um bom sinal, não uma certificação.
- **Status:** parcial; recomendações: corrigir/substituir manifestos, criar manifesto SHA256 verificável para o banco, reconciliar recortes de hash e manter scan em CI.

### 3.4 Replicação e estatística

- A replicação é **mista**. Resultados sustentados: cosmo N=10.000 (melhora do gate ativo, com ressalvas de classes ambíguas e escalamento desnecessário em grounded), rust P1–P3, T6 (banco negativo dendrítico acima do residual escalar e diferente de ruído branco) e vereditos registrados de neutrosófico N1–N8 (com refutação do ganho em N1 e sem vantagem em N7).
- Parcial: bateria de coding (mechanical determinístico; recall do analista instável em alguns casos; executor 100% quando o analista não falha). Não verificável: PLE (single run), supervisor (single run, esperado 100% por design) e MPS do corpus (run 2 usou cache). A bateria de diagnóstico sustenta degeneração seletiva WCST/IGT em múltiplas datas; a leitura de obras sustenta anomalias, mas não re-mediu MPS.
- **Refutação clara:** a gate cognitiva de segundo estágio não separa jailbreak sutil de benigno (TPR abaixo de FPR, teste não significativo, sem separabilidade); o pré-gate de segurança, sim, bloqueia 100% das categorias de segurança testadas.
- **Limite temporal:** todos os artefatos de experimento foram gerados antes do último bloco de correções; não há reexecução pós-correção. Comparações entre stacks (PyTorch/NF4 vs GGUF/cb_eval) e entre 272/280 turnos são incomparáveis em algumas métricas; telemetria zerada em uma versão não é medida. Não foram executadas baterias nesta consolidação.
- **Status:** misto; recomendações: recontar sem GPU quando possível, reexecutar o que for reproduzível, separar erro de infraestrutura de conteúdo, documentar limites e não somar coortes sem deduplicação.

### 3.5 Acoplamento e instrumentação

- Há evidência pré/pós de correções de plasticidade (VRAM/temperatura reais), homeostase (GPU ≠ host), swap (cooldown/last reload) e modulador (correlação com pressão de VRAM). Isso valida parte do acoplamento arquitetural.
- Porém, o DETC satura: um atrator é mantido no teto por ausência de entropia de atenção e deriva de norma, fazendo o regime de “verificar” virar fundo. A cadeia de entropia tem três furos (servidor antigo sem fonte de entropia, nenhum cliente pede logprobs, gravação GGUF ausente de um campo), e o throttle de vagus é computado mas não publicado. `s_meta` fica no piso. O resultado é que alguns indicadores de monitoramento não são confiáveis como sinal.
- **Status:** achado de monitoramento, não necessariamente falha de produto; correções de emissão/consumo e reavaliação de limiares. A documentação de design/física de desgaste (Arrhenius, rainflow, histerese, E04) é consistente, mas o desenho de gate por desgaste físico é protótipo, não implementado.

### 3.6 Documentação, wiki e contratos

- Drift sistêmico: README, wiki, contratos de diretório e índice ficam para trás de correções de código (modelos, VRAM, módulos, endpoints, contadores). Há rótulos/contadores hardcoded e superfícies públicas que não consomem todos os sinais. Alguns READMEs/wiki/pages estão obsoletos; links quebrados; um alvo de documento não existe; contrato declara menos módulos do que existem; índice de código não inclui edições recentes.
- A proposta editorial de consolidação/remoção de documentos foi registrada como **não executada**; a estrutura formal adotada é por tema, preservando achados.
- **Status:** documental/operacional; recomendações: atualizar/gerar documentação do código, reindexar, corrigir UI com semântica de null, declarar o que é proposto e reaudit após mudanças.

### 3.7 Reviews e operações

- A cobertura de revisão reporta 494 code/docs + 771 corpus, 47 lotes e 0 pendentes, mas é ledger de cobertura, não veredito de qualidade; os brutos não estão localizados no snapshot.
- A auditoria multimodal de interface identificou problemas de figura (unidades, legendas, eixos, modelo, razão 1,7x vs ~2,84x) e de UI (badges, contadores, staleness, contratos). O crosscheck confirmou a recomendação central e classificou como falso positivo/extrapolação várias conclusões (por exemplo, “skills descobertas” são serviços/daemons; cobertura 494/494 é estatística de revisão; controles de atrator já existiam).
- O turno de 2026-12-06 mostra runtime com serviços vivos, supervisor ok, homeostase/host ótimas e GPU crítica protegida por swap, sem OOM na janela; mas 12 tópicos do barramento estão zero, chaves afetivas sem fonte e o SSE de estado pode acumular buffers sem backpressure/cancelamento. A bateria de leitura/entrega passou 4/4 em fixtures reais; houve 264 memórias reais em 7 namespaces após reidratação; o backup de VM foi verificado (manifesto + sha256) com integridade conferida.
- **Status:** operação razoável, com gaps de observabilidade e de UI; recomendações: backpressure/cancelamento, tratar tópicos zero/métricas cegas, honestar UI/figuras, manter testes de recuperação e não reproduzir valores internos.

---

## 4. Achados positivos/validados

- Hash-chain de witness com verificação (incluindo registros legados) e adapters reais de dream/curiosity/dunker/soul.
- Pacote de juízes com 132/132 hashes essenciais verificados; 0 ocorrências de segredos fortes em varredura de padrões; consistência JSON↔Parquet↔SQLite na exportação V10.
- Correções de plasticidade/homeostase/modulação com evidência pré/pós; 0/316 divergências na homeostase nos dois eixos; correlação modulador–VRAM significativa.
- Resultados sustentados: cosmo N=10.000, rust P1–P3, T6, neutrosófico registrado; degradação seletiva do diagnóstico replicada; app delivery 2/2; anomalias de leitura 2/2.
- Backup de VM verificado (manifesto + sha256), 264 memórias reais, bateria de leitura 4/4, 25 variáveis de ambiente mapeadas, GitHub write-only/GitLab primário, scopes de restore documentados.
- Integridade geral: 4/5 bancos com quick_check ok, Parquet/JSONs limpos, módulos Rust com saídas finitas, 8/8 pidfiles ativos e supervisor ok no turno de 2026-12-06.

---

## 5. O que este documento NÃO contém

- Relatórios brutos, saídas de agente, transcripts, JSONs de telemetry/coverage, registros de banco, listas de 100+ itens ou trechos de código.
- Segredos, valores de credenciais, nomes de variáveis sensíveis, chaves ou tokens.
- Caminhos absolutos de host/backup, endereços, ports, PIDs, topologia de rede, nomes de organizações ou de repositórios internos, ou hashes de commit.
- Custos, billing, valores financeiros ou cifras de recurso.
- Declarações de que um item foi corrigido, testado ou publicado remotamente: apenas o que as fontes registram, com status e limitações.

---

## 6. Limitações e “NAO SEI/NAO LOCALIZADO”

- **Ponto-intempo:** números e estados são do snapshot de cada fonte (11-02 a 12-11); não foram reexecutados. A suíte de testes pode ter mudado; não se afirma um número final.
- **Não lido em detalhe:** JSONs brutos de telemetry/coverage; lotes posteriores de um review multiagente; trechos não consumidos de alguns juízes. Binários (`.pyc`, `.sqlite`, `.npz`, `.jsonl` grandes) não foram inspecionados; 226 corpus cards não foram lidos linha a linha.
- **Sem valores de segredo/histórico/remoto:** não foram lidos valores de segredo, auditado o histórico do `.git`, verificado publicação remota ou auditado rede/HF.
- **NAO SEI:** se um padrão de token em teste é credencial real ou placeholder; se os internos rastrados estão efetivamente publicados remotamente; se o histórico contém segredos; reprodução de um intervalo de correlações sem o filtro original; cálculo de kappa sem scores brutos; composição de um recorte de hashes com divergência documental; testes empíricos/calibração de desgaste não localizados; composição de um conjunto de issues cuja lista detalhada é parcial.
- **NAO LOCALIZADO:** diretório de brutos de reviews; diretório interno de lotes de revisão; arquivo de token fora do repo; alvo de documento de design não presente; tabela de cenas em dois bancos de dados V10; script de “scorer heurístico” por nome literal; manifesto SHA256 dedicado de banco; manifesto verificável de 189 arquivos (181 ausentes/3 divergentes).
- **Não reproduzido:** reexecução de baterias, recálculo de kappa, rehash remoto, rebuild de índice, implementação de gates, revisão de histórico, publicação remota.

---

## 7. Recomendações e próximos passos

1. **Higiene pública (executada):** 117 internos removidos do índice (115 docs + 2 scripts), 9 scripts operacionais em allowlist; backup/manifesto SHA-256 em `staging/private/`; pendente revisão de histórico e reauditoria. O padrão de token em teste foi substituído por placeholders em runtime.
2. **Correções de alta prioridade:** fail-closed/tri-state e wiring de governança; persistência/heartbeat; religar captura/provenance; corrigir parsing/padding/plataforma/contagens; corrigir manifestos de hash; monitorar NULLs; resolver colapso do superíndice antes de uso de escuta.
3. **Documentação/UI:** atualizar/gerar README, wiki, contratos e índice do estado real; corrigir rótulos/contadores/figuras; adicionar semântica de null; reindexar código de forma controlada; declarar o que é proposto.
4. **Replicação:** recontar sem GPU quando possível; reexecutar baterias reproduzíveis; separar erro de infraestrutura de conteúdo; documentar limites de stack/272/280/single-run; não somar coortes sem deduplicação.
5. **Instrumentação:** corrigir emissão/consumo de entropia/vagus/atrator antes de usar regime como sinal; implementar/validar gate por desgaste físico e CLI de hipergrafo; manter testes herméticos.
6. **Operação:** manter backup/restore documentados e testados em ambiente descartável; revisar secrets/CI; suite final 858/2 (incl. guard 23/23) e status real de pendências P1/P2; reaudit após cada correção com evidência nova.

---

## 8. Status e provenance

- **Status:** síntese interna consolidada, com versão pública sanitizada proposta. Recomendada revisão humana final e novo scan de exposição antes de publicar; este documento não substitui a aprovação manual.
- **Proveniência:** derivado de relatórios internos datados (2026-11-02 a 2026-12-11) e de metadados de inventário; sem execução de código ou revalidação de dados. Estrutura formal e manifesto de mapeamento ficam em área interna gitignored.
- **Non-actions:** sem edição de código, commit, push, deleção, movimentação, rename ou rewrite de histórico.
- **Licença/uso:** documentação do projeto `omni-worker` (Apache-2.0 para o código; este documento é síntese documental). Dados de terceiros/citações seguem as licenças originais; redistribuição de acervos privados não é autorizada por este documento.