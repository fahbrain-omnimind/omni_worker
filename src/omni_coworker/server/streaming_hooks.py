"""Streaming layer hooks & intervention registry for ``erika_torch_server``.

Replaces ``output_hidden_states=True`` during ``model.generate()`` by attaching
lightweight ``register_forward_hook`` callbacks on decoder layers. Each hook:
1. Applies any registered in-place layer intervention (steering / ablation).
2. Copies only the last token ``h[:, -1:, :]`` in ``float16`` to CPU RAM
   (~0 MB extra VRAM regardless of sequence length or generation steps).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any, Self

import torch

logger = logging.getLogger("erika_torch.hooks")

InterventionFn = Callable[[int, torch.Tensor], torch.Tensor | None]


def find_decoder_layers(model: Any) -> list[Any]:
    """Locate the transformer decoder layer list across HF / PEFT / Gemma4 models."""
    candidates = [model]
    base = getattr(model, "base_model", None)
    if base is not None:
        candidates.append(base)
    inner_model = getattr(model, "model", None)
    if inner_model is not None:
        candidates.append(inner_model)
    if base is not None and getattr(base, "model", None) is not None:
        candidates.append(base.model)

    for cand in list(candidates):
        lm = getattr(cand, "language_model", None)
        if lm is not None:
            candidates.append(lm)
            if getattr(lm, "model", None) is not None:
                candidates.append(lm.model)

    for cand in candidates:
        layers = getattr(cand, "layers", None)
        if layers is not None and hasattr(layers, "__len__") and len(layers) > 0:
            return list(layers)
    return []


class InterventionRegistry:
    """Thread-safe / per-generation registry of layer-wise tensor interventions."""

    def __init__(self) -> None:
        self._hooks: dict[int, list[InterventionFn]] = {}

    def register(self, layer_idx: int, fn: InterventionFn) -> None:
        self._hooks.setdefault(int(layer_idx), []).append(fn)

    def clear(self, layer_idx: int | None = None) -> None:
        if layer_idx is None:
            self._hooks.clear()
        else:
            self._hooks.pop(int(layer_idx), None)

    def apply(self, layer_idx: int, hidden: torch.Tensor) -> torch.Tensor:
        fns = self._hooks.get(int(layer_idx))
        if not fns:
            return hidden
        cur = hidden
        for fn in fns:
            out = fn(layer_idx, cur)
            if isinstance(out, torch.Tensor):
                cur = out
        return cur


class StreamingLayerRecorder:
    """Context manager capturing per-layer last-token activations to CPU RAM."""

    def __init__(
        self,
        model: Any,
        *,
        sample_every: int = 8,
        max_sampled_steps: int = 32,
        interventions: InterventionRegistry | None = None,
    ) -> None:
        self.layers = find_decoder_layers(model)
        self.sample_every = max(0, int(sample_every))
        self.max_sampled_steps = max(2, int(max_sampled_steps))
        self.interventions = interventions
        self._handles: list[Any] = []
        self._n_layers = len(self.layers)
        self._current_step: list[torch.Tensor | None] = [None] * self._n_layers
        self.last_step: tuple[torch.Tensor, ...] | None = None
        self.sampled_steps: list[tuple[torch.Tensor, ...]] = []
        self._step_count = 0

    def _make_hook(self, layer_idx: int) -> Callable[..., Any]:
        last_idx = self._n_layers - 1

        def _hook(_module: Any, _inputs: Any, output: Any) -> Any:
            if isinstance(output, tuple):
                h = output[0]
                rest = output[1:]
            else:
                h = output
                rest = None

            if not isinstance(h, torch.Tensor) or h.ndim < 3:
                return output

            if self.interventions is not None:
                h_new = self.interventions.apply(layer_idx, h)
                if h_new is not h:
                    h = h_new
                    output = (h, *rest) if rest is not None else h

            # Offload only last token in fp16 to CPU RAM (~0 MB VRAM overhead).
            cpu_tok = h[:1, -1:, :].detach().to(device="cpu", dtype=torch.float16, non_blocking=True)
            self._current_step[layer_idx] = cpu_tok

            if layer_idx == last_idx:
                if all(t is not None for t in self._current_step):
                    snap = tuple(t for t in self._current_step if t is not None)
                    self.last_step = snap
                    if self.sample_every > 0 and (
                        self._step_count == 0 or (self._step_count % self.sample_every) == 0
                    ):
                        if len(self.sampled_steps) < self.max_sampled_steps:
                            self.sampled_steps.append(snap)
                        else:
                            self.sampled_steps[-1] = snap
                self._step_count += 1
                self._current_step = [None] * self._n_layers

            return output

        return _hook

    def __enter__(self) -> Self:
        for idx, layer in enumerate(self.layers):
            self._handles.append(layer.register_forward_hook(self._make_hook(idx)))
        return self

    def __exit__(self, *_exc: object) -> None:
        for handle in self._handles:
            try:
                handle.remove()
            except Exception:  # noqa: BLE001, S110
                pass
        self._handles.clear()
        if self.last_step is not None and (
            not self.sampled_steps or self.sampled_steps[-1] is not self.last_step
        ):
            if len(self.sampled_steps) < self.max_sampled_steps:
                self.sampled_steps.append(self.last_step)
            else:
                self.sampled_steps[-1] = self.last_step
