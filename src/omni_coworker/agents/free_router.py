"""Free-provider router for background agent work.

EN: Discovers free chat models (OpenRouter `:free`, NVIDIA NIM) and
delegates prompts with failover/rotation. API keys are read from the
environment, or optionally from Kilo's imported OpenRouter credential
(never printed/logged). Prompts/results are not persisted here.

pt-BR: Descobre modelos free e delega prompts com rotação/failover. As
chaves vêm do ambiente ou, opcionalmente, da credencial OpenRouter
importada pelo Kilo — nunca são impressas nem logadas.
"""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

import httpx

OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"
OPENROUTER_CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
NVIDIA_MODELS_URL = "https://integrate.api.nvidia.com/v1/models"
NVIDIA_CHAT_URL = "https://integrate.api.nvidia.com/v1/chat/completions"

_TASK_SYSTEM = {
    "long-read": (
        "Leia o material e responda de forma estruturada. Marque [DADO] "
        "para o que está explícito, [INTERPRETAÇÃO] para inferências e "
        "'NÃO LOCALIZADO' para ausências. Não invente."),
    "review": (
        "Faça uma revisão técnica rigorosa: riscos, bugs, omissões e "
        "evidência verificável. Separe [DADO] de [INTERPRETAÇÃO]."),
    "search": (
        "Localize os trechos relevantes pedidos e cite caminho/arquivo. "
        "Se não existir, responda NÃO LOCALIZADO."),
    "generic": "Responda de forma direta e verificável.",
}


class RouterError(RuntimeError):
    pass


def _kilo_openrouter_key() -> str | None:
    """Read Kilo's imported OpenRouter key without ever logging it."""
    if os.getenv("OMNI_FREE_ROUTER_USE_KILO_CREDENTIAL", "1") not in (
            "1", "true", "yes"):
        return None
    db = Path.home() / ".local/share/kilo/kilo.db"
    if not db.is_file():
        return None
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            row = con.execute(
                "SELECT value FROM credential WHERE integration_id="
                "'openrouter' ORDER BY COALESCE(active,1) DESC LIMIT 1").fetchone()
        finally:
            con.close()
        if not row:
            return None
        data = json.loads(row[0])
        key = data.get("key") or data.get("apiKey") or data.get("token")
        if isinstance(key, str) and len(key) >= 16:
            return key
    except Exception:  # noqa: BLE001
        return None
    return None


def openrouter_key() -> tuple[str | None, str]:
    key = os.getenv("OPENROUTER_API_KEY")
    if key and len(key) >= 16:
        return key, "env"
    key = _kilo_openrouter_key()
    if key:
        return key, "kilo-credential"
    return None, "missing"


def nvidia_key() -> str | None:
    key = os.getenv("NVIDIA_API_KEY") or os.getenv("NVIDIA_NIM_API_KEY")
    return key if key and len(key) >= 16 else None


def list_free_models(provider: str = "auto") -> list[dict[str, Any]]:
    """Return free chat models, longest context first (when known)."""
    out: list[dict[str, Any]] = []
    if provider in ("auto", "openrouter"):
        try:
            with httpx.Client(timeout=30) as client:
                r = client.get(OPENROUTER_MODELS_URL)
                r.raise_for_status()
            for m in (r.json().get("data") or []):
                mid = str(m.get("id") or "")
                pricing = m.get("pricing") or {}
                price = str(pricing.get("prompt", ""))
                is_free = mid.endswith(":free") or price in ("0", "0.0")
                arch = m.get("architecture") or {}
                outs = set(arch.get("output_modalities") or [])
                if not is_free or (outs and outs != {"text"}):
                    continue
                out.append({
                    "provider": "openrouter",
                    "model": mid,
                    "context": int(m.get("context_length") or 0),
                })
        except httpx.HTTPError:
            pass
    if provider in ("auto", "nvidia"):
        key = nvidia_key()
        if key:
            try:
                with httpx.Client(timeout=30) as client:
                    r = client.get(
                        NVIDIA_MODELS_URL,
                        headers={"Authorization": f"Bearer {key}"})
                    r.raise_for_status()
                for m in (r.json().get("data") or []):
                    out.append({
                        "provider": "nvidia",
                        "model": str(m.get("id") or ""),
                        "context": 0,
                    })
            except httpx.HTTPError:
                pass
    out.sort(key=lambda x: (-int(x.get("context") or 0), x["model"]))
    return [m for m in out if m["model"]]


def _pick(models: list[dict], min_context: int) -> list[dict]:
    fitting = [m for m in models if int(m.get("context") or 0) >= min_context]
    return fitting or models


def _post_chat(provider: str, model: str, messages: list[dict],
               max_tokens: int) -> dict[str, Any]:
    if provider == "openrouter":
        key, _origin = openrouter_key()
        if not key:
            raise RouterError("OPENROUTER_API_KEY ausente (env e credencial "
                              "Kilo não encontradas)")
        url = OPENROUTER_CHAT_URL
    elif provider == "nvidia":
        key = nvidia_key()
        if not key:
            raise RouterError("NVIDIA_API_KEY/NVIDIA_NIM_API_KEY ausente")
        url = NVIDIA_CHAT_URL
    else:
        raise RouterError(f"provider desconhecido: {provider}")
    headers = {"Authorization": f"Bearer {key}",
               "Content-Type": "application/json"}
    if provider == "openrouter":
        headers["HTTP-Referer"] = "https://github.com/fahbrain-omnimind"
        headers["X-Title"] = "omni_worker-free-router"
    payload = {"model": model, "messages": messages,
               "max_tokens": max_tokens, "temperature": 0.2}
    with httpx.Client(timeout=180) as client:
        r = client.post(url, headers=headers, json=payload)
        if r.status_code in (401, 402, 403):
            raise RouterError(f"auth/cota negada ({r.status_code})")
        if r.status_code == 429 or r.status_code >= 500:
            raise RouterError(f"transiente {r.status_code}")
        r.raise_for_status()
        data = r.json()
    choices = data.get("choices") or []
    text = ""
    if choices:
        msg = choices[0].get("message") or {}
        text = msg.get("content") or msg.get("reasoning") or ""
    return {"text": text, "usage": data.get("usage") or {},
            "model": data.get("model") or model}


def delegate(prompt: str, task: str = "generic",
             provider: str = "auto", model: str | None = None,
             max_tokens: int = 1024, min_context: int = 32768) -> dict[str, Any]:
    """Dispatch a prompt to a free model, rotating on transient failures."""
    if not prompt or not prompt.strip():
        raise RouterError("prompt vazio")
    models = list_free_models(provider)
    if model:
        models = [{"provider": provider if provider != "auto" else "openrouter",
                   "model": model, "context": 0}]
    candidates = _pick(models, min_context)
    if not candidates:
        raise RouterError("nenhum modelo free disponível (chaves ausentes?)")
    system = _TASK_SYSTEM.get(task, _TASK_SYSTEM["generic"])
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": prompt}]
    attempts: list[dict[str, Any]] = []
    for cand in candidates[:6]:
        prov = cand["provider"]
        mid = cand["model"]
        try:
            res = _post_chat(prov, mid, messages, max_tokens)
            attempts.append({"provider": prov, "model": mid, "ok": True})
            return {"provider": prov, "model": res["model"],
                    "text": res["text"], "usage": res["usage"],
                    "attempts": attempts}
        except (RouterError, httpx.HTTPError) as exc:
            attempts.append({"provider": prov, "model": mid, "ok": False,
                             "error": str(exc)[:160]})
            continue
    raise RouterError("todos os modelos free falharam: "
                      + json.dumps(attempts[-3:], ensure_ascii=False))