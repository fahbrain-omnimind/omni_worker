"""kernel_daemon.metastability — s_meta/c_soma/angst/corroboration."""


def _bundle(psi=0.0, cpu=10.0, vram=(10.0, 20.0), temp=60.0, power=60.0,
            homeo="optimal", producing=True, dur=2.0):
    return {"soma": {"psi_io_some": psi, "psi_mem_some": psi,
                     "psi_cpu_some": psi, "cpu_percent": cpu,
                     "gpu_vram_used_gb": vram[0], "gpu_vram_total_gb": vram[1],
                     "gpu_temp_c": temp, "gpu_power_w": power},
            "homeostasis": {"state": homeo}, "producing": producing,
            "phi_meta": {"pressure_load": 0.2, "cohesion": 0.8},
            "duration_s": dur}


def test_payload_shape():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    out = mt.cycle(_bundle())
    for k in ("s_meta", "coherence_now", "m_t", "c_soma", "corroboration",
              "angst", "channels", "window"):
        assert k in out
    assert out["m_t"]["producing"] is True
    assert out["c_soma"]["c_soma"] > 0
    assert "não índice de Kelso" in out["note"]


def test_s_meta_dispersion():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    # canais travados (todos iguais) → coherence ~1 constante → s_meta ~0
    for _ in range(10):
        mt.cycle(_bundle(psi=50.0, cpu=50.0, vram=(10.0, 20.0), temp=58.5))
    locked = mt.cycle(_bundle(psi=50.0, cpu=50.0, vram=(10.0, 20.0), temp=58.5))
    # canais dispersos alternando → coherence oscila → s_meta > locked
    mt._reset()
    for i in range(10):
        psi = 90.0 if i % 2 else 0.0
        mt.cycle(_bundle(psi=psi, cpu=50.0, vram=(19.0, 20.0) if i % 2 else (5.0, 20.0), temp=80.0 if i % 2 else 40.0))
    varied = mt.cycle(_bundle())
    assert (varied["s_meta"] or 0) > (locked["s_meta"] or 0)


def test_angst_counts_degraded_run():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    for _ in range(3):
        out = mt.cycle(_bundle(homeo="warning"))
    assert out["angst"] == 3
    out = mt.cycle(_bundle(homeo="optimal"))
    assert out["angst"] == 0
    mt._reset()


def test_corroboration():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    out = mt.cycle(_bundle(psi=80.0, cpu=80.0, vram=(18.0, 20.0), temp=85.0))
    assert out["corroboration"] > 0.7
    mt._reset()


def test_missing_channels():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    out = mt.cycle({"soma": {}, "homeostasis": {}, "duration_s": 1.0})
    assert out["coherence_now"] is None and out["corroboration"] == 0.0
    mt._reset()


def _bundle_gpu(name=None, util=30.0, **kw):
    b = _bundle(**kw)
    b["soma"]["gpu_name"] = name
    b["soma"]["gpu_util_percent"] = util
    return b


def test_capacity_envelope_autodetect():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    out = mt.cycle(_bundle_gpu(name="NVIDIA L4", power=40.0))
    assert out["capacity"]["gpu_tdp_w"] == 72.0
    assert out["capacity"]["source"] == "gpu:L4"
    assert out["capacity"]["machine_tier"] == "tier2_l4"
    # 40W em L4=72W → power pressure 0.55 (não 0.25 do default 160W)
    assert abs(out["c_soma"]["power"] - 40.0 / 72.0) < 0.01
    out = mt.cycle(_bundle_gpu(name="NVIDIA A100-SXM4-80GB", power=40.0))
    assert out["capacity"]["gpu_tdp_w"] == 400.0
    assert abs(out["c_soma"]["power"] - 0.1) < 0.01
    mt._reset()


def test_machine_envelope_full():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    b = _bundle_gpu(name="NVIDIA L4")
    b["soma"].update({"cpu_count": 8, "cpu_count_physical": 4,
                      "ram_total_gb": 56.9,
                      "virt": {"container": True, "vm": "kvm",
                               "platform": "colab-family"}})
    cap = mt.cycle(b)["capacity"]
    assert cap["cpu_threads"] == 8 and cap["cpu_cores"] == 4
    assert cap["ram_total_gb"] == 56.9
    assert cap["virt_container"] is True
    assert cap["virt_platform"] == "colab-family"
    # sem GPU → tier cpu
    b2 = _bundle()
    b2["soma"]["gpu_vram_total_gb"] = 0.0
    assert mt.cycle(b2)["capacity"]["machine_tier"] == "cpu"
    mt._reset()


def test_capacity_env_override(monkeypatch):
    from omni_coworker.kernel_daemon import metastability as mt
    monkeypatch.setenv("OMNI_GPU_TDP_W", "250.0")
    mt._reset()
    out = mt.cycle(_bundle_gpu(name="NVIDIA L4", power=50.0))
    assert out["capacity"]["source"] == "env"
    assert abs(out["c_soma"]["power"] - 0.2) < 0.01
    mt._reset()


def test_gpu_util_is_a_channel():
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    out = mt.cycle(_bundle_gpu(name="NVIDIA L4", util=28.0))
    assert abs(out["channels"]["gpu_util"] - 0.28) < 0.001
    mt._reset()


def test_missing_homeo_freezes_angst_not_resets():
    """Telemetria de homeostasis ausente ≠ saúde: angst congela, não zera."""
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    for _ in range(3):
        mt.cycle(_bundle(homeo="warning"))
    out = mt.cycle({"soma": {}, "homeostasis": {}, "duration_s": 1.0})
    assert out["angst"] == 3 and out["m_t"]["homeo_state"] is None
    mt._reset()


def test_angst_tonic_never_zero_when_alive():
    """Vida sem angústia não existe: tônico >0 com telemetria viva; None=flatline."""
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    out = mt.cycle(_bundle(homeo="optimal", cpu=5.0, psi=1.0))
    assert out["angst"] == 0                     # run episódico zerado (saúde)
    assert out["angst_tonic"] is not None
    assert out["angst_tonic"] >= 0.03            # basal vital
    mt._reset()
    # pole saturado eleva o tônico
    out2 = mt.cycle(_bundle(homeo="optimal", cpu=95.0, psi=90.0))
    assert out2["angst_tonic"] > out["angst_tonic"]
    mt._reset()
    # sem nenhuma telemetria → flatline honesto
    out3 = mt.cycle({"soma": {}, "duration_s": 1.0})
    assert out3["angst_tonic"] is None
    mt._reset()


def test_angst_tonic_accumulates_run_term():
    """Run degradado alimenta o tônico como termo, não como todo."""
    from omni_coworker.kernel_daemon import metastability as mt
    mt._reset()
    mt.cycle(_bundle(homeo="optimal", cpu=50.0))
    base = mt.cycle(_bundle(homeo="optimal", cpu=50.0))["angst_tonic"]
    for _ in range(5):
        mt.cycle(_bundle(homeo="critical", cpu=50.0))
    stressed = mt.cycle(_bundle(homeo="critical", cpu=50.0))["angst_tonic"]
    assert stressed > base
    mt._reset()
