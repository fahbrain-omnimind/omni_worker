#!/usr/bin/env python3
"""Stream-extract Zenodo 24717690 (2024-04-08 Total Solar Eclipse ESID#895, CC-BY-4.0) to Parquet.

Disk-hygiene design:
  - Downloads 1 large .zip at a time, streams each WAV member directly from the ZipFile
    (zero full unzip to disk), computes physical acoustic descriptors (no relabeled faces),
    deletes the .zip immediately after extraction, and uploads the compact Parquet + metadata
    to `fabricioslv/omnimind-cosmophysics-audio-parquets` on Hugging Face.
"""

from __future__ import annotations

import io
import json
import re
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from huggingface_hub import HfApi
from scipy.io import wavfile

ROOT = Path("/content/omni_worker")
WORK_DIR = ROOT / "data" / "cosmo_audio_esid895_tmp"
OUT_DIR = ROOT / "data" / "cosmo_audio_esid895_parquet"
RECORD_ID = "24717690"
HF_REPO = "fabricioslv/omnimind-cosmophysics-audio-parquets"
TS_RE = re.compile(r"(2024\d{4})[_T-](\d{6})")


def _download_file(url: str, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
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


def _extract_wav_features(raw_bytes: bytes, member_name: str, zip_name: str) -> dict[str, Any] | None:
    if len(raw_bytes) < 128:
        return None
    try:
        sr, arr = wavfile.read(io.BytesIO(raw_bytes))
    except (ValueError, OSError, EOFError):
        return None
    if arr.size == 0 or sr <= 0:
        return None
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    x = arr.astype(np.float64)
    if np.issubdtype(arr.dtype, np.integer):
        max_v = float(np.iinfo(arr.dtype).max)
        if max_v > 0:
            x = x / max_v
    n = len(x)
    dur = float(n) / float(sr)
    rms = float(np.sqrt(np.mean(x * x)))
    peak = float(np.max(np.abs(x)))
    crest = peak / (rms + 1e-12)
    zcr = float(np.mean(np.abs(np.diff(np.signbit(x)))))

    # Cap FFT window to first 30s (or full clip if shorter) for fast uniform spectral estimate
    seg = x[: min(n, sr * 30)]
    win = np.hanning(len(seg))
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

    low_m = (freqs >= 20.0) & (freqs < 500.0)
    mid_m = (freqs >= 500.0) & (freqs < 4000.0)
    high_m = freqs >= 4000.0
    band_low = float(np.sum(p[low_m]))
    band_mid = float(np.sum(p[mid_m]))
    band_high = float(np.sum(p[high_m]))

    m = TS_RE.search(member_name)
    rec_date = m.group(1) if m else ""
    rec_time = m.group(2) if m else ""

    return {
        "site_id": "ESID_895",
        "zenodo_doi": "10.5281/zenodo.24717690",
        "zip_source": zip_name,
        "wav_member": Path(member_name).name,
        "rec_date": rec_date,
        "rec_time_utc": rec_time,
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

    # 1. Download small CSV metadata files and convert to Parquet
    for f in files:
        key = str(f.get("key") or "")
        link = (f.get("links") or {}).get("self")
        if not link:
            continue
        if key.endswith(".csv"):
            dst = WORK_DIR / key
            _download_file(link, dst)
            try:
                df_csv = pd.read_csv(dst)
                pq_out = OUT_DIR / f"esid895_meta_{Path(key).stem}.parquet"
                df_csv.to_parquet(pq_out, index=False)
                print(f"[CSV->PARQUET] {pq_out.name} ({len(df_csv)} rows)", flush=True)
            except (ValueError, OSError, KeyError) as exc:
                print(f"[WARN] CSV parse skipped for {key}: {exc}", flush=True)
            dst.unlink(missing_ok=True)

    # 2. Stream-process each large audio ZIP one by one, then delete ZIP immediately
    zip_files = [f for f in files if str(f.get("key", "")).endswith(".zip") and int(f.get("size", 0)) > 1000]
    zip_files.sort(key=lambda x: str(x.get("key", "")))
    for f in zip_files:
        key = str(f["key"])
        link = (f.get("links") or {}).get("self")
        size_mb = int(f.get("size", 0)) / (1024**2)
        dst = WORK_DIR / key
        print(f"[ZIP DOWNLOAD] {key} ({size_mb:.1f} MB)...", flush=True)
        _download_file(link, dst)

        zip_ok = 0
        with zipfile.ZipFile(dst, "r") as zf:
            wav_members = [m for m in zf.namelist() if m.lower().endswith(".wav")]
            print(f"[ZIP STREAM] {key}: {len(wav_members)} WAV members", flush=True)
            for idx, member in enumerate(wav_members):
                info = zf.getinfo(member)
                if info.file_size < 128:
                    skipped_empty += 1
                    continue
                raw = zf.read(member)
                feat = _extract_wav_features(raw, member, key)
                if feat is not None:
                    all_rows.append(feat)
                    zip_ok += 1
                else:
                    skipped_empty += 1
                if (idx + 1) % 250 == 0:
                    print(f"  [{key}] {idx + 1}/{len(wav_members)} processed ({zip_ok} valid)", flush=True)
        print(f"[ZIP DONE & CLEANUP] {key}: {zip_ok} valid WAVs -> deleting {dst.name}", flush=True)
        dst.unlink(missing_ok=True)

    df_audio = pd.DataFrame(all_rows)
    out_pq = OUT_DIR / "esid895_2024_eclipse_acoustic_timeseries.parquet"
    df_audio.to_parquet(out_pq, index=False)
    summary = {
        "site_id": "ESID_895",
        "zenodo_record": RECORD_ID,
        "doi": "10.5281/zenodo.24717690",
        "license": "cc-by-4.0",
        "n_valid_wavs": len(df_audio),
        "n_skipped_empty_or_corrupt": skipped_empty,
        "dates_counts": df_audio["rec_date"].value_counts().to_dict() if not df_audio.empty else {},
        "parquet_file": out_pq.name,
    }
    (OUT_DIR / "esid895_manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[PARQUET WRITTEN] {out_pq} ({len(df_audio)} rows, {skipped_empty} empty/corrupt skipped)", flush=True)

    # 3. Upload compact Parquet outputs to public HF dataset
    api = HfApi()
    api.upload_folder(
        folder_path=str(OUT_DIR),
        path_in_repo="esid895_2024_eclipse",
        repo_id=HF_REPO,
        repo_type="dataset",
        commit_message="Add Zenodo 24717690 (2024-04-08 Total Solar Eclipse ESID#895, CC-BY-4.0) acoustic timeseries Parquet",
    )
    print(f"[HF UPLOAD OK] https://huggingface.co/datasets/{HF_REPO}/tree/main/esid895_2024_eclipse", flush=True)

    # Clean up temporary working dir
    if WORK_DIR.exists():
        for p in WORK_DIR.glob("*"):
            p.unlink(missing_ok=True)
        WORK_DIR.rmdir()


if __name__ == "__main__":
    main()
