"""Sensor local de setores d15 (15 setores eclípticos de 24°).

EN: Computes geocentric ecliptic longitudes for Mercury..Neptune from the
public JPL "Approximate Positions of the Planets" Keplerian elements
(E. M. Standish, table valid 1800-2050 AD), then maps them onto the d15
wheel consumed by the affect kernel (`unexpected_d15_shift_n`).

"Unexpected" follows the sovereign report semantics: a planet whose d15
sector differs from the baseline (phase15_strange_lock_on uses the prior
history row; here the baseline is the same ephemeris 24h ago, matching
the daily report cadence). Self-contained: no network, no private-repo
import. Accuracy is arcminute-level — far below the 24° sector width.

pt-BR: sensor nasceu aqui. Efeméride pública (JPL/Standish), sem chamar
serviço externo em runtime e sem depender do repositório privado.
[INTERPRETAÇÃO] baseline de 24h no lugar da linha histórica do relatório.

[DADO] Fonte dos elementos orbitais: JPL Solar System Dynamics,
"Approximate Positions of the Planets" (Standish), tabela 1800-2050 AD.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

J2000_JD = 2451545.0
DAYS_PER_CENTURY = 36525.0

# a, e, I, L, varpi, Omega (deg) + rates per Julian century
# (JPL approximate elements, 1800-2050 AD)
_ELEMENTS: dict[str, tuple[float, ...]] = {
    "Mercury": (
        0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628,
        48.33076593, 0.00000037, 0.00001906, -0.00594749, 149472.67411175,
        0.16047689, -0.12534081,
    ),
    "Venus": (
        0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718,
        76.67984255, 0.00000390, -0.00004107, -0.00078890, 58517.81538729,
        0.00268329, -0.27769418,
    ),
    "Earth": (
        1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193,
        0.0, 0.00000562, -0.00004392, -0.01294668, 35999.37244981,
        0.32327364, 0.0,
    ),
    "Mars": (
        1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959,
        49.55953891, 0.00001847, 0.00007882, -0.00813131, 19140.30268499,
        0.44441088, -0.29257343,
    ),
    "Jupiter": (
        5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983,
        100.47390909, -0.00011607, -0.00013253, -0.00183714, 3034.74612775,
        0.21252668, 0.20469106,
    ),
    "Saturn": (
        9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831,
        113.66242448, -0.00125060, -0.00050991, 0.00193609, 1222.49362201,
        -0.41897216, -0.28867794,
    ),
    "Uranus": (
        19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630,
        74.01692503, -0.00196176, -0.00004397, -0.00242939, 428.48202785,
        0.40805281, 0.04240589,
    ),
    "Neptune": (
        30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227,
        131.78422574, 0.00026291, 0.00005105, 0.00035372, 218.45945325,
        -0.32241464, -0.00508664,
    ),
}

PLANETS: tuple[str, ...] = tuple(n for n in _ELEMENTS if n != "Earth")


def _julian_day(dt: datetime) -> float:
    """Julian Day (UTC). Naive datetimes are treated as UTC."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.timestamp() / 86400.0 + 2440587.5


def _kepler_eccentric_anomaly(mean_anomaly_rad: float, e: float) -> float:
    ecc = mean_anomaly_rad
    for _ in range(12):
        delta = (ecc - e * math.sin(ecc) - mean_anomaly_rad) / (
            1.0 - e * math.cos(ecc))
        ecc -= delta
        if abs(delta) < 1e-12:
            break
    return ecc


def _heliocentric_xyz(name: str, centuries: float) -> tuple[float, float, float]:
    """Heliocentric ecliptic J2000 coordinates (AU) at T centuries past J2000."""
    (a0, e0, i0, l0, p0, o0,
     adot, edot, idot, ldot, pdot, odot) = _ELEMENTS[name]
    a = a0 + adot * centuries
    e = e0 + edot * centuries
    inc = (i0 + idot * centuries) * math.pi / 180.0
    mean_lon = l0 + ldot * centuries
    varpi = (p0 + pdot * centuries) * math.pi / 180.0
    node = (o0 + odot * centuries) * math.pi / 180.0
    mean_anom = ((mean_lon - math.degrees(varpi)) % 360.0) * math.pi / 180.0

    ecc = _kepler_eccentric_anomaly(mean_anom, e)
    x_orb = a * (math.cos(ecc) - e)
    y_orb = a * math.sqrt(1.0 - e * e) * math.sin(ecc)

    arg_peri = varpi - node
    cw, sw = math.cos(arg_peri), math.sin(arg_peri)
    co, so = math.cos(node), math.sin(node)
    ci, si = math.cos(inc), math.sin(inc)

    x = (cw * co - sw * so * ci) * x_orb + (-sw * co - cw * so * ci) * y_orb
    y = (cw * so + sw * co * ci) * x_orb + (-sw * so + cw * co * ci) * y_orb
    z = (sw * si) * x_orb + (cw * si) * y_orb
    return x, y, z


def geocentric_longitudes(dt: datetime) -> dict[str, float]:
    """Geocentric ecliptic longitude (deg, 0-360) for each d15 planet."""
    centuries = (_julian_day(dt) - J2000_JD) / DAYS_PER_CENTURY
    ex, ey, _ = _heliocentric_xyz("Earth", centuries)
    out: dict[str, float] = {}
    for name in PLANETS:
        px, py, _ = _heliocentric_xyz(name, centuries)
        lon = math.degrees(math.atan2(py - ey, px - ex)) % 360.0
        out[name] = lon
    return out


def d15_sector(longitude_deg: float) -> int:
    """Sector 1..15 on the d15 wheel (24° each, 0° Aries starts sector 1)."""
    return int((longitude_deg % 360.0) // 24.0) + 1


def d15_sectors(dt: datetime) -> dict[str, int]:
    return {n: d15_sector(lon) for n, lon in geocentric_longitudes(dt).items()}


def unexpected_d15_shifts(
    hours: float = 24.0, now: datetime | None = None,
) -> list[str]:
    """Planets whose d15 sector changed vs `hours` ago (sorted names).

    Baseline = same ephemeris `hours` in the past (daily report cadence of
    the sovereign strange-lockon analysis). Returns [] before any change.
    """
    now = now or datetime.now(UTC)
    current = d15_sectors(now)
    baseline = d15_sectors(now - timedelta(hours=hours))
    return sorted(
        name for name, sector in current.items()
        if baseline.get(name) is not None and sector != baseline[name]
    )