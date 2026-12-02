"""Unit tests for streaming layer hooks & intervention registry."""

from __future__ import annotations

import pytest

torch = pytest.importorskip("torch")
nn = torch.nn

from omni_coworker.server.quantized_loader import detect_runtime_profile
from omni_coworker.server.streaming_hooks import (
    InterventionRegistry,
    StreamingLayerRecorder,
    find_decoder_layers,
)


class _DummyBlock(nn.Module):
    def __init__(self, dim: int) -> None:
        super().__init__()
        self.proj = nn.Linear(dim, dim, bias=False)
        with torch.no_grad():
            self.proj.weight.copy_(torch.eye(dim))

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor]:
        return (self.proj(x),)


class _DummyInner(nn.Module):
    def __init__(self, n_layers: int, dim: int) -> None:
        super().__init__()
        self.layers = nn.ModuleList([_DummyBlock(dim) for _ in range(n_layers)])

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        for layer in self.layers:
            x = layer(x)[0]
        return x


class _DummyModel(nn.Module):
    def __init__(self, n_layers: int = 4, dim: int = 16) -> None:
        super().__init__()
        self.model = _DummyInner(n_layers, dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.model(x)


def test_streaming_layer_recorder_captures_cpu_fp16_and_intervenes() -> None:
    model = _DummyModel(n_layers=4, dim=16)
    reg = InterventionRegistry()
    reg.register(1, lambda _idx, h: h + 2.0)

    x = torch.ones(1, 5, 16)
    with StreamingLayerRecorder(model, sample_every=1, interventions=reg) as rec:
        out = model(x)
        out2 = model(x)

    assert len(find_decoder_layers(model)) == 4
    assert rec.last_step is not None
    assert len(rec.last_step) == 4
    assert rec.last_step[0].device.type == "cpu"
    assert rec.last_step[0].dtype == torch.float16
    assert rec.last_step[0].shape == (1, 1, 16)
    assert torch.allclose(out, torch.full((1, 5, 16), 3.0))
    assert torch.allclose(out2, torch.full((1, 5, 16), 3.0))
    assert len(rec.sampled_steps) == 2


def test_detect_runtime_profile_shape() -> None:
    prof = detect_runtime_profile()
    assert prof["capture_mode"] == "streaming_cpu"
    assert "tier" in prof
    assert "vram_gb" in prof
