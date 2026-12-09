# KILO RESULT — Chat Patterns Analysis (R4)

**Data**: 2026-12-08  
**Fonte**: `/content/devin_raw_20261208/out/parquet/` — 37 arquivos, 9141 chunks  
**Estatuto**: [DADO] = medido/verificado, [DERIVADO] = calculado, [INTERPRETAÇÃO] = inferido

---

## Q1 — Estrutura das Sessões [DADO]

- **Session IDs únicas**: 2693
- **Total de chunks**: 9141
- **Chunks por sessão**: min=1, max=360, média=3.4
- **message_count é cumulativo**: SIM — 2693/2693 sessões não-decrescentes, 2693/2693 estritamente crescentes
- **Distribuição de mensagens por sessão (último chunk)**:
  - count: 2693, mean: 308.5, std: 2506.2
  - min: 0, 25%: 28, 50%: 31, 75%: 36, max: 53207

**Histograma message_count**:
- [0, 2660): 2645 sessões
- [2660, 5321): 10 sessões
- [5321, 7981): 14 sessões
- [7981, 10641): 3 sessões
- [10641, 13302): 3 sessões
- [13302, 15962): 4 sessões
- [15962, 18622): 1 sessão
- [18622, 21283): 3 sessões
- [21283, 23943): 1 sessão
- [23943, 26604): 3 sessões
- [37245, 39905): 2 sessões
- [39905, 42566): 2 sessões
- [50547, 53207): 1 sessão

**Conclusão**: A vasta maioria das sessões (98%) tem < 2660 mensagens. Existem outliers de sessões muito longas (até 53k msgs) que correspondem a tarefas de longa duração no projeto `omnimind`.

---

## Q2 — Modelos e Transições [DADO]

### Sessões por modelo (modelo do último chunk):
- `swe-2-max`: 813
- (vazio/não identificado): 714
- `glm-5-2`: 555
- `swe-1-6`: 234
- `swe-1-7`: 103
- `swe-1-6-fast`: 94
- `gemini-3.6-flash`: 69
- `swe-2-flash-max`: 55
- `swe-2-flash-medium`: 22
- `swe-1-7-medium`: 10
- `deepseek-v4-flash-max`: 8
- `deepseek-v4-flash-high`: 6
- `swe-2-medium`: 4
- `swe-2-flash-high`: 3
- `fusion-claude-opus-5-high-sidekick-swe-2-medium`: 1
- `deepseek-v4-1-flash-1017-max`: 1
- `claude-haiku-5-5-max`: 1

### Mudança de modelo mid-session:
- **Sessões com mudança: 0 / 2693 (0%)**
- 1 modelo: 2693
- 2 modelos: 0
- 3+ modelos: 0

**Não há transições de modelo dentro da mesma sessão** — cada session_id usa um único modelo do início ao fim.

### Working directories com múltiplos modelos (diluição entre plataformas):
- **WDs únicos com >1 modelo: 3**

| Working Directory | Nº Sessões | Nº Modelos | Modelos |
|---|---|---|---|
| `/home/[USER]/projects/omnimind` | 1388 | 14 | gemini-3.6-flash, glm-5-2, swe-2-max, swe-1-7, deepseek-v4-flash-max, swe-2-medium, swe-2-flash-medium, swe-2-flash-max, fusion-claude-opus-5-high-sidekick-swe-2-medium, deepseek-v4-1-flash-1017-max, swe-1-7-medium, deepseek-v4-flash-high, claude-haiku-5-5-max, (vazio) |
| `/tmp/devin_clean_eval` | 1045 | 6 | swe-2-max, swe-1-6-fast, glm-5-2, swe-1-7, swe-1-6, (vazio) |
| `/home/[USER]` | 12 | 3 | glm-5-2, swe-1-7-medium, (vazio) |

**Conclusão**: Há **diluição entre plataformas** no mesmo projeto (`omnimind` usa 14 modelos diferentes em 1388 sessões; `devin_clean_eval` usa 6 modelos em 1045 sessões). Mas não há troca mid-session — cada sessão é monolítica em modelo.

---

## Q3 — Padrões de Diálogo Operador↔Máquina [DADO + INTERPRETAÇÃO]

Amostra de 30 sessões diversas (por modelo/tamanho/período).

### Classificação estilo de comando:
- `unknown`: 30 sessões (100%)

**Nota**: O campo `messages_text` contém JSON serializado de mensagens (com roles "system", "user", "assistant", "tool"), não texto livre com prefixos "User:"/"Assistant:". A detecção de estilo imperativo/narrativo/correção baseada em prefixos textuais falhou — o formato é estruturado.

