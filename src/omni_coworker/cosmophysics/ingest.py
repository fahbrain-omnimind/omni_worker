"""Real-data cosmophysical & orbital ingestion (SDSS/Legacy/SkyView, JPL Horizons, DONKI/NOAA, HF, omnimind-sismico).

Strictly follows AGENTS.md Regra Zero & Regra de Integridade: no simulated or fabricated data.
"""
from __future__ import annotations

import hashlib
import io
import json
import logging
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from huggingface_hub import HfApi, hf_hub_download

logger = logging.getLogger(__name__)

_REPO_ROOT = Path(os.environ.get("OMNI_WORKER_ROOT") or Path(__file__).resolve().parents[3])
DEFAULT_CACHE_DIR = Path(os.environ.get("OMNI_COSMO_CACHE_DIR") or (_REPO_ROOT / "data/cosmo_cache"))
SISMICO_LOCAL_DATA = Path(os.environ.get("OMNI_SISMICO_DATA_DIR") or (_REPO_ROOT / "staging/omnimind-sismico/data"))
SISMICO_REMOTE_DATA_URL = "https://fahbrain-omnimind.github.io/omnimind-sismico/data"

# Real published J2000 coordinates (ICRS) for well-known quasars / AGNs.
QUASAR_CATALOG: dict[str, dict[str, Any]] = {
    "3C 273": {"ra": 187.2779, "dec": 2.0524, "z": 0.1583, "type": "Quasar (FSRQ)", "expected_morphology": "point_source"},
    "TON 618": {"ra": 187.1042, "dec": 31.4792, "z": 2.219, "type": "Hyperluminous Quasar", "expected_morphology": "point_source"},
    "NGC 4151": {"ra": 182.6357, "dec": 39.4057, "z": 0.0033, "type": "Seyfert 1 AGN", "expected_morphology": "extended_galaxy"},
    "3C 48": {"ra": 24.4221, "dec": 33.1598, "z": 0.367, "type": "Quasar (CSS)", "expected_morphology": "point_source"},
    "PKS 2155-304": {"ra": 329.7169, "dec": -30.2256, "z": 0.116, "type": "BL Lac Blazar", "expected_morphology": "point_source"},
    "M87": {"ra": 187.7059, "dec": 12.3911, "z": 0.0043, "type": "Radio Galaxy / AGN Jet", "expected_morphology": "extended_galaxy"},
    "NGC 1068": {"ra": 40.6696, "dec": -0.0133, "z": 0.0038, "type": "Seyfert 2 Spiral AGN", "expected_morphology": "extended_galaxy"},
}

# Negative controls (empty high-latitude fields & offset backgrounds) for Foil / Anti-Hallucination benchmark.
CONTROL_CATALOG: dict[str, dict[str, Any]] = {
    "Lockman Hole Field": {"ra": 161.2500, "dec": 58.0000, "type": "Empty / Low-HI Sky Field", "expected_morphology": "blank_or_field"},
    "Bootes Void Offset": {"ra": 218.0000, "dec": 46.0000, "type": "Low-Density Sky Field", "expected_morphology": "blank_or_field"},
    "3C273 Offset Control": {"ra": 187.4300, "dec": 2.2000, "type": "Offset Background Control", "expected_morphology": "blank_or_field"},
}

# Public real-time NOAA SWPC solar & coronagraph imagery (no API key required).
PUBLIC_SPACE_WEATHER_IMAGES: dict[str, str] = {
    "soho_lasco_c3": "https://services.swpc.noaa.gov/images/animations/lasco-c3/latest.jpg",
    "goes_suvi_195": "https://services.swpc.noaa.gov/images/animations/suvi/primary/195/latest.png",
}


