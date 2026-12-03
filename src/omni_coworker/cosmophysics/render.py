"""Headless PNG rendering of real omnimind-sismico snapshots for Gemma-4 multimodal inspection."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render_seismic_map_png(
    events_90d: dict[str, Any],
    predictions: dict[str, Any] | None = None,
    *,
    out_path: Path,
) -> Path:
    """Render global M>=4.0 seismicity and 5x5 deg alert cells to a PNG image."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    events = events_90d.get("events") or []
    lons = [float(e["lon"]) for e in events if "lon" in e and "lat" in e]
    lats = [float(e["lat"]) for e in events if "lon" in e and "lat" in e]
    mags = [float(e.get("m") or 4.0) for e in events if "lon" in e and "lat" in e]

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=140, facecolor="#0b1020")
    ax.set_facecolor("#10182e")
    if lons:
        sizes = [max(6.0, (m - 3.5) ** 2 * 14.0) for m in mags]
        sc = ax.scatter(lons, lats, s=sizes, c=mags, cmap="YlOrRd", alpha=0.72, edgecolors="none")
        cbar = fig.colorbar(sc, ax=ax, fraction=0.025, pad=0.02)
        cbar.set_label("Magnitude (M)", color="#cbd5e1", fontsize=9)
        cbar.ax.yaxis.set_tick_params(color="#cbd5e1", labelcolor="#cbd5e1")

    alerts = (predictions or {}).get("alerts") or []
    if alerts:
        al_lons = [float(a["cell_lon"]) for a in alerts if "cell_lon" in a and "cell_lat" in a]
        al_lats = [float(a["cell_lat"]) for a in alerts if "cell_lon" in a and "cell_lat" in a]
        if al_lons:
            ax.scatter(
                al_lons,
                al_lats,
                s=55,
                facecolors="none",
                edgecolors="#38bdf8",
                linewidths=1.0,
                label=f"5x5 Alert Cells (n={len(al_lons)})",
            )
            ax.legend(loc="lower left", facecolor="#0f172a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8)

    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    ax.grid(color="#1e293b", linestyle="--", linewidth=0.5)
    ax.set_xlabel("Longitude (deg)", color="#cbd5e1", fontsize=9)
    ax.set_ylabel("Latitude (deg)", color="#cbd5e1", fontsize=9)
    ax.tick_params(colors="#94a3b8", labelsize=8)
    ax.set_title(
        f"OmniMind Sismico — USGS 90d M>=4.0 (n={len(events)}) & 5x5 deg PPV Alerts",
        color="#f8fafc",
        fontsize=11,
        pad=10,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


def render_orbital_dome_png(
    orbital_signals: dict[str, Any],
    *,
    out_path: Path,
) -> Path:
    """Render celestial dome (alt/az polar projection) and tracked object positions to PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bodies = ((orbital_signals.get("ephemeris") or {}).get("bodies")) or []
    tracked = orbital_signals.get("tracked_objects") or []

    fig = plt.figure(figsize=(9.5, 4.8), dpi=140, facecolor="#0b1020")
    ax1 = fig.add_subplot(121, projection="polar", facecolor="#10182e")
    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.set_rlim(0, 90)
    ax1.grid(color="#1e293b", linestyle="--", linewidth=0.6)
    ax1.tick_params(colors="#94a3b8", labelsize=8)

    for b in bodies:
        alt = b.get("alt_deg")
        az = b.get("az_deg")
        if alt is None or az is None:
            continue
        r = max(0.0, 90.0 - float(alt))
        theta = math.radians(float(az))
        color = "#facc15" if b.get("name") in ("Sun", "Moon") else "#38bdf8"
        ax1.scatter([theta], [r], s=55, color=color, zorder=4)
        ax1.text(theta, min(87.0, r + 4.0), str(b.get("name", "?")), color="#e2e8f0", fontsize=7.5)
    ax1.set_title("Celestial Dome (Alt/Az)", color="#f8fafc", fontsize=10, pad=12)

    ax2 = fig.add_subplot(122, facecolor="#10182e")
    ras = [float(t["ra_deg"]) for t in tracked if "ra_deg" in t and "dec_deg" in t]
    decs = [float(t["dec_deg"]) for t in tracked if "ra_deg" in t and "dec_deg" in t]
    if ras:
        ax2.scatter(ras, decs, s=40, color="#a78bfa", edgecolors="#f8fafc", linewidths=0.5)
        for t in tracked[:12]:
            if "ra_deg" in t and "dec_deg" in t:
                label = str(t.get("target") or t.get("code") or "")[:10]
                ax2.text(float(t["ra_deg"]) + 1.5, float(t["dec_deg"]) + 1.0, label, color="#cbd5e1", fontsize=7)
    ax2.set_xlim(0, 360)
    ax2.set_ylim(-90, 90)
    ax2.grid(color="#1e293b", linestyle="--", linewidth=0.5)
    ax2.set_xlabel("RA (deg)", color="#cbd5e1", fontsize=8.5)
    ax2.set_ylabel("Dec (deg)", color="#cbd5e1", fontsize=8.5)
    ax2.tick_params(colors="#94a3b8", labelsize=8)
    ax2.set_title(f"Tracked Orbital Targets (n={len(tracked)})", color="#f8fafc", fontsize=10, pad=10)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path
