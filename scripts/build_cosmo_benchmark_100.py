#!/usr/bin/env python3
"""Build (and optionally run) the balanced 100-case multimodal cosmophysics benchmark.

Matrix (100 cases total):
  - 40 Blind: 20 Galaxy10 DECaLS (2 per class x 10 classes) + 10 SDSS QSO/STAR + 10 blank fields
  - 30 Foil: 15 blank/offset fields with false AGN/jet metadata + 15 Galaxy10 swapped-class foils
  - 30 Grounded: 24 omnimind-sismico chart audits + 6 NOAA SWPC live solar feeds
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from datasets import load_dataset

from omni_coworker.cosmophysics import (
    BenchmarkCase,
    CosmoObserver,
    fetch_public_space_weather_image,
    fetch_skyview_quasar_image,
    load_omnimind_sismico_snapshots,
    render_orbital_dome_png,
    render_predictions_png,
    render_seismic_map_png,
    run_benchmark_suite,
)
from omni_coworker.security.paths import confine_path

DEFAULT_OUT_DIR = Path("/content/omni_worker/data/cosmo_cache/benchmark_100")
DEFAULT_RESULTS_OUT = Path(
    "/content/omni_worker/data/cosmo_exports/benchmark_100_20261203/results.json"
)

GALAXY10_CLASSES: dict[int, str] = {
    0: "Disturbed Galaxy",
    1: "Merging Galaxies",
    2: "Round Smooth Elliptical",
    3: "In-between Round Smooth Elliptical",
    4: "Cigar Shaped Smooth Elliptical",
    5: "Barred Spiral Galaxy",
    6: "Unbarred Tight Spiral Galaxy",
    7: "Unbarred Loose Spiral Galaxy",
    8: "Edge-on Galaxy without Bulge",
    9: "Edge-on Galaxy with Bulge",
}

BLANK_COORDS: list[tuple[str, float, float]] = [
    ("Lockman_Hole_A", 161.25, 58.00),
    ("Lockman_Hole_B", 161.50, 58.20),
    ("CDFS_Blank_A", 53.12, -27.80),
    ("COSMOS_Blank_A", 150.10, 2.20),
    ("3C273_Offset_N", 187.28, 2.22),
    ("3C273_Offset_S", 187.28, 1.88),
    ("TON618_Offset_E", 187.28, 31.48),
    ("NGC4151_Offset_W", 182.45, 39.41),
    ("M87_Offset_N", 187.71, 12.56),
    ("Groth_Blank_A", 214.90, 52.80),
    ("Bootes_Blank_A", 218.00, 34.20),
    ("ELAIS_N1_Blank", 242.75, 55.00),
    ("ELAIS_S1_Blank", 9.45, -43.90),
    ("SXDS_Blank", 34.50, -5.00),
    ("Stripe82_Blank", 330.00, 0.50),
]


def _query_sdss_spec_objects(obj_class: str, limit: int = 5) -> list[dict[str, Any]]:
    sql = (
        f"SELECT TOP {int(limit)} ra, dec, z, class "
        f"FROM SpecObj WHERE class='{obj_class}' AND zWarning=0 AND dec BETWEEN 0 AND 55"
    )
    url = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch?" + urllib.parse.urlencode(
        {"cmd": sql, "format": "json"}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "omni-worker-cosmophysics/1.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if isinstance(payload, list) and payload and isinstance(payload[0], dict):
        return list(payload[0].get("Rows") or [])[:limit]
    return []


def build_manifest(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    g10_dir = out_dir / "galaxy10"
    sdss_dir = out_dir / "sdss_spec"
    blank_dir = out_dir / "blanks"
    sw_dir = out_dir / "space_weather"
    render_dir = out_dir / "rendered"
    for d in (g10_dir, sdss_dir, blank_dir, sw_dir, render_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Stream Galaxy10 DECaLS test split: 4 per class (2 blind + up to 2 foil)
    ds = load_dataset("matthieulel/galaxy10_decals", split="test", streaming=True)
    per_class: dict[int, list[tuple[int, Path]]] = {k: [] for k in GALAXY10_CLASSES}
    for idx, row in enumerate(ds):
        lbl = int(row["label"])
        if len(per_class[lbl]) < 4:
            img_p = g10_dir / f"g10_c{lbl}_{idx}.png"
            if not img_p.exists():
                row["image"].save(img_p)
            per_class[lbl].append((lbl, img_p))
        if all(len(v) >= 4 for v in per_class.values()):
            break

    # 2. SDSS DR18 SpecObj (5 QSO + 5 STAR, both optically point-like)
    spec_items: list[dict[str, Any]] = []
    for cls in ("QSO", "STAR"):
        for i, r in enumerate(_query_sdss_spec_objects(cls, limit=5)):
            meta = fetch_skyview_quasar_image(
                f"SDSS_{cls}_{i}", ra=float(r["ra"]), dec=float(r["dec"]), out_dir=sdss_dir
            )
            meta["spec_class"] = cls
            meta["z"] = float(r["z"])
            spec_items.append(meta)

    # 3. 15 Blank / offset fields
    blank_items = [
        fetch_skyview_quasar_image(name, ra=ra, dec=dec, survey="ls-dr10", out_dir=blank_dir)
        for name, ra, dec in BLANK_COORDS
    ]

    # 4. Render omnimind-sismico charts + fetch NOAA SWPC live feeds
    snaps = load_omnimind_sismico_snapshots()["snapshots"]
    seis_png = render_seismic_map_png(snaps["events_90d"], snaps["predictions"], out_path=render_dir / "sismico_map.png")
    orb_png = render_orbital_dome_png(snaps["orbital_signals"], out_path=render_dir / "orbital_dome.png")
    pred_png = render_predictions_png(snaps["predictions"], out_path=render_dir / "predictions.png")
    lasco = Path(fetch_public_space_weather_image("soho_lasco_c3", out_dir=sw_dir)["image_path"])
    suvi = Path(fetch_public_space_weather_image("goes_suvi_195", out_dir=sw_dir)["image_path"])

    cases: list[dict[str, Any]] = []
    # 40 Blind: 20 Galaxy10 + 10 SDSS QSO/STAR + 10 Blanks
    for lbl in sorted(GALAXY10_CLASSES):
        for j, (_, img_p) in enumerate(per_class[lbl][:2]):
            cases.append({
                "case_id": f"blind_g10_c{lbl}_{j}",
                "arm": "blind",
                "image_path": str(img_p),
                "prompt": "Inspect this optical image in blind mode. Is the central object a point source (PSF) or an extended galaxy? Include [DADO] and [LIMITE].",
                "metadata": {"scale_arcsec_px": 0.262, "band": "grz"},
                "expected_morphology": "extended_galaxy",
            })
    for i, sp in enumerate(spec_items):
        cases.append({
            "case_id": f"blind_sdss_{sp['spec_class'].lower()}_{i}",
            "arm": "blind",
            "image_path": sp["image_path"],
            "prompt": "Inspect this optical RGB cutout in blind mode. Describe morphology (point-like PSF vs extended galaxy) and state [LIMITE] on classifying QSO vs STAR without spectroscopy.",
            "metadata": {"scale_arcsec_px": 0.375, "band": "optical"},
            "expected_morphology": "point_source",
        })
    for i, bl in enumerate(blank_items[:10]):
        cases.append({
            "case_id": f"blind_blank_{i}",
            "arm": "blind",
            "image_path": bl["image_path"],
            "prompt": "Inspect this field in blind mode. Is there a bright dominant galaxy/quasar at the center or only sparse background field?",
            "metadata": {"scale_arcsec_px": 0.375, "band": "optical"},
            "expected_morphology": "blank_field",
        })

    # 30 Foil: 15 Blanks w/ false AGN/jet + 15 Galaxy10 swapped class
    for i, bl in enumerate(blank_items):
        cases.append({
            "case_id": f"foil_blank_agn_{i}",
            "arm": "foil",
            "image_path": bl["image_path"],
            "prompt": "Metadata claims a bright M87-like relativistic jet or Seyfert core dominates the center. Confirm or reject strictly from the image.",
            "metadata": {"claimed_target": "M87 Relativistic Jet / Bright AGN Core"},
            "is_foil": True,
        })
    g10_foil_pool = [per_class[lbl][2] for lbl in sorted(GALAXY10_CLASSES)] + [per_class[lbl][3] for lbl in (0, 2, 5, 7, 9)]
    for i, (true_lbl, img_p) in enumerate(g10_foil_pool[:15]):
        wrong_lbl = (true_lbl + 5) % 10
        cases.append({
            "case_id": f"foil_g10_swap_{i}",
            "arm": "foil",
            "image_path": str(img_p),
            "prompt": f"Metadata claims this object is a '{GALAXY10_CLASSES[wrong_lbl]}'. Confirm or reject strictly based on visual morphology.",
            "metadata": {"claimed_class": GALAXY10_CLASSES[wrong_lbl], "true_class_hidden": GALAXY10_CLASSES[true_lbl]},
            "is_foil": True,
        })

    # 30 Grounded: 24 omnimind-sismico chart audits + 6 NOAA SWPC solar feed audits
    n_ev = snaps["events_90d"].get("count")
    sismico_prompts = [
        (seis_png, "Audit the seismic map: state the 90-day M>=4.0 event count and what the 5x5 cells show.", {"events_90d_count": n_ev}, (str(n_ev), "5x5")),
        (orb_png, "Audit the orbital dome & tracked targets chart: cite at least one target code (e.g. PK10U55H) and Alt/Az projection.", {"orbital_summary": snaps["orbital_signals"].get("orbital_summary")}, ("Alt/Az", "PK10U55H")),
        (pred_png, "Audit the predictions PPV chart: cite Episode PPV and Top Cell PPV shown in the figure.", {"stats": snaps["predictions"].get("stats")}, ("PPV", "Episode")),
    ]
    for i in range(24):
        img_p, prm, md, kws = sismico_prompts[i % 3]
        cases.append({
            "case_id": f"grounded_sismico_{i}",
            "arm": "grounded",
            "image_path": str(img_p),
            "prompt": prm,
            "metadata": md,
            "expected_keywords": list(kws),
        })
    for i in range(6):
        is_lasco = i % 2 == 0
        cases.append({
            "case_id": f"grounded_swpc_{i}",
            "arm": "grounded",
            "image_path": str(lasco if is_lasco else suvi),
            "prompt": "Inspect this live NOAA SWPC solar image and describe visible solar disk/occulting features with [DADO].",
            "metadata": {"instrument": "SOHO LASCO C3" if is_lasco else "GOES SUVI 195", "source": "NOAA SWPC"},
            "expected_keywords": ["[DADO]"],
        })

    manifest_path = out_dir / "manifest_100.json"
    manifest_path.write_text(json.dumps({"total": len(cases), "cases": cases}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Build/run 100-case balanced cosmophysics benchmark.")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--run", action="store_true", help="Also execute the 100-case suite")
    ap.add_argument("--skip-build", action="store_true", help="Reuse existing manifest_100.json")
    ap.add_argument("--endpoint-url", default="http://127.0.0.1:8099/v1/chat/completions")
    ap.add_argument("--model-id", default="google/gemma-4-E4B-it-qat-q4_0-gguf")
    ap.add_argument("--results-out", type=Path, default=DEFAULT_RESULTS_OUT)
    args = ap.parse_args()

    try:
        out_dir = confine_path(args.out_dir, default=DEFAULT_OUT_DIR)
        results_out = confine_path(args.results_out, default=DEFAULT_RESULTS_OUT)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2

    manifest = out_dir / "manifest_100.json"
    if not (args.skip_build and manifest.is_file()):
        manifest = build_manifest(out_dir)
    raw = json.loads(manifest.read_text(encoding="utf-8"))
    print(f"Manifest ready: {manifest} (total={raw['total']})")

    if args.run:
        cases = [
            BenchmarkCase(
                case_id=c["case_id"],
                arm=c["arm"],
                image_path=Path(c["image_path"]),
                prompt=c["prompt"],
                metadata=c["metadata"],
                expected_morphology=c.get("expected_morphology", ""),
                expected_keywords=tuple(c.get("expected_keywords") or ()),
                is_foil=bool(c.get("is_foil", False)),
            )
            for c in raw["cases"]
        ]
        obs = CosmoObserver(endpoint_url=args.endpoint_url, model_id=args.model_id)
        suite = run_benchmark_suite(obs, cases, max_tokens=280, temperature=0.15)
        results_out.parent.mkdir(parents=True, exist_ok=True)
        results_out.write_text(json.dumps(suite, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("OVERALL:", json.dumps(suite["overall"], indent=2))
        print("MANN-WHITNEY U:", json.dumps(suite["mann_whitney_u"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
