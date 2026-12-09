#!/usr/bin/env python3
"""
Análise dos ~9k chunks de sessões Devin (2026-12-08)
Responde às 6 perguntas obrigatórias do BRIEF_KILO_R4_CHATS.md
"""

import pandas as pd
import numpy as np
import os
import glob
from pathlib import Path
import json
import re
from collections import Counter

# Config
PARQUET_DIR = "/content/devin_raw_20261208/out/parquet/"
OUTPUT_DIR = "/content/omni_worker/staging/chat_study_20261208/"

# Load all parquet files
print("Carregando arquivos parquet...")
files = glob.glob(os.path.join(PARQUET_DIR, "*.parquet"))
print(f"Encontrados {len(files)} arquivos")

dfs = []
for f in files:
    df = pd.read_parquet(f)
    dfs.append(df)

df = pd.concat(dfs, ignore_index=True)
print(f"Total de rows: {len(df)}")
print(f"Colunas: {df.columns.tolist()}")

# Save basic info
with open(os.path.join(OUTPUT_DIR, "basic_stats.txt"), "w") as f:
    f.write(f"Total chunks: {len(df)}\n")
    f.write(f"Colunas: {df.columns.tolist()}\n")
    f.write(f"Dtypes:\n{df.dtypes.to_string()}\n")

# ============================================================
# Q1: Estrutura - sessões únicas, chunk_idx, message_count
# ============================================================
print("\n=== Q1: ESTRUTURA ===")

unique_sessions = df['session_id'].nunique()
print(f"Session IDs únicas: {unique_sessions}")

# chunk_idx por sessão
chunk_counts = df.groupby('session_id')['chunk_idx'].agg(['min', 'max', 'count', 'nunique']).reset_index()
chunk_counts.columns = ['session_id', 'chunk_min', 'chunk_max', 'chunk_count', 'chunk_nunique']
print(f"Chunks por sessão - min: {chunk_counts['chunk_count'].min()}, max: {chunk_counts['chunk_count'].max()}, mean: {chunk_counts['chunk_count'].mean():.1f}")

# message_count é cumulativo? Verificar se aumenta dentro da mesma sessão
msg_check = df.sort_values(['session_id', 'chunk_idx']).groupby('session_id')['message_count'].apply(
    lambda x: list(x.values)).reset_index()
msg_check['is_increasing'] = msg_check['message_count'].apply(lambda x: all(x[i] <= x[i+1] for i in range(len(x)-1)))
msg_check['is_strictly_increasing'] = msg_check['message_count'].apply(lambda x: all(x[i] < x[i+1] for i in range(len(x)-1)))
print(f"Sessões com message_count não-decrescente: {msg_check['is_increasing'].sum()} / {len(msg_check)}")
print(f"Sessões com message_count estritamente crescente: {msg_check['is_strictly_increasing'].sum()} / {len(msg_check)}")

# Distribuição real de mensagens por sessão (usar o último chunk de cada sessão)
last_chunks = df.sort_values(['session_id', 'chunk_idx']).groupby('session_id').last().reset_index()
msg_dist = last_chunks['message_count'].describe()
print(f"\nDistribuição de message_count (último chunk por sessão):")
print(msg_dist)

# Histograma
hist, bins = np.histogram(last_chunks['message_count'], bins=20)
hist_data = list(zip(bins[:-1], bins[1:], hist))

with open(os.path.join(OUTPUT_DIR, "q1_structure.txt"), "w") as f:
    f.write(f"Session IDs únicas: {unique_sessions}\n")
    f.write(f"Total chunks: {len(df)}\n")
    f.write(f"Chunks por sessão - min: {chunk_counts['chunk_count'].min()}, max: {chunk_counts['chunk_count'].max()}, mean: {chunk_counts['chunk_count'].mean():.1f}\n")
    f.write(f"Sessões com message_count não-decrescente: {msg_check['is_increasing'].sum()} / {len(msg_check)}\n")
    f.write(f"Sessões com message_count estritamente crescente: {msg_check['is_strictly_increasing'].sum()} / {len(msg_check)}\n")
    f.write(f"\nDistribuição message_count:\n{msg_dist.to_string()}\n")
    f.write(f"\nHistograma (bin, count):\n")
    for b1, b2, c in hist_data:
        f.write(f"  [{b1:.0f}, {b2:.0f}): {c}\n")

print("Q1 salvo")

# ============================================================
# Q2: Modelos - sessões por modelo, mudanças mid-session, working_directory
# ============================================================
print("\n=== Q2: MODELOS ===")

# Sessões por modelo (usar último chunk de cada sessão para modelo "final")
model_per_session = last_chunks.groupby('model').size().sort_values(ascending=False)
print("Sessões por modelo (modelo do último chunk):")
print(model_per_session)

# Mudança de modelo mid-session
model_changes = df.sort_values(['session_id', 'chunk_idx']).groupby('session_id')['model'].apply(
    lambda x: list(x.unique())).reset_index()