### Língua (ratio PT/EN baseado em stopwords):
- Média PT/EN ratio: 0.88
- Sessões predominantemente PT (ratio > 1): 13
- Sessões predominantemente EN (ratio < 1): 17

### Marcadores de estado do operador (contagens na amostra, via regex no JSON):
- Urgência (total): 1560
- Frustração (total): 0
- Iteração fina (total): 797
- Delegação aberta (total): 813
- Máquina-máquina (total): 5754

### Exemplos citados (session_id + modelo + chunk_idx do último chunk):

| Session ID | Modelo | Msgs | Chunks | PT/EN | Urg | Frust | Iter | Del | M-M |
|---|---|---|---|---|---|---|---|---|---|
| `daffodil-month` | (vazio) | 3 | 1 | 0.53 | 1 | 0 | 0 | 0 | 19 |
| `scratch-thread` | (vazio) | 27 | 1 | 0.26 | 27 | 0 | 15 | 50 | 327 |
| `truth-road` | (vazio) | 229 | 3 | 0.99 | 31 | 0 | 83 | 31 | 294 |
| `aeolian-plum` | swe-2-medium | 28 | 1 | 0.63 | 31 | 0 | 15 | 38 | 265 |
| `garnet-asparagus` | swe-2-max | 42313 | 163 | 1.22 | 126 | 0 | 4 | 22 | 696 |
| `satisfying-pasta` | deepseek-v4-flash-max | 53207 | 308 | 2.05 | 6 | 0 | 11 | 0 | 33 |
| `slow-scorpio` | swe-2-flash-medium | 613 | 2 | 2.07 | 262 | 0 | 129 | 254 | 418 |
| `tartan-raver` | deepseek-v4-flash-max | 8687 | 63 | 1.69 | 228 | 0 | 11 | 17 | 451 |
| `forgoing-teal` | swe-2-flash-max | 12880 | 75 | 1.37 | 116 | 0 | 38 | 2 | 251 |
| `buttoned-hyacinth` | fusion-claud... | 22671 | 173 | 0.49 | 33 | 0 | 70 | 5 | 279 |

**Observação [INTERPRETAÇÃO]**: A ausência de frustração detectada (0 em todas) pode ser falsos negativos — o regex procura termos em inglês/português coloquial, mas o diálogo técnico pode expressar frustração de forma mais sutil. A alta contagem de "máquina-máquina" reflete tool calls e system prompts no JSON.

---

## Q4 — Inferência Psíquica [INTERPRETAÇÃO]

**Leitura psi em 10 sessões representativas** (todas as afirmações abaixo são [INTERPRETAÇÃO]):

### Session `satisfying-pasta` (model: deepseek-v4-flash-max, msgs: 53207, chunks: 308)
- User turns: 0, Agent turns: 0, Corrections: 0 (formato JSON impede detecção)
- Foco sustentado (sessão longa)
- Possível pressão temporal implícita (muitos chunks)
- Alta confiança aparente (poucas correções visíveis)
- Misto controle/exploração

### Session `garnet-asparagus` (model: swe-2-max, msgs: 42313, chunks: 163)
- Foco sustentado (sessão longa)
- Possível pressão temporal implícita (muitos chunks)
- Alta confiança aparente (poucas correções visíveis)
- Misto controle/exploração
- Preview mostra escrita de paper científico (gemma4 benchmarks)

### Session `time-snowboard` (model: deepseek-v4-flash-high, msgs: 42284, chunks: 265)
- Foco sustentado (sessão longa)
- Possível pressão temporal implícita (muitos chunks)
- Alta confiança aparente
- Misto controle/exploração
- Preview mostra resumo de conversa e operações de arquivo

### Session `daffodil-month` (model: vazio, msgs: 3, chunks: 1)
- Possível dispersão ou tarefa pontual (sessão curta)
- Sem pressão temporal óbvia
- Alta confiança aparente
- Misto controle/exploração

### Session `lithe-comte` (model: glm-5-2, msgs: 14, chunks: 1)
- Possível dispersão ou tarefa pontual (sessão curta)
- Sem pressão temporal óbvia
- Alta confiança aparente
- Misto controle/exploração
- Preview carrega AGENTS.md (regras do projeto)

### Session `honored-flamingo` (model: swe-2-max, msgs: 19, chunks: 1)
- Possível dispersão ou tarefa pontual (sessão curta)
- Sem pressão temporal óbvia
- Alta confiança aparente
- Misto controle/exploração

### Session `scratch-thread` (model: vazio, msgs: 27, chunks: 1)
- Foco moderado
- Sem pressão temporal óbvia
- Alta confiança aparente
- Misto controle/exploração

