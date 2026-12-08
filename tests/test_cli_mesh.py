"""cli_mesh — /proc exteroception scan + heartbeat registration."""


def _mk_proc(tmp_path, entries):
    for pid, comm in entries:
        d = tmp_path / str(pid)
        d.mkdir()
        (d / "comm").write_text(comm)
    return tmp_path


def test_scan_external_clis_detects_known(tmp_path):
    from omni_coworker.agency import cli_mesh
    proc = _mk_proc(tmp_path, [(100, "devin"), (101, "bash"),
                               (102, "kilo"), (103, "python"),
                               (104, "hermes")])
    out = cli_mesh.scan_external_clis(proc)
    assert [r["cli"] for r in out] == ["devin", "hermes", "kilo"]
    assert {r["pid"] for r in out} == {100, 102, 104}


def test_scan_external_clis_empty_dir(tmp_path):
    from omni_coworker.agency import cli_mesh
    assert cli_mesh.scan_external_clis(tmp_path) == []
    assert cli_mesh.scan_external_clis(tmp_path / "missing") == []


def test_scan_register_active_heartbeat(monkeypatch):
    from omni_coworker.agency import cli_mesh
    cli_mesh._LAST_SEEN.clear()
    monkeypatch.setattr(cli_mesh, "scan_external_clis",
                        lambda: [{"cli": "devin", "pid": 100,
                                  "comm": "devin", "ts": 1.0}])
    calls = []
    monkeypatch.setattr(cli_mesh, "register_activity",
                        lambda cli, pid, activity, meta=None:
                        calls.append(cli) or {"cli": cli})
    out = cli_mesh.scan_register_active(heartbeat_s=300.0)
    assert [r["cli"] for r in out] == ["devin"] and calls == ["devin"]
    # segundo scan dentro do heartbeat → não registra de novo
    cli_mesh.scan_register_active(heartbeat_s=300.0)
    assert calls == ["devin"]
    cli_mesh._LAST_SEEN.clear()
