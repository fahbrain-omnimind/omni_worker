# Briefing público de segurança — omni_worker (2026-12-11)

**Natureza:** síntese pública/formal. Documento derivado de relatórios internos, com exposição removida (caminhos, hosts/URLs internas, custos, segredos e saídas brutas). Não substitui relatórios brutos.
**Escopo:** arquitetura, baselines, correções P0, backlog P1, verificação/operação e política público/interno.
**Não inclui:** relatórios brutos, chaves/tokens, custos financeiros/billing, dados privados, caminhos de host/backup ou saídas de agentes. Este documento complementa o briefing formal curto em `BRIEFING_20261211.md`.

---

## 1. Resumo

`omni_worker` (pacote `omni-agent-coworker`, Apache-2.0) é um coworker agêntico soberano para competições Google Gemma 4, com interocepção somática, afeto derivado de tensores, modulação homeostática, governança constitucional e uma “Machine Public Soul”. Roda standalone ou acoplado a repositórios canônicos, com brains opcionais e kernels Rust opcionais. A documentação pública organiza papers, manuscritos, design, estudos, resultados consolidados e audits formais; detalhes brutos de execução ficam fora do repo público.

---

## 2. Baselines e método

| Fonte | Baseline / achado | Observação |
|---|---|---|
| SonarCloud (API anônima) | 53 BLOCKER+CRITICAL na API atual (32 CRITICAL / 21 BLOCKER); 55 no baseline 2026-12-09 (33/22) — 0 novas, 2 resolvidas em 15:37 | Triagem por regra/risco; não é veredito de qualidade geral. O gate `new` ainda aponta ao período 2026-12-09 até nova análise. |
| Kilo | 50 achados (5 CRITICAL, 10 HIGH, 25 MEDIUM, 10 LOW/INFO), com falsos positivos/limitações | Auditoria estática/forense; validar por contexto. |
| Hermes | 30 achados consolidados (1 CRITICAL, 6 HIGH, 17 MEDIUM, 6 LOW), com validação/correção dos achados do Kilo | Consistência entre juízes; divergências registradas. |
| Ruff `S,BLE` | 2.718 achados, dominados por `S101`, `S310`, `S603`, `S108`, `S607`, `S608`, `S105` | Triagem por risco; `S105`/`S6418` em código vendored são FP (`token` = afeto); `S608` em builders SQL é FP/baixo. |
| Plano histórico 2026-12-01/08 | 87 itens, 84 resolvidos, 3 obsoletos, 0 abertos | Status de plano, não garantia de correção em produção. |

Baselines são ponto-intempo e devem ser revalidadas antes de publicar. Números de achados não são métricas de qualidade do modelo. A leitura do Sonar é anônima e pode refletir o projeto publicado; não se reexecutou a auditoria nem o build de índice.

---

## 3. Correções aplicadas (P0)

| Tema | Correção | Testes |
|---|---|---|
| Paths/loop | `batch_id` 1..20, `erika_mode` allowlist, `out_dir` restrito (repo/ancestral/tmp, opt-in), `image_path` resolvido/confinado + symlinks fora rejeitados; `ah_cycles` validado antes do union | Testes de path traversal e validação de loop |
| Backup | Chave pública versionada (exceção no `.gitignore`), sidecar `<archive>.pub.pem`, restore prefere o sidecar, `data/backups` fora do tar, assinatura ECDSA P-256 obrigatória (fail-closed) | Testes de assinatura/backup (9/9, incluindo staging/unsigned/signed) |
| Restore | `--dest DIR` (staging) e `--allow-unsigned`; sem assinatura exige `--dest` (senão saída de erro); signed pode usar `--dest` ou o repo | Testes de staging/unsigned/signed |
| Brain | Gates server-side (`OMNI_COGNITIVE_GATE`, `OMNI_AFFECT_GATE`, `OMNI_GATE_FAIL_CLOSED`); `/basal_assistant` delega ao mesmo caminho gateado; veto final → 403; flags do cliente não desabilitam gates | Testes de cognitive gate (9/9) |
| Auth | `create_app(auth_enabled=None)` habilita por padrão (respeitando `OMNI_API_AUTH`); prefixes protegidos incluem `/mesh/`, `/brain/basal_assistant`, `/curiosity/`, `/loop/`, `/dream/`, `/soma/`, `/agency/`, `/kernel/`, `/telemetry/`, `/state/` | Testes de alvo 55/55 |
| restore_env | Token do GitLab via config/stdin (não em argv); checa/ajusta permissão 0600 do arquivo de credenciais, se existir | `bash -n`/revisão |

