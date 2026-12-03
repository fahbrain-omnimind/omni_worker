"""Conversational & multimodal Gemma-4 observer for cosmophysical imagery and data."""
from __future__ import annotations

import base64
import json
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_SYSTEM_PROMPT = (
    "You are the OmniMind Cosmophysical Observer (Gemma-4). "
    "Inspect the attached real astronomical/orbital/seismic images and metadata carefully. "
    "Follow epistemic rigor: distinguish directly observed visual/numeric features ([DADO]) "
    "from physical/statistical interpretation ([INTERPRETACAO]) and instrumentation limits ([LIMITE]). "
    "Never invent measurements or coordinates not present in the image or metadata."
)


def encode_image_data_url(image_path: Path) -> str:
    """Encode a local PNG/JPEG image as an OpenAI-compatible base64 data URL."""
    raw = image_path.read_bytes()
    suffix = image_path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if suffix in ("jpg", "jpeg") else "image/png"
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


@dataclass
class CosmoObserver:
    """Stateful conversational client for multimodal cosmophysical analysis via erika_gguf_server."""

    endpoint_url: str = "http://127.0.0.1:8099/v1/chat/completions"
    model_id: str = "google/gemma-4-E4B-it-qat-q4_0-gguf"
    system_prompt: str = DEFAULT_SYSTEM_PROMPT
    history: list[dict[str, Any]] = field(default_factory=list)

    def ask(
        self,
        prompt: str,
        *,
        image_paths: list[Path] | None = None,
        metadata: dict[str, Any] | None = None,
        max_tokens: int = 512,
        temperature: float = 0.2,
        timeout: int = 120,
    ) -> dict[str, Any]:
        """Send a conversational turn (optionally with images + metadata) and record cb_eval telemetry."""
        text_body = prompt
        if metadata:
            text_body = f"{prompt}\n\n[METADATA]\n{json.dumps(metadata, ensure_ascii=False, indent=2)}"

        content: Any
        if image_paths:
            parts: list[dict[str, Any]] = [{"type": "text", "text": text_body}]
            for img in image_paths:
                parts.append({"type": "image_url", "image_url": {"url": encode_image_data_url(img)}})
            content = parts
        else:
            content = text_body

        messages: list[dict[str, Any]] = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.history[-6:])
        messages.append({"role": "user", "content": content})

        payload = {
            "model": self.model_id,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "mode": "cosmophysical_observer",
            "task": "cosmo_multimodal_inspect" if image_paths else "cosmo_chat",
        }
        req = urllib.request.Request(
            self.endpoint_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        reply = str(((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "")
        # Keep text summary in history to avoid re-sending large base64 blobs on every follow-up turn.
        hist_note = f"[Attached {len(image_paths)} image(s): {[p.name for p in image_paths]}]\n" if image_paths else ""
        self.history.append({"role": "user", "content": hist_note + text_body})
        self.history.append({"role": "assistant", "content": reply})

        return {
            "reply": reply,
            "usage": data.get("usage") or {},
            "telemetry": data.get("telemetry") or {},
            "images": [str(p) for p in (image_paths or [])],
        }
