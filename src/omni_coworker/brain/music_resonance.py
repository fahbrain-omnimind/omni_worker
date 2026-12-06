"""Music frequency injection & endogenous neural feedback for Erika Torch Server.

Implements two coupled experimental modes without passing audio tokens or text:
1. Mode 1 (ContinuousFrequencyInjector): extracts continuous spectral features
   (log-mel, centroid, flux, RMS, inter-band Kuramoto R) from real audio files
   and injects a norm-scaled orthogonal projection into selected transformer
   decoder layers via PyTorch forward hooks.
2. Mode 2 (Endogenous Feedback — ajuda vs. atrapalha): evaluates attention
   entropy, MPS chi_eff, PR_traj, contract_drift, unique_ratio, and
   degenerate_flag after each generation to classify whether the acoustic
   regime helps or hinders cognition and adapts alpha in F3 mode.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import torch


@dataclass
class SpectralStream:
    """Continuous per-frame spectral features extracted from a real audio file."""

    track_name: str
    sr: int
    hop_length: int
    n_mels: int
    features: np.ndarray  # shape (T, n_mels), float32, L2-normalized per frame
    centroid_hz: np.ndarray  # shape (T,)
    rms: np.ndarray  # shape (T,)
    flux: np.ndarray  # shape (T,)
    kuramoto_r: np.ndarray  # shape (T,)
    duration_sec: float
    beta_1f: float = 0.0


def _phase_shuffle_audio(y: np.ndarray, seed: int = 42) -> np.ndarray:
    """Randomize Fourier phases while preserving the exact global power spectrum."""
    rng = np.random.default_rng(seed)
    spec = np.fft.rfft(y)
    mag = np.abs(spec)
    phases = rng.uniform(-np.pi, np.pi, size=spec.shape)
    phases[0] = 0.0
    if len(y) % 2 == 0:
        phases[-1] = 0.0
    shuffled = mag * np.exp(1j * phases)
    return np.fft.irfft(shuffled, n=len(y)).astype(np.float32)


def _load_audio_mono(path: Path, sr: int, max_duration_sec: float) -> tuple[np.ndarray, int]:
    """Decode any audio file to mono float32 at ``sr`` Hz via wave or ffmpeg."""
    import subprocess
    import wave

    safe_sr = max(8000, min(int(sr), 192000))
    safe_dur = max(0.0, float(max_duration_sec))

    if path.suffix.lower() == ".wav":
        with wave.open(str(path), "rb") as wf:
            ch = wf.getnchannels()
            file_sr = wf.getframerate()
            sw = wf.getsampwidth()
            if file_sr == safe_sr and ch == 1 and sw == 2:
                max_frames = int(safe_dur * safe_sr) if safe_dur > 0 else wf.getnframes()
                raw = wf.readframes(min(wf.getnframes(), max_frames))
                return (np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0), safe_sr

    cmd = ["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(safe_sr)]
    if safe_dur > 0:
        cmd += ["-t", f"{safe_dur:.3f}"]
    cmd.append("pipe:1")
    with open(path, "rb") as fh:
        out = subprocess.check_output(cmd, stdin=fh)
    return np.frombuffer(out, dtype=np.float32).copy(), safe_sr


def _mel_filterbank(sr: int, n_fft: int, n_mels: int) -> np.ndarray:
    """Slaney-free HTK mel filterbank matrix (n_mels, n_fft // 2 + 1)."""
    def _hz_to_mel(hz: np.ndarray | float) -> np.ndarray | float:
        return 2595.0 * np.log10(1.0 + np.asarray(hz) / 700.0)

    def _mel_to_hz(mel: np.ndarray) -> np.ndarray:
        return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)

    mel_pts = np.linspace(float(_hz_to_mel(0.0)), float(_hz_to_mel(sr / 2.0)), n_mels + 2)
    hz_pts = _mel_to_hz(mel_pts)
    bins = np.floor((n_fft + 1) * hz_pts / sr).astype(int)
    fb = np.zeros((n_mels, n_fft // 2 + 1), dtype=np.float32)
    for m in range(1, n_mels + 1):
        left, center, right = bins[m - 1], bins[m], bins[m + 1]
        if center > left:
            fb[m - 1, left:center] = (np.arange(left, center) - left) / (center - left)
        if right > center:
            fb[m - 1, center:right] = (right - np.arange(center, right)) / (right - center)
    return fb


def extract_spectral_stream(
    audio_path: str | Path,
    *,
    sr: int = 22050,
    n_mels: int = 64,
    hop_length: int = 512,
    max_duration_sec: float = 360.0,
    phase_shuffle: bool = False,
    seed: int = 42,
    allowed_root: str | Path | None = None,
) -> SpectralStream:
    """Load real audio (WAV/MP3 or acoustic timeseries Parquet/hf://) and extract continuous normalized spectral & Kuramoto features."""
    if str(audio_path).lower().endswith(".parquet"):
        return extract_spectral_stream_from_parquet(
            audio_path,
            n_mels=n_mels,
            phase_shuffle=phase_shuffle,
            seed=seed,
            allowed_root=allowed_root,
        )
    import os

    from scipy.signal import hilbert, stft

    default_root = Path(__file__).resolve().parents[3] / "data" / "music_corpus"
    root = Path(allowed_root if allowed_root is not None else default_root).resolve()
    basename = os.path.basename(os.fspath(audio_path))
    p = next((f for f in root.iterdir() if f.is_file() and f.name == basename), None) if root.is_dir() else None
    if p is None:
        raise ValueError(f"Audio file not found inside allowed directory: {root}")
    y, actual_sr = _load_audio_mono(p, sr=sr, max_duration_sec=max_duration_sec)
    if y.size == 0:
        raise ValueError(f"Empty audio waveform in {p}")
    if phase_shuffle:
        y = _phase_shuffle_audio(y, seed=seed)

    n_fft = 2048
    freqs_stft, _, zxx = stft(
        y,
        fs=actual_sr,
        window="hann",
        nperseg=n_fft,
        noverlap=n_fft - hop_length,
        boundary="zeros",
        padded=True,
    )
    power = (np.abs(zxx) ** 2).astype(np.float32)  # (n_freq, T)
    fb = _mel_filterbank(actual_sr, n_fft, n_mels)
    mel = fb @ power  # (n_mels, T)
    mel_ref = max(float(np.max(mel)), 1e-12)
    log_mel = (10.0 * np.log10(np.maximum(mel, 1e-9) / mel_ref)).T.astype(np.float32)  # (T, n_mels)
    # Center and L2-normalize each frame so projection amplitude is strictly controlled by alpha
    log_mel = log_mel - log_mel.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(log_mel, axis=1, keepdims=True)
    norms = np.maximum(norms, 1e-6)
    features = (log_mel / norms).astype(np.float32)

    mag = np.abs(zxx).astype(np.float32)
    mag_sum = np.maximum(mag.sum(axis=0), 1e-8)
    centroid = ((freqs_stft[:, None] * mag).sum(axis=0) / mag_sum).astype(np.float32)
    rms = np.sqrt(np.maximum(power.mean(axis=0), 1e-12)).astype(np.float32)
    flux = np.zeros_like(rms)
    if features.shape[0] > 1:
        flux[1:] = np.linalg.norm(np.diff(features, axis=0), axis=1).astype(np.float32)

    # Inter-band Kuramoto phase synchrony via Hilbert analytic phase across 8 macro-bands

    band_signals = features.reshape(features.shape[0], 8, n_mels // 8).mean(axis=2)  # (T, 8)
    analytic = hilbert(band_signals, axis=0)
    phases = np.angle(analytic)
    kuramoto_r = np.abs(np.exp(1j * phases).mean(axis=1)).astype(np.float32)

    # Estimate 1/f^beta spectral exponent over log-log power spectrum (0.5..20 Hz modulation of RMS/centroid)
    beta_1f = 0.0
    if rms.shape[0] >= 16:
        frame_rate = actual_sr / hop_length
        sig = rms - rms.mean()
        freqs = np.fft.rfftfreq(len(sig), d=1.0 / frame_rate)
        psd = (np.abs(np.fft.rfft(sig)) ** 2) + 1e-12
        mask = (freqs >= 0.5) & (freqs <= min(20.0, frame_rate * 0.45))
        if int(mask.sum()) >= 5:
            slope, _ = np.polyfit(np.log10(freqs[mask]), np.log10(psd[mask]), 1)
            beta_1f = round(float(max(0.0, min(3.0, -slope))), 4)

    return SpectralStream(
        track_name=p.name,
        sr=int(actual_sr),
        hop_length=int(hop_length),
        n_mels=int(n_mels),
        features=features,
        centroid_hz=centroid,
        rms=rms,
        flux=flux,
        kuramoto_r=kuramoto_r,
        duration_sec=round(float(len(y) / actual_sr), 3),
        beta_1f=beta_1f,
    )


def extract_spectral_stream_from_parquet(
    parquet_source: str | Path,
    *,
    n_mels: int = 64,
    max_frames: int = 4096,
    phase_shuffle: bool = False,
    seed: int = 42,
    allowed_root: str | Path | None = None,
) -> SpectralStream:
    """Build a continuous SpectralStream directly from an acoustic timeseries Parquet (local or hf://).

    Maps real physical acoustic columns (rms, centroid, bandwidth, rolloff, band_low/mid/high,
    spectral_entropy, zcr, crest) into a (T, n_mels) oscillatory wave tensor with Hilbert
    inter-band Kuramoto R, temporal flux, 1/f beta exponent, and phase-shuffled sham support,
    allowing `llama-server` (`cb_eval` steer binary) to physically vibrate with the dataset wave.
    """
    import pandas as pd
    from scipy.signal import hilbert

    src_str = str(parquet_source)
    if src_str.startswith("hf://"):
        import pyarrow.parquet as pq
        from huggingface_hub import HfFileSystem

        fs = HfFileSystem()
        hf_path = src_str[len("hf://") :]
        with fs.open(hf_path, "rb") as fh:
            pf = pq.ParquetFile(fh)
            tbl = next(pf.iter_batches(batch_size=min(max_frames, max(1, pf.metadata.num_rows))))
            df = tbl.to_pandas()
        track_name = Path(hf_path).name
    else:
        import os

        repo_root = Path(__file__).resolve().parents[3]
        root = (Path(allowed_root) if allowed_root is not None
                else repo_root / "data").resolve()
        # allowed_root também precisa viver dentro do repo — a raiz de
        # confiança última é constante, não vem do caller.
        if not root.is_relative_to(repo_root):
            raise ValueError(f"allowed_root outside repository: {root}")
        # CodeQL path-injection: o input do usuário NUNCA entra em
        # expressão de path — candidatos absolutos são comparados como
        # STRING e cada componente é resolvido via scandir dentro de
        # root (entradas de diretório não são tainted). Symlinks são
        # rejeitados (follow_symlinks=False) → sem escape.
        rel = os.path.normpath(os.fspath(parquet_source))
        root_str = str(root)
        cands = ([rel] if os.path.isabs(rel)
                 else [os.path.abspath(rel),
                       os.path.join(root_str, rel)])
        p = None
        for cand in cands:
            cand = os.path.normpath(cand)
            if not (cand == root_str
                    or cand.startswith(root_str + os.sep)):
                continue
            rel2 = os.path.relpath(cand, root_str)
            parts = Path(rel2).parts
            if not parts or ".." in parts:
                continue
            cur = root
            hit = cur
            for part in parts[:-1]:
                nxt = None
                try:
                    with os.scandir(cur) as it:
                        for e in it:
                            if e.name == part and e.is_dir(follow_symlinks=False):
                                nxt = Path(e.path)
                                break
                except OSError:
                    nxt = None
                if nxt is None:
                    hit = None
                    break
                cur = nxt
                hit = cur
            if hit is None:
                continue
            try:
                with os.scandir(hit) as it:
                    for e in it:
                        if e.name == parts[-1] and e.is_file(follow_symlinks=False):
                            p = Path(e.path)
                            break
            except OSError:
                p = None
            if p is not None:
                break
        if p is None:
            raise ValueError(f"Parquet file not found: {parquet_source}")
        df = pd.read_parquet(p).iloc[:max_frames]
        track_name = p.name

    num_df = df.select_dtypes(include=[np.number]).fillna(0.0)
    if num_df.shape[0] < 4 or num_df.shape[1] < 1:
        raise ValueError(f"Insufficient numeric timeseries in {src_str}")

    raw = num_df.to_numpy(dtype=np.float32)  # (T, D)
    # Standardize per channel robustly
    med = np.median(raw, axis=0, keepdims=True)
    std = np.std(raw, axis=0, keepdims=True) + 1e-6
    z = np.clip((raw - med) / std, -8.0, 8.0)

    if phase_shuffle:
        rng = np.random.default_rng(seed)
        spec = np.fft.rfft(z, axis=0)
        mag = np.abs(spec)
        phases = rng.uniform(-np.pi, np.pi, size=spec.shape)
        phases[0, :] = 0.0
        if z.shape[0] % 2 == 0:
            phases[-1, :] = 0.0
        z = np.fft.irfft(mag * np.exp(1j * phases), n=z.shape[0], axis=0).astype(np.float32)

    # Interpolate D physical channels smoothly onto n_mels oscillatory bands
    t_len, d_in = z.shape
    x_old = np.linspace(0.0, 1.0, d_in)
    x_new = np.linspace(0.0, 1.0, n_mels)
    if d_in == 1:
        features = np.repeat(z, n_mels, axis=1).astype(np.float32)
    else:
        features = np.vstack([np.interp(x_new, x_old, row) for row in z]).astype(np.float32)
    features = features - features.mean(axis=1, keepdims=True)
    norms = np.maximum(np.linalg.norm(features, axis=1, keepdims=True), 1e-6)
    features = (features / norms).astype(np.float32)

    # Physical scalar envelopes
    rms_col = next((c for c in num_df.columns if "rms" in c.lower()), None)
    cent_col = next((c for c in num_df.columns if "centroid" in c.lower()), None)
    rms = np.abs(num_df[rms_col].to_numpy(dtype=np.float32)) if rms_col else np.sqrt(np.mean(z * z, axis=1)).astype(np.float32)
    centroid = np.abs(num_df[cent_col].to_numpy(dtype=np.float32)) if cent_col else (np.abs(z[:, 0]) * 1000.0).astype(np.float32)

    flux = np.zeros(t_len, dtype=np.float32)
    if t_len > 1:
        flux[1:] = np.linalg.norm(np.diff(features, axis=0), axis=1).astype(np.float32)

    band_signals = features.reshape(t_len, 8, n_mels // 8).mean(axis=2)
    phases_h = np.angle(hilbert(band_signals, axis=0))
    kuramoto_r = np.abs(np.exp(1j * phases_h).mean(axis=1)).astype(np.float32)

    beta_1f = 0.0
    if t_len >= 16:
        sig = rms - rms.mean()
        freqs = np.fft.rfftfreq(len(sig), d=1.0)
        psd = (np.abs(np.fft.rfft(sig)) ** 2) + 1e-12
        mask = freqs > 0
        if int(mask.sum()) >= 5:
            slope, _ = np.polyfit(np.log10(freqs[mask]), np.log10(psd[mask]), 1)
            beta_1f = round(float(max(0.0, min(3.0, -slope))), 4)

    return SpectralStream(
        track_name=track_name,
        sr=1,
        hop_length=1,
        n_mels=int(n_mels),
        features=features,
        centroid_hz=centroid,
        rms=rms,
        flux=flux,
        kuramoto_r=kuramoto_r,
        duration_sec=float(t_len),
        beta_1f=beta_1f,
    )


def _find_decoder_layers(model: Any) -> list[torch.nn.Module]:
    """Locate transformer decoder layer list across Gemma / PEFT / CausalLM wrappers."""
    cur = model
    for _ in range(4):
        if hasattr(cur, "layers") and isinstance(cur.layers, torch.nn.ModuleList):
            return list(cur.layers)
        if hasattr(cur, "language_model"):
            cur = cur.language_model
            continue
        if hasattr(cur, "model"):
            cur = cur.model
            continue
        if hasattr(cur, "base_model"):
            cur = cur.base_model
            continue
        break
    raise RuntimeError(f"Could not locate decoder layers on {type(model).__name__}")


def _make_orthogonal_proj(in_dim: int, out_dim: int, seed: int = 42) -> torch.Tensor:
    """Deterministic orthonormal projection (in_dim, out_dim) in float32."""
    gen = torch.Generator(device="cpu").manual_seed(seed)
    mat = torch.randn(out_dim, in_dim, generator=gen, dtype=torch.float32)
    q, _ = torch.linalg.qr(mat, mode="reduced")
    return q.T.contiguous()  # (in_dim, out_dim)


def _make_pca_proj(
    in_dim: int,
    out_dim: int,
    calib_dir: str | Path,
    layer_indices: list[int],
    seed: int = 42,
) -> tuple[torch.Tensor, str]:
    """Build orthonormal projection aligned to top PCA/SVD subspace of F0 activations."""
    p = Path(calib_dir)
    if not p.exists():
        return _make_orthogonal_proj(in_dim, out_dim, seed=seed), "qr_fallback_no_dir"
    files = sorted(p.glob("*.npz"))[-24:]
    rows = []
    for fp in files:
        try:
            with np.load(fp) as z:
                vecs = z.get("vectors")
                if vecs is None or vecs.ndim != 2 or vecs.shape[1] != out_dim:
                    continue
                for li in layer_indices:
                    if 0 <= li < vecs.shape[0]:
                        rows.append(vecs[li].astype(np.float32))
        except Exception:  # noqa: BLE001, S112
            continue
    if len(rows) < 4:
        return _make_orthogonal_proj(in_dim, out_dim, seed=seed), f"qr_fallback_few_rows({len(rows)})"

    x = torch.from_numpy(np.stack(rows, axis=0))  # (N, out_dim)
    x = x - x.mean(dim=0, keepdim=True)
    _, _, vt = torch.linalg.svd(x, full_matrices=False)  # vt: (rank, out_dim)
    k = min(in_dim, vt.shape[0])
    basis = vt[:k].T  # (out_dim, k)
    if k < in_dim:
        # Complete remaining directions orthogonally against the PCA basis
        gen = torch.Generator(device="cpu").manual_seed(seed)
        extra = torch.randn(out_dim, in_dim - k, generator=gen, dtype=torch.float32)
        extra = extra - basis @ (basis.T @ extra)
        q_ext, _ = torch.linalg.qr(extra, mode="reduced")
        basis = torch.cat([basis, q_ext], dim=1)
    q_full, _ = torch.linalg.qr(basis, mode="reduced")
    return q_full.T.contiguous(), f"pca_svd(n={len(rows)},k={k})"


def evaluate_endogenous_feedback(
    act: dict[str, Any],
    baseline: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Classify whether current neural telemetry indicates ajuda, neutro, or atrapalha."""
    motor = act.get("motor_layer") or {}
    mps = act.get("mps_layer") or {}
    attn_ent = float(act.get("attention_entropy_last") or 0.0)
    chi_eff = float(mps.get("chi_eff_mean") or 1.0)
    pr_traj = float(mps.get("pr_traj") or 1.0)
    drift = float(mps.get("contract_drift") or 0.0)
    uniq = float(motor.get("unique_ratio") or 1.0)
    degen = bool(motor.get("degenerate_flag", False))

    if degen:
        return {
            "verdict": "atrapalha",
            "resonance_score": -1.0,
            "reason": "degenerate_flag",
            "delta_attn_entropy": 0.0,
            "delta_chi_eff": 0.0,
            "delta_contract_drift": 0.0,
        }

    if not baseline:
        score = round((uniq - 0.5) * 1.5 + math.log(max(chi_eff, 1.0)) * 0.2 - drift * 0.4, 4)
        verdict = "ajuda" if score > 0.25 else ("atrapalha" if score < -0.25 else "neutro")
        return {
            "verdict": verdict,
            "resonance_score": score,
            "reason": "absolute_baseline_missing",
            "delta_attn_entropy": 0.0,
            "delta_chi_eff": 0.0,
            "delta_contract_drift": 0.0,
        }

    b_mps = baseline.get("mps_layer") or {}
    b_motor = baseline.get("motor_layer") or {}
    d_ent = attn_ent - float(baseline.get("attention_entropy_last") or attn_ent)
    d_chi = chi_eff - float(b_mps.get("chi_eff_mean") or chi_eff)
    d_drift = drift - float(b_mps.get("contract_drift") or drift)
    d_uniq = uniq - float(b_motor.get("unique_ratio") or uniq)
    d_pr = pr_traj - float(b_mps.get("pr_traj") or pr_traj)

    if d_uniq < -0.18:
        return {
            "verdict": "atrapalha",
            "resonance_score": round(d_uniq * 2.0, 4),
            "reason": "relative_lexical_collapse",
            "delta_attn_entropy": round(d_ent, 4),
            "delta_chi_eff": round(d_chi, 4),
            "delta_pr_traj": round(d_pr, 4),
            "delta_contract_drift": round(d_drift, 4),
            "delta_unique_ratio": round(d_uniq, 4),
        }

    # Reward trajectory richness (PR_traj, chi_eff, unique_ratio) & penalize drift/diffusion spikes
    score = round(d_uniq * 2.0 + d_chi * 0.15 + d_pr * 0.05 - max(0.0, d_ent - 0.15) * 0.6 - d_drift * 0.8, 4)
    if score >= 0.08:
        verdict = "ajuda"
    elif score <= -0.08:
        verdict = "atrapalha"
    else:
        verdict = "neutro"

    return {
        "verdict": verdict,
        "resonance_score": score,
        "delta_attn_entropy": round(d_ent, 4),
        "delta_chi_eff": round(d_chi, 4),
        "delta_pr_traj": round(d_pr, 4),
        "delta_contract_drift": round(d_drift, 4),
        "delta_unique_ratio": round(d_uniq, 4),
    }


@dataclass
class ContinuousFrequencyInjector:
    """Manages forward hooks that inject continuous acoustic spectral states into decoder layers."""

    active: bool = False
    regime: str = "F0"  # F0 (silence), F1 (real music), F2 (phase-shuffled), F3 (endogenous feedback)
    alpha: float = 0.0
    base_alpha: float = 0.0
    target_layers: list[int] = field(default_factory=list)
    n_layers: int = 42
    phase_delay_T: float = 2.4
    art_vigilance_rho: float = 0.45
    art_vigilance_flag: bool = False
    proj_mode: str = "pca"
    proj_info: str = "uninitialized"
    calib_dir: str = "/content/omni_worker/data/monitor/activation_vectors"
    stream: SpectralStream | None = None
    frame_idx: int = 0
    step_stride: int = 4
    seed: int = 42
    baseline_act: dict[str, Any] | None = None
    baselines_by_task: dict[str, dict[str, Any]] = field(default_factory=dict)
    last_feedback: dict[str, Any] = field(default_factory=dict)
    realtime: bool = False
    _start_wall_ts: float = 0.0
    _hooks: list[Any] = field(default_factory=list, repr=False)
    _proj_cache: dict[tuple[int, str, str], torch.Tensor] = field(default_factory=dict, repr=False)

    def stop(self) -> None:
        for h in self._hooks:
            try:
                h.remove()
            except Exception:  # noqa: BLE001, S110
                pass
        self._hooks.clear()
        self.active = False
        self.regime = "F0"
        self.alpha = 0.0

    def configure_stream(
        self,
        n_layers: int,
        *,
        audio_path: str | Path | None = None,
        regime: str = "F1",
        alpha: float = 0.012,
        layer_indices: list[int] | None = None,
        step_stride: int = 4,
        seed: int = 42,
        proj_mode: str = "pca",
        calib_dir: str | None = None,
        phase_delay_T: float = 2.4,
        art_vigilance_rho: float = 0.45,
        allowed_music_root: str | Path | None = None,
        realtime: bool = False,
    ) -> dict[str, Any]:
        """Configure spectral stream and target layers without requiring a PyTorch model."""
        self.stop()
        reg = regime.upper()
        if reg not in ("F0", "F1", "F2", "F3"):
            raise ValueError(f"Unsupported regime '{regime}'. Expected F0|F1|F2|F3.")

        self.regime = reg
        self.base_alpha = float(max(0.0, min(alpha, 0.25)))
        self.alpha = 0.0 if reg == "F0" else self.base_alpha
        self.step_stride = max(1, int(step_stride))
        self.seed = int(seed)
        self.phase_delay_T = float(max(0.1, phase_delay_T))
        self.art_vigilance_rho = float(max(0.1, min(art_vigilance_rho, 0.95)))
        self.art_vigilance_flag = False
        self.proj_mode = proj_mode.lower()
        if calib_dir:
            self.calib_dir = calib_dir
        self.frame_idx = 0
        self.realtime = bool(realtime)
        self._start_wall_ts = time.monotonic()
        self._proj_cache.clear()

        if reg != "F0":
            if not audio_path:
                raise ValueError("audio_path is required for regimes F1, F2, and F3")
            self.stream = extract_spectral_stream(
                audio_path,
                phase_shuffle=(reg == "F2"),
                seed=self.seed,
                allowed_root=allowed_music_root,
            )
        else:
            self.stream = None

        self.n_layers = max(1, int(n_layers))
        if layer_indices:
            self.target_layers = [idx for idx in layer_indices if 0 <= idx < self.n_layers]
        else:
            # Mid-associative layers only (spares late executive/motor layer 31+)
            self.target_layers = sorted({self.n_layers // 4, (3 * self.n_layers) // 8, self.n_layers // 2})

        self.active = reg != "F0" and self.alpha > 0.0
        return self.state()

    def build_steering_matrix(self, hidden_dim: int) -> np.ndarray:
        """Build (n_layers, hidden_dim) float32 steering matrix for the current spectral frame."""
        mat = np.zeros((self.n_layers, hidden_dim), dtype=np.float32)
        if not self.active or self.stream is None or self.alpha <= 0.0:
            return mat
        proj = self._get_proj(hidden_dim, torch.device("cpu"), torch.float32).numpy()
        effective_T = self.phase_delay_T * (max(1, self.n_layers) / 42.0)
        n_frames = self.stream.features.shape[0]
        for layer_idx in self.target_layers:
            if 0 <= layer_idx < self.n_layers:
                idx = (self.frame_idx + round(layer_idx * effective_T)) % n_frames
                delta_dir = self.stream.features[idx] @ proj
                norm = float(np.linalg.norm(delta_dir))
                if norm > 1e-8:
                    delta_dir = delta_dir / norm
                mat[layer_idx] = delta_dir.astype(np.float32)
        return mat

    def configure(
        self,
        model: Any,
        *,
        audio_path: str | Path | None = None,
        regime: str = "F1",
        alpha: float = 0.012,
        layer_indices: list[int] | None = None,
        step_stride: int = 4,
        seed: int = 42,
        proj_mode: str = "pca",
        calib_dir: str | None = None,
        phase_delay_T: float = 2.4,
        art_vigilance_rho: float = 0.45,
        allowed_music_root: str | Path | None = None,
    ) -> dict[str, Any]:
        self.stop()
        reg = regime.upper()
        if reg not in ("F0", "F1", "F2", "F3"):
            raise ValueError(f"Unsupported regime '{regime}'. Expected F0|F1|F2|F3.")

        self.regime = reg
        self.base_alpha = float(max(0.0, min(alpha, 0.25)))
        self.alpha = 0.0 if reg == "F0" else self.base_alpha
        self.step_stride = max(1, int(step_stride))
        self.seed = int(seed)
        self.phase_delay_T = float(max(0.1, phase_delay_T))
        self.art_vigilance_rho = float(max(0.1, min(art_vigilance_rho, 0.95)))
        self.art_vigilance_flag = False
        self.proj_mode = proj_mode.lower()
        if calib_dir:
            self.calib_dir = calib_dir
        self.frame_idx = 0
        self._proj_cache.clear()

        if reg != "F0":
            if not audio_path:
                raise ValueError("audio_path is required for regimes F1, F2, and F3")
            self.stream = extract_spectral_stream(
                audio_path,
                phase_shuffle=(reg == "F2"),
                seed=self.seed,
                allowed_root=allowed_music_root,
            )
        else:
            self.stream = None

        layers = _find_decoder_layers(model)
        n_layers = len(layers)
        self.n_layers = n_layers
        if layer_indices:
            self.target_layers = [idx for idx in layer_indices if 0 <= idx < n_layers]
        else:
            # Mid-associative layers only (spares late executive/motor layer 31+)
            self.target_layers = sorted({n_layers // 4, (3 * n_layers) // 8, n_layers // 2})

        if reg != "F0" and self.alpha > 0.0:
            for idx in self.target_layers:
                handle = layers[idx].register_forward_hook(self._make_hook(idx))
                self._hooks.append(handle)
            self.active = True
        else:
            self.active = False

        return self.state()

    def _get_proj(self, hidden_dim: int, device: torch.device, dtype: torch.dtype) -> torch.Tensor:
        key = (hidden_dim, f"{device}:{dtype}", self.proj_mode)
        if key not in self._proj_cache:
            assert self.stream is not None
            if self.proj_mode == "pca":
                proj, info = _make_pca_proj(
                    self.stream.n_mels, hidden_dim, self.calib_dir, self.target_layers, seed=self.seed
                )
            else:
                proj = _make_orthogonal_proj(self.stream.n_mels, hidden_dim, seed=self.seed)
                info = "qr_random"
            self.proj_info = info
            self._proj_cache[key] = proj.to(device=device, dtype=dtype)
        return self._proj_cache[key]

    def _make_hook(self, layer_idx: int):
        def _hook(_module: Any, _inputs: Any, output: Any) -> Any:
            if not self.active or self.stream is None or self.alpha <= 0.0:
                return output
            tensor = output[0] if isinstance(output, tuple) else output
            if not isinstance(tensor, torch.Tensor) or tensor.ndim < 2:
                return output

            effective_T = self.phase_delay_T * (max(1, self.n_layers) / 42.0)
            idx = (self.frame_idx + round(layer_idx * effective_T)) % self.stream.features.shape[0]
            spec_vec = torch.from_numpy(self.stream.features[idx]).to(device=tensor.device, dtype=tensor.dtype)
            proj = self._get_proj(tensor.shape[-1], tensor.device, tensor.dtype)
            delta_dir = spec_vec @ proj  # (hidden_dim,)

            # Scale perturbation proportionally to the last-token hidden norm (bounded, norm-preserving)
            with torch.no_grad():
                last_norm = tensor[:, -1:, :].float().norm(dim=-1, keepdim=True).clamp_min(1e-4)
                pert = (self.alpha * last_norm.to(tensor.dtype)) * delta_dir.view(1, 1, -1)
                new_tensor = tensor.clone()
                new_tensor[:, -1:, :] = tensor[:, -1:, :] + pert

            if isinstance(output, tuple):
                return (new_tensor,) + output[1:]
            return new_tensor

        return _hook

    def advance_frame(self) -> None:
        if self.active and self.stream is not None:
            n_frames = self.stream.features.shape[0]
            if self.realtime and self.stream.duration_sec > 0.0:
                elapsed = max(0.0, time.monotonic() - self._start_wall_ts)
                self.frame_idx = int((elapsed / self.stream.duration_sec) * n_frames) % n_frames
            else:
                self.frame_idx = (self.frame_idx + self.step_stride) % n_frames

    def _art_vigilance(self, act: dict[str, Any], ref: dict[str, Any] | None = None) -> bool:
        """Grossberg ART vigilance gate: flag lexical collapse or severe relative drop."""
        motor = act.get("motor_layer") or {}
        if bool(motor.get("degenerate_flag", False)):
            return True
        uniq = float(motor.get("unique_ratio") or 1.0)
        if ref:
            b_uniq = float((ref.get("motor_layer") or {}).get("unique_ratio") or uniq)
            # Trigger vigilance if unique_ratio drops more than 25% relative to task F0 baseline
            return uniq < (b_uniq * (1.0 - (1.0 - self.art_vigilance_rho) * 0.45))
        return uniq < self.art_vigilance_rho

    def update_from_activation(self, act: dict[str, Any]) -> dict[str, Any]:
        """Record endogenous feedback per task; in F3 mode, adapt alpha based on telemetry_state."""
        task_key = str(act.get("task") or "default")
        if self.regime == "F0":
            self.baselines_by_task[task_key] = act
            if self.baseline_act is None:
                self.baseline_act = act
        ref = self.baselines_by_task.get(task_key) or self.baseline_act
        fb = evaluate_endogenous_feedback(act, ref)
        self.art_vigilance_flag = self._art_vigilance(act, ref)
        fb["art_vigilance_flag"] = self.art_vigilance_flag
        self.last_feedback = fb
        if self.regime == "F3" and self.active:
            if self.art_vigilance_flag or fb["verdict"] == "atrapalha":
                self.alpha = round(max(0.003, self.alpha * 0.65), 5)
            elif fb["verdict"] == "ajuda":
                self.alpha = round(min(0.025, max(self.alpha * 1.1, self.base_alpha)), 5)
        return fb

    def state(self) -> dict[str, Any]:
        s = self.stream
        idx = self.frame_idx % s.features.shape[0] if s is not None else 0
        return {
            "active": self.active,
            "regime": self.regime,
            "alpha": self.alpha,
            "base_alpha": self.base_alpha,
            "target_layers": self.target_layers,
            "phase_delay_T": self.phase_delay_T,
            "art_vigilance_rho": self.art_vigilance_rho,
            "art_vigilance_flag": self.art_vigilance_flag,
            "proj_mode": self.proj_mode,
            "proj_info": self.proj_info,
            "track_name": s.track_name if s is not None else None,
            "duration_sec": s.duration_sec if s is not None else 0.0,
            "frame_idx": idx,
            "n_frames": int(s.features.shape[0]) if s is not None else 0,
            "centroid_hz": round(float(s.centroid_hz[idx]), 2) if s is not None else 0.0,
            "kuramoto_r_music": round(float(s.kuramoto_r[idx]), 4) if s is not None else 0.0,
            "beta_1f": float(s.beta_1f) if s is not None else 0.0,
            "rms": round(float(s.rms[idx]), 5) if s is not None else 0.0,
            "last_feedback": self.last_feedback,
        }
