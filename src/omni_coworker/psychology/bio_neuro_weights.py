"""bio_neuro_weights — Bio-neuro & dendritic morphology weight resolver for the Lack Graph.

Substitui pesos manuais arbitrários no grafo dimensional de faltas por pesos
derivados da própria malha bio-neuro do ecossistema OmniMind:
  1. Coalisões distribuídas nas 7 RSNs do Conectoma Humano (HCP: VIS, SOM, DAN,
     VAN, LIM, FPN, DMN) ancoradas em Computacao_Psicanalitica_v3.2.md (§4.12);
  2. Matriz canônica 10×10 do Freud10D / `activation_beta.dendritic_morphology`
     (`load_worker_weight_matrix`, `dendritic_depth`, `morphology_score`,
     `prune_deep_connections` — Giseli de Sousa, 2012/2015);
  3. Telemetria viva de `activation_beta.dendritic_scan` (`dendritic_depth`,
     `morphology_score`, `ipr_dim_mean`, `eff_dim_ratio_mean`, `contract_drift`);
  4. Contração espectral de Banach (||W_contractive||_2 <= 0.85 < 1.0) garantindo
     decaimento monótono de Lyapunov V(x) = 0.5 * ||x||^2 sem reescala arbitrária;
  5. Gating dinâmico não-destrutivo por coerência de fase (`sovereign_kuramoto` /
     tACS / correlação quântica |ZZ|), histerese de Schmitt [0.35, 0.50]
     (`RepressionChannel` / CODEX LPC) e Contrato de Negativo Epistêmico
     (`absent_fields`, sem ruído sintético quando um canal estiver ausente).

Pure-Python (zero dependências obrigatórias de torch/numpy; integra com
`activation_beta.dendritic_morphology` e `activation_beta.dendritic_scan`
em modo fail-open quando disponíveis no runtime).
"""

from __future__ import annotations

import json
import logging
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 1. Âncoras HCP 7 RSNs (ordem: VIS, SOM, DAN, VAN, LIM, FPN, DMN)
#    Fonte: Computacao_Psicanalitica_v3.2.md (§4.12)
# ---------------------------------------------------------------------------
RSN_ORDER: tuple[str, ...] = ("VIS", "SOM", "DAN", "VAN", "LIM", "FPN", "DMN")

HCP_RSN_PROFILES: dict[str, tuple[float, ...]] = {
    #                  VIS   SOM   DAN   VAN   LIM   FPN   DMN
    "freud":     (0.00, 0.20, 0.00, 0.25, 0.55, 0.00, 0.00),  # Xi (Núcleo / Qη)
    "ferenczi":  (0.00, 0.00, 0.00, 0.00, 0.60, 0.00, 0.40),  # Upsilon (Inconsciente / cisão)
    "lacan":     (0.00, 0.00, 0.30, 0.00, 0.00, 0.50, 0.20),  # Theta (Cadeia / S(Ⱥ))
    "klein":     (0.00, 0.00, 0.00, 0.35, 0.00, 0.45, 0.20),  # Eta (Norma / EP↔D)
    "winnicott": (0.00, 0.20, 0.00, 0.30, 0.00, 0.00, 0.50),  # Kappa (Holding / fronteira)
    "dolto":     (0.45, 0.35, 0.20, 0.00, 0.00, 0.00, 0.00),  # Phi (Esquema vs Imagem)
    "groddeck":  (0.00, 0.30, 0.00, 0.50, 0.20, 0.00, 0.00),  # Omega (Interocepção / sintoma)
    "nasio":     (0.00, 0.20, 0.00, 0.45, 0.35, 0.00, 0.00),  # Omega/Xi (Dor-afeto / ruptura)
}

# Mapeamento núcleo -> índice canônico na matriz 10×10 do Freud10D / dendritic_morphology.py
# Ordem: 0=Phi, 1=Psi, 2=Omega, 3=Theta, 4=Upsilon, 5=Xi, 6=Zeta, 7=Eta, 8=Kappa, 9=Lambda
NUCLEUS_TO_FREUD10D_IDX: dict[str, int] = {
    "dolto": 0,      # Phi (Percepção / esquema corporal)
    "groddeck": 2,   # Omega (Qualidade consciente / interocepção)
    "nasio": 2,      # Omega (Dor-afeto / ruptura) — acoplado também a Xi (5)
    "lacan": 3,      # Theta (Pré-consciente / cadeia significante)
    "ferenczi": 4,   # Upsilon (Inconsciente profundo / clivagem)
    "freud": 5,      # Xi (Núcleo endógeno / Id)
    "klein": 7,      # Eta (Fronteira normativa / posição)
    "winnicott": 8,  # Kappa (Nebenmensch / transferência / holding)
}

