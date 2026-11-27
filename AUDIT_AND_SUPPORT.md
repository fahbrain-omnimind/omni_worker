# How to Audit in 5 Minutes & Support Independent Research

## 1. Quick CPU-Only Verification (No GPU / No Cloud Credits Required)

You can audit the hermetic Python suite and the Rust–Python kernel parity contract on any standard Linux `x86_64` host:

```bash
# 1. Hermetic unit tests (no LLM / no GPU required)
PYTHONPATH=src python -m pytest tests/ -x -q

# 2. Rust <-> Python kernel parity gate (requires compiled PyO3 crates via scripts/build_kernel.sh)
PYTHONPATH=src python -m pytest tests/test_kernel_parity.py -v
```

To inspect the LLM–Kernel circuit coupling (`B0` baseline, `B1` shadow, `B2` active Kuramoto + Freud10D):
- [`scripts/circuit_experiment_orchestrator.py`](scripts/circuit_experiment_orchestrator.py)
- [`scripts/kernel_shadow_mode.py`](scripts/kernel_shadow_mode.py)
- [`src/omni_coworker/kernel_hooks/compute.py`](src/omni_coworker/kernel_hooks/compute.py)

## 2. How to Critique or Contribute

- **Technical critique & code review:** Open an Issue or Pull Request on [`fahbrain-omnimind/omni_worker`](https://github.com/fahbrain-omnimind/omni_worker/issues).
- **Upstream Sovereign Kernel:** [`fahbrain-omnimind/Doxihewu-OmniMind-Kernel`](https://github.com/fahbrain-omnimind/Doxihewu-OmniMind-Kernel) ([Portal](https://fahbrain-omnimind.github.io/Doxihewu-OmniMind-Kernel/)).
- **License clarity:** This repository is licensed under **Apache-2.0** ([`LICENSE`](LICENSE)).

## 3. Infrastructure & Hardware Support

This project is developed independently without institutional grants. Contributions directly sustain local hardware, open benchmarks, and reproducible public mirrors.

See [`.github/FUNDING.yml`](.github/FUNDING.yml), the repository **Sponsor** button on GitHub, or direct support channels:
- **GitHub Sponsors:** https://github.com/sponsors/fahbrain-omnimind
- **Ko-fi:** https://ko-fi.com/fahbrain_doxihewu
- **Wise:** https://wise.com/pay/me/fabriciod1324
