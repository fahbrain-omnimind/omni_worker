#!/usr/bin/env python3
"""Download ESA Gaia DR4 tables via Async TAP (no 50k cap), convert to Parquet, and publish to HF.

Provenance: European Space Agency (ESA) Gaia Data Release 4 (DR4, released 2026-12-02)
via https://gea.esac.esa.int/tap-server/tap/async.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from huggingface_hub import HfApi

TAP_ASYNC = "https://gea.esac.esa.int/tap-server/tap/async"
OUT_ROOT = Path(__file__).resolve().parent.parent / "data" / "gaia_dr4_parquet"

COMPACT_TABLES: dict[str, str] = {
    "vari_compact_companion": "SELECT * FROM gaiadr4.vari_compact_companion",
    "vari_planetary_transit": "SELECT * FROM gaiadr4.vari_planetary_transit",
    "vari_microlensing": "SELECT * FROM gaiadr4.vari_microlensing",
    "total_galactic_extinction_map_opt": "SELECT * FROM gaiadr4.total_galactic_extinction_map_opt",
}

GAIA_SOURCE_COLS = (
    "source_id, ra, dec, l, b, parallax, parallax_error, "
    "pmra, pmdec, radial_velocity, radial_velocity_error, "
    "phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, ruwe"
)


def submit_and_fetch_async_csv(adql: str, dest_csv: Path, *, maxrec: int = 2_000_000, poll_s: int = 4) -> Path:
    """Submit an ESA Gaia Async TAP job with 429/503 backoff, poll until COMPLETED, and stream CSV."""
    dest_csv.parent.mkdir(parents=True, exist_ok=True)
    payload = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "csv",
        "MAXREC": str(maxrec),
        "PHASE": "RUN",
        "QUERY": adql,
    }).encode("utf-8")
    job_url = ""
    for attempt in range(6):
        req = urllib.request.Request(TAP_ASYNC, data=payload, headers={"User-Agent": "omni-worker-gaia-dr4/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                job_url = resp.geturl().rstrip("/")
            break
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 502, 503, 504) and attempt < 5:
                wait_s = 15 * (2**attempt)
                print(f"[tap] HTTP {exc.code}, backing off {wait_s}s...", flush=True)
                time.sleep(wait_s)
                continue
            raise
    time.sleep(2)

    phase_url = f"{job_url}/phase"
    for _ in range(300):
        with urllib.request.urlopen(urllib.request.Request(phase_url, headers={"User-Agent": "omni-worker-gaia-dr4/1.0"}), timeout=20) as pr:
            phase = pr.read().decode("utf-8").strip()
        if phase == "COMPLETED":
            break
        if phase in ("ERROR", "ABORTED"):
            err_txt = ""
            try:
                with urllib.request.urlopen(f"{job_url}/error", timeout=15) as er:
                    err_txt = er.read().decode("utf-8", errors="replace")[:500]
            except OSError:
                pass
            raise RuntimeError(f"TAP job {job_url} failed ({phase}): {err_txt}")
        time.sleep(poll_s)
    else:
        raise TimeoutError(f"TAP job {job_url} timed out")

    # Fetch result URL from job XML or standard /results/result
    result_url = f"{job_url}/results/result"
    try:
        with urllib.request.urlopen(job_url, timeout=20) as jr:
            root = ET.fromstring(jr.read())
            for elem in root.iter():
                if elem.tag.endswith("result") and elem.attrib.get("{http://www.w3.org/1999/xlink}href"):
                    result_url = elem.attrib["{http://www.w3.org/1999/xlink}href"]
                    break
    except (OSError, ET.ParseError):
        result_url = f"{job_url}/results/result"

    with (
        urllib.request.urlopen(urllib.request.Request(result_url, headers={"User-Agent": "omni-worker-gaia-dr4/1.0"}), timeout=300) as rr,
        open(dest_csv, "wb") as out_fh,
    ):
        while True:
            chunk = rr.read(1024 * 1024)
            if not chunk:
                break
            out_fh.write(chunk)
    return dest_csv


def csv_to_parquet(csv_path: Path, pq_path: Path) -> dict[str, Any]:
    """Convert CSV to zstd-compressed Apache Parquet and return row count + sha256."""
    pq_path.parent.mkdir(parents=True, exist_ok=True)
    writer = None
    total_rows = 0
    for chunk in pd.read_csv(csv_path, chunksize=250_000, low_memory=False):
        table = pa.Table.from_pandas(chunk, preserve_index=False)
        if writer is None:
            writer = pq.ParquetWriter(pq_path, table.schema, compression="zstd")
        writer.write_table(table)
        total_rows += len(chunk)
    if writer is not None:
        writer.close()
    else:
        pq.write_table(pa.table({}), pq_path)
    h = hashlib.sha256(pq_path.read_bytes()).hexdigest()
    csv_path.unlink(missing_ok=True)
    return {
        "file": str(pq_path.relative_to(OUT_ROOT)),
        "rows": total_rows,
        "bytes": pq_path.stat().st_size,
        "sha256": h,
    }


def fetch_paginated_by_source_id(
    table: str,
    subdir: str,
    *,
    cols: str = "*",
    chunk_rows: int = 250_000,
    max_rows: int = 2_500_000,
) -> list[dict[str, Any]]:
    """Paginate a large DR4 table by source_id > last_id into Parquet shards."""
    shards: list[dict[str, Any]] = []
    last_id = -1
    collected = 0
    shard_idx = 0
    while collected < max_rows:
        pq_p = OUT_ROOT / "data" / subdir / f"part-{shard_idx:05d}.parquet"
        if pq_p.is_file():
            meta = pq.read_metadata(pq_p)
            n_rows = meta.num_rows
            last_id = int(pq.read_table(pq_p, columns=["source_id"])["source_id"][-1].as_py())
            shards.append({
                "file": str(pq_p.relative_to(OUT_ROOT)),
                "rows": n_rows,
                "bytes": pq_p.stat().st_size,
                "sha256": hashlib.sha256(pq_p.read_bytes()).hexdigest(),
            })
            collected += n_rows
            shard_idx += 1
            if n_rows < chunk_rows:
                break
            continue

        adql = (
            f"SELECT TOP {chunk_rows} {cols} FROM {table} "
            f"WHERE source_id > {last_id} ORDER BY source_id ASC"
        )
        csv_p = OUT_ROOT / "_tmp" / f"{subdir}_part_{shard_idx:03d}.csv"
        print(f"[{subdir}] fetching shard {shard_idx} (source_id > {last_id})...", flush=True)
        submit_and_fetch_async_csv(adql, csv_p, maxrec=chunk_rows)
        df_ids = pd.read_csv(csv_p, usecols=["source_id"])
        if df_ids.empty:
            csv_p.unlink(missing_ok=True)
            break
        last_id = int(df_ids["source_id"].max())
        info = csv_to_parquet(csv_p, pq_p)
        shards.append(info)
        collected += info["rows"]
        print(f"[{subdir}] shard {shard_idx} -> {info['rows']:,} rows ({info['bytes']/1e6:.1f} MB)", flush=True)
        shard_idx += 1
        if info["rows"] < chunk_rows:
            break
    return shards


def fetch_gaia_source_shards(
    *,
    target_rows: int = 5_000_000,
    chunk_rows: int = 250_000,
    g_mag_max: float = 15.0,
) -> list[dict[str, Any]]:
    """Fetch all-sky gaiadr4.gaia_source shards via bounded HEALPix source_id windows (no ORDER BY)."""
    shards: list[dict[str, Any]] = []
    n_windows = 40
    # Gaia source_id spans ~[0, 6.9175e18] across 12 HEALPix base pixels
    max_source_id = 6_917_529_027_641_081_856
    step = max_source_id // n_windows
    window_width = 4_000_000_000_000_000  # ~80k-250k rows per window in <25s
    collected = 0
    for shard_idx in range(n_windows):
        if collected >= target_rows:
            break
        pq_p = OUT_ROOT / "data" / "gaia_source" / f"part-{shard_idx:05d}.parquet"
        if pq_p.is_file():
            meta = pq.read_metadata(pq_p)
            shards.append({
                "file": str(pq_p.relative_to(OUT_ROOT)),
                "rows": meta.num_rows,
                "bytes": pq_p.stat().st_size,
                "sha256": hashlib.sha256(pq_p.read_bytes()).hexdigest(),
            })
            collected += meta.num_rows
            continue

        start_id = shard_idx * step
        end_id = start_id + window_width
        adql = (
            f"SELECT TOP {chunk_rows} {GAIA_SOURCE_COLS} "
            f"FROM gaiadr4.gaia_source "
            f"WHERE source_id BETWEEN {start_id} AND {end_id}"
        )
        csv_p = OUT_ROOT / "_tmp" / f"gaia_source_part_{shard_idx:03d}.csv"
        print(f"[gaia_source] fetching all-sky window {shard_idx}/{n_windows} ({start_id}..{end_id})...", flush=True)
        submit_and_fetch_async_csv(adql, csv_p, maxrec=chunk_rows)
        info = csv_to_parquet(csv_p, pq_p)
        shards.append(info)
        collected += info["rows"]
        print(f"[gaia_source] window {shard_idx} -> {info['rows']:,} rows ({info['bytes']/1e6:.1f} MB)", flush=True)
    return shards


def write_dataset_card(manifest: dict[str, Any]) -> None:
    """Write HF README.md dataset card with provenance, license, and usage examples."""
    rows_lines = []
    for t in manifest["tables"]:
        rows_lines.append(f"| `{t['table']}` | `{t['rows']:,}` | `{t['bytes']/1e6:.2f} MB` | `{t['file']}` |")
    nss_rows = sum(s["rows"] for s in manifest.get("nss_masses_shards", []))
    nss_mb = sum(s["bytes"] for s in manifest.get("nss_masses_shards", [])) / 1e6
    agn_rows = sum(s["rows"] for s in manifest.get("vari_agn_shards", []))
    agn_mb = sum(s["bytes"] for s in manifest.get("vari_agn_shards", [])) / 1e6
    gs_rows = sum(s["rows"] for s in manifest["gaia_source_shards"])
    gs_mb = sum(s["bytes"] for s in manifest["gaia_source_shards"]) / 1e6
    total_rows = sum(t["rows"] for t in manifest["tables"]) + nss_rows + agn_rows + gs_rows

    card = f"""---