model_changes['n_models'] = model_changes['model'].apply(len)
model_changes['changed'] = model_changes['n_models'] > 1
print(f"\nSessões com mudança de modelo mid-session: {model_changes['changed'].sum()} / {len(model_changes)}")
print(f"Sessões com 1 modelo: {(model_changes['n_models'] == 1).sum()}")
print(f"Sessões com 2 modelos: {(model_changes['n_models'] == 2).sum()}")
print(f"Sessões com 3+ modelos: {(model_changes['n_models'] >= 3).sum()}")

# Detalhar transições
transitions = []
for _, row in model_changes[model_changes['changed']].iterrows():
    sess = row['session_id']
    models_in_order = df[df['session_id'] == sess].sort_values('chunk_idx')['model'].tolist()
    # Detectar mudanças
    for i in range(1, len(models_in_order)):
        if models_in_order[i] != models_in_order[i-1]:
            transitions.append({
                'session_id': sess,
                'from_model': models_in_order[i-1],
                'to_model': models_in_order[i],
                'chunk_idx': i
            })

transitions_df = pd.DataFrame(transitions)
print(f"\nTotal transições modelo->modelo: {len(transitions_df)}")
if len(transitions_df) > 0:
    print("Top transições:")
    print(transitions_df.groupby(['from_model', 'to_model']).size().sort_values(ascending=False).head(20))

# Working directory repetido entre modelos diferentes
wd_model = df.groupby('working_directory')['model'].apply(lambda x: list(x.unique())).reset_index()
wd_model['n_models'] = wd_model['model'].apply(len)
wd_multi = wd_model[wd_model['n_models'] > 1]
print(f"\nWorking directories com múltiplos modelos: {len(wd_multi)}")
if len(wd_multi) > 0:
    print("Top WDs com mais modelos:")
    wd_multi_sorted = wd_model.sort_values('n_models', ascending=False).head(20)
    for _, r in wd_multi_sorted.iterrows():
        print(f"  {r['working_directory']}: {r['n_models']} modelos - {r['model']}")

# Sessões onde working_directory se repete entre modelos diferentes
# (mesmo session_id não, mas mesmo WD em sessões diferentes com modelos diferentes)
sess_wd_model = df.groupby(['session_id', 'working_directory', 'model']).size().reset_index()
wd_sess_model = sess_wd_model.groupby('working_directory').agg(
    n_sessions=('session_id', 'nunique'),
    n_models=('model', 'nunique'),
    models=('model', lambda x: list(x.unique()))
).reset_index()
wd_sess_model = wd_sess_model[wd_sess_model['n_models'] > 1].sort_values('n_sessions', ascending=False)
print(f"\nWDs com sessões usando modelos diferentes: {len(wd_sess_model)}")
print(wd_sess_model.head(20).to_string())

with open(os.path.join(OUTPUT_DIR, "q2_models.txt"), "w") as f:
    f.write("=== SESSÕES POR MODELO ===\n")
    f.write(model_per_session.to_string())
    f.write("\n\n=== MUDANÇA DE MODELO MID-SESSION ===\n")
    f.write(f"Sessões com mudança: {model_changes['changed'].sum()} / {len(model_changes)}\n")
    f.write(f"Sessões com 1 modelo: {(model_changes['n_models'] == 1).sum()}\n")
    f.write(f"Sessões com 2 modelos: {(model_changes['n_models'] == 2).sum()}\n")
    f.write(f"Sessões com 3+ modelos: {(model_changes['n_models'] >= 3).sum()}\n")
    if len(transitions_df) > 0:
        f.write("\nTransições modelo->modelo:\n")
        f.write(transitions_df.groupby(['from_model', 'to_model']).size().sort_values(ascending=False).to_string())
    f.write("\n\n=== WORKING DIRECTORIES COM MÚLTIPLOS MODELOS ===\n")
    f.write(f"WDs únicos com >1 modelo: {len(wd_multi)}\n")
    f.write(wd_sess_model.head(30).to_string())

print("Q2 salvo")

# ============================================================
# Q3: Padrões de diálogo - amostrar ~30 sessões diversas
# ============================================================
print("\n=== Q3: PADRÕES DE DIÁLOGO ===")

# Amostrar sessões diversas: por modelo, tamanho, período
sample_sessions = []

