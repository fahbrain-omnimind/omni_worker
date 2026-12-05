#!/usr/bin/env python3
"""True constant-memory streaming extractor for Zenodo 24717690 (2024-04-08 Total Solar Eclipse ESID#895).

Each daily AudioMoth ZIP contains multi-gigabyte continuous WAV recordings (hours long).
Instead of loading a 4-6 GB WAV into RAM, this script opens each member via
`zipfile.ZipFile.open()` + `wave.open()` and reads 60-second windows (~20 MB RAM max),
emitting a minute-by-minute physical acoustic timeseries Parquet (~4,000+ rows across
2024-04-06, 2024-04-07, and 2024-04-08), deleting each ZIP right after processing, and
uploading to `fabricioslv/omnimind-cosmophysics-audio-parquets` on Hugging Face.
"""

from __future__ import annotations

import json
import re
import time
import urllib.request
import wave
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from huggingface_hub import HfApi

ROOT = Path("/content/omni_worker")
WORK_DIR = ROOT / "data" / "cosmo_audio_esid895_tmp"
OUT_DIR = ROOT / "data" / "cosmo_audio_esid895_parquet"
RECORD_ID = "24717690"
HF_REPO = "fabricioslv/omnimind-cosmophysics-audio-parquets"
TS_RE = re.compile(r"(2024\d{4})[_T-](\d{6})")
WINDOW_SEC = 60


def _download_file(url: str, dst: Path, expected_size: int | None = None) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if expected_size and dst.is_file() and dst.stat().st_size == expected_size:
        print(f"[CACHE HIT] {dst.name} ({expected_size / (1024**2):.1f} MB)", flush=True)
        return
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "omni-worker/1.0"})
            with urllib.request.urlopen(req, timeout=120) as resp, dst.open("wb") as fout:
                while True:
                    chunk = resp.read(1024 * 1024)
                    if not chunk:
                        break
                    fout.write(chunk)
            return
        except (OSError, TimeoutError) as exc:
            wait = 5 * (attempt + 1)
            print(f"[WARN] download retry {attempt + 1} for {dst.name}: {exc} (sleep {wait}s)", flush=True)
            time.sleep(wait)
    raise RuntimeError(f"Failed to download {url}")


