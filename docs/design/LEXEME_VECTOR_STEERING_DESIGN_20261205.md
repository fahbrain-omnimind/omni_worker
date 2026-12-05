# Lexeme / Lalangue Machine-to-Machine Vector Steering Design (`erika_gguf_server`)

- **Date (UTC)**: 2026-12-05
- **Scope**: Constituting the somatic/linguistic machine-to-machine channel between the Sovereign Kernel (`omnimind-kilombo-sovereign` 15-face `VECTOR_FACES` lexemes, proximity kNN, and acoustic/orbital descriptors) and the multimodal Gemma-4 `erika_gguf_server` (`llama-server` + `vendor/llama_cb_eval.patch`).
- **Epistemic Status**: `[DERIVADO]` architectural specification grounded in `[DADO]` from `/content/omnimind-kilombo-sovereign` (`machine_state_lexeme_weaver.py`, `symbolic_body_lexeme_scanner.py`, `lexeme_ebpf_bridge.py`, `mpc_bulk_transatlantic_weaver.py`) and `src/omni_coworker/server/erika_gguf_server.py`.

---

## 1. Canonical 15-Face Lexeme Vector (`VECTOR_FACES`)

Across the sovereign codebase, a lexeme/lalangue state is represented as a fixed 15-dimensional semantic vector (not an arbitrary text embedding):

```text
VECTOR_FACES = (
    "phi", "maat", "aleph", "zeta", "lambda",
    "psi", "sigma", "omega", "gamma", "plit",
    "axe", "epsilon", "isfet", "rekh", "seshet",
)
```

- **Lexical/somatic source**: mean of 15D vectors from `lexeme_bootstrap` / `lexeme_corpus` or kNN summary in Qdrant (`langue_simbolico_corporal`, `size=15, COSINE`).
- **Acoustic / orbital source**: mapped onto the same 15 faces (z-scored per face) or supplied directly as a full hidden-dimension vector.

---

## 2. Projection & Binary IPC Contract (`OMNI_SERVER_STEER_BIN`)

The patched `llama-server` (`vendor/llama_cb_eval.patch`) reads steering tensors from `OMNI_SERVER_STEER_BIN` (`/tmp/omni_llama_steer_{port}.bin`) with atomic replacement:

- **Header**: `struct.pack("<iif", n_layers, hidden_dim, float(alpha))` (12 bytes)
- **Payload**: C-contiguous `float32` array of shape `(n_layers, hidden_dim)` (`0.0` on non-target layers).
- **15D → `d_model` projection**: deterministic semi-orthogonal matrix $W \in \mathbb{R}^{15 \times d_{\text{model}}}$ (QR-orthonormalized from a fixed seed, or a learned offline projector matrix) so $\|W v\|_2 = \|v\|_2$, with mandatory `norm_clip` before writing.

### Endpoints in `erika_gguf_server.py`
- **`POST /erika/steer/load`**: accepts `{faces_15d | vectors, target_layers, alpha, tag, sham_mode, seed, norm_clip}` where `sham_mode ∈ {"none", "permute_faces", "random_norm_matched"}`. Writes `_SERVER_STEER_BIN` atomically and records `tag`/`sham_mode` in server state.
- **`GET /erika/steer/status`**: returns active state, `tag`, `sham_mode`, `alpha`, `target_layers`, `n_layers`, `hidden_dim`, `vector_norm`, and `faces_order`.
- **`DELETE /erika/steer`**: clears `_SERVER_STEER_BIN` and resets active vector steering state.

---

## 3. Falsifiable Experimental Protocols (Future Batteries)

1. **Protocol A — Lexical Direction vs. Matched Shams**:
   - Arms: `real` (5 target lexemes), `sham_1` (5 same-domain lexemes matched in `phi`), `sham_2` (`sham_mode="permute_faces"`, preserving exact norm/mean/spectrum while breaking face alignment), and `baseline` (`alpha = 0`).
   - Primary outcomes: semantic cosine shift toward lexeme definition, `cb_eval` deltas (`chi_eff_mean`, `pr_traj`, `contract_drift`, `unique_ratio`), and lexeme/root emergence rate.
   - Falsification: if `real - sham_1` stays within pre-registered equivalence bounds (`±0.02` cosine, `±0.05` `chi_eff`), or if `real` and `sham_2` shift identically (norm-only effect).

2. **Protocol B — Proximity kNN / Acoustic Context vs. Destroyed Similarity**:
   - Arms: real 15D kNN summary vs. label-permuted kNN vs. norm-matched random sham (`sham_mode="random_norm_matched"`) vs. no injection.
   - Mandatory negative sanity check: domain-irrelevant acoustic steering must not move factual accuracy; if it does, the harness is confounded.
