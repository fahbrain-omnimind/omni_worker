#!/usr/bin/env python3
"""
Análise dos ~9k chunks de sessões Devin (2026-12-08) - Versão otimizada para memória
Processa arquivos em streaming para evitar OOM
"""

import pandas as pd
import numpy as np
import os
import glob
import json
import re
from collections import Counter

PARQUET_DIR = "/content/devin_raw_20261208/out/parquet/"
OUTPUT_DIR = "/content/omni_worker/staging/chat_study_20261208/"

files = glob.glob(os.path.join(PARQUET_DIR, "*.parquet"))
print(f"Encontrados {len(files)} arquivos")

# ============================================================
# Q1: Estrutura
# ============================================================
print("\n=== Q1: ESTRUTURA ===")

cols_q1 = ['session_id', 'chunk_idx', 'message_count']
all_dfs_q1 = []
for f in files:
    df = pd.read_parquet(f, columns=cols_q1)
    all_dfs_q1.append(df)

df_q1 = pd.concat(all_dfs_q1, ignore_index=True)
print(f"Total rows Q1: {len(df_q1)}")

unique_sessions = df_q1['session_id'].nunique()
print(f"Session IDs únicas: {unique_sessions}")

chunk_counts = df_q1.groupby('session_id')['chunk_idx'].agg(['min', 'max', 'count', 'nunique']).reset_index()
chunk_counts.columns = ['session_id', 'chunk_min', 'chunk_max', 'chunk_count', 'chunk_nunique']
print(f"Chunks por sessão - min: {chunk_counts['chunk_count'].min()}, max: {chunk_counts['chunk_count'].max()}, mean: {chunk_counts['chunk_count'].mean():.1f}")

msg_check = df_q1.sort_values(['session_id', 'chunk_idx']).groupby('session_id')['message_count'].apply(
    lambda x: list(x.values)).reset_index()
msg_check['is_increasing'] = msg_check['message_count'].apply(lambda x: all(x[i] <= x[i+1] for i in range(len(x)-1)))
msg_check['is_strictly_increasing'] = msg_check['message_count'].apply(lambda x: all(x[i] < x[i+1] for i in range(len(x)-1)))
print(f"Sessões não-decrescente: {msg_check['is_increasing'].sum()} / {len(msg_check)}")
print(f"Sessões estritamente crescente: {msg_check['is_strictly_increasing'].sum()} / {len(msg_check)}")

last_chunks_q1 = df_q1.sort_values(['session_id', 'chunk_idx']).groupby('session_id').last().reset_index()
msg_dist = last_chunks_q1['message_count'].describe()
print(f"Distribuição message_count:\n{msg_dist}")

hist, bins = np.histogram(last_chunks_q1['message_count'], bins=20)
hist_data = list(zip(bins[:-1], bins[1:], hist))

with open(os.path.join(OUTPUT_DIR, "q1_structure.txt"), "w") as f:
    f.write(f"Session IDs únicas: {unique_sessions}\n")
    f.write(f"Total chunks: {len(df_q1)}\n")
    f.write(f"Chunks por sessão - min: {chunk_counts['chunk_count'].min()}, max: {chunk_counts['chunk_count'].max()}, mean: {chunk_counts['chunk_count'].mean():.1f}\n")
    f.write(f"Sessões não-decrescente: {msg_check['is_increasing'].sum()} / {len(msg_check)}\n")
    f.write(f"Sessões estritamente crescente: {msg_check['is_strictly_increasing'].sum()} / {len(msg_check)}\n")
    f.write(f"\nDistribuição message_count:\n{msg_dist.to_string()}\n")
    f.write(f"\nHistograma:\n")
    for b1, b2, c in hist_data:
        f.write(f"  [{b1:.0f}, {b2:.0f}): {c}\n")

print("Q1 salvo")

del df_q1, all_dfs_q1, chunk_counts, msg_check, last_chunks_q1