def _http_get_bytes(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "omni-worker-cosmophysics/1.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _write_meta(target_path: Path, meta: dict[str, Any]) -> Path:
    meta_path = target_path.with_suffix(target_path.suffix + ".meta.json")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta_path


def _is_valid_image_bytes(raw: bytes, *, min_std: float = 3.0) -> tuple[bool, float]:
    """Verify image header and reject blank/all-black cutouts (common outside SDSS footprint)."""
    if not raw.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")):
        return False, 0.0
    try:
        from PIL import Image

        with Image.open(io.BytesIO(raw)) as im:
            arr = np.asarray(im.convert("L"), dtype=np.float32)
            std = float(np.std(arr))
            return std >= min_std, round(std, 3)
    except (ImportError, OSError, ValueError) as exc:
        logger.debug("pixel_std falhou, fallback byte-size: %s", exc)
        # If Pillow is unavailable, fallback to byte-size heuristic (>4 KB for 384x384).
        return len(raw) > 4096, -1.0


def fetch_skyview_quasar_image(
    target: str,
    *,
    ra: float | None = None,
    dec: float | None = None,
    survey: str = "SDSS DR18",
    size_deg: float = 0.04,
    pixels: int = 384,
    out_dir: Path | None = None,
    min_pixel_std: float = 3.0,
) -> dict[str, Any]:
    """Download a real astronomical cutout JPEG from SDSS DR18, DESI Legacy DR10, or NASA SkyView."""
    dest_dir = (out_dir or DEFAULT_CACHE_DIR / "quasars").resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)

    cat_info = QUASAR_CATALOG.get(target) or CONTROL_CATALOG.get(target)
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
    skyview_survey = survey if survey.upper() not in ("SDSS DR18", "LS-DR10", "LEGACY") else "DSS2 Red"
    skyview_url = "https://skyview.gsfc.nasa.gov/current/cgi/runquery.pl?" + urllib.parse.urlencode(
        {
            "Position": f"{ra:.6f},{dec:.6f}",
            "Survey": skyview_survey,
            "Size": f"{float(size_deg):.5f}",
            "Pixels": str(int(pixels)),
            "Return": "JPG",
        }
    )

    # Prefer Legacy DR10 first for Southern hemisphere (SDSS has poor Southern coverage) or explicit request
    if survey.lower().startswith(("ls-", "legacy")) or dec < -10.0:
        candidates = [
            ("DESI Legacy Survey DR10", ls_url),
            ("SDSS DR18 SkyServer", sdss_url),
            (f"NASA SkyView ({skyview_survey})", skyview_url),
        ]
    elif survey.upper() not in ("SDSS DR18", "SDSS"):
        candidates = [
            (f"NASA SkyView ({skyview_survey})", skyview_url),
            ("DESI Legacy Survey DR10", ls_url),
            ("SDSS DR18 SkyServer", sdss_url),
        ]
    else:
        candidates = [
            ("SDSS DR18 SkyServer", sdss_url),
            ("DESI Legacy Survey DR10", ls_url),
            (f"NASA SkyView ({skyview_survey})", skyview_url),
        ]

    used_source = ""
    used_url = ""
    raw = b""
    pixel_std = 0.0
    tried: list[str] = []

    for src_name, url in candidates:
        tried.append(src_name)
        try:
            blob = _http_get_bytes(url, timeout=45)
        except (urllib.error.URLError, OSError):
            continue
        ok, pstd = _is_valid_image_bytes(blob, min_std=min_pixel_std)
        if ok:
            used_source = src_name
            used_url = url
            raw = blob
            pixel_std = pstd
            break

    if not raw:
        raise RuntimeError(
            f"No astronomical cutout service returned a valid non-blank image for {target} (tried: {tried})."
        )

    safe_name = "".join(c if c.isalnum() else "_" for c in f"{target}_{survey}")
    digest = hashlib.sha256(raw).hexdigest()[:12]
    ext = ".png" if raw.startswith(b"\x89PNG\r\n\x1a\n") else ".jpg"
    img_path = dest_dir / f"{safe_name}_{digest}{ext}"
    img_path.write_bytes(raw)

    meta = {
        "source": used_source,
        "url": used_url,
        "target": target,
        "ra_deg": ra,
        "dec_deg": dec,
        "survey": survey,
        "size_deg": size_deg,
        "scale_arcsec_per_px": round(scale_arcsec, 4),
        "pixels": pixels,
        "pixel_std": pixel_std,
        "catalog": cat_info or {},
        "sha256": hashlib.sha256(raw).hexdigest(),
        "fetched_at_utc": datetime.now(UTC).isoformat(),
        "image_path": str(img_path),
    }
    _write_meta(img_path, meta)
    return meta