Hardening operacional registrado: venv default/perfil, `load_secrets.sh` com 0600/LF/uma export por linha, assinatura/sidecar de backup, exclusão de `data/backups`/segredos do archive, pulse reativado. Os testes de assinatura/backup passam 9/9; há 3 testes novos de restore. Suite final: **880 passed/2 skipped** (incl. **24/24** testes do guard e **10/10** da nova camada `omni_coworker.security.paths`: `confine_path`/`open_readonly_sqlite`/`safe_http_url`); `--all` em 1.267 arquivos limpo. Lote de contenção 2026-12-11: S8702 allowlist, S8703/S8706/S8707 em ~25 entry points (defaults reais do argparse), S5131/S5145/S5332, S1845/S2583/S3516/S5850/S7773/S1244/S7708 documentados, 18 labels de acessibilidade, SRI no Chart.js, `requirements.txt` fixado e 117 linhas S7688 adicionais (169 no total). Lote 2: S5443 com dirs/arquivos privados (0700/0600), follow-ups S8706/S8707, sinks S8703, S6418 verificado como dados (NOSONAR), reescritas S8786, CI supply-chain (`--only-binary` + lock/pins) e permissions do pages no job deploy; NOSONAR documentados em operator_history/tool_guard (contratos externos/teste) e S5725 Tailwind auto-hospedado com sha384 SRI + crossorigin (CDN removido; vendored em `docs/vendor` e `soul/static/vendor`). Pacote quântico: `reference/quantum_real_pack.npz` é a fonte pública canônica (sanitizado/versionado); `scripts/verify_quantum_real_pack.py` valida arrays/schemas e falha se houver refs a `/content/*.db`/segredos — o runtime não lê mais os bancos da i5. Suite final: **880 passed/2 skipped**. CI valida no push.

---

## 4. Backlog P1 (aberto)

- **Rotação de token:** política de entropia mínima e sem escolha do cliente para segredo compartilhado; rate/log/persistência explícita.
- **`review_loop`:** gate humano, sandbox/read-only, sem rede/credenciais git, sem push automático; sanitizar/quarentenar corpus externo.
- **`guard_sanitize` (parcial):** padrões ampliados para `glpat-`, `hf_`, `xox`, atributos `_KEY`/`_HMAC_KEY`/`_PRIVATE_KEY`/`_LEGACY_*`, base64/hex e entropia; 23/23 testes locais e `--all` em 1.267 arquivos limpo; pre-commit e CI ativos. Pendente: escanear histórico e rotacionar expostos.
- **Auto-restore:** fail-closed, comparação de versão/commit/backup prévio, staging/allowlist, não copiar `scripts/` cegamente; remover/depreciar opt-in de restore sem assinatura.
- **Lockfile/hashes:** `uv sync --locked`/`pip install --require-hashes`, extras fixos, verificação de downloads (`llama.cpp` commit, HF revisions/checksums).
- **XSS no dashboard:** corrigido — escaping de todos os sinks dinâmicos (`innerHTML`), `escapeHtml` passou a escapar aspas e headers CSP/nosniff/`X-Frame-Options`/`Referrer-Policy` no app; testes de regressão em `tests/test_dashboard_security.py`. S5131 só fecha em nova análise Sonar.
- **MD5:** corrigido em `corpus_integrity_app` (SHA-256, contrato e testes atualizados); S4790 só fecha em nova análise Sonar.
- **Caminhos/tmp previsíveis em runtime:** aberto — diretório privado 0700 + `tempfile`/`mkstemp`/`os.replace`/0600; fixtures/tooling documentados/isolados.
- **Supply chain:** revisions/checksums em builds/downloads; lockfile com hashes.
- **Autenticação/autorização:** `/mesh/*` com auth/allowlist/rate/prune; rotação de token; proteção de telemetria/estado; escopo de memória/tenant e sanitização de rehidratação; permissões de estado/backup; provisioning da chave pública de backup.
- **Operação/hardening:** CI em 3.13, `pyphi` em extra separado, rotação de logs, timeouts/retry, `doctor`, `free_router`, permissões 0600/0700, perfis full/lean, `OMNI_SYSTEM_SITE_PACKAGES=0`.
- **Higiene pública (executada):** 117 internos removidos do índice (115 docs + 2 scripts), 9 scripts operacionais em allowlist; backup/manifesto SHA-256 em `staging/private/`; pendente revisão de histórico, reauditoria e docs públicos antigos.

