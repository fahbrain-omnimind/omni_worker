"""Real-data cosmophysical & orbital ingestion (NASA SkyView, JPL Horizons, DONKI/NOAA, HF, omnimind-sismico).

Strictly follows AGENTS.md Regra Zero & Regra de Integridade: no simulated or fabricated data.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from huggingface_hub import HfApi, hf_hub_download

DEFAULT_CACHE_DIR = Path("/content/omni_worker/data/cosmo_cache")
SISMICO_LOCAL_DATA = Path("/content/omni_worker/staging/omnimind-sismico/data")
SISMICO_REMOTE_DATA_URL = "https://fahbrain-omnimind.github.io/omnimind-sismico/data"

# Real published J2000 coordinates (ICRS) for well-known quasars / AGNs.
QUASAR_CATALOG: dict[str, dict[str, Any]] = {
    "3C 273": {"ra": 187.2779, "dec": 2.0524, "z": 0.1583, "type": "Quasar (FSRQ)"},
    "TON 618": {"ra": 187.1042, "dec": 31.4792, "z": 2.219, "type": "Hyperluminous Quasar"},
    "NGC 4151": {"ra": 182.6357, "dec": 39.4057, "z": 0.0033, "type": "Seyfert 1 AGN"},
    "3C 48": {"ra": 24.4221, "dec": 33.1598, "z": 0.367, "type": "Quasar (CSS)"},
    "PKS 2155-304": {"ra": 329.7169, "dec": -30.2256, "z": 0.116, "type": "BL Lac Blazar"},
    "M87": {"ra": 187.7059, "dec": 12.3911, "z": 0.0043, "type": "Radio Galaxy / AGN Jet"},
}


def _http_get_bytes(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "omni-worker-cosmophysics/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _write_meta(target_path: Path, meta: dict[str, Any]) -> Path:
    meta_path = target_path.with_suffix(target_path.suffix + ".meta.json")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta_path


def fetch_skyview_quasar_image(
    target: str,
    *,
    ra: float | None = None,
    dec: float | None = None,
    survey: str = "SDSS DR18",
    size_deg: float = 0.04,
    pixels: int = 384,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Download a real astronomical cutout JPEG from SDSS DR18 SkyServer (or Legacy Survey DR10 fallback)."""
    dest_dir = (out_dir or DEFAULT_CACHE_DIR / "quasars").resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    cat_info = QUASAR_CATALOG.get(target)
    if ra is None or dec is None:
        if cat_info is None:
            raise ValueError(f"Unknown target '{target}' and no (ra, dec) provided.")
        ra = float(cat_info["ra"])
        dec = float(cat_info["dec"])

    scale_arcsec = max(0.1, (float(size_deg) * 3600.0) / max(64, int(pixels)))
    sdss_url = "https://skyserver.sdss.org/dr18/SkyServerWS/ImgCutout/getjpeg?" + urllib.parse.urlencode(
        {"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "scale": f"{scale_arcsec:.4f}", "width": str(int(pixels)), "height": str(int(pixels))}
    )
    ls_url = "https://www.legacysurvey.org/viewer/jpeg-cutout?" + urllib.parse.urlencode(
        {"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "layer": "ls-dr10", "pixscale": f"{scale_arcsec:.4f}", "size": str(int(pixels))}
    )

    used_source = "SDSS DR18 SkyServer"
    used_url = sdss_url
    raw = b""
    try:
        raw = _http_get_bytes(sdss_url, timeout=45)
    except (urllib.error.URLError, OSError):
        raw = b""
    if not raw.startswith(b"\xff\xd8\xff"):
        used_source = "DESI Legacy Survey DR10"
        used_url = ls_url
        raw = _http_get_bytes(ls_url, timeout=45)
    if not raw.startswith(b"\xff\xd8\xff"):
        raise RuntimeError(f"Astronomical cutout service did not return a JPEG image (got {len(raw)} bytes).")

    safe_name = "".join(c if c.isalnum() else "_" for c in f"{target}_{survey}")
    digest = hashlib.sha256(raw).hexdigest()[:12]
    img_path = dest_dir / f"{safe_name}_{digest}.jpg"
    img_path.write_bytes(raw)

    meta = {
        "source": used_source,
        "url": used_url,
        "target": target,
        "ra_deg": ra,
        "dec_deg": dec,
        "survey": survey,
        "size_deg": size_deg,
        "pixels": pixels,
        "catalog": cat_info or {},
        "sha256": hashlib.sha256(raw).hexdigest(),
        "fetched_at_utc": datetime.now(UTC).isoformat(),
        "image_path": str(img_path),
    }
    _write_meta(img_path, meta)
    return meta


def fetch_jpl_horizons_ephemeris(
    command: str = "499",
    *,
    center: str = "500@399",
    start_time: str | None = None,
    stop_time: str | None = None,
    step_size: str = "1 d",
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Query NASA/JPL Horizons HTTP API for real orbital ephemeris."""
    now = datetime.now(UTC)
    start = start_time or now.strftime("%Y-%m-%d")
    stop = stop_time or (now + timedelta(days=5)).strftime("%Y-%m-%d")
    params = {
        "format": "json",
        "COMMAND": f"'{command}'",
        "OBJ_DATA": "'YES'",
        "MAKE_EPHEM": "'YES'",
        "EPHEM_TYPE": "'OBSERVER'",
        "CENTER": f"'{center}'",
        "START_TIME": f"'{start}'",
        "STOP_TIME": f"'{stop}'",
        "STEP_SIZE": f"'{step_size}'",
        "QUANTITIES": "'1,9,20'",
    }
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(params)
    payload = json.loads(_http_get_bytes(url, timeout=45).decode("utf-8"))
    result_text = str(payload.get("result") or "")

    rows: list[str] = []
    in_soe = False
    for line in result_text.splitlines():
        if "$$SOE" in line:
            in_soe = True
            continue
        if "$$EOE" in line:
            break
        if in_soe and line.strip():
            rows.append(line.strip())

    out = {
        "source": "NASA/JPL Horizons API",
        "command": command,
        "center": center,
        "start_time": start,
        "stop_time": stop,
        "step_size": step_size,
        "ephemeris_rows": rows,
        "raw_excerpt": result_text[:1800],
        "fetched_at_utc": datetime.now(UTC).isoformat(),
    }
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        safe = "".join(c if c.isalnum() else "_" for c in command)
        (out_dir / f"horizons_{safe}.json").write_text(
            json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return out


def fetch_nasa_donki_space_weather(
    kind: str = "FLR",
    *,
    days: int = 7,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Fetch real space-weather events from NASA DONKI, with NOAA SWPC Kp fallback."""
    key = api_key or os.environ.get("NASA_API_KEY") or "DEMO_KEY"
    end_dt = datetime.now(UTC)
    start_dt = end_dt - timedelta(days=days)
    donki_url = (
        f"https://api.nasa.gov/DONKI/{kind}?"
        + urllib.parse.urlencode(
            {
                "startDate": start_dt.strftime("%Y-%m-%d"),
                "endDate": end_dt.strftime("%Y-%m-%d"),
                "api_key": key,
            }
        )
    )
    try:
        events = json.loads(_http_get_bytes(donki_url, timeout=30).decode("utf-8"))
        if isinstance(events, list):
            return {
                "source": f"NASA DONKI ({kind})",
                "count": len(events),
                "events": events[:15],
                "fetched_at_utc": end_dt.isoformat(),
            }
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        donki_err = str(exc)
    else:
        donki_err = "unexpected payload"

    kp_url = "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json"
    kp_rows = json.loads(_http_get_bytes(kp_url, timeout=30).decode("utf-8"))
    return {
        "source": "NOAA SWPC Planetary Kp (DONKI fallback)",
        "donki_error": donki_err,
        "count": len(kp_rows) if isinstance(kp_rows, list) else 0,
        "latest": kp_rows[-5:] if isinstance(kp_rows, list) else [],
        "fetched_at_utc": end_dt.isoformat(),
    }


def load_omnimind_sismico_snapshots(
    *,
    local_dir: Path | None = None,
    prefer_remote: bool = False,
) -> dict[str, Any]:
    """Load real sanitized snapshots from omnimind-sismico (local clone or GitHub Pages)."""
    names = ("meta.json", "events_90d.json", "predictions.json", "orbital_signals.json", "climate_indices.json")
    base_dir = local_dir or SISMICO_LOCAL_DATA
    snapshots: dict[str, Any] = {}
    origin = "local" if (not prefer_remote and base_dir.is_dir()) else "remote"

    for name in names:
        if origin == "local":
            p = base_dir / name
            if p.is_file():
                snapshots[name.removesuffix(".json")] = json.loads(p.read_text(encoding="utf-8"))
        else:
            raw = _http_get_bytes(f"{SISMICO_REMOTE_DATA_URL}/{name}", timeout=30)
            snapshots[name.removesuffix(".json")] = json.loads(raw.decode("utf-8"))

    return {"origin": origin, "snapshots": snapshots}


def fetch_hf_orbital_dataset(
    repo_id: str,
    *,
    filename: str | None = None,
    pattern: str | None = None,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """List or download orbital/cosmophysical files from public or private Hugging Face datasets."""
    token = os.environ.get("HF_TOKEN") or None
    api = HfApi(token=token)
    info = api.dataset_info(repo_id)
    siblings = [s.rfilename for s in (info.siblings or [])]
    if pattern:
        matched = [s for s in siblings if pattern in s]
    else:
        matched = siblings

    downloaded: list[str] = []
    if filename:
        dest = (out_dir or DEFAULT_CACHE_DIR / "hf").resolve()
        dest.mkdir(parents=True, exist_ok=True)
        local_p = hf_hub_download(
            repo_id=repo_id,
            filename=filename,
            repo_type="dataset",
            token=token,
            local_dir=str(dest),
        )
        downloaded.append(local_p)

    return {
        "repo_id": repo_id,
        "private": bool(getattr(info, "private", False)),
        "files_total": len(siblings),
        "matched_files": matched[:30],
        "downloaded": downloaded,
        "fetched_at_utc": datetime.now(UTC).isoformat(),
    }