def _pcm_bytes_to_float(raw: bytes, sampwidth: int, nchannels: int) -> np.ndarray:
    if sampwidth == 2:
        arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sampwidth == 4:
        arr = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    elif sampwidth == 1:
        arr = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    elif sampwidth == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        signed = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int8).astype(np.int32) << 16))
        arr = signed.astype(np.float32) / 8388608.0
    else:
        return np.array([], dtype=np.float32)
    if nchannels > 1 and arr.size >= nchannels:
        arr = arr[: (arr.size // nchannels) * nchannels].reshape(-1, nchannels).mean(axis=1)
    return arr


def _window_features(
    x: np.ndarray,
    sr: int,
    zip_name: str,
    member_name: str,
    win_idx: int,
    rec_date: str,
    rec_time: str,
) -> dict[str, Any]:
    n = len(x)
    dur = float(n) / float(sr)
    rms = float(np.sqrt(np.mean(x * x)))
    peak = float(np.max(np.abs(x)))
    crest = peak / (rms + 1e-12)
    zcr = float(np.mean(np.abs(np.diff(np.signbit(x)))))

    # FFT on up to 10s sub-segment (fast + uniform frequency resolution, <5 MB RAM)
    seg = x[: min(n, sr * 10)]
    win = np.hanning(len(seg)).astype(np.float32)
    spec = np.abs(np.fft.rfft(seg * win)) ** 2
    freqs = np.fft.rfftfreq(len(seg), d=1.0 / sr)
    spec_sum = float(np.sum(spec)) + 1e-18
    p = spec / spec_sum

    centroid = float(np.sum(freqs * p))
    bw = float(np.sqrt(np.sum(((freqs - centroid) ** 2) * p)))
    cdf = np.cumsum(p)
    roll85_idx = int(np.searchsorted(cdf, 0.85))
    roll85 = float(freqs[min(roll85_idx, len(freqs) - 1)])
    flatness = float(np.exp(np.mean(np.log(spec + 1e-18))) / (np.mean(spec) + 1e-18))
    p_nz = p[p > 0]
    spec_ent = float(-np.sum(p_nz * np.log2(p_nz)) / max(1.0, np.log2(len(p))))

    band_low = float(np.sum(p[(freqs >= 20.0) & (freqs < 500.0)]))
    band_mid = float(np.sum(p[(freqs >= 500.0) & (freqs < 4000.0)]))
    band_high = float(np.sum(p[freqs >= 4000.0]))

    return {
        "site_id": "ESID_895",
        "zenodo_doi": "10.5281/zenodo.24717690",
        "zip_source": zip_name,
        "wav_member": Path(member_name).name,
        "rec_date": rec_date,
        "rec_time_start_utc": rec_time,
        "window_index": win_idx,
        "offset_sec": win_idx * WINDOW_SEC,
        "sample_rate_hz": int(sr),
        "duration_sec": round(dur, 4),
        "rms": rms,
        "peak": peak,
        "crest_factor": crest,
        "zcr": zcr,
        "spectral_centroid_hz": centroid,
        "spectral_bandwidth_hz": bw,
        "spectral_rolloff85_hz": roll85,
        "spectral_flatness": flatness,
        "spectral_entropy": spec_ent,
        "band_low_ratio": band_low,
        "band_mid_ratio": band_mid,
        "band_high_ratio": band_high,
    }


def _stream_wav_member(zf: zipfile.ZipFile, member: str, zip_name: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    m = TS_RE.search(member)
    rec_date = m.group(1) if m else ""
    rec_time = m.group(2) if m else ""
    try:
        with zf.open(member, "r") as zfp, wave.open(zfp, "rb") as wf:
            sr = wf.getframerate()
            sw = wf.getsampwidth()
            nch = wf.getnchannels()
            if sr <= 0 or sw not in (1, 2, 3, 4):
                return rows
            frames_per_win = sr * WINDOW_SEC
            win_idx = 0
            while True:
                raw = wf.readframes(frames_per_win)
                if not raw:
                    break
                x = _pcm_bytes_to_float(raw, sw, nch)
                if x.size < max(64, sr):
                    break
                rows.append(_window_features(x, sr, zip_name, member, win_idx, rec_date, rec_time))
                win_idx += 1
                if win_idx % 200 == 0:
                    print(f"    [{Path(member).name}] {win_idx} x {WINDOW_SEC}s windows streamed", flush=True)
    except (wave.Error, EOFError, OSError, ValueError) as exc:
        print(f"  [WARN] wave stream error on {member}: {exc}", flush=True)
    return rows


def main() -> None:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    url = f"https://zenodo.org/api/records/{RECORD_ID}"
    req = urllib.request.Request(url, headers={"User-Agent": "omni-worker/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        rec = json.loads(resp.read().decode("utf-8"))

    files = rec.get("files") or []
    all_rows: list[dict[str, Any]] = []
    skipped_empty = 0

    for f in files:
        key = str(f.get("key") or "")
        link = (f.get("links") or {}).get("self")
        if not link or not key.endswith(".csv"):
            continue
        pq_out = OUT_DIR / f"esid895_meta_{Path(key).stem}.parquet"
        if pq_out.is_file():
            continue
        dst = WORK_DIR / key
        _download_file(link, dst)
        try:
            df_csv = pd.read_csv(dst)
            df_csv.to_parquet(pq_out, index=False)
            print(f"[CSV->PARQUET] {pq_out.name} ({len(df_csv)} rows)", flush=True)
        except (ValueError, OSError, KeyError) as exc:
            print(f"[WARN] CSV parse skipped for {key}: {exc}", flush=True)
        dst.unlink(missing_ok=True)

    zip_files = [f for f in files if str(f.get("key", "")).endswith(".zip") and int(f.get("size", 0)) > 1000]
    zip_files.sort(key=lambda x: str(x.get("key", "")))
    for f in zip_files:
        key = str(f["key"])
        link = (f.get("links") or {}).get("self")
        size_b = int(f.get("size", 0))
        dst = WORK_DIR / key
        print(f"[ZIP DOWNLOAD] {key} ({size_b / (1024**2):.1f} MB)...", flush=True)
        _download_file(link, dst, expected_size=size_b)

        zip_windows = 0
        with zipfile.ZipFile(dst, "r") as zf:
            wav_members = [m for m in zf.namelist() if m.lower().endswith(".wav")]
            print(f"[ZIP STREAM] {key}: {len(wav_members)} WAV members (60s constant-RAM windows)", flush=True)
            for member in wav_members:
                if zf.getinfo(member).file_size < 128:
                    skipped_empty += 1
                    continue
                wrows = _stream_wav_member(zf, member, key)
                all_rows.extend(wrows)
                zip_windows += len(wrows)
        print(f"[ZIP DONE & CLEANUP] {key}: {zip_windows} windows -> deleting {dst.name}", flush=True)
        dst.unlink(missing_ok=True)

    df_audio = pd.DataFrame(all_rows)
    out_pq = OUT_DIR / "esid895_2024_eclipse_acoustic_timeseries.parquet"
    df_audio.to_parquet(out_pq, index=False)
    summary = {
        "site_id": "ESID_895",
        "zenodo_record": RECORD_ID,
        "doi": "10.5281/zenodo.24717690",
        "license": "cc-by-4.0",
        "window_sec": WINDOW_SEC,
        "n_windows": len(df_audio),
        "n_skipped_empty_or_corrupt": skipped_empty,
        "dates_counts": df_audio["rec_date"].value_counts().to_dict() if not df_audio.empty else {},
        "parquet_file": out_pq.name,
    }
    (OUT_DIR / "esid895_manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[PARQUET WRITTEN] {out_pq} ({len(df_audio)} x {WINDOW_SEC}s windows)", flush=True)

    api = HfApi()
    api.upload_folder(
        folder_path=str(OUT_DIR),
        path_in_repo="esid895_2024_eclipse",
        repo_id=HF_REPO,
        repo_type="dataset",
        commit_message="Add Zenodo 24717690 (ESID#895, CC-BY-4.0) 60s-window acoustic timeseries Parquet",
    )
    print(f"[HF UPLOAD OK] https://huggingface.co/datasets/{HF_REPO}/tree/main/esid895_2024_eclipse", flush=True)

    if WORK_DIR.exists():
        for p in WORK_DIR.glob("*"):
            p.unlink(missing_ok=True)
        WORK_DIR.rmdir()


if __name__ == "__main__":
    main()
