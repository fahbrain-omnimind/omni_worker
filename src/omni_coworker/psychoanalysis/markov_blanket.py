"""markov_blanket.py — Poincaré Markov blanket + PyPhi-ready TPM.

English: faithful port of the sovereign's clinical Markov blanket
dynamics (poincare_markov_blanket.py + simulate_prior_conflict_hyperbolic.py,
livro §19/B§9). Belief μ evolves on the Poincaré disk via Möbius addition,
modulated by resistance r, permeability, transference axis τ, under a
therapeutic-ambiguity gain α.

The blanket supplies what PyPhi needs and generic telemetry lacks:
PRINCIPLED elements (FEP partition: internal {M,R,T} vs external {Z}
coupled through sensory error + active prediction channels) and a real
transition structure. The 4 causal nodes → 16 states → coarse-grained
TPM (Monte Carlo over consistent microstates) → exact Φ within PyPhi's
~10-node ceiling. This is the only scale at which IIT is computable
here — the blanket boundary, not the whole runtime.

pt-BR: port fiel da dinâmica do Markov blanket soberano. O blanket dá
elementos principiados (partição FEP) + estrutura de transição — o
requisito do PyPhi que telemetria genérica não tem. TPM coarse-grained
via Monte Carlo; Φ exato factível a 4 nós.

Labels (OW-MATH-001): the TPM is [PRX-data]; Φ computed by PyPhi on it
is [EXP] — a real IIT-3.0 computation over a coarse-grained abstraction
of the blanket dynamics, never a consciousness measure of the worker.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from omni_coworker.soma.real_noise import RealNoiseStream

# Node order — the blanket's minimal causal organs (4-node core).
# Z = external world (EXOGENOUS OPEN-LOOP DRIVER: no active or internal
# states return to Z; Z evolves via its own persistence/regime flip).
NODES = ("Z", "M", "R", "T")
# 6-node: the blanket's own channels become elements — E sensory error
# relay and P permeability gate (FEP: internal {M,R,T} / blanket {E,P}
# / external {Z}). The E bridge can integrate Z into the complex.
# Z remains an EXOGENOUS OPEN-LOOP DRIVER (no active states return to Z).
NODES6 = ("Z", "E", "M", "R", "T", "P")

# Sovereign constants (simulate_prior_conflict_hyperbolic.py —
# DO NOT tune: they reproduce the livro §19/B§9 simulation).
TARGET = np.array([0.6, 0.4])          # prior_target
ETA = 0.25                            # base learning rate
DECAY = 0.88                          # resistance decay λ
RHO = 0.15                            # resistance gain ρ
ETA_TRANS = 0.08                      # transference learning rate
TAU0 = np.array([0.8, -0.2])          # initial transference axis
Z_FLIP_P = 0.03                       # P(world-regime flip)/step (~t=30 shift, Markovized)
NOISE_STD = 0.03                      # sovereign noise magnitude (Markov-safe stochastic)

# Binarization thresholds — the sovereign's own classification constants.
Z_THRESH = 0.3    # z[0] regime split (early [0.1,-0.1] vs late [0.62,0.38])
M_THRESH = 0.3    # dH(mu, target) — "Nova crença estabilizada" criterion
R_THRESH = 0.4    # "Resistance" criterion
E_THRESH = 0.3    # "Symptomatic regression" error criterion (observable)


def mobius_add(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Möbius addition in the Poincaré disk (|x|<1)."""
    u = np.asarray(u, dtype=float)
    v = np.asarray(v, dtype=float)
    uv = float(np.dot(u, v))
    uu = float(np.dot(u, u))
    vv = float(np.dot(v, v))
    num = (1 + 2 * uv + vv) * u + (1 - uu) * v
    den = 1 + 2 * uv + uu * vv
    return num / max(den, 1e-12)


def hyperbolic_dist(u: np.ndarray, v: np.ndarray) -> float:
    """Poincaré disk distance."""
    u = np.asarray(u, dtype=float)
    v = np.asarray(v, dtype=float)
    diff = u - v
    num = 2.0 * float(np.dot(diff, diff))
    den = (1.0 - float(np.dot(u, u))) * (1.0 - float(np.dot(v, v)))
    arg = 1.0 + num / max(den, 1e-12)
    return float(np.arccosh(max(1.0, arg)))


