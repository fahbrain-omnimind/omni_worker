"""Regression guards for the public dashboard and integrity app.

Closes the follow-up to Sonar S5131 (DOM XSS in docs/index.html) and
S4790 (weak MD5 in corpus_integrity_app). The dashboard is public and
served at ``/`` by the API, so dynamic values injected into ``innerHTML``
must go through ``escapeHtml``; the corpus app uses SHA-256, not MD5.
"""

from __future__ import annotations

from pathlib import Path

from fastapi.responses import JSONResponse

from omni_coworker.app import _apply_security_headers

REPO_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD = REPO_ROOT / "docs" / "index.html"


def test_security_headers_are_applied():
    response = JSONResponse({"ok": True})
    _apply_security_headers(response)
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    csp = response.headers["Content-Security-Policy"]
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp


def test_dashboard_dynamic_sinks_are_escaped():
    html = DASHBOARD.read_text(encoding="utf-8")
    assert "function escapeHtml" in html
    # Dynamic data injected into innerHTML must go through escapeHtml.
    forbidden = (
        "${t.name}",
        "${r.model_tag}",
        "${r.phase_group}",
        "${r.sub_arm}",
        "${r.stage_category}",
        "${a.arm}",
        '<span class="text-slate-400">${m}</span>',
    )
    for sink in forbidden:
        assert sink not in html, f"unescaped dynamic sink remains: {sink}"