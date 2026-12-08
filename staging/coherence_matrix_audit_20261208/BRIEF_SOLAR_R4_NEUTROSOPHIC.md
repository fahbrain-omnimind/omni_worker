# BRIEF SOLAR (Nous) ROUND 4 — Matrizes formais neutrosóficas (2026-12-08)

**Escopo**: read-only. Escreva o resultado em
`staging/coherence_matrix_audit_20261208/SOLAR_RESULT_R4_NEUTROSOPHIC.md`.
NÃO edite código. Estatuto epistêmico [DADO]/[DERIVADO]/[INTERPRETAÇÃO]
em cada afirmação.

## Fonte

`staging/coherence_matrix_audit_20261208/neutrosophic_book.txt` —
Neutrosophic Cybersecurity Mathematical (Jafari/Smarandache/Nordo 2026).
~700KB. Use grep/sed para localizar capítulos; NÃO leia o livro inteiro
linearmente.

## Contexto [DADO]

O omni_worker emite métricas escalares por ciclo em
`data/shared_workspace.sqlite` (tópicos `kernel.*`, `agency.*`).
Queremos mapear nossos dados para o formalismo neutrosófico (T,I,F):
T=grau de verdade/membership, I=indeterminação, F=falsidade/
contra-evidência — possivelmente como matrizes/cubos por canal.

## Perguntas obrigatórias

1. **Formalismo central**: extraia do livro as definições formais de:
   (a) conjunto neutrosófico (T,I,F) e restrição sobre soma;
   (b) cubo/neutrosophic cube [0,1]³ e ordem parcial ⪯;
   (c) operações de fusão/convexidade entre fontes;
   (d) abstention/recusa quando I alto.
   Citar capítulo/seção do livro para cada.

2. **Matrizes**: o livro define matrizes neutrosóficas (ex.: matrizes de
   relação, matrizes de decisão, neutrosophic adjacency)? Extraia a
   construção formal (elementos, operações, fecho).

3. **Métricas derivadas**: quais escalares o livro deriva de (T,I,F)?
   (ex.: score=T−F, indeterminacy normalizada, distância ao vértice
   ideal, entropia neutrosófica). Listar fórmulas exatas.

4. **Mapeamento proposto**: para 5 dos nossos canais reais —
   `coherence_now` (metastability), `integration` (phi_meta),
   `synergy_proxy` (ignition), `kuramoto_r` (sovereign_kuramoto),
   `scalar_lack` (lack_graph) — proponha como derivar T, I, F a partir
   do que já existe no bundle (ex.: F ← tension_penalty do freud10d,
   I ← absent_fields do envelope). Tabela:
   `canal → T←campo → I←campo → F←campo → justificativa`.

5. **Ciberceticismo**: o livro aplica (T,I,F) a cybersecurity; quais
   construções transferem diretamente para "saúde de um sistema
   telemétrico" (detecção de anomalia = polo F; abstinência de
   decisão = polo I)?

Formato: markdown, citações de seção do livro, tabela de mapeamento.