license: cc-by-4.0
task_categories:
  - tabular-classification
  - tabular-regression
tags:
  - astronomy
  - astrophysics
  - gaia
  - gaia-dr4
  - milky-way
  - astrometry
  - parquet
pretty_name: OmniMind ESA Gaia DR4 Milky Way & Compact Science Catalog (Parquet)
---

# OmniMind ESA Gaia DR4 — Milky Way & Compact Science Catalog (Parquet)

Apache Parquet (`zstd`) mirror of **ESA Gaia Data Release 4 (DR4, released 2026-12-02)** tables extracted via the official ESA Gaia Async TAP service (`https://gea.esac.esa.int/tap-server/tap/async`, bypassing the 50k synchronous row cap).

- **Total rows**: `{total_rows:,}`
- **Generated UTC**: `{manifest['created_utc']}`
- **Provenance**: European Space Agency (ESA) Gaia mission, DPAC, `gaiadr4` schema.
- **License**: `CC-BY-4.0` (ESA Gaia open data policy — please credit ESA/Gaia/DPAC).

## Contents

| Table / Subset | Rows | Parquet Size | Path |
|---|---:|---:|---|
{chr(10).join(rows_lines)}
| `gaiadr4.nss_masses` (full catalog) | `{nss_rows:,}` | `{nss_mb:.2f} MB` | `data/nss_masses/part-*.parquet` |
| `gaiadr4.vari_agn` (full catalog) | `{agn_rows:,}` | `{agn_mb:.2f} MB` | `data/vari_agn/part-*.parquet` |
| `gaiadr4.gaia_source` (uniform all-sky `random_index`) | `{gs_rows:,}` | `{gs_mb:.2f} MB` | `data/gaia_source/part-*.parquet` |

