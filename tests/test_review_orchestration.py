"""Hermetic tests for review_loop rotation and gemma_corpus_worker."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import gemma_corpus_worker as gcw  # noqa: E402
import review_loop as rl  # noqa: E402


def test_review_loop_rotates_devin_and_kilo_and_fallbacks():
    even = rl._candidate_backends(32)
    odd = rl._candidate_backends(31)
    assert even[0][0] == "devin"
    assert odd[0][0] == "kilo"
    assert odd[1][0] == "devin"
    # Fallback 1M ultra-cheap models are at the tail
    assert even[-1][1] in rl.CHEAP_1M_FALLBACK
    assert odd[-1][1] in rl.CHEAP_1M_FALLBACK


def test_record_batch_results_preserves_parallel_corpus_updates(tmp_path, monkeypatch):
    tracker_path = tmp_path / "review_coverage.json"
    lock_path = tmp_path / ".coverage.lock"
    initial = {
        "version": 1,
        "updated_utc": "t0",
        "code": {"docs/a.md": {"status": "pending"}},
        "corpus": {"/tmp/p1.pdf.txt": {"status": "reviewed", "by": "gemma-local-26b"}},
        "batches": [],
    }
    tracker_path.write_text(json.dumps(initial), encoding="utf-8")
    monkeypatch.setattr(rl, "TRACKER", tracker_path)
    monkeypatch.setattr(rl, "LOCK_FILE", lock_path)
    monkeypatch.setattr(rl, "REPO", tmp_path)

    rl._record_batch_results(
        "code",
        ["docs/a.md"],
        "devin:swe-2-flash-high",
        31,
        "docs",
        "docs",
        tmp_path / "data/review_batches/batch_031_docs.md",
    )
    saved = json.loads(tracker_path.read_text(encoding="utf-8"))
    assert saved["code"]["docs/a.md"]["by"] == "devin:swe-2-flash-high"
    assert saved["corpus"]["/tmp/p1.pdf.txt"]["by"] == "gemma-local-26b"
    assert saved["batches"][0]["by"] == "devin:swe-2-flash-high"


def test_gemma_corpus_worker_sample_and_slug(tmp_path):
    p = tmp_path / "sample paper (2026).pdf.txt"
    p.write_text("A" * 500 + "B" * 500, encoding="utf-8")
    sampled = gcw._sample_text(p, max_chars=200)
    assert "TRECHO INTERMEDIÁRIO OMITIDO" in sampled
    assert sampled.startswith("A")
    assert sampled.endswith("B")
    assert gcw._slug(str(p)).startswith("sample_paper_2026")
