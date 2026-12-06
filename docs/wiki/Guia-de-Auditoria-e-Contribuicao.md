# Guia de Auditoria, Reprodução & Contribuição / Audit, Reproduction & Contribution Guide

## 1. Fronteira Arquitetural (`i5` vs VM L4)
- **Host soberano (`omnimind-kilombo-sovereign`):** abriga `AdmissibilityRegistry` (`3a-R`), `admissibility_federation.py` (`IntegrationLoopGate` sombra) e `mesh_tpm_latest.json`.
- **VM L4 (`omni_worker`):** testbed dual-brain (`26B@80K + E4B@8K`), `kernel_daemon`, `integration_loop`, `soma/gpu_wear.py`, `omni_code_index` (FAISS 768D/384D) e portal GitHub Pages.

## 2. Como Reproduzir e Testar / How to Reproduce & Test
```bash
# Suíte hermética / Hermetic test suite
pytest -q tests/

# Busca semântica no código (FAISS 768D colibri-embed-ptbr + 384D)
python3 scripts/code_index_search.py "gpu wear arrhenius gate"

# Reprodução do batch_20 (500 casos, requer :8098 e :8099)
PYTHONPATH=src python3 scripts/cosmo_queue_10k.py --run-batch 20 --erika-mode cognitive_gate --out-dir data/cosmo_repro
```

## 3. Pedidos Abertos de Auditoria & Contribuição / Open Audit & Contribution Calls
1. **Calibração física (`soma/gpu_wear.py`):** revisão independente de `WearCalibration` (`Ea = 0.0201 eV` EDLC vs silício/BGA) e limiares de histerese em séries longas de GPU.
2. **Reprodução independente (`batch_20` / `N=10.000`):** validar seletividade, taxa de resgate e `chi_eff` em outra L4/A10/A100.
3. **Forense dos Parquets `gemelo`:** auditar os 3 SHA-256 em `fabricioslv/omnimind-retired-bodies/sovereign_gemelo_runtime/parquet_20261206/` e investigar saturação de `dominant_affect_token` / `h_phase_lock`.
4. **Fase 3 borromeana (`3a-O` completo):** ensaio pareado `gate ON` vs `gate OFF` no `IntegrationLoopGate` sobre `mesh_tpm` no host `i5`.

*Links:* [AUDIT_AND_SUPPORT.md](../blob/master/AUDIT_AND_SUPPORT.md) · [KILO_README_MAIN.md](../blob/master/docs/audits/judges_docs_wiki_20261206/KILO_README_MAIN.md) · [DEVIN_WIKI.md](../blob/master/docs/audits/judges_docs_wiki_20261206/DEVIN_WIKI.md)
