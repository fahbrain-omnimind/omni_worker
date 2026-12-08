# BRIEF NEMOTRON (OpenRouter) ROUND 4 — Auditoria fórmulas×métricas×payloads (2026-12-08)

Você é um auditor matemático. Abaixo está o código-fonte COMPLETO dos
módulos de telemetria do omni_worker (Python) + um payload real de
exemplo. Analise e produza um relatório markdown. NÃO invente campos;
cite a função/linha aproximada de cada achado. Marque cada afirmação
com [DADO] (evidência no código) ou [INTERPRETAÇÃO].

## Perguntas obrigatórias

1. **Matriz fórmula→métrica**: para cada métrica publicada nos
   payloads, liste a expressão matemática exata que a produz
   (domínio, agregação, janela). Tabela: `métrica → fórmula →
   entradas → saída → módulo`.

2. **Correlação fórmula×complexidade**: quais fórmulas reduzem a
   complexidade do sinal (ex.: binarização, clip, threshold, média
   de pares) vs quais preservam? Para cada redutora: quanto da
   variância original sobrevive? Onde um colapso de cardinalidade
   (ex.: flag binária sobre sinal contínuo) torna a métrica
   degenerada quando a janela é quase constante?

3. **Elementos emitidos**: cruze o que cada módulo EMITE no payload
   com o que as fórmulas realmente usam como entrada. Liste campos
   publicados que são derivados-triviais de outros campos do mesmo
   payload (redundância) e campos computados que nunca são publicados
   (trabalho invisível).

4. **Degenerescência formal**: identifique as 3 fórmulas com maior
   risco de saturar/colapsar (constante ou binária) sob regime real
   e justifique matematicamente (ex.: MI sobre variáveis quase
   constantes → 0; cos-similaridade sobre vetor quase constante → 1;
   pstdev sobre pressões correlacionadas → enviesado).

5. **Proposta priorizada**: 3 alterações de fórmula de maior
   ganho informacional por linha alterada — para cada: fórmula atual,
   fórmula proposta, por que mede mais (entropia preservada,
   cardinalidade, janela mínima).

Formato: markdown com tabelas; sem código executável necessário.

===== CÓDIGO-FONTE =====
