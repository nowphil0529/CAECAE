"""Collect the Experiment 04 Fluent results of the 11 housing designs into tables and plots.

Inputs : <run>/cases/H*_t*_N*/results.csv (no radiation) and results_eps0.1.csv (emissivity 0.1)
Outputs: results/design_summary.csv, images/tmax_vs_H.png, images/tmax_vs_mass.png
Mass and fin area are computed from the nominal geometry (Al6061-T6, rho = 2700 kg/m3).
"""
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RUN = Path.home() / "ansys-work" / "exp03_run" / "cases"
EXP = Path(__file__).resolve().parents[1]
R, R_IN, L, RHO = 0.040, 0.036, 0.100, 2700.0
DESIGNS = [(10, 2, 8), (10, 2, 16), (10, 2, 24), (20, 2, 8), (20, 2, 16), (20, 2, 24),
           (30, 2, 8), (30, 2, 16), (30, 2, 24), (20, 1, 16), (20, 3, 16)]

rows = []
for H, t, N in DESIGNS:
    tag = f"H{H}_t{t}_N{N}"
    r = dict(design=tag, H_mm=H, t_mm=t, N=N)
    h, tt = H / 1000, t / 1000
    r["mass_g"] = RHO * (math.pi * (R ** 2 - R_IN ** 2) * L + N * h * tt * L) * 1000
    r["area_m2"] = (2 * math.pi * R * L - N * tt * L) + N * (2 * h * L + tt * L + 2 * h * tt)
    for suffix, label in (("results.csv", "norad"), ("results_eps0.1.csv", "eps0.1")):
        f = RUN / tag / suffix
        if f.exists():
            d = pd.read_csv(f).iloc[0]
            r[f"Tmax_{label}_C"] = d.T_max_C
            r[f"Tend_{label}_C"] = d.T_end_avg_C
            r[f"Rth_{label}_KW"] = d.Rth_KW
            r[f"converged_{label}"] = bool(d.converged)
            if label == "eps0.1":
                r["rad_share_pct"] = d.rad_share_pct
    rows.append(r)
df = pd.DataFrame(rows)
df.to_csv(EXP / "results" / "design_summary.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 200)
print(df.to_string(index=False, float_format=lambda v: f"{v:.4g}"))

# ---- plots (data only)
colors = {8: "#2a5d9f", 16: "#c0392b", 24: "#1e8449"}
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
t2 = df[df.t_mm == 2]
for N, g in t2.groupby("N"):
    ax.plot(g.H_mm, g.Tmax_norad_C, "o-", color=colors[N], label=f"N = {N}, no radiation")
    if "Tmax_eps0.1_C" in g and g["Tmax_eps0.1_C"].notna().any():
        ax.plot(g.H_mm, g["Tmax_eps0.1_C"], "s--", color=colors[N], mfc="none",
                label=f"N = {N}, emissivity 0.1")
ax.set_xticks([10, 20, 30])
ax.set_xlabel("Fin height H [mm]")
ax.set_ylabel("Max. housing temperature [°C]")
ax.set_title("t = 2 mm, 40 W, 25 °C ambient")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(EXP / "images" / "tmax_vs_H.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
col = "Tmax_eps0.1_C" if "Tmax_eps0.1_C" in df and df["Tmax_eps0.1_C"].notna().all() else "Tmax_norad_C"
ax.plot(df.mass_g, df[col], "o", color="#2a5d9f")
for _, d in df.iterrows():
    ax.annotate(re.sub(r"_", " ", d.design), (d.mass_g, d[col]), fontsize=7,
                xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("Housing mass [g]")
ax.set_ylabel("Max. housing temperature [°C]")
ax.set_title("emissivity 0.1" if col == "Tmax_eps0.1_C" else "no radiation")
fig.tight_layout()
fig.savefig(EXP / "images" / "tmax_vs_mass.png")
plt.close(fig)