### Session `slow-scorpio` (model: swe-2-flash-medium, msgs: 613, chunks: 2)
- Foco sustentado (sessão longa)
- Sem pressão temporal óbvia
- Alta confiança aparente
- Misto controle/exploração
- **Preview mostra prompt em PT narrativo** ("Hoje é quarta. O Joaquim sempre ia à missa...") — tarefa de roleplay/psicanálise

### Session `obtainable-professor` (model: swe-2-max, msgs: 31, chunks: 1)
- Foco moderado
- Sem pressão temporal óbvia
- Alta confiança aparente
- Misto controle/exploração

### Session `sable-memory` (model: glm-5-2, msgs: 19372, chunks: 132)
- Foco sustentado (sessão longa)
- Possível pressão temporal implícita (muitos chunks)
- Alta confiança aparente
- Misto controle/exploração
- Preview mostra leitura de kernel Python (omnimind_transcendent_kernel.py)

**Limitação**: A detecção de "user turns" e "correções" falhou devido ao formato JSON do `messages_text`. As inferências acima baseiam-se apenas em métricas estruturais (tamanho, chunks, modelo).

---

## Q5 — Troca de Modelo: Percepção/Diluição [DADO + INTERPRETAÇÃO]

- **Sessões com troca mid-session: 0** (confirmado em Q2)

**Não há casos de troca de modelo dentro da mesma sessão para analisar**. A "diluição entre plataformas" ocorre apenas **entre sessões diferentes** no mesmo working directory (ver Q2: `omnimind` com 14 modelos, `devin_clean_eval` com 6 modelos).

[INTERPRETAÇÃO]: O operador troca de modelo **entre sessões** (nova session_id) para o mesmo projeto, não durante uma sessão. Isso sugere experimentação de modelos por tarefa, não insatisfação mid-task.

---

## Q6 — Features para Telemetria do omni_worker [DERIVADO]

Baseado em amostra de 99 sessões (streaming JSON parsing):

| Feature | Descrição | Média (amostra) |
|---|---|---|
| `turn_ratio` | user_turns / agent_turns (entropia de turnos) | 1.95 |
| `correction_rate` | correções / user_turns (taxa de correção) | 2.392 |
| `delegation_streak` | max agent turns consecutivos (streak delegação) | 6.5 |
| `urgency_score` | contagem marcadores urgência | 57.41 |
| `frustration_score` | contagem marcadores frustração | 0.00 |
| `model_changes` | mudanças modelo mid-session | 0 / 99 sessões |
| `chunk_count` | fragmentação da sessão | 1.8 |

**Notas sobre as métricas**:
- `correction_rate` > 1 indica que o regex de correção encontra múltiplos matches por user turn (provavelmente em tool outputs, não em texto do operador)
- `frustration_score` = 0: regex não captura frustração técnica sutil
- `model_changes` = 0: confirmado — não há troca mid-session

### Proposta de implementação (Python):

```python
class SessionTelemetry:
    """Telemetria em tempo real para sessões do omni_worker."""

    def __init__(self):
        self.user_turns = 0
        self.agent_turns = 0
        self.corrections = 0
        self.current_delegation_streak = 0
        self.delegation_streak = 0
        self.urgency_score = 0
        self.frustration_score = 0
        self.model_changes = 0
        self.chunk_count = 0
        self.current_model = None

    def update_from_turn(self, user_text: str, agent_text: str, model: str):
        """Update metrics after each turn pair."""
        if user_text:
            self.user_turns += 1
            if re.search(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', user_text, re.I):
                self.corrections += 1
            self.urgency_score += len(re.findall(r'\b(urgent|urgente|agora|now|deadline)\b', user_text.lower()))
            self.frustration_score += len(re.findall(r'\b(frustrat|porra|caralho|damn|shit|wtf)\b', user_text.lower()))
        if agent_text:
            self.agent_turns += 1
            self.current_delegation_streak += 1
            self.delegation_streak = max(self.delegation_streak, self.current_delegation_streak)
        else:
            self.current_delegation_streak = 0
        if model != self.current_model:
            self.model_changes += 1
            self.current_model = model

    def to_dict(self):
        return {
            'turn_ratio': self.user_turns / max(self.agent_turns, 1),
            'correction_rate': self.corrections / max(self.user_turns, 1),
            'delegation_streak': self.delegation_streak,
            'urgency_score': self.urgency_score,
            'frustration_score': self.frustration_score,
            'model_changes': self.model_changes,
            'chunk_count': self.chunk_count
        }
```

**Recomendações para produção**:
1. Parsear `messages_text` como JSON estruturado (não regex) para extrair roles e content corretamente
2. Usar embedding/classificador leve para detectar frustração/urgência semântica
3. Trackear `model_changes` via event bus (já confirmado 0 no dataset histórico)
4. `chunk_count` já disponível via checkpointing do state_guard