# Profundidades dendríticas locais por núcleo (§4.12, Giseli de Sousa / Freud10D)
LOCAL_DENDRITIC_DEPTH: dict[str, float] = {
    "freud": 1.50,
    "ferenczi": 2.45,
    "lacan": 1.70,
    "klein": 1.65,
    "winnicott": 1.60,
    "dolto": 1.25,
    "groddeck": 1.40,
    "nasio": 1.45,
}

# Banda de histerese de Schmitt (RepressionChannel / CODEX LPC)
SCHMITT_LOW_DEFAULT: float = 0.35
SCHMITT_HIGH_DEFAULT: float = 0.50

# Norma espectral contrativa de Banach (Computacao_Psicanalitica_v3.2.md §4.12)
BANACH_TARGET_L2: float = 0.85


# ---------------------------------------------------------------------------
# 2. Álgebra linear em Python puro (compatível com dendritic_morphology.py)
# ---------------------------------------------------------------------------
def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na <= 1e-12 or nb <= 1e-12:
        return 0.0
    return dot / (na * nb)


def spectral_norm_l2(mat: Sequence[Sequence[float]], iters: int = 32) -> float:
    """Estima ||W||_2 via power iteration em W^T W (Python puro, determinístico)."""
    n = len(mat)
    if n == 0:
        return 0.0
    v = [1.0 / math.sqrt(n)] * n
    sigma = 0.0
    for _ in range(iters):
        wv = [sum(mat[i][j] * v[j] for j in range(n)) for i in range(n)]
        sigma = math.sqrt(sum(x * x for x in wv))
        if sigma <= 1e-12:
            return 0.0
        wtwv = [sum(mat[i][j] * wv[i] for i in range(n)) for j in range(n)]
        norm = math.sqrt(sum(x * x for x in wtwv))
        if norm <= 1e-12:
            return sigma
        v = [x / norm for x in wtwv]
    return sigma


def project_banach_ball(
    mat: Sequence[Sequence[float]],
    target_l2: float = BANACH_TARGET_L2,
) -> tuple[list[list[float]], float]:
    """Projeta matriz na bola espectral ||W||_2 <= target_l2 (< 1.0)."""
    l2 = spectral_norm_l2(mat)
    if l2 <= target_l2 or l2 <= 1e-12:
        return [list(row) for row in mat], l2
    scale = target_l2 / l2
    return [[val * scale for val in row] for row in mat], l2 * scale


def graph_dendritic_depth(mat: Sequence[Sequence[float]], edge_eps: float = 0.01) -> float:
    """Caminho médio mais curto (BFS) — espelho puro-Python de dendritic_morphology.dendritic_depth."""
    n = len(mat)
    if n <= 1:
        return 0.0
    total = 0.0
    count = 0
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        queue = [s]
        head = 0
        while head < len(queue):
            u = queue[head]
            head += 1
            row = mat[u]
            for v in range(n):
                if u != v and row[v] > edge_eps and dist[v] < 0:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        for v in range(n):
            if v != s and dist[v] > 0:
                total += dist[v]
                count += 1
    return total / max(1, count)


def graph_morphology_score(mat: Sequence[Sequence[float]], edge_eps: float = 0.01) -> float:
    """1 - depth / (N - 1) em [0, 1] — espelho de dendritic_morphology.morphology_score."""
    n = len(mat)
    if n <= 1:
        return 1.0
    depth = graph_dendritic_depth(mat, edge_eps=edge_eps)
    return max(0.0, 1.0 - depth / float(n - 1))