@dataclass
class BlanketState:
    """Continuous microstate of the clinical blanket."""
    mu: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0]))
    r: float = 0.0
    tau: np.ndarray = field(default_factory=lambda: TAU0.copy())


def blanket_step(state: BlanketState, z: np.ndarray, alpha: float,
                 noise: np.ndarray, rng: np.random.Generator,
                 closed_loop: bool = False) -> tuple[BlanketState, dict]:
    """One dynamics step — sovereign-faithful.

    English: observation → prediction error → Möbius belief update →
    transference/resistance/permeability. Returns new state + observables.
    z flips regime with probability Z_FLIP_P (Markov version of the
    deterministic t=30 shift in the sovereign sim). When closed_loop=True,
    internal resistance modulates Z flip probability (active feedback).
    """
    z = np.asarray(z, dtype=float)
    eff_flip = max(0.02, min(0.5, Z_FLIP_P * (0.5 + state.r))) if closed_loop else Z_FLIP_P
    if rng.random() < eff_flip:
        z = np.array([0.62, 0.38]) if z[0] <= Z_THRESH else np.array([0.1, -0.1])

    y = z + noise
    y_hat = state.mu * (1.0 - 0.25 * state.r)
    error = y - y_hat
    error_mag = float(np.linalg.norm(error))

    mu_norm_sq = float(np.dot(state.mu, state.mu))
    error_l1 = error + state.tau * (1.0 - mu_norm_sq)
    tau_next = state.tau + ETA_TRANS * error_l1
    m = float(np.linalg.norm(tau_next))
    if m > 0.0:
        state.tau = (tau_next / m) * 0.8

    if alpha > 0.7:
        permeability = 0.1 + 0.8 * abs(math.sin(rng.random() * math.pi))
    else:
        permeability = 0.5 * (1.0 - alpha) + 0.4 * (1.0 - state.r)
    permeability = max(0.05, min(0.95, permeability))

    gain = 1.0 / (1.0 + state.r * 1.8) * (1.0 - alpha * 0.6)
    state.mu = mobius_add(state.mu, ETA * gain * error)

    phi_res = max(0.0, float(np.dot(error, state.tau))) ** 2
    state.r = max(0.0, min(1.0, DECAY * state.r + RHO * phi_res))

    observ = {
        "error": error, "error_mag": error_mag,
        "permeability": permeability, "gain": gain,
        "dH": hyperbolic_dist(state.mu, TARGET),
        "z": z,  # world state actually used (post-flip)
    }
    return state, observ


def _error_mag0(z: np.ndarray, mu: np.ndarray, r: float) -> float:
    """Expected (noiseless) prediction error — the E observable."""
    return float(np.linalg.norm(z - mu * (1.0 - 0.25 * r)))


def _permeability0(alpha: float, r: float) -> float:
    """Expected permeability given (alpha, r) — the P observable."""
    p = 0.5 * (1.0 - alpha) + 0.4 * (1.0 - r)
    return max(0.05, min(0.95, p))


def binarize(z: np.ndarray, state: BlanketState, observ: dict,
             alpha: float = 0.35, nodes6: bool = False) -> tuple:
    """Continuous microstate → node bits.

    English: the coarse-graining map — each bit is a sovereign-defined
    clinical threshold, not an arbitrary discretization. nodes6 adds
    E (error channel) and P (permeability gate) as elements. For alpha > 0.7
    (stochastic permeability regime), uses the realized observ["permeability"]
    when present so P does not collapse to constant 0.
    """
    perm_val = (
        float(observ["permeability"])
        if alpha > 0.7 and "permeability" in observ
        else _permeability0(alpha, state.r)
    )
    base = (
        int(z[0] > Z_THRESH),
        int(_error_mag0(z, state.mu, state.r) > E_THRESH),
        int(observ["dH"] <= M_THRESH),
        int(state.r >= R_THRESH),
        int(state.tau[0] > 0.0),
        int(perm_val >= 0.5),
    )
    if nodes6:
        return base
    return (base[0], base[2], base[3], base[4])


