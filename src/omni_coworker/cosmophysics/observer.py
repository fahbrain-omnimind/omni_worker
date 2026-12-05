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
    "Never invent measurements or coordinates not present in the image or metadata. "
    "Remember: in broadband optical cutouts, a point-like quasar cannot be distinguished from a foreground star "
    "by morphology alone without spectroscopy/redshift or multi-wavelength cross-match."
)

# Fields safe to share in blind mode (physical scale/band only, no target name/class/redshift leakage)
_BLIND_SAFE_META_KEYS = ("survey", "size_deg", "scale_arcsec_per_px", "scale_arcsec_px", "pixels", "band")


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

    def check_health(self, timeout: int = 5) -> dict[str, Any]:
        """Query /health on the configured erika_gguf_server."""
        base = self.endpoint_url.split("/v1/")[0].rstrip("/")
        with urllib.request.urlopen(f"{base}/health", timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def ask(
        self,
        prompt: str,
        *,
        image_paths: list[Path] | None = None,
        metadata: dict[str, Any] | None = None,
        blind: bool = False,
        stateless: bool = False,
        max_tokens: int = 512,
        temperature: float = 0.2,
        timeout: int = 120,
        extra_system_context: str | None = None,
        mode_override: str | None = None,
    ) -> dict[str, Any]:
        """Send a conversational turn (optionally blind, stateless, or with volatile reflexive context) and record cb_eval telemetry."""
        text_body = prompt
        if metadata:
            effective_meta = (
                {k: v for k, v in metadata.items() if k in _BLIND_SAFE_META_KEYS}
                if blind
                else metadata
            )
            if effective_meta:
                text_body = f"{prompt}\n\n[METADATA]\n{json.dumps(effective_meta, ensure_ascii=False, indent=2)}"

        content: Any
        if image_paths:
            parts: list[dict[str, Any]] = [{"type": "text", "text": text_body}]
            for img in image_paths:
                parts.append({"type": "image_url", "image_url": {"url": encode_image_data_url(img)}})
            content = parts
        else:
            content = text_body

        sys_prompt = self.system_prompt
        if extra_system_context:
            sys_prompt = f"{sys_prompt}\n\n{extra_system_context.strip()}"

        messages: list[dict[str, Any]] = [{"role": "system", "content": sys_prompt}]
        if not stateless:
            messages.extend(self.history[-6:])
        messages.append({"role": "user", "content": content})

        mode_val = mode_override or ("cosmophysical_observer_blind" if blind else "cosmophysical_observer")
        payload = {
            "model": self.model_id,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "mode": mode_val,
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
        if not stateless:
            hist_note = f"[Attached {len(image_paths)} image(s): {[p.name for p in image_paths]}]\n" if image_paths else ""
            self.history.append({"role": "user", "content": hist_note + text_body})
            self.history.append({"role": "assistant", "content": reply})

        return {
            "reply": reply,
            "blind": blind,
            "usage": data.get("usage") or {},
            "telemetry": data.get("telemetry") or {},
            "images": [str(p) for p in (image_paths or [])],
        }