def load_canonical_freud10d_matrix(apply_shortcuts: bool = False, n_shortcuts: int = 3) -> list[list[float]]:
    """Carrega W (10×10) de `activation_beta.dendritic_morphology` ou fallback canônico idêntico."""
    try:
        from ..activation_beta import dendritic_morphology as dm  # type: ignore
        w = dm.load_worker_weight_matrix()
        if apply_shortcuts and n_shortcuts > 0:
            w = dm.prune_deep_connections(w, n_shortcuts=n_shortcuts)
        return [[float(x) for x in row] for row in w.tolist()]
    except (ImportError, RuntimeError, OSError) as exc:
        logger.debug("dendritic_morphology indisponível, usando matriz canônica: %s", exc)

    # Fallback puro-Python idêntico a dendritic_morphology.load_worker_weight_matrix()
    n = 10
    w = [[0.2 if i == j else 0.0 for j in range(n)] for i in range(n)]
    edges = [
        (0, 1, 0.80),  # Phi -> Psi
        (1, 2, 0.70),  # Psi -> Omega
        (1, 3, 0.60),  # Psi -> Theta
        (3, 4, 0.30),  # Theta -> Upsilon
        (4, 1, 0.20),  # Upsilon -> Psi
        (1, 5, 0.45),  # Psi -> Xi
        (4, 5, 0.75),  # Upsilon -> Xi
        (3, 6, 0.55),  # Theta -> Zeta
        (5, 6, 0.90),  # Xi -> Zeta
        (6, 7, 0.50),  # Zeta -> Eta
        (7, 1, 0.40),  # Eta -> Psi
        (6, 8, 0.60),  # Zeta -> Kappa
        (8, 9, 0.50),  # Kappa -> Lambda
        (9, 0, 0.30),  # Lambda -> Phi
    ]
    for i, j, val in edges:
        w[i][j] = val

    if apply_shortcuts and n_shortcuts > 0:
        added = 0
        for jump in (2, 3):
            for idx in range(0, n - jump, 2):
                if added >= n_shortcuts:
                    break
                i, j = idx, idx + jump
                if w[i][j] < 0.01:
                    w[i][j] = 0.35
                    added += 1
            if added >= n_shortcuts:
                break
    return w


# ---------------------------------------------------------------------------
# 3. Histerese de Schmitt [0.35, 0.50] e utilitário quântico |ZZ|
# ---------------------------------------------------------------------------
@dataclass
class SchmittHysteresisGate:
    """Banda de histerese [0.35, 0.50] para evitar chattering em clivagem/ruptura."""

    low: float = SCHMITT_LOW_DEFAULT
    high: float = SCHMITT_HIGH_DEFAULT
    active: bool = False

    def step(self, signal: float) -> bool:
        if not self.active and signal >= self.high:
            self.active = True
        elif self.active and signal <= self.low:
            self.active = False
        return self.active


def parse_quantum_zz_correlation(payload: Any) -> float | None:
    """Extrai |<ZZ>| = |P(00) + P(11) - P(01) - P(10)| de JSON quântico ou dict.

    Compatível com o formato de 0FA566F6C1ADC855487220C5BBF60892.json.
    Retorna None se os campos não estiverem presentes (Negativo Epistêmico).
    """
    if payload is None:
        return None
    if isinstance(payload, (str, Path)):
        path = Path(payload)
        if not path.is_file():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
            logger.debug("payload quântico inválido em %s: %s", path, exc)
            return None
    if not isinstance(payload, dict):
        return None

    # Localiza o dicionário de probabilidades de 2 qubits em níveis comuns
    probs: dict[str, Any] | None = None
    for candidate in (
        payload,
        payload.get("probabilities"),
        payload.get("measurementProbabilities"),
        payload.get("result", {}).get("probabilities") if isinstance(payload.get("result"), dict) else None,
        payload.get("data", {}).get("probabilities") if isinstance(payload.get("data"), dict) else None,
    ):
        if isinstance(candidate, dict) and {"00", "11"}.issubset(candidate.keys()):
            probs = candidate
            break
    if probs is None:
        return None

    try:
        p00 = float(probs.get("00", 0.0))
        p01 = float(probs.get("01", 0.0))
        p10 = float(probs.get("10", 0.0))
        p11 = float(probs.get("11", 0.0))
        total = p00 + p01 + p10 + p11
        if total <= 1e-12:
            return None
        zz = (p00 + p11 - p01 - p10) / total
        return max(0.0, min(1.0, abs(zz)))
    except Exception as exc:  # noqa: BLE001 — telemetria fail-open
        logger.debug("quantum_zz falhou: %s", exc)
        return None