def _sample_consistent(bits: tuple, rng: np.random.Generator,
                       alpha: float = 0.35,
                       max_tries: int = 6000) -> tuple:
    """Rejection-sample a continuous (z, mu, r, tau) matching node bits.

    English: accepts 4-bit (Z,M,R,T) or 6-bit (Z,E,M,R,T,P) tuples —
    the E and P bits constrain the joint (z,mu,r) via the noiseless
    error/permeability observables, so rejection happens on the full
    constraint set, not independently per node.
    """
    n = len(bits)
    if n == 6:
        zb, eb, mb_, rb, tb, pb = bits
    elif n == 4:
        zb, mb_, rb, tb = bits
        eb = pb = None
    else:
        raise ValueError(f"bits must be 4 or 6, got {n}")
    for _ in range(max_tries):
        if zb:
            z = np.array([0.62, 0.38]) + rng.normal(0, 0.05, 2)
            if z[0] <= Z_THRESH:
                continue
        else:
            z = np.array([0.1, -0.1]) + rng.normal(0, 0.05, 2)
            if z[0] > Z_THRESH:
                continue
        while True:
            mu = rng.uniform(-0.9, 0.9, 2)
            if np.dot(mu, mu) < 0.9 ** 2:
                break
        r = float(rng.uniform(R_THRESH, 1.0) if rb
                  else rng.uniform(0.0, R_THRESH))
        # joint constraints from the channel bits
        if eb is not None and (_error_mag0(z, mu, r) > E_THRESH) != bool(eb):
            continue
        if pb is not None and alpha <= 0.7 and \
                (_permeability0(alpha, r) >= 0.5) != bool(pb):
            continue
        if (hyperbolic_dist(mu, TARGET) <= M_THRESH) != bool(mb_):
            continue
        th = rng.uniform(0, 2 * math.pi)
        tau = np.array([math.cos(th), math.sin(th)]) * 0.8
        if (tau[0] > 0.0) != bool(tb):
            continue
        st = BlanketState(mu=mu, r=r)
        st.tau = tau
        return z, st
    raise RuntimeError(f"no consistent microstate for bits {bits}")


def build_tpm(alpha: float, k: int = 600, seed: int = 0,
              nodes6: bool = False,
              unreachable_policy: str = "absorbing_self_loop",
              closed_loop: bool = False) -> tuple[np.ndarray, np.ndarray, dict]:
    """Coarse-grained TPM over the blanket nodes via Monte Carlo.

    unreachable_policy:
      - "absorbing_self_loop" (legacy default): joint[s, s] = 1.0 (creates
        absorbing components with eigenvalue 1 and can inflate PyPhi Phi).
      - "mean_reachable" (recommended for PyPhi): fills unreachable rows with
        the mean transition distribution across reachable states (unique
        ergodic eigenvalue 1, avoids artificial deterministic counterfactuals).
      - "uniform_reachable": uniform over reachable states only.
      - "uniform": uniform over all 2^n states.
    """
    valid_policies = {"absorbing_self_loop", "mean_reachable", "uniform_reachable", "uniform"}
    if unreachable_policy not in valid_policies:
        raise ValueError(f"unreachable_policy must be one of {sorted(valid_policies)}, got {unreachable_policy!r}")

    rng = np.random.default_rng(seed)
    real_noise = RealNoiseStream(source="auto")
    n = len(NODES6) if nodes6 else len(NODES)
    n_states = 2 ** n
    joint = np.zeros((n_states, n_states))
    unreachable: list[int] = []
    for s_idx in range(n_states):
        bits = tuple((s_idx >> (n - 1 - i)) & 1 for i in range(n))
        counts = np.zeros(n_states)
        tried = 0
        for _ in range(k):
            try:
                z, st = _sample_consistent(bits, rng, alpha)
            except RuntimeError:
                tried += 1
                if tried > 3:
                    break
                continue
            noise = real_noise.next_vector(2, NOISE_STD)
            st2, obs = blanket_step(st, z, alpha, noise, rng, closed_loop=closed_loop)
            nxt = binarize(obs["z"], st2, obs, alpha=alpha, nodes6=nodes6)
            n_idx = sum(b << (n - 1 - i) for i, b in enumerate(nxt))
            counts[n_idx] += 1
        total = counts.sum()
        if total > 0:
            joint[s_idx] = counts / total
        else:
            unreachable.append(s_idx)

    reachable = [s for s in range(n_states) if s not in set(unreachable)]
    if unreachable:
        if unreachable_policy == "absorbing_self_loop":
            for s_idx in unreachable:
                joint[s_idx, s_idx] = 1.0
        elif unreachable_policy == "mean_reachable" and reachable:
            mean_row = joint[reachable].mean(axis=0)
            row_sum = float(mean_row.sum())
            fill = mean_row / row_sum if row_sum > 0 else np.full(n_states, 1.0 / n_states)
            for s_idx in unreachable:
                joint[s_idx] = fill
        elif unreachable_policy == "uniform_reachable" and reachable:
            fill = np.zeros(n_states)
            fill[reachable] = 1.0 / len(reachable)
            for s_idx in unreachable:
                joint[s_idx] = fill
        else:
            fill = np.full(n_states, 1.0 / n_states)
            for s_idx in unreachable:
                joint[s_idx] = fill

    # state-by-node marginals: sbn[s][j] = P(node j ON at t+1 | s)
    sbn = np.zeros((n_states, n))
    for s_idx in range(n_states):
        for j in range(n):
            sbn[s_idx, j] = sum(joint[s_idx, ns] for ns in range(n_states)
                                if (ns >> (n - 1 - j)) & 1)

    conv_desc = (
        "absorbing_self_loop: unreachable states receive joint[s, s] = 1.0 "
        "(legacy; creates absorbing components with lambda=1 — use "
        "unreachable_policy='mean_reachable' and reachable_stationary_distribution() "
        "for PyPhi sensitivity control)."
        if unreachable_policy == "absorbing_self_loop"
        else f"{unreachable_policy}: unreachable rows filled without absorbing self-loops."
    )
    return joint, sbn, {
        "unreachable": unreachable,
        "unreachable_count": len(unreachable),
        "unreachable_policy": unreachable_policy,
        "closed_loop": closed_loop,
        "open_loop_driver": None if closed_loop else "Z",
        "driver_explanation": (
            "Closed-loop mode: active resistance/permeability modulates Z flip probability."
            if closed_loop
            else (
                "Z is an exogenous open-loop driver (no active or internal states "
                "return to Z in connectivity_matrix); it drives the blanket via "
                "the sensory error channel E."
            )
        ),
        "self_loop_convention": conv_desc,
        "nodes_order": NODES6 if nodes6 else NODES,
        "total_states": n_states,
    }