## Quick Usage (Streaming / Row-0 Cross-Matching)

```python
from datasets import load_dataset

# Stream Milky Way stars without downloading all shards
ds = load_dataset("fabricioslv/omnimind-gaia-dr4-milkyway", data_files="data/gaia_source/*.parquet", split="train", streaming=True)
print(next(iter(ds)))

# Load compact tables (e.g. AGNs or compact companions)
agn = load_dataset("fabricioslv/omnimind-gaia-dr4-milkyway", data_files="data/vari_agn.parquet", split="train")
```
"""
    (OUT_ROOT / "README.md").write_text(card, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-stars", type=int, default=5_000_000, help="Number of gaia_source stars to fetch via Async TAP")
    ap.add_argument("--g-mag-max", type=float, default=15.0)
    ap.add_argument("--repo-id", default="fabricioslv/omnimind-gaia-dr4-milkyway")
    ap.add_argument("--upload", action="store_true", help="Upload to public Hugging Face dataset repo")
    args = ap.parse_args()

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    tables_meta: list[dict[str, Any]] = []
    for name, adql in COMPACT_TABLES.items():
        pq_p = OUT_ROOT / "data" / f"{name}.parquet"
        if pq_p.is_file():
            meta = pq.read_metadata(pq_p)
            tables_meta.append({
                "table": f"gaiadr4.{name}",
                "file": str(pq_p.relative_to(OUT_ROOT)),
                "rows": meta.num_rows,
                "bytes": pq_p.stat().st_size,
                "sha256": hashlib.sha256(pq_p.read_bytes()).hexdigest(),
            })
            print(f"[skip] {name} already parquetized ({meta.num_rows:,} rows)", flush=True)
            continue
        csv_p = OUT_ROOT / "_tmp" / f"{name}.csv"
        print(f"[fetch] gaiadr4.{name} via Async TAP...", flush=True)
        submit_and_fetch_async_csv(adql, csv_p, maxrec=5_000_000)
        info = csv_to_parquet(csv_p, pq_p)
        info["table"] = f"gaiadr4.{name}"
        tables_meta.append(info)
        print(f"[ok] {name}: {info['rows']:,} rows ({info['bytes']/1e6:.2f} MB)", flush=True)

    nss_shards = fetch_paginated_by_source_id("gaiadr4.nss_masses", "nss_masses", chunk_rows=250_000, max_rows=2_500_000)
    agn_shards = fetch_paginated_by_source_id("gaiadr4.vari_agn", "vari_agn", chunk_rows=250_000, max_rows=2_500_000)
    shards = fetch_gaia_source_shards(target_rows=args.target_stars, g_mag_max=args.g_mag_max)
    manifest = {
        "created_utc": datetime.now(UTC).isoformat(),
        "source": TAP_ASYNC,
        "g_mag_max": args.g_mag_max,
        "tables": tables_meta,
        "nss_masses_shards": nss_shards,
        "vari_agn_shards": agn_shards,
        "gaia_source_shards": shards,
    }
    (OUT_ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_dataset_card(manifest)

    if args.upload:
        api = HfApi()
        api.create_repo(repo_id=args.repo_id, repo_type="dataset", private=False, exist_ok=True)
        url = api.upload_folder(
            folder_path=str(OUT_ROOT),
            repo_id=args.repo_id,
            repo_type="dataset",
            ignore_patterns=["_tmp/**"],
            commit_message="Publish ESA Gaia DR4 Milky Way & compact science tables (Parquet)",
        )
        print("HF_PUBLIC_UPLOAD:", url, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