# ---------------------------------------------------------------------------
# 4. BioNeuroWeightResolver — coração não-arbitrário da malha de faltas
# ---------------------------------------------------------------------------
@dataclass
class BioNeuroTelemetry:
    """Leitura viva da malha bio-neuro (campos ausentes permanecem None)."""

    # Telemetria de activation_beta.dendritic_scan.scan_trajectory()
    dendritic_depth: float | None = None
    morphology_score: float | None = None
    ipr_dim_mean: float | None = None
    eff_dim_ratio_mean: float | None = None
    contract_drift: float | None = None
    # Telemetria de sovereign_kuramoto / kernel_lifetime.json
    kuramoto_r: float | None = None
    freud10d_kuramoto_triad: float | None = None
    nucleus_phases: dict[str, float] | None = None
    # Correlação quântica |ZZ| (opcional)
    quantum_zz: float | None = None
    # Resistência de entrada normalizada (Allen Cell Types RI 54..310 MOhm -> [0.5, 1.5])
    allen_ri_gain: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> BioNeuroTelemetry:
        if not isinstance(data, dict):
            return cls()

        def _opt_float(key: str) -> float | None:
            val = data.get(key)
            if val is None:
                return None
            try:
                return float(val)
            except (TypeError, ValueError):
                return None

        phases_raw = data.get("nucleus_phases")
        phases = (
            {str(k): float(v) for k, v in phases_raw.items()}
            if isinstance(phases_raw, dict)
            else None
        )
        return cls(
            dendritic_depth=_opt_float("dendritic_depth"),
            morphology_score=_opt_float("morphology_score"),
            ipr_dim_mean=_opt_float("ipr_dim_mean"),
            eff_dim_ratio_mean=_opt_float("eff_dim_ratio_mean"),
            contract_drift=_opt_float("contract_drift"),
            kuramoto_r=_opt_float("omega_kuramoto_r") or _opt_float("kuramoto_r"),
            freud10d_kuramoto_triad=_opt_float("freud10d_kuramoto_triad"),
            nucleus_phases=phases,
            quantum_zz=_opt_float("quantum_zz"),
            allen_ri_gain=_opt_float("allen_ri_gain"),
        )

    def absent_fields(self) -> list[str]:
        """Contrato de Negativo Epistêmico: lista explícita de canais sem leitura."""
        absent: list[str] = []
        for fname in (
            "dendritic_depth",
            "morphology_score",
            "ipr_dim_mean",
            "eff_dim_ratio_mean",
            "contract_drift",
            "kuramoto_r",
            "freud10d_kuramoto_triad",
            "quantum_zz",
            "allen_ri_gain",
        ):
            if getattr(self, fname) is None:
                absent.append(fname)
        return absent