def reachable_stationary_distribution(
    joint: np.ndarray,
    unreachable: list[int] | set[int] | None = None,
    max_iter: int = 2000,
    tol: float = 1e-12,
) -> np.ndarray:
    """Compute stationary distribution strictly over reachable states."""
    n_states = joint.shape[0]
    unreach_set = set(unreachable or [])
    reach = [s for s in range(n_states) if s not in unreach_set]
    pi = np.zeros(n_states, dtype=float)
    if not reach:
        return np.full(n_states, 1.0 / n_states)
    sub = joint[np.ix_(reach, reach)]
    row_sums = sub.sum(axis=1, keepdims=True)
    sub = np.where(row_sums > 0, sub / np.where(row_sums > 0, row_sums, 1.0), 1.0 / len(reach))
    v = np.full(len(reach), 1.0 / len(reach), dtype=float)
    for _ in range(max_iter):
        v_next = v @ sub
        if float(np.abs(v_next - v).sum()) < tol:
            v = v_next
            break
        v = v_next
    s = float(v.sum())
    pi[reach] = v / s if s > 0 else 1.0 / len(reach)
    return pi


def blanket_screening_diagnostics(
    joint: np.ndarray,
    unreachable: list[int] | None = None,
    nodes6: bool = True,
) -> dict[str, float]:
    """Quantify conditional mutual information I(I; Z | B) for screening-off audit ([F-14]).

    For nodes6=True (Z, E, M, R, T, P): Z={0}, B={1, 5}, I={2, 3, 4}.
    Returns stationary I(I_t; Z_t), I(I_t; Z_t | B_t), and dynamic I(I_{t+1}; Z_t | I_t, B_t)
    in bits (0.0 indicates exact screening-off).
    """
    if not nodes6:
        raise ValueError("blanket_screening_diagnostics requires nodes6=True (Z,E,M,R,T,P)")
    n_states = joint.shape[0]
    if n_states != 64:
        raise ValueError(f"expected 64 states for nodes6=True, got {n_states}")

    pi = reachable_stationary_distribution(joint, unreachable)

    def _bits(s: int) -> tuple[int, int, int]:
        z = (s >> 5) & 1
        b = (((s >> 4) & 1) << 1) | (s & 1)  # (E, P)
        i_state = (s >> 1) & 0b111            # (M, R, T)
        return z, b, i_state

    # Stationary joint P(Z_t, B_t, I_t)
    p_zbi = np.zeros((2, 4, 8), dtype=float)
    for s in range(n_states):
        if pi[s] > 0:
            z, b, i_s = _bits(s)
            p_zbi[z, b, i_s] += pi[s]

    p_zi = p_zbi.sum(axis=1)
    p_z = p_zi.sum(axis=1)
    p_i = p_zi.sum(axis=0)
    mi_iz = 0.0
    for z in range(2):
        for i_s in range(8):
            if p_zi[z, i_s] > 1e-15:
                mi_iz += p_zi[z, i_s] * math.log2(p_zi[z, i_s] / (p_z[z] * p_i[i_s]))

    p_b = p_zbi.sum(axis=(0, 2))
    p_zb = p_zbi.sum(axis=2)
    p_bi = p_zbi.sum(axis=0)
    cmi_iz_b = 0.0
    for z in range(2):
        for b in range(4):
            for i_s in range(8):
                val = p_zbi[z, b, i_s]
                if val > 1e-15 and p_b[b] > 1e-15:
                    cmi_iz_b += val * math.log2((val * p_b[b]) / (p_zb[z, b] * p_bi[b, i_s]))

    # Dynamic I(I_{t+1}; Z_t | I_t, B_t) under stationary pi
    p_dyn = np.zeros((2, 4, 8, 8), dtype=float)  # (z_t, b_t, i_t, i_{t+1})
    for s in range(n_states):
        if pi[s] <= 1e-15:
            continue
        z, b, i_s = _bits(s)
        for ns in range(n_states):
            prob = pi[s] * joint[s, ns]
            if prob > 1e-15:
                _, _, i_next = _bits(ns)
                p_dyn[z, b, i_s, i_next] += prob

    p_bi_d = p_dyn.sum(axis=(0, 3))
    p_zbi_d = p_dyn.sum(axis=3)
    p_bi_inext = p_dyn.sum(axis=0)
    cmi_dyn = 0.0
    for z in range(2):
        for b in range(4):
            for i_s in range(8):
                for i_n in range(8):
                    val = p_dyn[z, b, i_s, i_n]
                    if val > 1e-15 and p_bi_d[b, i_s] > 1e-15:
                        cmi_dyn += val * math.log2(
                            (val * p_bi_d[b, i_s]) / (p_zbi_d[z, b, i_s] * p_bi_inext[b, i_s, i_n])
                        )

    return {
        "mi_internal_z_bits": round(float(max(0.0, mi_iz)), 6),
        "cmi_internal_z_given_blanket_bits": round(float(max(0.0, cmi_iz_b)), 6),
        "cmi_next_internal_z_given_internal_blanket_bits": round(float(max(0.0, cmi_dyn)), 6),
    }