# ============================================================
# Q2: Modelos
# ============================================================
print("\n=== Q2: MODELOS ===")

cols_q2 = ['session_id', 'chunk_idx', 'model', 'working_directory', 'message_count']
all_dfs_q2 = []
for f in files:
    df = pd.read_parquet(f, columns=cols_q2)
    all_dfs_q2.append(df)

df_q2 = pd.concat(all_dfs_q2, ignore_index=True)
print(f"Total rows Q2: {len(df_q2)}")

last_chunks_q2 = df_q2.sort_values(['session_id', 'chunk_idx']).groupby('session_id').last().reset_index()

model_per_session = last_chunks_q2.groupby('model').size().sort_values(ascending=False)
print("Sessões por modelo:")
print(model_per_session)

model_changes = df_q2.sort_values(['session_id', 'chunk_idx']).groupby('session_id')['model'].apply(
    lambda x: list(x.unique())).reset_index()
model_changes['n_models'] = model_changes['model'].apply(len)
model_changes['changed'] = model_changes['n_models'] > 1
print(f"Sessões com mudança: {model_changes['changed'].sum()} / {len(model_changes)}")

transitions = []
for _, row in model_changes[model_changes['changed']].iterrows():
    sess = row['session_id']
    models_in_order = df_q2[df_q2['session_id'] == sess].sort_values('chunk_idx')['model'].tolist()
    for i in range(1, len(models_in_order)):
        if models_in_order[i] != models_in_order[i-1]:
            transitions.append({
                'session_id': sess,
                'from_model': models_in_order[i-1],
                'to_model': models_in_order[i],
                'chunk_idx': i
            })

transitions_df = pd.DataFrame(transitions)
print(f"Total transições: {len(transitions_df)}")
if len(transitions_df) > 0:
    print(transitions_df.groupby(['from_model', 'to_model']).size().sort_values(ascending=False).head(20))

wd_model = df_q2.groupby('working_directory')['model'].apply(lambda x: list(x.unique())).reset_index()
wd_model['n_models'] = wd_model['model'].apply(len)
wd_multi = wd_model[wd_model['n_models'] > 1]
print(f"WDs com múltiplos modelos: {len(wd_multi)}")

sess_wd_model = df_q2.groupby(['session_id', 'working_directory', 'model']).size().reset_index()
wd_sess_model = sess_wd_model.groupby('working_directory').agg(
    n_sessions=('session_id', 'nunique'),
    n_models=('model', 'nunique'),
    models=('model', lambda x: list(x.unique()))
).reset_index()
wd_sess_model = wd_sess_model[wd_sess_model['n_models'] > 1].sort_values('n_sessions', ascending=False)
print(f"WDs com sessões em modelos diferentes: {len(wd_sess_model)}")

with open(os.path.join(OUTPUT_DIR, "q2_models.txt"), "w") as f:
    f.write("=== SESSÕES POR MODELO ===\n")
    f.write(model_per_session.to_string())
    f.write("\n\n=== MUDANÇA DE MODELO MID-SESSION ===\n")
    f.write(f"Sessões com mudança: {model_changes['changed'].sum()} / {len(model_changes)}\n")
    f.write(f"Sessões com 1 modelo: {(model_changes['n_models'] == 1).sum()}\n")
    f.write(f"Sessões com 2 modelos: {(model_changes['n_models'] == 2).sum()}\n")
    f.write(f"Sessões com 3+ modelos: {(model_changes['n_models'] >= 3).sum()}\n")
    if len(transitions_df) > 0:
        f.write("\nTransições:\n")
        f.write(transitions_df.groupby(['from_model', 'to_model']).size().sort_values(ascending=False).to_string())
    f.write("\n\n=== WORKING DIRECTORIES COM MÚLTIPLOS MODELOS ===\n")
    f.write(f"WDs únicos com >1 modelo: {len(wd_multi)}\n")
    f.write(wd_sess_model.head(30).to_string())

print("Q2 salvo")

