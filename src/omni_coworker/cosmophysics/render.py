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
    """Render global M>=4.0 seismicity and 5x5 deg alert cells (colored by track_record) to PNG."""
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
        groups = [
            ("proven", "#34d399", "Alerts proven"),
            ("promising", "#38bdf8", "Alerts promising"),
            ("other", "#fbbf24", "Alerts noisy/untested"),
        ]
        for gkey, edge_col, lbl in groups:
            sub = [
                a for a in alerts
                if "cell_lon" in a and "cell_lat" in a and (
                    (a.get("track_record") == gkey) if gkey in ("proven", "promising")
                    else a.get("track_record") not in ("proven", "promising")
                )
            ]
            if sub:
                ax.scatter(
                    [float(a["cell_lon"]) for a in sub],
                    [float(a["cell_lat"]) for a in sub],
                    s=60,
                    marker="s",
                    facecolors="none",
                    edgecolors=edge_col,
                    linewidths=1.1,
                    label=f"{lbl} (n={len(sub)})",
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
    """Render celestial dome (alt/az polar projection, incl. below-horizon markers) and tracked targets."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bodies = ((orbital_signals.get("ephemeris") or {}).get("bodies")) or []
    tracked = orbital_signals.get("tracked_objects") or []

    fig = plt.figure(figsize=(9.5, 4.8), dpi=140, facecolor="#0b1020")
    ax1 = fig.add_subplot(121, projection="polar", facecolor="#10182e")
    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.set_rlim(0, 95)
    ax1.grid(color="#1e293b", linestyle="--", linewidth=0.6)
    ax1.tick_params(colors="#94a3b8", labelsize=8)

    # Horizon ring at r=90
    ring_theta = [math.radians(d) for d in range(0, 361, 5)]
    ax1.plot(ring_theta, [90.0] * len(ring_theta), color="#475569", linewidth=1.2)

    for b in bodies:
        alt = b.get("alt_deg")
        az = b.get("az_deg")
        if alt is None or az is None:
            continue
        alt_f = float(alt)
        up = bool(b.get("above_horizon", alt_f >= 0.0))
        r = max(0.0, min(93.5, 90.0 - alt_f))
        theta = math.radians(float(az))
        color = "#facc15" if b.get("name") in ("Sun", "Moon") else ("#38bdf8" if up else "#64748b")
        ax1.scatter(
            [theta],
            [r],
            s=55 if up else 36,
            facecolors=color if up else "none",
            edgecolors=color,
            linewidths=1.4,
            zorder=4,
        )
        ax1.text(theta, min(92.0, r + 4.0), str(b.get("name", "?")), color="#e2e8f0" if up else "#94a3b8", fontsize=7.5)
    ax1.set_title("Celestial Dome (Alt/Az · Ring=0°)", color="#f8fafc", fontsize=10, pad=12)

    ax2 = fig.add_subplot(122, facecolor="#10182e")
    ras = [float(t["ra_deg"]) for t in tracked if "ra_deg" in t and "dec_deg" in t]
    decs = [float(t["dec_deg"]) for t in tracked if "ra_deg" in t and "dec_deg" in t]
    if ras:
        ax2.scatter(ras, decs, s=50, color="#a78bfa", edgecolors="#f8fafc", linewidths=0.6)
        summary_codes: list[str] = []
        for idx, t in enumerate(tracked[:12]):
            if "ra_deg" in t and "dec_deg" in t:
                label = str(t.get("target") or t.get("code") or "")[:12]
                if label and label not in summary_codes:
                    summary_codes.append(label)
                dy = 2.5 if idx % 2 == 0 else -4.5
                ax2.text(float(t["ra_deg"]) + 2.0, float(t["dec_deg"]) + dy, label, color="#e2e8f0", fontsize=8.5)
        if summary_codes:
            ax2.text(
                0.03,
                0.96,
                "Targets: " + ", ".join(summary_codes[:6]),
                transform=ax2.transAxes,
                va="top",
                ha="left",
                color="#f8fafc",
                fontsize=8,
                bbox={"facecolor": "#0f172a", "edgecolor": "#475569", "alpha": 0.85, "pad": 3},
            )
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


def render_predictions_png(
    predictions: dict[str, Any],
    *,
    out_path: Path,
) -> Path:
    """Render monthly forecast outcomes and active Bayesian PPV distribution to PNG."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    outcomes = predictions.get("outcomes_monthly") or {}
    alerts = predictions.get("alerts") or []
    months = sorted(outcomes.keys())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=140, facecolor="#0b1020")
    for ax in (ax1, ax2):
        ax.set_facecolor("#10182e")
        ax.grid(color="#1e293b", linestyle="--", linewidth=0.5)
        ax.tick_params(colors="#94a3b8", labelsize=8)

    if months:
        conf = [int((outcomes[m] or {}).get("Confirmed") or 0) for m in months]
        fals = [int((outcomes[m] or {}).get("Falsified") or 0) for m in months]
        pend = [int((outcomes[m] or {}).get("Pending") or 0) for m in months]
        ax1.plot(months, conf, marker="o", color="#34d399", label="Confirmed")
        ax1.plot(months, fals, marker="o", color="#fb7185", label="Falsified")
        ax1.plot(months, pend, marker="o", linestyle="--", color="#38bdf8", label="Pending")
        ax1.tick_params(axis="x", rotation=30)
        ax1.legend(facecolor="#0f172a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8)
    ax1.set_title("Monthly Forecast Outcomes (30d Window)", color="#f8fafc", fontsize=10)
    ax1.set_ylabel("Daily Alert Rows", color="#cbd5e1", fontsize=8.5)

    ppvs = [float(a.get("ppv_bayesiano") or 0.0) for a in alerts]
    if ppvs:
        ax2.hist(ppvs, bins=12, color="#22d3ee", alpha=0.8, edgecolor="#0f172a")
    stats = predictions.get("stats") or {}
    ax2.set_title(
        f"Active Alerts Bayesian PPV (n={len(alerts)} · dedup PPV={stats.get('episode_ppv_pct', '?')}%)",
        color="#f8fafc",
        fontsize=9.5,
    )
    ax2.set_xlabel("Bayesian PPV (%)", color="#cbd5e1", fontsize=8.5)
    ax2.set_ylabel("Alert Cells", color="#cbd5e1", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path
