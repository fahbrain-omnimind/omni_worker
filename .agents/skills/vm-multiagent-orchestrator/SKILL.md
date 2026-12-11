---
name: vm-multiagent-orchestrator
description: Orquestração de revisão e síntese multiagente na VM usando rotação de modelos free (Devin SWE-2 Flash High, Kilo OpenRouter :free, NVIDIA NIM, fallback 1M ultra-barato) e Gemma local (:8098/:8099) para o corpus .pdf.txt. Use ao rodar ou ajustar review_loop.py, gemma_corpus_worker.py ou delegar tarefas longas.
---

# VM Multiagent Orchestrator (`omni_worker`)

## Roteamento por Tipo de Tarefa (Economia de Quota)
1. **Revisão de Código e Docs (`scripts/review_loop.py`):**
   - Alterna lotes pares/ímpares entre `devin --permission-mode dangerous --model swe-2-flash-high -p` (Free) e `kilo run --auto -m <modelo>` no pool `:free` do OpenRouter (`nemotron-3-ultra`, `nemotron-3.5-lightning`, `particle-1`, `ernie-5.5-flash-preview`, `gemma-4-31b-it`, `gemma-4-26b-a4b-it`).
   - Fallback automático 1M ultra-barato (`z-ai/glm-5.2` `$0.007/1M`, `deepseek/deepseek-v4.1-flash-1017` `$0.020/1M`) apenas se todos os free falharem.
   - Usa `fcntl.flock` em `docs/audits/CONSOLIDATED_PUBLIC_2026-12-11.md` para não colidir com o worker do corpus.
2. **Estudo e Síntese do Corpus `.pdf.txt` (`scripts/gemma_corpus_worker.py`):**
   - Usa **exclusivamente os servidores Gemma locais da VM** (`:8098` 26B e fallback `:8099` E4B, `ctx 8192`) — custo zero de API externa.
   - Gera fichas em `docs/reviews/corpus_cards/`, anexa em `docs/reviews/ACERVO_SYNTHESIS_2026-12-06.md` e sincroniza a cada 10 fichas.
3. **Triagem & Aplicação Ativa (Coordenador):**
   - Valida achados `P0`/`P1` no código real, corrige em commits atômicos com testes herméticos (`pytest`), reinicia daemons afetados quando seguro e audita o banco vivo (`shared_workspace.sqlite`) após o próximo ciclo.
