"""Tests for scripts/guard_sanitize.py (stdlib-only, no secret values in repo).

O guard detecta prefixos de provedores, atribuições nomeadas (incluindo HMAC/
PRIVATE/LEGACY) e valores codificados (base64/hex) em contexto de segredo.
Falsos positivos comuns (vars de ambiente, chamadas de função, nomes de
dataset com "task-", caminhos e nomes de arquivo) devem continuar limpos.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import guard_sanitize as guard


def _rules(text: str) -> set[str]:
    return {hit.rule for hit in guard.scan_text(text)}


def test_dedicated_provider_prefixes() -> None:
    assert "github_token" in _rules("ghp_" + "a" * 30)
    assert "github_token" in _rules("github_pat_" + "a" * 30)
    assert "openai_key" in _rules("sk-proj-" + "a" * 30)
    assert "openai_key" in _rules("sk-ant-" + "a" * 30)
    assert "google_api_key" in _rules("AIza" + "a" * 30)
    assert "aws_access_key" in _rules("AKIA" + "A" * 16)
    assert "huggingface_token" in _rules("hf_" + "a" * 30)
    assert "gitlab_token" in _rules("glpat-" + "a" * 20)
    assert "slack_token" in _rules("xoxb-" + "a" * 20)
    assert "stripe_live_key" in _rules("sk_live_" + "a" * 30)


def test_named_assignments_including_hmac_and_encoded() -> None:
    alnum = "abc" + "def1234567890"
    hexvalue = "0123" * 8
    b64 = "QUJDREVGR0hJSktMTU5PUFFSU1RVVldYWVo="

    assert "named_secret_assignment" in _rules(
        'API_KEY = "' + alnum + '"'
    )
    assert "named_secret_assignment" in _rules(
        'MY_HMAC_KEY = "' + hexvalue + '"'
    )
    assert "named_secret_assignment" in _rules(
        'LEGACY_HMAC_KEY = "' + hexvalue + '"'
    )
    assert "named_secret_assignment" in _rules(
        'PRIVATE_KEY = "' + hexvalue + '"'
    )
    assert "named_secret_assignment" in _rules(
        'token = "' + b64 + '"'
    )
    assert "secret_assignment_encoded" in _rules(
        'password = "' + hexvalue + '"'
    )


@pytest.mark.parametrize(
    "text",
    [
        'api_key = "test"',
        'token = os.environ["TOKEN"]',
        "password = None",
        'HF_TOKEN = "hf_secret123456"',
        'MY_PRIVATE_TOKEN = "tok-1234567890"',
        'SOME_API_KEY = "secret-key-value"',
        'tags=["gemma4", "hf_competition"]',
        "token = extract_bearer_token(request.headers)",
        "dataset `gemma-4-task-soundness-and-local-results`",
        "Risk-Aware--Development",
        "dominant_token = 'floo-afex-current'",
        "frame_token_list = prefix_close_ids + tokenizer.encode(frame_text)",
        "sanitize_secret_text = redact_token_patterns",
        '_HMAC_KEY_ENV = "OMNIMIND_CONSTITUTIONAL_HMAC_KEY"',
        '_HMAC_KEY_FILE_ENV = "OMNIMIND_CONSTITUTIONAL_HMAC_KEY_FILE"',
        (
            'SECRETS_ENV_FILE="${OMNI_SECRETS_ENV_FILE:-'
            '/root/.config/omni_colab_secrets.env}"'
        ),
        (
            '[ -z "${GITLAB_TOKEN:-}" ] && '
            '[ -n "${GLAB_FAHBRAIN_TOKEN:-}" ] && '
            'export GITLAB_TOKEN="$GLAB_FAHBRAIN_TOKEN"'
        ),
        (
            'GITLAB_CREDS="${GITLAB_TOKEN_FILE:-}"'
            'if [ -z "${GITLAB_TOKEN:-}" ] && [ -n "$GITLAB_CREDS" ] && [ -f "$GITLAB_CREDS" ]; then'
            '  GITLAB_TOKEN="$(GITLAB_CREDS="$GITLAB_CREDS" python3 -c '
            '"print(open(os.environ[\'GITLAB_CREDS\']).read().strip().split('
            '\'=\',1)[1].strip())" 2>/dev/null || true)"'
            'fi'
        ),
    ],
)
def test_clean_cases_do_not_false_positive(text: str) -> None:
    assert guard.scan_text(text) == []


def test_scan_paths_reports_rule_and_line_without_value(tmp_path: Path) -> None:
    secret = "glpat-" + "a" * 20
    path = tmp_path / "config.py"
    path.write_text('GITLAB_TOKEN = "' + secret + '"\n', encoding="utf-8")

    hits = guard.scan_paths([path])
    assert hits
    found_path, hit = hits[0]
    assert found_path == path
    assert hit.rule == "gitlab_token"
    assert hit.line == 1
    assert secret not in repr(hits)


def test_append_log_has_rule_line_and_no_values(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("OMNI_GUARD_LOG_DIR", str(tmp_path))
    log = tmp_path / "guard.jsonl"
    guard._append_log(log, [(Path("x.py"), guard.Hit("gitlab_token", 3))])

    event = json.loads(log.read_text(encoding="utf-8").strip())
    assert event["event"] == "guard.secret_blocked"
    assert event["file"] == "x.py"
    assert event["rule"] == "gitlab_token"
    assert event["line"] == 3
    assert "value" not in event


def test_append_log_rejects_outside_allowed_roots(tmp_path: Path, monkeypatch) -> None:
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    monkeypatch.setenv("OMNI_GUARD_LOG_DIR", str(allowed))
    monkeypatch.setenv("OMNI_STATE_DIR", str(tmp_path / "state"))
    outside = tmp_path / "outside" / "guard.jsonl"
    with pytest.raises(ValueError, match="outside allowed roots"):
        guard._append_log(outside, [])


def test_all_tracked_tree_is_clean() -> None:
    # Regressão: o guard não deve acusar o próprio repório (nem fixtures).
    assert guard.main(["--all", "--quiet"]) == 0