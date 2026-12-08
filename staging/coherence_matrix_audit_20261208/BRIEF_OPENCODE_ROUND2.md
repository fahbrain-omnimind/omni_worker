# BRIEF OPENCODE ROUND 2 — Fundamentos bibliográficos para coerência de malha (2026-12-08)

**Escopo**: read-only. Estudo bibliográfico: extrair da bibliografia
neuro/systems/engineering-math os fundamentos formais para medir
coerência/integração/sincronia num sistema telemétrico como o omni_worker.
Escreva em `staging/coherence_matrix_audit_20261208/OPENCODE_RESULT_ROUND2.md`.

**NÃO edite código. Leitura apenas.**

## Corpus a consultar

1. `/content/neuro_system_engineering_mathematics/txt/` — 45 obras `.pdf.txt`
   (papers ScienceDirect neuro/comportamento, Kreyszig Advanced Engineering
   Mathematics, Kaplan Advanced Calculus, multi-agent consensus control,
   model-free adaptive control, acoplamento efático Cunha 2021, etc.).
2. `staging/coherence_matrix_audit_20261208/neutrosophic_book.txt` —
   Neutrosophic Cybersecurity (Jafari/Smarandache/Nordo 2026): cubo [0,1]³,
   fusão convexa, ordem parcial ⪯, abstention.
3. `docs/design/OW-STU-016*` (auditoria IIT 3.0/4.0 vs GWT — Doerig, Merker,
   COGITATE), `docs/design/OW-MATH-001*` (scale_stack), demais `docs/design/*`
   relevantes a metastabilidade/coerência.
4. `/content/acervo_livros/manifest_129_livros_20261023.json` +
   `manifest_acervo_180_obras_20261109.json` — catálogo das obras
   fundamentais vetorizadas (use para localizar títulos relevantes).

## Contexto do problema [DADO]

O omni_worker mede "coerência" por ciclo. Descobrimos que:
- `phi_meta.integration` (MI pairwise sobre 7 flags binárias) ≈ 0 porque as
  flags quase não variam (2 estados distintos em janela de 40) — medida
  degenerada por falta de entropia.
- `synergy_proxy` (MI entre séries binárias de ativação de prefixos do bus)
  ≈ 0 porque o bus só tem tráfego quando agentes CLI delegam — nesta VM
  o regime é esparso.
- `kuramoto_r_triad` ≈ 0.97 saturado — possivelmente degenerado também
  (fases extraídas de vetor 10D quase constante → r≈1 trivial).
- `coherence_now` (1−2·pstdev sobre pressões de hardware) funciona mas mede
  só a soma.

## Perguntas obrigatórias (estatuto epistêmico em cada resposta)

1. **Fundamentos**: o que a bibliografia define como medida válida de
   coerência/sincronia/integração para sistemas dinâmicos? Citar obra+capítulo
   (Kreyszig: análise espectral/correlação; consensus control: parâmetro de
   ordem; neuro papers: metastabilidade/sincronia neural).
2. **Degenerescência**: o que a literatura diz sobre medidas de informação
   mútua/entropia quando as variáveis são quase constantes? Como se mede
   integração sob entropia degenerada (normalização, granularidade,
   variáveis latentes contínuas vs binarizadas)?
3. **Regimes esparsos**: como consenso/coerência é medido em sistemas
   event-driven/esparsos (ver paper Event-Triggered Consensus)? Analogia
   para nosso bus quieto: medir atividade vs medir estrutura?
4. **GWT-lite**: segundo OW-STU-016 e os papers neuro do corpus, o que
   caracteriza "ignição" de um workspace — diversidade de broadcast basta,
   ou exige amplificação não-linear + recorrência sustentada?
5. **Proposta fundamentada**: quais 2-3 medidas de coerência da bibliografia
   são implementáveis com O(window)/ciclo sobre nossos canais existentes
   (phi_meta, freud10d.state_vec, kuramoto, soma, bus)? Para cada uma:
   fórmula, requisito mínimo de dados, comportamento sob regime degenerado.

Formato: markdown, citações obra+capítulo/página quando possível, estatuto
epistêmico em cada afirmação, tabela comparativa final das medidas propostas.