---

## 5. Verificação e operação

- Testes: suíte de assinatura/backup 9/9; cognitive gate 9/9; alvo de rotas de auth 55/55; testes de path traversal/loop e restore aplicados. Suite final a registrar.
- Backup/assinatura: backup assinado/verificado; sidecar gerado no próximo ciclo; restore sem chave pública/assinatura falha fechado; `data/backups` fora do tar.
- Integridade de bancos SQLite: 48/48 `integrity_check`/`quick_check` ok; 0 corrupção/locks; 1 banco com 149 órfãos de FK (não corrupção) — investigação interna. Não incluir caminhos/intermediários.
- Pulse: batida única executada e pusheada em GitHub/GitLab; loop reiniciado. Não reproduzir hash/commit interno aqui.
- Implantação: VM efêmera (≤24h, Colab/secret manager) vs usuário instalando em máquina própria; ports/endpoints autenticadas; secrets fora do repo/backup; backups internos não públicos; só alguns npz no dado do git; scripts de ambiente (Tailscale/bootstrap Colab) ficam fora do repo público.
- Perfis/opcionalidade: full/lean, brains opcionais, acervo/assets/kernel/code index opcionais, venv obrigatório, lockfile/`--frozen`, `OMNI_SYSTEM_SITE_PACKAGES=0`; documentar peso/disco.

---

## 6. Issues e política público/interno

O repo público recebe este briefing, o plano público e issues sanitizadas. Relatórios brutos (Kilo/Hermes/Sonar JSON), chaves, custos e detalhe interno ficam em storage/repo interno (gitignored) e não são commitados. Issues públicas usam template com escopo, risco, correção, testes, critério de saída, rollout/rollback e limitações; nunca colar segredo, caminho interno, transcript ou linha de DB. Issues internas referenciam a pública e guardam evidência bruta em storage interno.

**Próximos passos:** concluir a higiene pública (117 removidos do índice, 9 em allowlist; histórico/reaudição pendentes), fechar sub-issues conforme commits, tratar P1 em fatias com re-auditoria, e reaudit após cada correção; suite final 880/2 registrada, CI valida no push.

---

## 7. O que este briefing não contém

Nenhum segredo/token/chave privada, custo financeiro/billing, caminho de host/backup privado, dado de usuário, relatório bruto de agente/lote ou saída bruta. Valores sensíveis, se presentes em anexos, devem ser mascarados antes de publicar. A chave HMAC constitucional identificada em auditoria foi tratada como comprometida; a correção exige remover o fallback, exigir chave externa 0600/fail-closed e rotacionar, sem reproduzir o valor aqui.

---

## 8. Limitações e “NAO SEI/NAO LOCALIZADO”

- Auditoria estática + probes de leitura; não foi pentest contra serviço real, não se testaram GPUs/brains/tráfego real, não se executaram carga/DoS, veto forçado, build completo de índice com symlink ou injeção de memória end-to-end.
- Histórico do repositório não foi auditado para segredos passados; um arquivo não rastrado hoje pode estar em versões anteriores.
- Não foi verificado se os internos rastreados estão efetivamente publicados no GitHub/GitLab; foi verificado só o índice local.
- Conteúdo de scripts de ambiente sensíveis e do relatório de integridade de bancos interno: **NAO SEI** (não lidos). Arquivo de token em texto plano fora do repo: **NAO LOCALIZADO** no host atual (segundo relatório). Diretórios internos de review batches/data: **NAO LOCALIZADO**.
- Suite final: **NAO SEI/pendente**. Valores de segredo: não lidos/validados.
- Contagens são snapshot; arquivos gerados por testes/agentes podem aparecer/desaparecer. Re-rodar inventariação/publicação antes de afirmar limpeza.

---

## 9. Checklist antes de publicar

- [ ] Scan de segredos em nomes/padrões, sem imprimir valores; rotacionar qualquer segredo já publicado.
- [ ] Concluir histórico/reaudição após a remoção dos 117 do índice; confirmar allowlist de 9 scripts, build Pages e escaneamento final.
- [ ] Verificar `.gitignore`, `git ls-files` e clone limpo; remover do index (sem apagar) o que for interno, com coordenação.
- [ ] Revisar por leitura (não só script) o briefing e o diff público; conferir que não há caminhos/hosts/custos/raw.
- [ ] Rodar testes/CI, build Pages, smoke test e verificação pós-publicação.
- [ ] Confirmar suite final no CI e registrar o número no briefing; build Pages, smoke test e verificação pós-publicação.