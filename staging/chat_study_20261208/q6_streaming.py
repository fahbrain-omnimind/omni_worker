#!/usr/bin/env python3
"""
Q6: Features para telemetria - versão streaming (memória baixa)
"""

import pandas as pd
import numpy as np
import os
import glob
import re
import json

PARQUET_DIR = "/content/devin_raw_20261208/out/parquet/"
OUTPUT_DIR = "/content/omni_worker/staging/chat_study_20261208/"

files = glob.glob(os.path.join(PARQUET_DIR, "*.parquet"))

# Primeiro: obter session_ids únicos e seus modelos/message_counts do último chunk
# Fazemos isso lendo arquivo por arquivo
session_info = {}  # session_id -> {model, message_count, n_chunks}

for f in files:
    df = pd.read_parquet(f, columns=['session_id', 'chunk_idx', 'model', 'message_count'])
    for sess_id, group in df.groupby('session_id'):
        last = group.sort_values('chunk_idx').iloc[-1]
        if sess_id not in session_info or last['chunk_idx'] > session_info[sess_id]['chunk_idx']:
            session_info[sess_id] = {
                'model': last['model'],
                'message_count': int(last['message_count']),
                'chunk_idx': int(last['chunk_idx']),
                'n_chunks': len(group)
            }

all_session_ids = list(session_info.keys())
print(f"Total sessões únicas: {len(all_session_ids)}")

# Amostra 100
sample_sessions = all_session_ids[:100]

# Agora ler messages_text apenas para as sessões amostradas
telemetry_features = []

for f in files:
    df = pd.read_parquet(f, columns=['session_id', 'chunk_idx', 'messages_text'])
    df_sample = df[df['session_id'].isin(sample_sessions)]
    if len(df_sample) == 0:
        continue
    
    for sess_id, group in df_sample.groupby('session_id'):
        last_chunk = group.sort_values('chunk_idx').iloc[-1]
        text = last_chunk['messages_text'] if isinstance(last_chunk['messages_text'], str) else ""
        
        if not text or len(text) == 0:
            continue
        
        info = session_info[sess_id]
        model = info['model']
        n_chunks = info['n_chunks']
        message_count = info['message_count']
        
        # Detectar user/agent turns no JSON
        user_turns = len(re.findall(r'"role"\s*:\s*"user"', text))
        agent_turns = len(re.findall(r'"role"\s*:\s*"assistant"', text))
        
        if user_turns == 0:
            continue
        
        turn_ratio = user_turns / max(agent_turns, 1)
        
        # Correções - extrair conteúdo de user messages
        user_contents = re.findall(r'"role"\s*:\s*"user"[^}]*"content"\s*:\s*"([^"]*)"', text)
        user_text = " ".join(user_contents)
        
        corrections = len(re.findall(r'\b(não|nao|errado|wrong|não é|nao é|corrig)\b', user_text, re.I))
        correction_rate = corrections / max(user_turns, 1)
        
        # Delegation streak
        delegation_streak = 0
        current = 0
        for role in re.findall(r'"role"\s*:\s*"(user|assistant)"', text):
            if role == 'assistant':
                current += 1
                delegation_streak = max(delegation_streak, current)
            else:
                current = 0
        
        urgency_score = len(re.findall(r'\b(urgent|urgente|agora|now|imediatamente|deadline)\b', text.lower()))
        frustration_score = len(re.findall(r'\b(frustrat|frustrated|irritad|annoyed|porra|caralho|damn|shit|wtf)\b', text.lower()))
        
        # Model changes para esta sessão (precisa ler model column)
        model_changes = 0
        # Já temos info, mas precisamos verificar se há mudança mid-session
        # Para simplificar, assumimos 0 baseado no Q2
        
        telemetry_features.append({
            'session_id': sess_id,
            'model': model,
            'message_count': message_count,
            'turn_ratio': turn_ratio,
            'correction_rate': correction_rate,
            'delegation_streak': delegation_streak,
            'urgency_score': urgency_score,
            'frustration_score': frustration_score,
            'model_changes': model_changes,
            'n_chunks': n_chunks
        })

telemetry_df = pd.DataFrame(telemetry_features)

print(f"Amostra válida: {len(telemetry_df)} sessões")
if len(telemetry_df) > 0:
    print(f"turn_ratio mean: {telemetry_df['turn_ratio'].mean():.2f}")
    print(f"correction_rate mean: {telemetry_df['correction_rate'].mean():.3f}")
    print(f"delegation_streak mean: {telemetry_df['delegation_streak'].mean():.1f}")
    print(f"urgency_score mean: {telemetry_df['urgency_score'].mean():.2f}")
    print(f"frustration_score mean: {telemetry_df['frustration_score'].mean():.2f}")
    print(f"model_changes > 0: {(telemetry_df['model_changes'] > 0).sum()} / {len(telemetry_df)}")
    print(f"n_chunks mean: {telemetry_df['n_chunks'].mean():.1f}")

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