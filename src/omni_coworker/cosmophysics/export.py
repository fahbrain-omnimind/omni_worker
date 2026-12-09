"""Sanitized Markdown/JSON/PNG export for private Hugging Face datasets and omnimind-sismico linking."""
from __future__ import annotations

import json
import logging
import os
import re
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

from huggingface_hub import HfApi

_SENSITIVE_PATTERNS = (
    re.compile(r"/content/[^\s\"']+"),
    re.compile(r"/home/[^\s\"']+"),
    re.compile(r"/root/[^\s\"']+"),
    re.compile(r"/kaggle/[^\s\"']+"),
    re.compile(r"hf_[A-Za-z0-9]{10,}"),
    re.compile(r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{16,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"glpat-[A-Za-z0-9_-]{12,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"(?i)(api_key|token|secret|password)=[^&\s\"']+"),
    re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"),
)


def sanitize_text(text: str) -> str:
    """Strip local filesystem paths, API keys, tokens, and private IPs before export."""
    cleaned = text
    for pat in _SENSITIVE_PATTERNS:
        cleaned = pat.sub("[REDACTED]", cleaned)
    return cleaned


def _copy_image_stripped(src: Path, dest: Path) -> None:
    """Copy image while stripping EXIF/text metadata when Pillow is available."""
    try:
        from PIL import Image

        with Image.open(src) as im:
            clean = Image.new(im.mode, im.size)
            clean.putdata(list(im.getdata()))
            clean.save(dest)
            return
    except Exception as exc:  # noqa: BLE001 — fallback: cópia crua se strip falhar
        logger.debug("strip EXIF falhou em %s, copiando bruto: %s", src, exc)
    shutil.copy2(src, dest)


def export_sanitized_bundle(
    *,
    out_dir: Path,
    title: str,
    analyses: list[dict[str, Any]],
    image_paths: list[Path] | None = None,
    sources_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write a sanitized MD + JSON + images bundle ready for private HF upload."""
    out_dir.mkdir(parents=True, exist_ok=True)
    img_dir = out_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    copied_images: list[str] = []
    for img in image_paths or []:
        if img.is_file():
            dest = img_dir / img.name
            _copy_image_stripped(img, dest)
            copied_images.append(f"images/{img.name}")

    ts = datetime.now(UTC).isoformat()
    sanitized_analyses = [
        {
            "target": sanitize_text(str(a.get("target") or "unknown")),
            "arm": sanitize_text(str(a.get("arm") or "grounded")),
            "reply": sanitize_text(str(a.get("reply") or "")),
            "telemetry": {
                "model": (a.get("telemetry") or {}).get("model"),
                "mps_layer": (a.get("telemetry") or {}).get("mps_layer"),
                "motor_layer": (a.get("telemetry") or {}).get("motor_layer"),
            },
            "usage": a.get("usage") or {},
        }
        for a in analyses
    ]

    bundle_json = {
        "title": sanitize_text(title),
        "generated_at_utc": ts,
        "images": copied_images,
        "sources": json.loads(sanitize_text(json.dumps(sources_meta or {}, ensure_ascii=False))),
        "analyses": sanitized_analyses,
    }
    json_path = out_dir / "cosmophysics_report.json"
    json_path.write_text(json.dumps(bundle_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md_lines = [
        f"# {bundle_json['title']}",
        "",
        f"- **Generated (UTC)**: `{ts}`",
        f"- **Images**: {', '.join(f'`{p}`' for p in copied_images) or 'none'}",
        "",
    ]
    for idx, item in enumerate(sanitized_analyses, 1):
        mps = item["telemetry"].get("mps_layer") or {}
        md_lines.extend(
            [
                f"## {idx}. {item['target']} ({item['arm']})",
                "",
                f"- **Telemetry (`cb_eval`)**: `chi_eff={mps.get('chi_eff_mean')}`, `ipr_mean={mps.get('ipr_mean')}`, `pr_traj={mps.get('pr_traj')}`, `contract_drift={mps.get('contract_drift')}`",
                "",
                item["reply"],
                "",
            ]
        )
    md_path = out_dir / "README.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return {"out_dir": str(out_dir), "readme": str(md_path), "json": str(json_path), "images": copied_images}


def upload_bundle_to_hf(
    *,
    bundle_dir: Path,
    repo_id: str,
    path_in_repo: str = "",
    commit_message: str = "Add sanitized cosmophysics observation bundle",
) -> str:
    """Upload a sanitized bundle directory to a private or public Hugging Face dataset repo."""
    token = os.environ.get("HF_TOKEN") or None
    api = HfApi(token=token)
    res = api.upload_folder(
        folder_path=str(bundle_dir),
        repo_id=repo_id,
        repo_type="dataset",
        path_in_repo=path_in_repo or f"cosmophysics/{bundle_dir.name}",
        commit_message=commit_message,
    )
    return str(res)
