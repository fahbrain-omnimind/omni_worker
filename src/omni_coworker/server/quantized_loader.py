"""Quantized model loader helpers for ``erika_torch_server``.

Detects checkpoint quantization metadata (``bitsandbytes``, ``compressed-tensors``,
``awq``, ``gptq``) or explicit ``--quant-backend`` overrides and builds safe
``from_pretrained`` kwargs without double-quantizing pre-quantized checkpoints.
"""

from __future__ import annotations

import logging
from typing import Any

import torch

logger = logging.getLogger("erika_torch.quantized")

SUPPORTED_BACKENDS = ("auto", "bnb-4bit", "compressed-tensors", "awq", "gptq", "fp16")


def detect_runtime_profile() -> dict[str, Any]:
    """Detect GPU tier & runtime defaults without forcing BF16."""
    if not torch.cuda.is_available():
        return {
            "tier": "cpu",
            "vram_gb": 0.0,
            "sm": 0,
            "n_gpus": 0,
            "capture_mode": "streaming_cpu",
            "kv_cache_quant": False,
            "max_attn_tokens": 512,
        }
    props = torch.cuda.get_device_properties(0)
    vram_gb = round(props.total_memory / (1024**3), 2)
    sm = props.major * 10 + props.minor
    n_gpus = torch.cuda.device_count()
    if vram_gb <= 6.0:
        tier = "tier0_edge"
    elif vram_gb <= 16.0:
        tier = "tier1_t4"
    else:
        tier = "tier2_l4"
    return {
        "tier": tier,
        "vram_gb": vram_gb,
        "sm": sm,
        "n_gpus": n_gpus,
        "capture_mode": "streaming_cpu",
        "kv_cache_quant": sm >= 75,
        "max_attn_tokens": 2048 if vram_gb >= 16.0 else 1024,
    }


def detect_quantization(cfg: Any, quant_backend: str = "auto", load_4bit: bool = False) -> dict[str, Any]:
    """Return resolved quantization metadata for a HuggingFace config."""
    qc = getattr(cfg, "quantization_config", None) or {}
    ckpt_method = qc.get("quant_method") if isinstance(qc, dict) else getattr(qc, "quant_method", None)
    backend = (quant_backend or "auto").strip().lower()
    if backend not in SUPPORTED_BACKENDS:
        raise ValueError(f"Unsupported quant_backend={quant_backend!r}; expected one of {SUPPORTED_BACKENDS}")

    if backend == "auto":
        if ckpt_method:
            resolved = str(ckpt_method).lower()
        elif load_4bit:
            resolved = "bnb-4bit"
        else:
            resolved = "fp16"
    else:
        resolved = backend

    return {
        "ckpt_method": ckpt_method,
        "resolved": resolved,
        "prequantized": ckpt_method is not None,
        "qc": qc if isinstance(qc, dict) else {},
    }


def build_load_kwargs(
    cfg: Any,
    *,
    device: str = "auto",
    load_4bit: bool = False,
    cpu_offload: bool = False,
    vram_gb: float | None = None,
    eager_attn: bool = False,
    quant_backend: str = "auto",
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build ``AutoModelForCausalLM.from_pretrained`` kwargs and quantization info."""
    info = detect_quantization(cfg, quant_backend=quant_backend, load_4bit=load_4bit)
    resolved = info["resolved"]
    qc = info["qc"]

    kwargs: dict[str, Any] = {"device_map": device}
    if eager_attn:
        kwargs["attn_implementation"] = "eager"

    if cpu_offload:
        kwargs["max_memory"] = {
            0: f"{int(vram_gb) if vram_gb else 19}GiB",
            "cpu": "40GiB",
        }

    if resolved in ("compressed-tensors", "awq", "gptq"):
        # Pre-quantized non-bnb checkpoints carry their own quant_config;
        # avoid overriding with BitsAndBytesConfig.
        kwargs["dtype"] = torch.bfloat16
    elif resolved in ("bitsandbytes", "bnb-4bit"):
        from transformers import BitsAndBytesConfig

        if cpu_offload:
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.bfloat16,
                bnb_4bit_quant_type=qc.get("bnb_4bit_quant_type", "nf4"),
                bnb_4bit_use_double_quant=bool(qc.get("bnb_4bit_use_double_quant", True)),
                llm_int8_enable_fp32_cpu_offload=True,
            )
        elif info["ckpt_method"] == "bitsandbytes":
            kwargs["dtype"] = torch.bfloat16
        else:
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
            )
    else:
        kwargs["dtype"] = torch.float16 if device == "auto" or "cuda" in device else torch.float32

    logger.info("quantized_loader: resolved=%s ckpt=%s cpu_offload=%s", resolved, info["ckpt_method"], cpu_offload)
    return kwargs, info