# Por modelo - pegar 2-3 sessões por modelo
for model in last_chunks['model'].unique():
    model_sessions = last_chunks[last_chunks['model'] == model]['session_id'].tolist()
    # Ordenar por message_count e pegar small, medium, large
    model_df = last_chunks[last_chunks['session_id'].isin(model_sessions)].sort_values('message_count')
    if len(model_df) >= 3:
        sample_sessions.extend([
            model_df.iloc[0]['session_id'],  # smallest
            model_df.iloc[len(model_df)//2]['session_id'],  # median
            model_df.iloc[-1]['session_id']  # largest
        ])
    else:
        sample_sessions.extend(model_df['session_id'].tolist())

# Deduplicar e limitar a ~30
sample_sessions = list(dict.fromkeys(sample_sessions))[:30]
print(f"Amostra de {len(sample_sessions)} sessões: {sample_sessions}")

# Analisar messages_text para cada sessão amostrada
dialogue_analysis = []

for sess_id in sample_sessions:
    sess_data = df[df['session_id'] == sess_id].sort_values('chunk_idx')
    model = sess_data.iloc[-1]['model']
    wd = sess_data.iloc[-1]['working_directory']
    n_chunks = len(sess_data)
    total_msgs = sess_data.iloc[-1]['message_count']
    
    # Pegar o último chunk (mais mensagens) para análise de texto
    last_chunk = sess_data.iloc[-1]
    text = last_chunk['messages_text']
    
    # Análise básica do texto
    text_len = len(text) if isinstance(text, str) else 0
    
    # Detectar padrões de operador
    # Procurar por padrões de comando imperativo
    imperative_patterns = [
        r'^\s*(faça|fazer|execute|rode|run|create|criar|edite|editar|fix|corrigir|mude|mudar|adicion|adicione|remova|remover|delete|apagar)\b',
        r'^\s*(please|por favor)\s+(faça|fazer|execute|run|create|criar|fix|corrigir)',
    ]
    
    # Procurar correções "não, é..."
    correction_patterns = [
        r'\b(não|nao|not|não é|nao é|errado|wrong|incorreto)\b',
        r'\b(na verdade|actually|nao é isso|não é isso)\b',
    ]
    
    # Língua
    pt_words = len(re.findall(r'\b(o|a|os|as|de|do|da|dos|das|em|no|na|nos|nas|para|por|com|sem|que|e|ou|se|como|mais|menos|muito|pouco|bem|mal|sim|não|nao)\b', text.lower())) if isinstance(text, str) else 0
    en_words = len(re.findall(r'\b(the|a|an|of|to|in|for|with|on|at|by|from|as|is|are|was|were|be|been|have|has|had|do|does|did|will|would|could|should|may|might|must|can|this|that|these|those|it|he|she|they|we|you|i|me|him|her|them|us|my|your|his|her|its|our|their)\b', text.lower())) if isinstance(text, str) else 0
    
    # Urgência/frustração
    urgency_markers = len(re.findall(r'\b(urgent|urgente|agora|now|imediatamente|immediately|rápido|fast|pressa|hurry|deadline|prazo)\b', text.lower())) if isinstance(text, str) else 0
    frustration_markers = len(re.findall(r'\b(frustrat|frustrated|irritad|annoyed|porra|caralho|merda|damn|shit|fuck|wtf|aff|argh|ugh)\b', text.lower())) if isinstance(text, str) else 0
    
    # Iteração fina
    iteration_markers = len(re.findall(r'\b(ajuste|ajustar|tweak|fine.tune|pequeno|small|minor|detalhe|detail|correção|correction|refin)\b', text.lower())) if isinstance(text, str) else 0
    
    # Delegação aberta
    delegation_markers = len(re.findall(r'\b(você decide|you decide|faça como|do as|como quiser|as you wish|livre|free|autonomous|autônomo)\b', text.lower())) if isinstance(text, str) else 0
    
    # Máquina-máquina: turnos sem operador (procurar por system prompts, agent-agent)
    machine_machine = len(re.findall(r'\b(system|sistema|agent|agente|delegat|sub.agent|subagent|handoff|passar para|transfer)\b', text.lower())) if isinstance(text, str) else 0
    
    # Classificação estilo comando
    if isinstance(text, str):
        # Pegar primeiras linhas que parecem comandos do usuário
        lines = text.split('\n')
        user_lines = [l for l in lines if l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:'))][:5]
        cmd_style = "imperativo_curto" if any(len(l.split()) < 10 for l in user_lines) else "narrativo"
        if any(re.search(r'\b(não|nao|errado|wrong|não é|nao é)\b', l, re.I) for l in user_lines):
            cmd_style = "correcao"
    else:
        cmd_style = "unknown"
    
    dialogue_analysis.append({
        'session_id': sess_id,
        'model': model,
        'working_directory': wd,
        'n_chunks': n_chunks,
        'message_count': total_msgs,
        'text_len': text_len,
        'cmd_style': cmd_style,
        'pt_words': pt_words,
        'en_words': en_words,
        'lang_ratio': pt_words / max(en_words, 1),
        'urgency': urgency_markers,
        'frustration': frustration_markers,
        'iteration': iteration_markers,
        'delegation': delegation_markers,
        'machine_machine': machine_machine,
        'text_preview': text[:500] if isinstance(text, str) else str(text)[:500]
    })

dialogue_df = pd.DataFrame(dialogue_analysis)
print(dialogue_df[['session_id', 'model', 'message_count', 'cmd_style', 'lang_ratio', 'urgency', 'frustration', 'iteration', 'delegation', 'machine_machine']].to_string())

with open(os.path.join(OUTPUT_DIR, "q3_dialogue.txt"), "w") as f:
    f.write("=== ANÁLISE DE ~30 SESSÕES AMOSTREADAS ===\n\n")
    for _, row in dialogue_df.iterrows():
        f.write(f"\n--- Session: {row['session_id']} ---\n")
        f.write(f"Model: {row['model']}\n")
        f.write(f"WD: {row['working_directory']}\n")
        f.write(f"Chunks: {row['n_chunks']}, Messages: {row['message_count']}\n")
        f.write(f"Cmd Style: {row['cmd_style']}\n")
        f.write(f"Lang Ratio (PT/EN): {row['lang_ratio']:.2f} (PT:{row['pt_words']}, EN:{row['en_words']})\n")
        f.write(f"Urgency: {row['urgency']}, Frustration: {row['frustration']}, Iteration: {row['iteration']}, Delegation: {row['delegation']}, Machine-Machine: {row['machine_machine']}\n")
        f.write(f"Text Preview: {row['text_preview']}\n")

print("Q3 salvo")

# ============================================================
# Q4: Inferência psíquica - ~10 sessões representativas
# ============================================================
print("\n=== Q4: INFERÊNCIA PSÍQUICA ===")

# Selecionar 10 sessões representativas (diversas em tamanho, modelo, padrões)
psych_sessions = dialogue_df.nlargest(3, 'message_count')['session_id'].tolist()  # grandes
psych_sessions += dialogue_df.nsmallest(3, 'message_count')['session_id'].tolist()  # pequenas
psych_sessions += dialogue_df.nlargest(2, 'frustration')['session_id'].tolist()  # frustração
psych_sessions += dialogue_df.nlargest(2, 'iteration')['session_id'].tolist()  # iteração fina
psych_sessions = list(dict.fromkeys(psych_sessions))[:10]

psych_analysis = []

for sess_id in psych_sessions:
    sess_data = df[df['session_id'] == sess_id].sort_values('chunk_idx')
    last_chunk = sess_data.iloc[-1]
    text = last_chunk['messages_text'] if isinstance(last_chunk['messages_text'], str) else ""
    model = last_chunk['model']
    total_msgs = last_chunk['message_count']
    n_chunks = len(sess_data)
    
    # Análise mais profunda do texto
    lines = text.split('\n')
    user_turns = [l for l in lines if l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:'))]
    agent_turns = [l for l in lines if l.strip().startswith(('Assistant:', 'Agente:', 'Devin:', 'Model:'))]
    
    # Inferência [INTERPRETAÇÃO]
    interpretation = []
    
    # Foco vs dispersão
    if total_msgs > 100:
        interpretation.append("Foco sustentado (sessão longa)")
    elif total_msgs < 20:
        interpretation.append("Possível dispersão ou tarefa pontual (sessão curta)")
    else:
        interpretation.append("Foco moderado")
    
    # Pressão temporal
    if any('urgent' in l.lower() or 'urgente' in l.lower() or 'agora' in l.lower() or 'deadline' in l.lower() for l in user_turns):
        interpretation.append("Pressão temporal explícita [INTERPRETAÇÃO]")
    elif n_chunks > 5:
        interpretation.append("Possível pressão temporal implícita (muitos chunks) [INTERPRETAÇÃO]")
    else:
        interpretation.append("Sem pressão temporal óbvia")
    
    # Confiança nos agentes
    correction_count = sum(1 for l in user_turns if re.search(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', l, re.I))
    if correction_count > 5:
        interpretation.append("Baixa confiança inicial, correções frequentes [INTERPRETAÇÃO]")
    elif correction_count > 0:
        interpretation.append("Confiança calibrada com correções pontuais [INTERPRETAÇÃO]")
    else:
        interpretation.append("Alta confiança aparente (poucas correções visíveis) [INTERPRETAÇÃO]")
    
    # Controle vs exploração
    imperative_count = sum(1 for l in user_turns if re.search(r'^\s*(faça|fazer|execute|rode|run|create|criar|edite|fix|corrigir|mude|adicion|remova)\b', l, re.I))
    exploratory_count = sum(1 for l in user_turns if re.search(r'\b(como|what|qual|explor|test|tent|ver se|see if|try|experiment)\b', l, re.I))
    if imperative_count > exploratory_count * 2:
        interpretation.append("Padrão de controle direto [INTERPRETAÇÃO]")
    elif exploratory_count > imperative_count:
        interpretation.append("Padrão de exploração aberta [INTERPRETAÇÃO]")
    else:
        interpretation.append("Misto controle/exploração [INTERPRETAÇÃO]")
    
    psych_analysis.append({
        'session_id': sess_id,
        'model': model,
        'message_count': total_msgs,
        'n_chunks': n_chunks,
        'user_turns': len(user_turns),
        'agent_turns': len(agent_turns),
        'corrections': correction_count,
        'interpretation': interpretation,
        'text_preview': text[:800]
    })

with open(os.path.join(OUTPUT_DIR, "q4_psych.txt"), "w") as f:
    f.write("=== INFERÊNCIA PSÍQUICA - 10 SESSÕES REPRESENTATIVAS ===\n")
    f.write("NOTA: Todas as inferências abaixo são [INTERPRETAÇÃO], não fatos.\n\n")
    for pa in psych_analysis:
        f.write(f"\n--- Session: {pa['session_id']} (model: {pa['model']}, msgs: {pa['message_count']}, chunks: {pa['n_chunks']}) ---\n")
        f.write(f"User turns: {pa['user_turns']}, Agent turns: {pa['agent_turns']}, Corrections: {pa['corrections']}\n")
        for interp in pa['interpretation']:
            f.write(f"  - {interp}\n")
        f.write(f"Text preview: {pa['text_preview']}\n")

print("Q4 salvo")

# ============================================================
# Q5: Troca de modelo - percepção/diluição
# ============================================================
print("\n=== Q5: TROCA DE MODELO ===")

# Analisar sessões com mudança de modelo
model_switch_sessions = model_changes[model_changes['changed']]['session_id'].tolist()
print(f"Sessões com troca de modelo: {len(model_switch_sessions)}")

switch_analysis = []

for sess_id in model_switch_sessions[:15]:  # analisar até 15
    sess_data = df[df['session_id'] == sess_id].sort_values('chunk_idx')
    chunks_info = []
    for _, chunk in sess_data.iterrows():
        text = chunk['messages_text'] if isinstance(chunk['messages_text'], str) else ""
        chunks_info.append({
            'chunk_idx': chunk['chunk_idx'],
            'model': chunk['model'],
            'message_count': chunk['message_count'],
            'text_len': len(text),
            'text_preview': text[:300]
        })
    
    # Verificar se operador nota/comenta a troca
    full_text = " ".join([c['text_preview'] for c in chunks_info])
    operator_notices = bool(re.search(r'\b(model|modelo|troca|switch|mudou|changed|different|diferente|gpt|claude|gemini|swe)\b', full_text, re.I))
    
    # Comparar estilo/qualidade entre chunks de modelos diferentes
    models_in_session = sess_data['model'].unique()
    
    switch_analysis.append({
        'session_id': sess_id,
        'models': list(models_in_session),
        'chunks': chunks_info,
        'operator_notices': operator_notices,
        'n_chunks': len(chunks_info)
    })

with open(os.path.join(OUTPUT_DIR, "q5_model_switch.txt"), "w") as f:
    f.write("=== ANÁLISE DE TROCA DE MODELO ===\n")
    f.write(f"Total sessões com troca: {len(model_switch_sessions)}\n\n")
    for sa in switch_analysis:
        f.write(f"\n--- Session: {sa['session_id']} ---\n")
        f.write(f"Modelos: {sa['models']}\n")
        f.write(f"Operador notou a troca: {'SIM [DADO]' if sa['operator_notices'] else 'NÃO OBSERVADO [DADO]'}\n")
        for c in sa['chunks']:
            f.write(f"  Chunk {c['chunk_idx']}: model={c['model']}, msgs={c['message_count']}, len={c['text_len']}\n")
            f.write(f"    Preview: {c['text_preview']}\n")
        # [INTERPRETAÇÃO] sobre diferença de estilo
        if len(sa['models']) >= 2:
            f.write(f"  [INTERPRETAÇÃO] Mudança de {sa['models'][0]} para {sa['models'][1]} - ")
            f.write("possível diferença de verbosidade/estilo observável nos previews acima\n")

print("Q5 salvo")

# ============================================================
# Q6: Features para telemetria do omni_worker
# ============================================================
print("\n=== Q6: FEATURES PARA TELEMETRIA ===")

# Calcular métricas agregadas
# Entropia de turnos (distribuição user vs agent)
# Taxa de correção (correções / total user turns)
# Streaks de delegação (turnos consecutivos de agente sem intervenção)

telemetry_features = []

for sess_id in last_chunks['session_id'].tolist()[:100]:  # amostra 100 para features
    sess_data = df[df['session_id'] == sess_id].sort_values('chunk_idx')
    last_chunk = sess_data.iloc[-1]
    text = last_chunk['messages_text'] if isinstance(last_chunk['messages_text'], str) else ""
    
    lines = text.split('\n')
    user_turns = [l for l in lines if l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:'))]
    agent_turns = [l for l in lines if l.strip().startswith(('Assistant:', 'Agente:', 'Devin:', 'Model:'))]
    
    if len(user_turns) == 0:
        continue
    
    # Entropia de turnos (simplificada: razão user/agent)
    turn_ratio = len(user_turns) / max(len(agent_turns), 1)
    
    # Taxa de correção
    corrections = sum(1 for l in user_turns if re.search(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', l, re.I))
    correction_rate = corrections / len(user_turns)
    
    # Streak de delegação (max agent turns consecutivos)
    # Simplificado: blocos de agent_turns entre user_turns
    delegation_streak = 0
    current_streak = 0
    for l in lines:
        if l.strip().startswith(('Assistant:', 'Agente:', 'Devin:', 'Model:')):
            current_streak += 1
            delegation_streak = max(delegation_streak, current_streak)
        elif l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:')):
            current_streak = 0
    
    # Urgência/frustração score
    urgency_score = len(re.findall(r'\b(urgent|urgente|agora|now|imediatamente|deadline)\b', text.lower()))
    frustration_score = len(re.findall(r'\b(frustrat|frustrated|irritad|annoyed|porra|caralho|damn|shit|wtf)\b', text.lower()))
    
    # Mudança de modelo
    model_changes_count = sess_data['model'].nunique() - 1
    
    telemetry_features.append({
        'session_id': sess_id,
        'model': last_chunk['model'],
        'message_count': last_chunk['message_count'],
        'turn_ratio': turn_ratio,
        'correction_rate': correction_rate,
        'delegation_streak': delegation_streak,
        'urgency_score': urgency_score,
        'frustration_score': frustration_score,
        'model_changes': model_changes_count,
        'n_chunks': len(sess_data)
    })

telemetry_df = pd.DataFrame(telemetry_features)

with open(os.path.join(OUTPUT_DIR, "q6_telemetry.txt"), "w") as f:
    f.write("=== PROPOSTA DE FEATURES DE TELEMETRIA ===\n\n")
    f.write("Features calculadas por sessão (amostra 100):\n\n")
    f.write("1. turn_ratio (user_turns / agent_turns) - entropia de turnos\n")
    f.write(f"   Mean: {telemetry_df['turn_ratio'].mean():.2f}, Std: {telemetry_df['turn_ratio'].std():.2f}\n")
    f.write("\n2. correction_rate (correções / user_turns) - taxa de correção\n")
    f.write(f"   Mean: {telemetry_df['correction_rate'].mean():.3f}, Std: {telemetry_df['correction_rate'].std():.3f}\n")
    f.write("\n3. delegation_streak (max agent turns consecutivos) - streaks de delegação\n")
    f.write(f"   Mean: {telemetry_df['delegation_streak'].mean():.1f}, Max: {telemetry_df['delegation_streak'].max()}\n")
    f.write("\n4. urgency_score / frustration_score - marcadores afetivos\n")
    f.write(f"   Urgency mean: {telemetry_df['urgency_score'].mean():.2f}, Frustration mean: {telemetry_df['frustration_score'].mean():.2f}\n")
    f.write("\n5. model_changes (mudanças de modelo mid-session) - instabilidade de plataforma\n")
    f.write(f"   Sessions with changes: {(telemetry_df['model_changes'] > 0).sum()} / {len(telemetry_df)}\n")
    f.write("\n6. n_chunks (fragmentação da sessão) - granularidade de checkpoint\n")
    f.write(f"   Mean: {telemetry_df['n_chunks'].mean():.1f}\n")
    
    f.write("\n\n=== PROPOSTA DE IMPLEMENTAÇÃO NO OMNI_WORKER ===\n")
    f.write("""
class SessionTelemetry:
    \"\"\"Telemetria em tempo real para sessões do omni_worker.\"\"\"
    
    def __init__(self):
        self.turn_ratio = 0.0          # user/agent turn balance
        self.correction_rate = 0.0     # corrections per user turn
        self.delegation_streak = 0     # max consecutive agent turns
        self.urgency_score = 0         # urgency markers count
        self.frustration_score = 0     # frustration markers count
        self.model_changes = 0         # mid-session model switches
        self.chunk_count = 0           # session fragmentation
    
    def update_from_turn(self, user_text: str, agent_text: str, model: str):
        \"\"\"Update metrics after each turn pair.\"\"\"
        # correction detection
        if re.search(r'\\b(não|nao|errado|wrong|não é|nao é|corrig)\\b', user_text, re.I):
            self.corrections += 1
        self.user_turns += 1
        
        # delegation streak
        if agent_text and not user_text:
            self.current_delegation_streak += 1
            self.delegation_streak = max(self.delegation_streak, self.current_delegation_streak)
        else:
            self.current_delegation_streak = 0
        
        # urgency/frustration
        self.urgency_score += len(re.findall(r'\\b(urgent|urgente|agora|now|deadline)\\b', user_text.lower()))
        self.frustration_score += len(re.findall(r'\\b(frustrat|porra|caralho|damn|shit|wtf)\\b', user_text.lower()))
        
        # model change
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
""")

print("Q6 salvo")

# ============================================================
# Compilar resultado final
# ============================================================
print("\n=== COMPILANDO RESULTADO FINAL ===")

with open(os.path.join(OUTPUT_DIR, "KILO_RESULT_CHAT_PATTERNS.md"), "w") as f:
    f.write("# KILO RESULT — Chat Patterns Analysis (R4)\n\n")
    f.write(f"**Data**: 2026-12-08  \n")
    f.write(f"**Fonte**: `/content/devin_raw_20261208/out/parquet/` — 37 arquivos, {len(df)} chunks  \n")
    f.write(f"**Estatuto**: [DADO] = medido/verificado, [DERIVADO] = calculado, [INTERPRETAÇÃO] = inferido  \n\n")
    
    # Q1
    f.write("## Q1 — Estrutura das Sessões [DADO]\n\n")
    f.write(f"- **Session IDs únicas**: {unique_sessions}  \n")
    f.write(f"- **Total de chunks**: {len(df)}  \n")
    f.write(f"- **Chunks por sessão**: min={chunk_counts['chunk_count'].min()}, max={chunk_counts['chunk_count'].max()}, média={chunk_counts['chunk_count'].mean():.1f}  \n")
    f.write(f"- **message_count é cumulativo**: {'SIM' if msg_check['is_increasing'].all() else 'NÃO (algumas sessões não)'} — {msg_check['is_increasing'].sum()}/{len(msg_check)} sessões não-decrescentes, {msg_check['is_strictly_increasing'].sum()} estritamente crescentes  \n")
    f.write(f"- **Distribuição de mensagens por sessão (último chunk)**:  \n")
    f.write(f"  - count: {int(msg_dist['count'])}, mean: {msg_dist['mean']:.1f}, std: {msg_dist['std']:.1f}  \n")
    f.write(f"  - min: {msg_dist['min']:.0f}, 25%: {msg_dist['25%']:.0f}, 50%: {msg_dist['50%']:.0f}, 75%: {msg_dist['75%']:.0f}, max: {msg_dist['max']:.0f}  \n")
    f.write("\n**Histograma message_count**:\n")
    for b1, b2, c in hist_data:
        f.write(f"- [{b1:.0f}, {b2:.0f}): {c} sessões\n")
    
    # Q2
    f.write("\n## Q2 — Modelos e Transições [DADO]\n\n")
    f.write("### Sessões por modelo (modelo do último chunk):\n")
    for model, count in model_per_session.items():
        f.write(f"- {model}: {count} sessões\n")
    
    f.write(f"\n### Mudança de modelo mid-session:\n")
    f.write(f"- Sessões com mudança: {model_changes['changed'].sum()} / {len(model_changes)} ({model_changes['changed'].sum()/len(model_changes)*100:.1f}%)\n")
    f.write(f"- 1 modelo: {(model_changes['n_models'] == 1).sum()}\n")
    f.write(f"- 2 modelos: {(model_changes['n_models'] == 2).sum()}\n")
    f.write(f"- 3+ modelos: {(model_changes['n_models'] >= 3).sum()}\n")
    
    if len(transitions_df) > 0:
        f.write("\n**Top transições modelo→modelo**:\n")
        trans_counts = transitions_df.groupby(['from_model', 'to_model']).size().sort_values(ascending=False)
        for (fm, tm), cnt in trans_counts.head(15).items():
            f.write(f"- {fm} → {tm}: {cnt} transições\n")
    
    f.write(f"\n### Working directories com múltiplos modelos (diluição entre plataformas):\n")
    f.write(f"- WDs únicos com >1 modelo: {len(wd_multi)}\n")
    f.write("- Top WDs por número de sessões com modelos diferentes:\n")
    for _, r in wd_sess_model.head(15).iterrows():
        f.write(f"  - `{r['working_directory']}`: {r['n_sessions']} sessões, {r['n_models']} modelos ({', '.join(r['models'])})\n")
    
    # Q3
    f.write("\n## Q3 — Padrões de Diálogo Operador↔Máquina [DADO + INTERPRETAÇÃO]\n\n")
    f.write(f"Amostra de {len(dialogue_df)} sessões diversas (por modelo/tamanho/período).\n\n")
    
    f.write("### Classificação estilo de comando:\n")
    style_counts = dialogue_df['cmd_style'].value_counts()
    for style, count in style_counts.items():
        f.write(f"- {style}: {count} sessões\n")
    
    f.write("\n### Língua (ratio PT/EN):\n")
    f.write(f"- Média PT/EN ratio: {dialogue_df['lang_ratio'].mean():.2f}\n")
    f.write(f"- Sessões predominantemente PT (ratio > 1): {(dialogue_df['lang_ratio'] > 1).sum()}\n")
    f.write(f"- Sessões predominantemente EN (ratio < 1): {(dialogue_df['lang_ratio'] < 1).sum()}\n")
    
    f.write("\n### Marcadores de estado do operador (contagens na amostra):\n")
    f.write(f"- Urgência (total): {dialogue_df['urgency'].sum()}\n")
    f.write(f"- Frustração (total): {dialogue_df['frustration'].sum()}\n")
    f.write(f"- Iteração fina (total): {dialogue_df['iteration'].sum()}\n")
    f.write(f"- Delegação aberta (total): {dialogue_df['delegation'].sum()}\n")
    f.write(f"- Máquina-máquina (total): {dialogue_df['machine_machine'].sum()}\n")
    
    f.write("\n### Exemplos citados (session_id + chunk_idx):\n")
    for _, row in dialogue_df.head(10).iterrows():
        f.write(f"- `{row['session_id']}` (model={row['model']}, msgs={row['message_count']}, style={row['cmd_style']}, PT/EN={row['lang_ratio']:.1f})  \n")
        f.write(f"  Urg:{row['urgency']} Frust:{row['frustration']} Iter:{row['iteration']} Del:{row['delegation']} M-M:{row['machine_machine']}\n")
    
    # Q4
    f.write("\n## Q4 — Inferência Psíquica [INTERPRETAÇÃO]\n\n")
    f.write("**Leitura psi em 10 sessões representativas** (todas as afirmações abaixo são [INTERPRETAÇÃO]):\n\n")
    for pa in psych_analysis:
        f.write(f"### Session `{pa['session_id']}` (model={pa['model']}, msgs={pa['message_count']}, chunks={pa['n_chunks']})\n")
        f.write(f"- User turns: {pa['user_turns']}, Agent turns: {pa['agent_turns']}, Corrections: {pa['corrections']}\n")
        for interp in pa['interpretation']:
            f.write(f"- {interp}\n")
        f.write("\n")
    
    # Q5
    f.write("## Q5 — Troca de Modelo: Percepção/Diluição [DADO + INTERPRETAÇÃO]\n\n")
    f.write(f"Sessões com troca mid-session: {len(model_switch_sessions)}\n\n")
    
    for sa in switch_analysis[:10]:
        f.write(f"### Session `{sa['session_id']}`\n")
        f.write(f"- Modelos: {' → '.join(sa['models'])}\n")
        f.write(f"- Operador notou a troca: {'**SIM** [DADO]' if sa['operator_notices'] else 'Não observado [DADO]'}\n")
        f.write("- Chunks:\n")
        for c in sa['chunks']:
            f.write(f"  - Chunk {c['chunk_idx']}: model={c['model']}, msgs={c['message_count']}, len={c['text_len']}\n")
        if len(sa['models']) >= 2:
            f.write(f"- [INTERPRETAÇÃO] Transição {sa['models'][0]}→{sa['models'][1]}: ")
            f.write("diferença de estilo/qualidade potencialmente observável nos previews; ")
            f.write("operador " + ("reage explicitamente" if sa['operator_notices'] else "não comenta explicitamente") + "\n")
        f.write("\n")
    
    # Q6
    f.write("## Q6 — Features para Telemetria do omni_worker [DERIVADO]\n\n")
    f.write("Baseado em amostra de 100 sessões:\n\n")
    f.write("| Feature | Descrição | Média (amostra) |\n")
    f.write("|---------|-----------|-----------------|\n")
    f.write(f"| `turn_ratio` | user_turns / agent_turns (entropia de turnos) | {telemetry_df['turn_ratio'].mean():.2f} |\n")
    f.write(f"| `correction_rate` | correções / user_turns (taxa de correção) | {telemetry_df['correction_rate'].mean():.3f} |\n")
    f.write(f"| `delegation_streak` | max agent turns consecutivos (streak delegação) | {telemetry_df['delegation_streak'].mean():.1f} |\n")
    f.write(f"| `urgency_score` | contagem marcadores urgência | {telemetry_df['urgency_score'].mean():.2f} |\n")
    f.write(f"| `frustration_score` | contagem marcadores frustração | {telemetry_df['frustration_score'].mean():.2f} |\n")
    f.write(f"| `model_changes` | mudanças modelo mid-session | {(telemetry_df['model_changes'] > 0).sum()} / {len(telemetry_df)} sessões |\n")
    f.write(f"| `chunk_count` | fragmentação da sessão | {telemetry_df['n_chunks'].mean():.1f} |\n")
    
    f.write("\n### Proposta de implementação (Python):\n\n")
    f.write("```python\n")
    f.write("class SessionTelemetry:\n")
    f.write('    """Telemetria em tempo real para sessões do omni_worker."""\n')
    f.write("\n")
    f.write("    def __init__(self):\n")
    f.write("        self.user_turns = 0\n")
    f.write("        self.agent_turns = 0\n")
    f.write("        self.corrections = 0\n")
    f.write("        self.current_delegation_streak = 0\n")
    f.write("        self.delegation_streak = 0\n")
    f.write("        self.urgency_score = 0\n")
    f.write("        self.frustration_score = 0\n")
    f.write("        self.model_changes = 0\n")
    f.write("        self.chunk_count = 0\n")
    f.write("        self.current_model = None\n")
    f.write("\n")
    f.write("    def update_from_turn(self, user_text: str, agent_text: str, model: str):\n")
    f.write('        """Update metrics after each turn pair."""\n')
    f.write("        if user_text:\n")
    f.write("            self.user_turns += 1\n")
    f.write("            if re.search(r'\\b(não|nao|errado|wrong|não é|nao é|corrig)\\b', user_text, re.I):\n")
    f.write("                self.corrections += 1\n")
    f.write("            self.urgency_score += len(re.findall(r'\\b(urgent|urgente|agora|now|deadline)\\b', user_text.lower()))\n")
    f.write("            self.frustration_score += len(re.findall(r'\\b(frustrat|porra|caralho|damn|shit|wtf)\\b', user_text.lower()))\n")
    f.write("        if agent_text:\n")
    f.write("            self.agent_turns += 1\n")
    f.write("            self.current_delegation_streak += 1\n")
    f.write("            self.delegation_streak = max(self.delegation_streak, self.current_delegation_streak)\n")
    f.write("        else:\n")
    f.write("            self.current_delegation_streak = 0\n")
    f.write("        if model != self.current_model:\n")
    f.write("            self.model_changes += 1\n")
    f.write("            self.current_model = model\n")
    f.write("\n")
    f.write("    def to_dict(self):\n")
    f.write("        return {\n")
    f.write("            'turn_ratio': self.user_turns / max(self.agent_turns, 1),\n")
    f.write("            'correction_rate': self.corrections / max(self.user_turns, 1),\n")
    f.write("            'delegation_streak': self.delegation_streak,\n")
    f.write("            'urgency_score': self.urgency_score,\n")
    f.write("            'frustration_score': self.frustration_score,\n")
    f.write("            'model_changes': self.model_changes,\n")
    f.write("            'chunk_count': self.chunk_count\n")
    f.write("        }\n")
    f.write("```\n")

print("RESULTADO FINAL SALVO em staging/chat_study_20261208/KILO_RESULT_CHAT_PATTERNS.md")
print("Arquivos auxiliares salvos no mesmo diretório.")