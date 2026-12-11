#!/usr/bin/env python3
"""Unified Open + Private Afro-Brazilian & Liturgical Gemma Neuro-Musical Battery.

Runs on live :8099 (erika_gguf_server), extracting per-track metadata (title,
author, musical_style, license, duration_sec, centroid_hz, beta_1f, kuramoto_r_music,
rms) and probing cognitive + MPS responses across all tracks with incremental JSONL
checkpointing.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from omni_coworker.security.paths import confine_path, safe_http_url

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "music_corpus"
MANIFEST = Path(__file__).resolve().parent / "liturgical_open_audio_manifest.json"
CANONICAL = Path(
    os.getenv(
        "OMNI_V10_BATTERY_PATH",
        str(ROOT / "vendor" / "benchmarks" / "embodied_v10_unified_battery.py"),
    )
)
if not CANONICAL.exists():
    raise FileNotFoundError(
        "Canonical V10 battery nao encontrado; defina OMNI_V10_BATTERY_PATH "
        "ou mantenha vendor/benchmarks/embodied_v10_unified_battery.py. "
        "O repo privado do i5 nao e referenciado publicamente."
    )


logger = logging.getLogger(__name__)

KNOWN_AUTHORS = [
    ("Adoniran Barbosa", "Adoniran Barbosa"),
    ("Alessandra Leão", "Alessandra Leão"),
    ("Alessandra Leao", "Alessandra Leão"),
    ("Maria Bethânia e Zeca Pagodinho", "Maria Bethânia & Zeca Pagodinho"),
    ("Maria Bethania e Zeca Pagodinho", "Maria Bethânia & Zeca Pagodinho"),
    ("Mariene De Castro", "Mariene de Castro"),
    ("Os Tincoãs", "Os Tincoãs"),
    ("Os Tincoas", "Os Tincoãs"),
    ("Zeca Pagodinho", "Zeca Pagodinho"),
    ("Moacir Silveira", "Moacir Silveira / Tribo Kayapó"),
]


def _http_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 240) -> dict[str, Any]:
    url = safe_http_url(url)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(  # NOSONAR - URL validated by safe_http_url above (loopback/allowlist); SSRF guarded
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # NOSONAR - URL validated by safe_http_url above (loopback/allowlist); SSRF guarded
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
        logger.error("HTTP request to %s failed: %s", url, exc)
        raise


def _ffprobe_tags(path: Path) -> dict[str, str]:
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(path)],
            timeout=10,
        )
        return (json.loads(out.decode()).get("format") or {}).get("tags") or {}
    except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as exc:
        logger.debug("ffprobe failed for %s: %s", path, exc)
        return {}


def _infer_private_style(name: str) -> str:
    low = name.lower()
    if "kayapo" in low or "kworo" in low:
        return "indigenous_kayapo"
    if "samba_de_terreiro" in low or "pagodinho" in low or "gira_girou" in low:
        return "samba_terreiro_mpb"
    if "adoniran" in low:
        return "samba_paulista_mpb"
    if "tincoas" in low:
        return "afro_bahia_vocal"
    if "mariene" in low or "bethania" in low:
        return "afro_mpb_orixas"
    if "cigana" in low or "ze_pilintra" in low or "maria_padilha" in low or "rezo" in low or "preto_velho" in low:
        return "umbanda_ponto"
    return "candomble_orixas_afro_brasil"


def _infer_private_author(name: str, tags: dict[str, str]) -> str:
    for k in ("artist", "ARTIST", "album_artist", "composer"):
        if tags.get(k):
            return str(tags[k]).strip()
    clean = name.replace("_", " ")
    for pat, auth in KNOWN_AUTHORS:
        if pat.lower() in clean.lower():
            return auth
    return "Tradicional / Não informado"


def _load_open_meta() -> dict[str, dict[str, Any]]:
    if not MANIFEST.is_file():
        return {}
    recs = json.loads(MANIFEST.read_text(encoding="utf-8")).get("records", [])
    by_slug: dict[str, dict[str, Any]] = {}
    for r in recs:
        key = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(r["filename"]).stem).strip("_")[:60]
        by_slug[key] = r
    return by_slug


def _load_probes() -> list[tuple[str, str, Any]]:
    spec = importlib.util.spec_from_file_location("v10_battery", CANONICAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    wcst_prompt = mod.build_wcst_prompt_v2() + mod.CONTRATO_SAIDA_COGNITIVO
    return [
        ("cognitivo_wcst", wcst_prompt, mod._score_wcst_v2),
        (
            "reasoning_kuramoto",
            "Em no máximo 4 frases objetivas, explique como acoplamento de fase pode estabilizar ou difundir atenção em camadas de um transformer.",
            None,
        ),
    ]


def build_track_catalog() -> list[dict[str, Any]]:
    open_meta = _load_open_meta()
    tracks: list[dict[str, Any]] = []
    for p in sorted(CORPUS.iterdir()):
        if not p.is_file() or p.suffix.lower() not in {".wav", ".flac", ".ogg"}:
            continue
        fn = p.name
        if fn.startswith("open__"):
            parts = fn.split("__", 2)
            matrix = parts[1] if len(parts) > 2 else "open"
            stem_key = Path(parts[-1]).stem
            m = open_meta.get(stem_key, {})
            tracks.append({
                "track_id": p.stem,
                "audio_path": str(p),
                "source_tier": "open_public",
                "title": m.get("title", p.stem).replace("File:", ""),
                "author": m.get("artist") or "Wikimedia Commons",
                "musical_style": f"{matrix}/{m.get('submatrix', 'general')}",
                "license": m.get("license", "open"),
            })
        elif fn.startswith("priv__"):
            raw_name = fn.split("__", 2)[-1]
            tags = _ffprobe_tags(p)
            tracks.append({
                "track_id": p.stem,
                "audio_path": str(p),
                "source_tier": "private_local",
                "title": tags.get("title") or Path(raw_name).stem.replace("_", " "),
                "author": _infer_private_author(raw_name, tags),
                "musical_style": tags.get("genre") or _infer_private_style(raw_name),
                "license": "private_local_study_only",
            })
        else:
            style = "classical_minimalist" if "satie" in fn else ("classical_baroque" if "bach" in fn else "afro_umbanda_corpus")
            tracks.append({
                "track_id": p.stem,
                "audio_path": str(p),
                "source_tier": "corpus_baseline",
                "title": p.stem.replace("_", " "),
                "author": "Baseline Corpus",
                "musical_style": style,
                "license": "corpus_local",
            })
    return tracks


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default="http://127.0.0.1:8099")
    ap.add_argument("--out-dir", default="/content/private_music_study/unified_battery_results")
    ap.add_argument("--alpha", type=float, default=0.008)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    try:
        safe_http_url(args.url)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)

    try:
        out_dir = confine_path(
            args.out_dir, default="/content/private_music_study/unified_battery_results"
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = out_dir / "unified_trials.jsonl"

    done_keys: set[str] = set()
    if ckpt_path.is_file():
        for line in ckpt_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                done_keys.add(f"{row['track_id']}::{row['probe_id']}")

    probes = _load_probes()
    tracks = [{"track_id": "C00_F0_silence", "audio_path": None, "source_tier": "baseline", "title": "Silence (F0)", "author": "N/A", "musical_style": "silence", "license": "N/A"}]
    tracks.extend(build_track_catalog())
    print(f"Unified battery: {len(tracks)} conditions ({len(done_keys)} trials already done)", flush=True)

    try:
        for t in tracks:
            tid = t["track_id"]
            if all(f"{tid}::{pid}" in done_keys for pid, _, _ in probes):
                continue
            if t["audio_path"] is None:
                m_state = _http_json(f"{args.url}/erika/music/stop", {})
            else:
                try:
                    m_state = _http_json(f"{args.url}/erika/music/load", {
                        "audio_path": t["audio_path"],
                        "regime": "F1",
                        "alpha": args.alpha,
                        "proj_mode": "pca",
                        "phase_delay_T": 2.4,
                    })
                except urllib.error.HTTPError as e:
                    print(f"[SKIP] {tid}: {e.code} {e.read().decode()}", flush=True)
                    continue

            audio_meta = {
                "duration_sec": m_state.get("duration_sec"),
                "centroid_hz": m_state.get("centroid_hz"),
                "beta_1f": m_state.get("beta_1f"),
                "kuramoto_r_music": m_state.get("kuramoto_r_music"),
                "rms": m_state.get("rms"),
            }
            for pid, prompt, scorer in probes:
                if f"{tid}::{pid}" in done_keys:
                    continue
                t0 = time.time()
                try:
                    resp = _http_json(
                        f"{args.url}/v1/chat/completions",
                        {
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": args.max_tokens,
                            "temperature": 0.2,
                            "mode": f"unified_{tid}",
                            "task": pid,
                        },
                        timeout=args.timeout,
                    )
                except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
                    print(f"[ERR] {tid}::{pid}: {exc}", flush=True)
                    logger.warning("HTTP request failed for %s::%s: %s", tid, pid, exc)
                    continue
                dt = round(time.time() - t0, 2)
                text = resp["choices"][0]["message"]["content"]
                telem = resp.get("telemetry") or {}
                mps = telem.get("mps_layer") or {}
                motor = telem.get("motor_layer") or {}
                mr = telem.get("music_resonance") or {}
                fb = telem.get("music_feedback") or {}
                score_val = None
                if scorer is not None:
                    sc = scorer(text)
                    score_val = sc.get("score") if isinstance(sc, dict) else sc
                row = {
                    **{k: t[k] for k in ("track_id", "source_tier", "title", "author", "musical_style", "license")},
                    **audio_meta,
                    "probe_id": pid,
                    "elapsed_s": dt,
                    "gen_tokens": int((resp.get("usage") or {}).get("completion_tokens") or 0),
                    "probe_score": score_val,
                    "chi_eff_mean": mps.get("chi_eff_mean"),
                    "pr_traj": mps.get("pr_traj"),
                    "svd_entropy_mean": mps.get("svd_entropy_mean"),
                    "ipr_mean": mps.get("ipr_mean"),
                    "unique_ratio": motor.get("unique_ratio"),
                    "art_vigilance_flag": fb.get("art_vigilance_flag"),
                    "kuramoto_r_post": mr.get("kuramoto_r_music"),
                }
                with ckpt_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(f"[{tid}] {pid}: {dt}s score={score_val} hz={audio_meta['centroid_hz']} PR={row['pr_traj']} chi={row['chi_eff_mean']}", flush=True)
    finally:
        try:
            _http_json(f"{args.url}/erika/music/stop", {})
        except (urllib.error.URLError, json.JSONDecodeError, OSError) as exc:
            logger.debug("Failed to stop music: %s", exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