def fetch_public_space_weather_image(
    name: str = "soho_lasco_c3",
    *,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    """Download public real-time solar/coronagraph imagery from NOAA SWPC."""
    if name not in PUBLIC_SPACE_WEATHER_IMAGES:
        raise ValueError(f"Unknown space weather image '{name}'; choose from {sorted(PUBLIC_SPACE_WEATHER_IMAGES)}")
    url = PUBLIC_SPACE_WEATHER_IMAGES[name]
    raw = _http_get_bytes(url, timeout=45)
    ok, pstd = _is_valid_image_bytes(raw, min_std=2.0)
    if not ok:
        raise RuntimeError(f"NOAA SWPC image '{name}' failed image integrity check (bytes={len(raw)}, std={pstd}).")

    dest_dir = (out_dir or DEFAULT_CACHE_DIR / "space_weather").resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(raw).hexdigest()[:12]
    ext = ".png" if raw.startswith(b"\x89PNG\r\n\x1a\n") else ".jpg"
    img_path = dest_dir / f"{name}_{digest}{ext}"
    img_path.write_bytes(raw)
    meta = {
        "source": "NOAA SWPC Public Real-Time Feed",
        "url": url,
        "target": name,
        "pixel_std": pstd,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "fetched_at_utc": datetime.now(UTC).isoformat(),
        "image_path": str(img_path),
    }
    _write_meta(img_path, meta)
    return meta


def fetch_public_benchmark_pack(
    *,
    out_dir: Path | None = None,
    quasars: tuple[str, ...] = ("3C 273", "TON 618", "NGC 4151", "M87", "PKS 2155-304"),
    controls: tuple[str, ...] = ("Lockman Hole Field", "3C273 Offset Control"),
    space_weather: tuple[str, ...] = ("soho_lasco_c3", "goes_suvi_195"),
) -> dict[str, Any]:
    """Download a curated, balanced pack of public astronomical + control + solar images."""
    base = (out_dir or DEFAULT_CACHE_DIR / "benchmark_pack").resolve()
    base.mkdir(parents=True, exist_ok=True)
    pack: dict[str, Any] = {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "positives": [],
        "controls": [],
        "space_weather": [],
        "errors": [],
    }
    for name in quasars:
        try:
            pack["positives"].append(fetch_skyview_quasar_image(name, out_dir=base / "positives"))
        except (urllib.error.URLError, OSError, RuntimeError) as exc:
            pack["errors"].append({"target": name, "error": str(exc)})
    for name in controls:
        try:
            pack["controls"].append(fetch_skyview_quasar_image(name, survey="ls-dr10", out_dir=base / "controls"))
        except (urllib.error.URLError, OSError, RuntimeError) as exc:
            pack["errors"].append({"target": name, "error": str(exc)})
    for name in space_weather:
        try:
            pack["space_weather"].append(fetch_public_space_weather_image(name, out_dir=base / "space_weather"))
        except (urllib.error.URLError, OSError, RuntimeError) as exc:
            pack["errors"].append({"target": name, "error": str(exc)})

    manifest_path = base / "pack_manifest.json"
    manifest_path.write_text(json.dumps(pack, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    pack["manifest_path"] = str(manifest_path)
    return pack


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
    matched = [s for s in siblings if pattern in s] if pattern else siblings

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