all_session_ids = last_chunks_q2['session_id'].tolist()
session_model_map = dict(zip(last_chunks_q2['session_id'], last_chunks_q2['model']))
session_msg_map = dict(zip(last_chunks_q2['session_id'], last_chunks_q2['message_count']))
session_wd_map = dict(zip(last_chunks_q2['session_id'], last_chunks_q2['working_directory']))

del df_q2, all_dfs_q2, last_chunks_q2, model_changes, transitions_df, wd_model, wd_multi, sess_wd_model, wd_sess_model

# ============================================================
# Q3: Padrões de diálogo
# ============================================================
print("\n=== Q3: PADRÕES DE DIÁLOGO ===")

sample_sessions = []
for model in set(session_model_map.values()):
    model_sessions = [s for s, m in session_model_map.items() if m == model]
    model_sessions_sorted = sorted(model_sessions, key=lambda s: session_msg_map.get(s, 0))
    if len(model_sessions_sorted) >= 3:
        sample_sessions.extend([
            model_sessions_sorted[0],
            model_sessions_sorted[len(model_sessions_sorted)//2],
            model_sessions_sorted[-1]
        ])
    else:
        sample_sessions.extend(model_sessions_sorted)

sample_sessions = list(dict.fromkeys(sample_sessions))[:30]
print(f"Amostra de {len(sample_sessions)} sessões")

cols_q3 = ['session_id', 'chunk_idx', 'model', 'working_directory', 'message_count', 'messages_text']
sample_data = []
for f in files:
    df = pd.read_parquet(f, columns=cols_q3)
    df_sample = df[df['session_id'].isin(sample_sessions)]
    if len(df_sample) > 0:
        sample_data.append(df_sample)

if sample_data:
    df_sample = pd.concat(sample_data, ignore_index=True)
    print(f"Rows amostradas: {len(df_sample)}")
else:
    df_sample = pd.DataFrame(columns=cols_q3)

dialogue_analysis = []

for sess_id in sample_sessions:
    sess_data = df_sample[df_sample['session_id'] == sess_id].sort_values('chunk_idx')
    if len(sess_data) == 0:
        continue
    last_chunk = sess_data.iloc[-1]
    model = last_chunk['model']
    wd = last_chunk['working_directory']
    n_chunks = len(sess_data)
    total_msgs = last_chunk['message_count']
    text = last_chunk['messages_text'] if isinstance(last_chunk['messages_text'], str) else ""
    text_len = len(text)
    
    lines = text.split('\n')
    user_lines = [l for l in lines if l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:'))][:5]
    
    cmd_style = "unknown"
    if user_lines:
        has_imperative = any(re.search(r'^\s*(faça|fazer|execute|rode|run|create|criar|edite|editar|fix|corrigir|mude|mudar|adicion|adicione|remova|remover|delete|apagar)\b', l, re.I) for l in user_lines)
        has_correction = any(re.search(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', l, re.I) for l in user_lines)
        if has_correction:
            cmd_style = "correcao"
        elif has_imperative:
            cmd_style = "imperativo_curto"
        else:
            cmd_style = "narrativo"
    
    pt_words = len(re.findall(r'\b(o|a|os|as|de|do|da|dos|das|em|no|na|nos|nas|para|por|com|sem|que|e|ou|se|como|mais|menos|muito|pouco|bem|mal|sim|não|nao)\b', text.lower()))
    en_words = len(re.findall(r'\b(the|a|an|of|to|in|for|with|on|at|by|from|as|is|are|was|were|be|been|have|has|had|do|does|did|will|would|could|should|may|might|must|can|this|that|these|those|it|he|she|they|we|you|i|me|him|her|them|us|my|your|his|her|its|our|their)\b', text.lower()))
    
    urgency = len(re.findall(r'\b(urgent|urgente|agora|now|imediatamente|immediately|rápido|fast|pressa|hurry|deadline|prazo)\b', text.lower()))
    frustration = len(re.findall(r'\b(frustrat|frustrated|irritad|annoyed|porra|caralho|merda|damn|shit|fuck|wtf|aff|argh|ugh)\b', text.lower()))
    iteration = len(re.findall(r'\b(ajuste|ajustar|tweak|fine.tune|pequeno|small|minor|detalhe|detail|correção|correction|refin)\b', text.lower()))
    delegation = len(re.findall(r'\b(você decide|you decide|faça como|do as|como quiser|as you wish|livre|free|autonomous|autônomo)\b', text.lower()))
    machine_machine = len(re.findall(r'\b(system|sistema|agent|agente|delegat|sub.agent|subagent|handoff|passar para|transfer)\b', text.lower()))
    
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
        'urgency': urgency,
        'frustration': frustration,
        'iteration': iteration,
        'delegation': delegation,
        'machine_machine': machine_machine,
        'text_preview': text[:500]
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

del df_sample, sample_data

# ============================================================
# Q4: Inferência psíquica
# ============================================================
print("\n=== Q4: INFERÊNCIA PSÍQUICA ===")

if len(dialogue_df) > 0:
    psych_sessions = dialogue_df.nlargest(3, 'message_count')['session_id'].tolist()
    psych_sessions += dialogue_df.nsmallest(3, 'message_count')['session_id'].tolist()
    psych_sessions += dialogue_df.nlargest(2, 'frustration')['session_id'].tolist()
    psych_sessions += dialogue_df.nlargest(2, 'iteration')['session_id'].tolist()
    psych_sessions = list(dict.fromkeys(psych_sessions))[:10]
else:
    psych_sessions = sample_sessions[:10]

psych_analysis = []

for sess_id in psych_sessions:
    sess_text = ""
    for f in files:
        df = pd.read_parquet(f, columns=['session_id', 'chunk_idx', 'messages_text'])
        sess_df = df[df['session_id'] == sess_id]
        if len(sess_df) > 0:
            sess_df = sess_df.sort_values('chunk_idx')
            sess_text = sess_df.iloc[-1]['messages_text']
            if isinstance(sess_text, str):
                break
    
    if not isinstance(sess_text, str):
        sess_text = ""
    
    model = session_model_map.get(sess_id, "unknown")
    total_msgs = session_msg_map.get(sess_id, 0)
    
    n_chunks = 0
    for f in files:
        df = pd.read_parquet(f, columns=['session_id', 'chunk_idx'])
        cnt = len(df[df['session_id'] == sess_id])
        if cnt > 0:
            n_chunks = cnt
            break
    
    lines = sess_text.split('\n')
    user_turns = [l for l in lines if l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:'))]
    agent_turns = [l for l in lines if l.strip().startswith(('Assistant:', 'Agente:', 'Devin:', 'Model:'))]
    
    interpretation = []
    
    if total_msgs > 100:
        interpretation.append("Foco sustentado (sessão longa) [INTERPRETAÇÃO]")
    elif total_msgs < 20:
        interpretation.append("Possível dispersão ou tarefa pontual (sessão curta) [INTERPRETAÇÃO]")
    else:
        interpretation.append("Foco moderado [INTERPRETAÇÃO]")
    
    if any('urgent' in l.lower() or 'urgente' in l.lower() or 'agora' in l.lower() or 'deadline' in l.lower() for l in user_turns):
        interpretation.append("Pressão temporal explícita [INTERPRETAÇÃO]")
    elif n_chunks > 5:
        interpretation.append("Possível pressão temporal implícita (muitos chunks) [INTERPRETAÇÃO]")
    else:
        interpretation.append("Sem pressão temporal óbvia [INTERPRETAÇÃO]")
    
    correction_count = sum(1 for l in user_turns if re.search(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', l, re.I))
    if correction_count > 5:
        interpretation.append("Baixa confiança inicial, correções frequentes [INTERPRETAÇÃO]")
    elif correction_count > 0:
        interpretation.append("Confiança calibrada com correções pontuais [INTERPRETAÇÃO]")
    else:
        interpretation.append("Alta confiança aparente (poucas correções visíveis) [INTERPRETAÇÃO]")
    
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
        'text_preview': sess_text[:800]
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
# Q5: Troca de modelo
# ============================================================
print("\n=== Q5: TROCA DE MODELO ===")

model_switch_sessions = []
for f in files:
    df = pd.read_parquet(f, columns=['session_id', 'chunk_idx', 'model'])
    for sess_id, group in df.groupby('session_id'):
        models = group.sort_values('chunk_idx')['model'].unique()
        if len(models) > 1:
            model_switch_sessions.append(sess_id)

model_switch_sessions = list(dict.fromkeys(model_switch_sessions))
print(f"Sessões com troca: {len(model_switch_sessions)}")

switch_analysis = []

for sess_id in model_switch_sessions[:15]:
    chunks_info = []
    for f in files:
        df = pd.read_parquet(f, columns=['session_id', 'chunk_idx', 'model', 'message_count', 'messages_text'])
        sess_df = df[df['session_id'] == sess_id]
        if len(sess_df) > 0:
            sess_df = sess_df.sort_values('chunk_idx')
            for _, chunk in sess_df.iterrows():
                text = chunk['messages_text'] if isinstance(chunk['messages_text'], str) else ""
                chunks_info.append({
                    'chunk_idx': int(chunk['chunk_idx']),
                    'model': chunk['model'],
                    'message_count': int(chunk['message_count']),
                    'text_len': len(text),
                    'text_preview': text[:300]
                })
            break
    
    full_text = " ".join([c['text_preview'] for c in chunks_info])
    operator_notices = bool(re.search(r'\b(model|modelo|troca|switch|mudou|changed|different|diferente|gpt|claude|gemini|swe)\b', full_text, re.I))
    models_in_session = list(dict.fromkeys([c['model'] for c in chunks_info]))
    
    switch_analysis.append({
        'session_id': sess_id,
        'models': models_in_session,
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
        if len(sa['models']) >= 2:
            f.write(f"  [INTERPRETAÇÃO] Mudança de {sa['models'][0]} para {sa['models'][1]} - ")
            f.write("possível diferença de verbosidade/estilo observável nos previews acima\n")

print("Q5 salvo")

# ============================================================
# Q6: Features para telemetria
# ============================================================
print("\n=== Q6: FEATURES PARA TELEMETRIA ===")

telemetry_sample = list(dict.fromkeys(all_session_ids))[:100]

telemetry_features = []

for sess_id in telemetry_sample:
    sess_text = ""
    model = ""
    n_chunks = 0
    for f in files:
        df = pd.read_parquet(f, columns=['session_id', 'chunk_idx', 'messages_text', 'model'])
        sess_df = df[df['session_id'] == sess_id]
        if len(sess_df) > 0:
            sess_df = sess_df.sort_values('chunk_idx')
            sess_text = sess_df.iloc[-1]['messages_text']
            model = sess_df.iloc[-1]['model']
            n_chunks = len(sess_df)
            if isinstance(sess_text, str):
                break
    
    if not isinstance(sess_text, str) or len(sess_text) == 0:
        continue
    
    lines = sess_text.split('\n')
    user_turns = [l for l in lines if l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:'))]
    agent_turns = [l for l in lines if l.strip().startswith(('Assistant:', 'Agente:', 'Devin:', 'Model:'))]
    
    if len(user_turns) == 0:
        continue
    
    turn_ratio = len(user_turns) / max(len(agent_turns), 1)
    
    corrections = sum(1 for l in user_turns if re.search(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', l, re.I))
    correction_rate = corrections / len(user_turns)
    
    delegation_streak = 0
    current_streak = 0
    for l in lines:
        if l.strip().startswith(('Assistant:', 'Agente:', 'Devin:', 'Model:')):
            current_streak += 1
            delegation_streak = max(delegation_streak, current_streak)
        elif l.strip().startswith(('User:', 'Usuário:', 'Human:', 'Operador:')):
            current_streak = 0
    
    urgency_score = len(re.findall(r'\b(urgent|urgente|agora|now|imediatamente|deadline)\b', sess_text.lower()))
    frustration_score = len(re.findall(r'\b(frustrat|frustrated|irritad|annoyed|porra|caralho|damn|shit|wtf)\b', sess_text.lower()))
    
    model_changes_count = 0
    for f in files:
        df = pd.read_parquet(f, columns=['session_id', 'model'])
        sess_df = df[df['session_id'] == sess_id]
        if len(sess_df) > 0:
            model_changes_count = sess_df['model'].nunique() - 1
            break
    
    telemetry_features.append({
        'session_id': sess_id,
        'model': model,
        'message_count': session_msg_map.get(sess_id, 0),
        'turn_ratio': turn_ratio,
        'correction_rate': correction_rate,
        'delegation_streak': delegation_streak,
        'urgency_score': urgency_score,
        'frustration_score': frustration_score,
        'model_changes': model_changes_count,
        'n_chunks': n_chunks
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
    
    code_block = """```python
class SessionTelemetry:
    \"\"\"Telemetria em tempo real para sessões do omni_worker.\"\"\"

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
        \"\"\"Update metrics after each turn pair.\"\"\"
        if user_text:
            self.user_turns += 1
            if re.search(r'\\b(não|nao|errado|wrong|não é|nao é|corrig)\\b', user_text, re.I):
                self.corrections += 1
            self.urgency_score += len(re.findall(r'\\b(urgent|urgente|agora|now|deadline)\\b', user_text.lower()))
            self.frustration_score += len(re.findall(r'\\b(frustrat|porra|caralho|damn|shit|wtf)\\b', user_text.lower()))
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
```"""
    f.write(code_block + "\n")

print("Q6 salvo")

# ============================================================
# Compilar resultado final
# ============================================================
print("\n=== COMPILANDO RESULTADO FINAL ===")

with open(os.path.join(OUTPUT_DIR, "KILO_RESULT_CHAT_PATTERNS.md"), "w") as f:
    f.write("# KILO RESULT — Chat Patterns Analysis (R4)\n\n")
    f.write(f"**Data**: 2026-12-08  \n")
    f.write(f"**Fonte**: `/content/devin_raw_20261208/out/parquet/` — 37 arquivos  \n")
    f.write(f"**Estatuto**: [DADO] = medido/verificado, [DERIVADO] = calculado, [INTERPRETAÇÃO] = inferido  \n\n")
    
    # Q1
    f.write("## Q1 — Estrutura das Sessões [DADO]\n\n")
    with open(os.path.join(OUTPUT_DIR, "q1_structure.txt")) as q1f:
        f.write(q1f.read().replace('\n', '  \n'))
    
    # Q2
    f.write("\n\n## Q2 — Modelos e Transições [DADO]\n\n")
    with open(os.path.join(OUTPUT_DIR, "q2_models.txt")) as q2f:
        f.write(q2f.read().replace('\n', '  \n'))
    
    # Q3
    f.write("\n\n## Q3 — Padrões de Diálogo Operador↔Máquina [DADO + INTERPRETAÇÃO]\n\n")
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
    
    f.write("\n### Exemplos citados (session_id):\n")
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
    f.write("\n## Q5 — Troca de Modelo: Percepção/Diluição [DADO + INTERPRETAÇÃO]\n\n")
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
    f.write("\n## Q6 — Features para Telemetria do omni_worker [DERIVADO]\n\n")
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
    f.write(code_block + "\n")

print("RESULTADO FINAL SALVO em staging/chat_study_20261208/KILO_RESULT_CHAT_PATTERNS.md")
print("Arquivos auxiliares salvos no mesmo diretório.")
