"""
Regenerative Braking Energy Estimator
Author: Roaa Sameh Mohamed | Siemens Mobility Fit4Rail Portfolio Project
Description: Physics-based simulation of energy recovered through regenerative
             braking on a metro rail route. Models kinetic energy, braking events,
             recovery efficiency, and cumulative energy savings per trip.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# ─────────────────────────────────────────────
#  METRO TRAIN PARAMETERS  (Cairo Metro Line 3 reference)
# ─────────────────────────────────────────────
TRAIN_MASS_KG       = 350_000   # kg  — fully loaded 6-car metro set
MAX_SPEED_KMH       = 90        # km/h — line top speed
REGEN_EFFICIENCY    = 0.75      # 75%  — fraction of braking energy recovered
STATIONS            = [
    "Attaba", "Nasser", "Maspero", "Kit Kat", "Imbaba",
    "Al-Bohy", "Qobbah Bridge", "Haykestep", "Omar ibn al-Khattab"
]
INTER_STATION_DIST_KM = [1.2, 0.9, 1.5, 1.1, 0.8, 1.3, 1.0, 0.95]  # km between stations

# ─────────────────────────────────────────────
#  PHYSICS ENGINE
# ─────────────────────────────────────────────
def speed_profile(distance_km: float, v_max_kmh: float, n_points: int = 200):
    """
    Generate a trapezoidal speed profile for one inter-station segment.
    Train accelerates to v_max, cruises, then brakes to rest.
    Returns arrays: (distance_m, speed_ms, time_s)
    """
    d = distance_km * 1000          # metres
    v_max = v_max_kmh / 3.6         # m/s

    accel_dist  = min(d * 0.3, 500)
    decel_dist  = min(d * 0.3, 500)
    cruise_dist = d - accel_dist - decel_dist

    x_accel  = np.linspace(0, accel_dist,  n_points // 3)
    x_cruise = np.linspace(accel_dist, accel_dist + cruise_dist, n_points // 3)
    x_decel  = np.linspace(accel_dist + cruise_dist, d, n_points // 3 + 1)

    v_accel  = v_max * np.sqrt(x_accel / accel_dist + 1e-9)
    v_cruise = np.full_like(x_cruise, v_max)
    v_decel  = v_max * np.sqrt(1 - (x_decel - x_decel[0]) / (decel_dist + 1e-9))

    x = np.concatenate([x_accel, x_cruise, x_decel])
    v = np.concatenate([v_accel, v_cruise, v_decel])
    v = np.clip(v, 0, v_max)

    # Time from speed profile (dx/v)
    dx = np.diff(x, prepend=x[0])
    dt = np.where(v > 0.1, dx / v, 0)
    t  = np.cumsum(dt)

    return x, v, t


def kinetic_energy_joules(mass_kg: float, speed_ms: float) -> float:
    """KE = ½mv²"""
    return 0.5 * mass_kg * speed_ms ** 2


def braking_energy_recovered(mass_kg: float, v_entry_ms: float,
                              v_exit_ms: float, efficiency: float) -> float:
    """Energy recovered during braking event (J → kWh)."""
    delta_ke = kinetic_energy_joules(mass_kg, v_entry_ms) - \
               kinetic_energy_joules(mass_kg, v_exit_ms)
    recovered_j   = max(delta_ke, 0) * efficiency
    recovered_kwh = recovered_j / 3_600_000
    return recovered_kwh


# ─────────────────────────────────────────────
#  ROUTE SIMULATION
# ─────────────────────────────────────────────
def simulate_route(efficiency: float = REGEN_EFFICIENCY):
    """
    Simulate one full trip across all inter-station segments.
    Returns per-segment results and cumulative energy data.
    """
    results = []
    cumulative_kwh = 0.0

    for i, dist_km in enumerate(INTER_STATION_DIST_KM):
        v_max_seg = MAX_SPEED_KMH * (0.85 + 0.15 * (dist_km / max(INTER_STATION_DIST_KM)))
        x, v, t = speed_profile(dist_km, v_max_seg)

        v_peak      = v.max()            # m/s — top speed this segment
        v_at_brake  = v_peak             # braking starts from peak
        recovered   = braking_energy_recovered(
            TRAIN_MASS_KG, v_at_brake, 0, efficiency
        )
        cumulative_kwh += recovered

        energy_without = kinetic_energy_joules(TRAIN_MASS_KG, v_peak) / 3_600_000
        saving_pct = (recovered / energy_without * 100) if energy_without > 0 else 0

        results.append({
            "segment":        f"{STATIONS[i]} → {STATIONS[i+1]}",
            "distance_km":    dist_km,
            "v_peak_kmh":     v_peak * 3.6,
            "recovered_kwh":  recovered,
            "cumulative_kwh": cumulative_kwh,
            "saving_pct":     saving_pct,
            "x": x, "v": v, "t": t,
        })

    return results


# ─────────────────────────────────────────────
#  VISUALISATION
# ─────────────────────────────────────────────
def plot_results(results: list, efficiency: float):
    fig = plt.figure(figsize=(14, 10), facecolor="#0f1117")
    fig.suptitle(
        "Regenerative Braking Energy Estimator\n"
        "Siemens Mobility — Fit4Rail Portfolio Project | Roaa Sameh Mohamed",
        color="white", fontsize=13, fontweight="bold", y=0.98
    )

    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.45, wspace=0.35)

    TEAL   = "#1DBFAA"
    AMBER  = "#F5A623"
    CORAL  = "#E85D3A"
    PURPLE = "#9B7FE8"
    GRID   = "#2a2d35"
    TEXT   = "#c8ccd4"

    segments     = [r["segment"].split(" → ")[1] for r in results]
    recovered    = [r["recovered_kwh"] for r in results]
    cumulative   = [r["cumulative_kwh"] for r in results]
    saving_pct   = [r["saving_pct"] for r in results]

    # ── Plot 1: Energy recovered per segment ────────────────
    ax1 = fig.add_subplot(gs[0, 0])
    bars = ax1.bar(range(len(segments)), recovered, color=TEAL, alpha=0.85, width=0.6)
    ax1.set_facecolor("#161a22")
    ax1.set_title("Energy recovered per braking event", color=TEXT, fontsize=10)
    ax1.set_xlabel("Destination station", color=TEXT, fontsize=8)
    ax1.set_ylabel("Energy (kWh)", color=TEXT, fontsize=8)
    ax1.set_xticks(range(len(segments)))
    ax1.set_xticklabels(segments, rotation=35, ha="right", fontsize=7, color=TEXT)
    ax1.tick_params(colors=TEXT)
    ax1.spines[:].set_color(GRID)
    ax1.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax1.set_axisbelow(True)
    for bar, val in zip(bars, recovered):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                 f"{val:.2f}", ha="center", va="bottom", color=TEAL, fontsize=7)

    # ── Plot 2: Cumulative energy savings ───────────────────
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(range(len(segments)), cumulative, color=AMBER,
             linewidth=2.5, marker="o", markersize=6, markerfacecolor="#0f1117")
    ax2.fill_between(range(len(segments)), cumulative, alpha=0.15, color=AMBER)
    ax2.set_facecolor("#161a22")
    ax2.set_title("Cumulative energy saved (full trip)", color=TEXT, fontsize=10)
    ax2.set_xlabel("Destination station", color=TEXT, fontsize=8)
    ax2.set_ylabel("Cumulative energy (kWh)", color=TEXT, fontsize=8)
    ax2.set_xticks(range(len(segments)))
    ax2.set_xticklabels(segments, rotation=35, ha="right", fontsize=7, color=TEXT)
    ax2.tick_params(colors=TEXT)
    ax2.spines[:].set_color(GRID)
    ax2.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax2.set_axisbelow(True)
    total = cumulative[-1]
    ax2.annotate(f"Total: {total:.1f} kWh",
                 xy=(len(segments)-1, total),
                 xytext=(len(segments)-3, total * 0.75),
                 color=AMBER, fontsize=9, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2))

    # ── Plot 3: Speed profile (one segment example) ─────────
    ax3 = fig.add_subplot(gs[1, 0])
    seg = results[2]   # pick the longest segment
    ax3.plot(seg["x"] / 1000, seg["v"] * 3.6, color=PURPLE, linewidth=2)
    ax3.fill_between(seg["x"] / 1000, seg["v"] * 3.6, alpha=0.1, color=PURPLE)
    ax3.set_facecolor("#161a22")
    ax3.set_title(f"Speed profile — {seg['segment']}", color=TEXT, fontsize=10)
    ax3.set_xlabel("Distance (km)", color=TEXT, fontsize=8)
    ax3.set_ylabel("Speed (km/h)", color=TEXT, fontsize=8)
    ax3.tick_params(colors=TEXT)
    ax3.spines[:].set_color(GRID)
    ax3.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax3.set_axisbelow(True)
    # Shade braking zone
    braking_start = seg["x"][np.argmax(seg["v"])]
    ax3.axvspan(braking_start / 1000, seg["x"][-1] / 1000,
                alpha=0.15, color=CORAL, label="Braking zone (regen)")
    ax3.legend(fontsize=8, facecolor="#161a22", labelcolor=CORAL, framealpha=0.5)

    # ── Plot 4: Efficiency sensitivity ─────────────────────
    ax4 = fig.add_subplot(gs[1, 1])
    eff_range   = np.linspace(0.5, 0.95, 50)
    total_saved = []
    for eff in eff_range:
        r = simulate_route(eff)
        total_saved.append(r[-1]["cumulative_kwh"])

    ax4.plot(eff_range * 100, total_saved, color=CORAL, linewidth=2.5)
    ax4.fill_between(eff_range * 100, total_saved, alpha=0.12, color=CORAL)
    ax4.axvline(efficiency * 100, color=AMBER, linewidth=1.5,
                linestyle="--", label=f"Current η = {efficiency*100:.0f}%")
    ax4.set_facecolor("#161a22")
    ax4.set_title("Total savings vs. regeneration efficiency", color=TEXT, fontsize=10)
    ax4.set_xlabel("Regeneration efficiency (%)", color=TEXT, fontsize=8)
    ax4.set_ylabel("Total energy saved (kWh)", color=TEXT, fontsize=8)
    ax4.tick_params(colors=TEXT)
    ax4.spines[:].set_color(GRID)
    ax4.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax4.set_axisbelow(True)
    ax4.legend(fontsize=8, facecolor="#161a22", labelcolor=AMBER, framealpha=0.5)

    # ── Summary box ─────────────────────────────────────────
    daily_trips  = 300    # trains/day on a busy metro line
    co2_per_kwh  = 0.47   # kg CO₂ / kWh (Egyptian grid factor)
    daily_saving = total * daily_trips
    daily_co2    = daily_saving * co2_per_kwh

    summary = (
        f"  One trip:  {total:.1f} kWh saved  |  "
        f"300 trains/day:  {daily_saving:,.0f} kWh  |  "
        f"CO₂ avoided:  {daily_co2:,.0f} kg/day  "
    )
    fig.text(0.5, 0.01, summary, ha="center", color=TEAL,
             fontsize=9, fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#161a22",
                       edgecolor=TEAL, linewidth=0.8))

    plt.savefig("regen_braking_report.png", dpi=180,
                bbox_inches="tight", facecolor=fig.get_facecolor())
    print("✅ Chart saved → regen_braking_report.png")
    plt.show()


# ─────────────────────────────────────────────
#  REPORT PRINTER
# ─────────────────────────────────────────────
def print_report(results: list):
    print("\n" + "═"*65)
    print("  REGENERATIVE BRAKING ENERGY ESTIMATOR")
    print("  Siemens Mobility — Fit4Rail Project | Roaa Sameh Mohamed")
    print("═"*65)
    print(f"  {'Segment':<35} {'Peak km/h':>9} {'Recovered kWh':>13} {'Cumul. kWh':>10}")
    print("─"*65)
    for r in results:
        print(f"  {r['segment']:<35} {r['v_peak_kmh']:>9.1f} "
              f"{r['recovered_kwh']:>13.3f} {r['cumulative_kwh']:>10.3f}")
    print("─"*65)
    total      = results[-1]["cumulative_kwh"]
    daily      = total * 300
    co2_saved  = daily * 0.47
    print(f"  Total energy recovered (one trip):   {total:.3f} kWh")
    print(f"  Estimated daily savings (300 trains): {daily:,.1f} kWh")
    print(f"  CO₂ avoided per day:                 {co2_saved:,.1f} kg")
    print(f"  Regeneration efficiency assumed:      {REGEN_EFFICIENCY*100:.0f}%")
    print("═"*65 + "\n")


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    results = simulate_route()
    print_report(results)
    plot_results(results, REGEN_EFFICIENCY)