@dataclass
class BioNeuroWeightResolver:
    """Resolve e atualiza a matriz contrativa W entre núcleos de falta.

    Os pesos estruturais vêm de:
      W_raw[i, j] = cos(RSN_i, RSN_j) * exp(-(d_i - 1) / d_mean) * (1 + W_freud10d[pi(i), pi(j)])
    seguidos de projeção na bola espectral de Banach ||W||_2 <= target_l2 (0.85).
    """

    nuclei: list[str] = field(default_factory=lambda: list(HCP_RSN_PROFILES.keys()))
    rsn_profiles: dict[str, tuple[float, ...]] = field(
        default_factory=lambda: dict(HCP_RSN_PROFILES)
    )
    local_depths: dict[str, float] = field(
        default_factory=lambda: dict(LOCAL_DENDRITIC_DEPTH)
    )
    freud10d_mapping: dict[str, int] = field(
        default_factory=lambda: dict(NUCLEUS_TO_FREUD10D_IDX)
    )
    target_l2: float = BANACH_TARGET_L2
    apply_dendritic_shortcuts: bool = True
    n_shortcuts: int = 3
    W: list[list[float]] = field(init=False, default_factory=list)
    spectral_norm: float = field(init=False, default=0.0)
    structural_depth: float = field(init=False, default=0.0)
    structural_morphology_score: float = field(init=False, default=0.0)
    empirical_updates: int = field(init=False, default=0)

    def __post_init__(self) -> None:
        self.rebuild_structural_matrix()

    def register_nucleus(
        self,
        name: str,
        rsn_profile: Sequence[float],
        local_depth: float = 1.50,
        freud10d_idx: int | None = None,
    ) -> None:
        """Registra novo núcleo teórico (ex: bion, hawking, jung) e recalcula W."""
        if len(rsn_profile) != len(RSN_ORDER):
            raise ValueError(f"rsn_profile deve ter {len(RSN_ORDER)} componentes ({RSN_ORDER}).")
        if name not in self.nuclei:
            self.nuclei.append(name)
        self.rsn_profiles[name] = tuple(float(x) for x in rsn_profile)
        self.local_depths[name] = float(local_depth)
        if freud10d_idx is not None:
            self.freud10d_mapping[name] = int(freud10d_idx)
        self.rebuild_structural_matrix()

    def rebuild_structural_matrix(self) -> list[list[float]]:
        """Constrói W_contractive a partir de HCP 7 RSNs + Freud10D + morfologia dendrítica."""
        freud_w = load_canonical_freud10d_matrix(
            apply_shortcuts=self.apply_dendritic_shortcuts,
            n_shortcuts=self.n_shortcuts,
        )
        n = len(self.nuclei)
        mean_depth = sum(self.local_depths.get(k, 1.50) for k in self.nuclei) / max(1, n)

        raw = [[0.0] * n for _ in range(n)]
        for i, src in enumerate(self.nuclei):
            r_src = self.rsn_profiles.get(src, (1.0 / 7.0,) * 7)
            d_src = self.local_depths.get(src, mean_depth)
            # Atenuação eletrotônica pela profundidade dendrítica do emissor
            atten = math.exp(-max(0.0, d_src - 1.0) / max(0.5, mean_depth))
            fi = self.freud10d_mapping.get(src)

            for j, dst in enumerate(self.nuclei):
                if i == j:
                    continue
                r_dst = self.rsn_profiles.get(dst, (1.0 / 7.0,) * 7)
                sim = _cosine(r_src, r_dst)
                fj = self.freud10d_mapping.get(dst)
                freud_edge = (
                    freud_w[fi][fj]
                    if (fi is not None and fj is not None and 0 <= fi < 10 and 0 <= fj < 10)
                    else 0.0
                )
                # Mesmo quando dois núcleos compartilham pouca RSN, a via Freud10D
                # preserva acoplamento direcional; quando não há ambos, mantém esparso.
                base = sim if sim > 0.0 else (0.15 * freud_edge)
                raw[i][j] = base * atten * (1.0 + freud_edge)

        self.W, self.spectral_norm = project_banach_ball(raw, target_l2=self.target_l2)
        self.structural_depth = graph_dendritic_depth(self.W)
        self.structural_morphology_score = graph_morphology_score(self.W)
        return self.W

    def effective_matrix(self, telemetry: BioNeuroTelemetry | None = None) -> list[list[float]]:
        """Aplica gating dinâmico não-destrutivo (Kuramoto / tACS / dendritic_scan / |ZZ|).

        Não sobrescreve self.W; apenas modula a condutância efetiva no passo atual
        e garante preservação estrita da contração de Banach (||W_eff||_2 <= target_l2).
        """
        n = len(self.nuclei)
        if telemetry is None:
            return [list(row) for row in self.W]

        # 1. Ganho global de coerência de fase (Kuramoto triad / R / quantum |ZZ|)
        coherence_signals: list[float] = []
        if telemetry.freud10d_kuramoto_triad is not None:
            coherence_signals.append(max(0.0, min(1.0, telemetry.freud10d_kuramoto_triad)))
        if telemetry.kuramoto_r is not None:
            coherence_signals.append(max(0.0, min(1.0, telemetry.kuramoto_r)))
        if telemetry.quantum_zz is not None:
            coherence_signals.append(max(0.0, min(1.0, telemetry.quantum_zz)))

        # Modulador em [0.70, 1.00]: nunca zera a anatomia nem ultrapassa a bola de Banach
        global_phase_gain = (
            0.70 + 0.30 * (sum(coherence_signals) / len(coherence_signals))
            if coherence_signals
            else 1.0
        )

        # 2. Modulador morfológico vivo de dendritic_scan.scan_trajectory()
        morph_gain = 1.0
        if telemetry.morphology_score is not None:
            ms = max(0.0, min(1.0, telemetry.morphology_score))
            morph_gain *= 0.80 + 0.20 * ms
        if telemetry.contract_drift is not None:
            # Drift alto reduz confiabilidade do acoplamento de longo alcance
            drift = max(0.0, min(1.0, telemetry.contract_drift))
            morph_gain *= 1.0 - 0.15 * drift

        eff = [[0.0] * n for _ in range(n)]
        phases = telemetry.nucleus_phases or {}
        for i, src in enumerate(self.nuclei):
            for j, dst in enumerate(self.nuclei):
                if i == j:
                    continue
                pair_phase = 1.0
                if src in phases and dst in phases:
                    pair_phase = 0.5 * (1.0 + math.cos(phases[dst] - phases[src]))
                eff[i][j] = self.W[i][j] * global_phase_gain * morph_gain * pair_phase

        # Garante invariante contrativo mesmo sob qualquer combinação de telemetria
        eff_contractive, _ = project_banach_ball(eff, target_l2=self.target_l2)
        return eff_contractive

    def dendritic_coincidence_gain(self, telemetry: BioNeuroTelemetry | None = None) -> float:
        """Ganho da não-linearidade dendrítica (Aizenbud FCI × Allen RI × dendritic_scan)."""
        gain = 1.0
        if telemetry is None:
            return gain
        if telemetry.allen_ri_gain is not None:
            gain *= max(0.5, min(1.5, telemetry.allen_ri_gain))
        if telemetry.eff_dim_ratio_mean is not None:
            # Maior dimensão efetiva (menor concentração IPR) aumenta seletividade coincidente
            eff_r = max(0.0, min(1.0, telemetry.eff_dim_ratio_mean))
            gain *= 0.85 + 0.30 * eff_r
        return round(gain, 4)

    def update_from_empirical_coupling(
        self,
        empirical_pairs: Iterable[dict[str, Any]],
        learning_rate: float = 0.15,
    ) -> float:
        """Atualiza pesos a partir de co-variações empíricas (ex: kernel_lifetime cross_predictions).

        Cada item pode conter: {"source": str, "target": str, "corr_abs": float, "r2": float, "mi": float}.
        Após a atualização conservadora, re-projeta na bola de Banach ||W||_2 <= target_l2.
        """
        idx_map = {name: idx for idx, name in enumerate(self.nuclei)}
        lr = max(0.01, min(0.5, float(learning_rate)))
        updated = [list(row) for row in self.W]
        changed = False

        for item in empirical_pairs:
            src = str(item.get("source", ""))
            dst = str(item.get("target", ""))
            if src not in idx_map or dst not in idx_map or src == dst:
                continue
            strength = item.get("corr_abs")
            if strength is None:
                strength = item.get("r2")
            if strength is None:
                mi = item.get("mi")
                strength = math.tanh(float(mi) / 2.0) if mi is not None else None
            if strength is None:
                continue
            target_val = max(0.0, min(1.0, float(strength)))
            i, j = idx_map[src], idx_map[dst]
            updated[i][j] = (1.0 - lr) * updated[i][j] + lr * target_val
            changed = True

        if changed:
            self.W, self.spectral_norm = project_banach_ball(updated, target_l2=self.target_l2)
            self.structural_depth = graph_dendritic_depth(self.W)
            self.structural_morphology_score = graph_morphology_score(self.W)
            self.empirical_updates += 1
        return self.spectral_norm

    def try_read_live_dendritic_scan(self, step_dir: str | None = None) -> BioNeuroTelemetry | None:
        """Tenta ler telemetria viva de `activation_beta.dendritic_scan.scan_latest()` (fail-open)."""
        try:
            from ..activation_beta.dendritic_scan import scan_latest  # type: ignore
            latest = scan_latest(step_dir=step_dir)
            return BioNeuroTelemetry.from_dict(latest) if latest else None
        except (ImportError, RuntimeError, OSError) as exc:
            logger.debug("dendritic_scan.scan_latest indisponível: %s", exc)
            return None

    def snapshot(self) -> dict[str, Any]:
        """Resumo serializável da topologia bio-neuro atual."""
        return {
            "nuclei": list(self.nuclei),
            "spectral_norm_l2": round(self.spectral_norm, 6),
            "banach_target_l2": self.target_l2,
            "banach_contractive": self.spectral_norm <= self.target_l2 + 1e-6,
            "structural_depth": round(self.structural_depth, 4),
            "structural_morphology_score": round(self.structural_morphology_score, 4),
            "empirical_updates": self.empirical_updates,
        }