"""Conversation supervisor.

English: FastAPI router exposing /supervisor/review and /soul/affect/conversation.
pt-BR: Router FastAPI expondo /supervisor/review e /soul/affect/conversation.
"""

from __future__ import annotations


def create_supervisor_router():
    try:
        from fastapi import APIRouter

        router = APIRouter(tags=["supervisor"])

        @router.post("/supervisor/review")
        async def review(payload: dict | None = None):
            payload = payload or {}
            transcript = payload.get("transcript") or payload.get("text") or ""
            if isinstance(transcript, list):
                transcript = " ".join(str(x) for x in transcript)
            text = str(transcript)
            # heuristics: repetition, token fixation, length
            tokens = text.split()
            unique = len(set(tokens))
            repetition = 1.0 - (unique / max(1, len(tokens)))
            # token fixation: most frequent token share
            from collections import Counter

            counts = Counter(tokens)
            fixation = (counts.most_common(1)[0][1] / len(tokens)) if tokens else 0.0
            length_score = min(1.0, len(tokens) / 200.0)
            risk = min(1.0, 0.4 * repetition + 0.4 * fixation + 0.2 * length_score)
            return {
                "risk": round(risk, 4),
                "repetition": round(repetition, 4),
                "fixation": round(fixation, 4),
                "length": len(tokens),
            }

        @router.get("/soul/affect/conversation")
        async def affect_conversation():
            # aggregate across every session-keyed tracer — /brain/chat
            # feeds get_affect_tracer(session_id=...), so the default
            # singleton alone reports L0/0 turns during real sessions
            try:
                from ..agency.affect_tracer import all_levels
                agg = all_levels()
                top_session = next(
                    (s for s in agg["sessions"] if s["level_n"] == agg["level_n"]),
                    None,
                )
                return {
                    "affect_level": agg["level"],
                    "turns_recorded": agg["turns"],
                    "sessions": len(agg["sessions"]),
                    "reasons": (top_session or {}).get("reasons", []),
                }
            except Exception as e:  # noqa: BLE001
                return {"affect_level": "L0", "reasons": [type(e).__name__]}

        return router
    except Exception:  # noqa: BLE001
        from fastapi import APIRouter

        router = APIRouter(tags=["supervisor"])

        @router.get("/health")
        def health():
            return {"status": "unavailable", "error": "supervisor_init_failed"}

        return router