def connectivity_matrix(nodes6: bool = False, closed_loop: bool = False) -> np.ndarray:
    """Directed effective connectivity at node grain (from→to).

    When closed_loop=False (default), Z is an OPEN-LOOP DRIVER (column 0 has
    only the Z→Z persistence loop). When closed_loop=True, active feedback
    (P→Z in 6-node or R→Z in 4-node) closes the blanket loop onto Z.
    """
    if nodes6:
        # order Z E M R T P; cm[i][j] = i → j
        cm = np.array([
            [1, 1, 1, 1, 1, 0],   # Z → Z,E,M,R,T (world → error relay)
            [0, 0, 1, 1, 1, 0],   # E → M,R,T (sensory → internal)
            [0, 1, 1, 1, 1, 0],   # M → E,M,R,T (prediction → error)
            [0, 1, 1, 1, 1, 1],   # R → E,M,R,T,P (gain+distort+perm)
            [0, 0, 0, 1, 1, 0],   # T → R,T (alignment + persistence)
            [0, 0, 0, 0, 0, 0],   # P → nothing (effect-pure readout)
        ], dtype=float)
        if closed_loop:
            cm[5, 0] = 1.0  # P → Z active feedback
        return cm
    # order Z M R T; cm[i][j] = i → j
    cm = np.array([
        [1, 1, 1, 1],   # Z → Z,M,R,T (via sensory error channel)
        [0, 1, 1, 1],   # M → M,R,T (prediction → error)
        [0, 1, 1, 1],   # R → M,R,T (gain + distortion)
        [0, 0, 1, 1],   # T → R,T (resistance alignment + persistence)
    ], dtype=float)
    if closed_loop:
        cm[2, 0] = 1.0  # R → Z active feedback
    return cm
