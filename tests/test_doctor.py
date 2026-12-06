"""Hermetic tests for agency.doctor (stall detection, Gemma diagnosis, CLI dispatch)."""

from __future__ import annotations

from omni_coworker.agency import doctor


def test_is_daemon_stalled():
    stalled, age = doctor.is_daemon_stalled({"interval_s": 60.0, "last_ts": 100.0}, now=300.0)
    assert stalled is True and age == 200.0
    stalled2, age2 = doctor.is_daemon_stalled({"interval_s": 60.0, "last_ts": 250.0}, now=300.0)
    assert stalled2 is False and age2 == 50.0


def test_check_and_preserve_diagnoses_and_dispatches_on_stall(monkeypatch, tmp_path):
    class _FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"interval_s": 60.0, "cycles": 8107, "errors": 0, "last_ts": 100.0}

    class _FakeClient:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def get(self, url):
            return _FakeResp()

    monkeypatch.setattr(doctor.httpx, "Client", _FakeClient)
    monkeypatch.setattr(doctor, "DOCTOR_LATEST", tmp_path / "doctor_latest.json")
    monkeypatch.setattr(doctor, "ask_gemma_diagnosis", lambda st, log: "PyPhi fork deadlock")
    monkeypatch.setattr(doctor, "dispatch_to_cli", lambda diag: "devin:ok")
    res = doctor.check_and_preserve(dispatch=True)
    assert res["stalled"] is True
    assert res["diagnosis"] == "PyPhi fork deadlock"
    assert res["dispatched"] == "devin:ok"
    assert (tmp_path / "doctor_latest.json").is_file()
