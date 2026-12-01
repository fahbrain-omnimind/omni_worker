"""AnalystAgent - Análise psicanalítica e clínica.

English: Psychoanalytic analyst agent.
pt-BR: Agente analista psicanalítico.
"""

from __future__ import annotations

from typing import Any


class AnalystAgent:
    """Agente de análise psicanalítica"""
    
    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}
        self.mode = "analyst"
    
    def analyze(self, session: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze a session.

        English: Tries the canonical analyst adapter, then the analyst
        brain role; falls back to the static reading.
        pt-BR: Tenta o adapter analista canônico, depois o brain role
        analista; cai na leitura estática.
        """
        session = session or {}
        try:
            from ..agency.analyst import analyze_session
            result = analyze_session(session)
            data = result.get("data") or {}
            if result.get("source") not in (None, "fallback") and not data.get("error"):
                return {"agent": "AnalystAgent", "reading": data, **result}
        except Exception:  # noqa: BLE001, S110
            pass
        try:
            import json

            from ._llm import brain_chat_json

            llm = brain_chat_json(
                [
                    {
                        "role": "system",
                        "content": (
                            "You are a clinical session analyst. Reply ONLY with "
                            'JSON: {"coherence": 0..1, "tension": 0..1, '
                            '"acceptance_criteria": [str, ...], "leitura_clinica": str}.'
                        ),
                    },
                    {"role": "user", "content": json.dumps(session, ensure_ascii=False)},
                ],
                role="analyst",
                max_tokens=300,
            )
            if llm:
                return {
                    "agent": "AnalystAgent",
                    "status": "analyzed",
                    "source": "brain:analyst",
                    "reading": llm,
                    "insights": [],
                }
        except Exception:  # noqa: BLE001, S110
            pass
        return {
            "agent": "AnalystAgent",
            "status": "unavailable",
            "source": "fallback",
            "reading": {
                "coherence": None,
                "tension": None,
                "acceptance_criteria": [
                    "Maintain modular structure",
                    "Preserve separation of concerns",
                    "Ensure test coverage",
                ],
                "leitura_clinica": None,
            },
            "insights": [],
        }
    
    def interpret(self, context: str) -> dict[str, Any]:
        """Interpret context.
        
        English: Provides interpretation.
        pt-BR: Fornece interpretação.
        """
        return {
            "agent": "AnalystAgent",
            "interpretation": "Context analysis pending",
            "symbols": []
        }
