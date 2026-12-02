"""Collect the Experiment 08 Fluent results into a table and plots (data only).

Inputs : <run>/cases/<tag>/results.csv (no radiation) and results_eps0.1.csv for the four
         Experiment 08 cases, plus H30_t2_N24 from Experiment 04 for comparison
Outputs: results/exp08_summary.csv, results/cases/*.csv (copies),
         images/tmax_vs_thickness.png, images/sensitivity.png
"""
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RUN = Path.home() / "ansys-work" / "exp03_run" / "cases"
EXP = Path(__file__).resolve().parents[1]
CASES = ["H30_t1_N24", "H30_t2_N24", "H30_t3_N24", "H30_t2_N24_q50", "H30_t2_N24_amb40"]
(EXP / "results" / "cases").mkdir(parents=True, exist_ok=True)
(EXP / "images").mkdir(exist_ok=True)

rows = []
for tag in CASES:
    for suffix, label in (("results.csv", "no_rad"), ("results_eps0.1.csv", "eps0.1")):
        f = RUN / tag / suffix
        d = pd.read_csv(f).iloc[0]
        shutil.copy(f, EXP / "results" / "cases" / f"{tag}_{label}.csv")
        q = d.get("q_motor_W", 40.0)
        amb = d.get("T_amb_C", 25.0) if "T_amb_C" in d else 25.0
        rows.append(dict(case=tag, radiation=label, q_motor_W=q, T_amb_C=amb, iterations=int(d.iterations),
                         converged=bool(d.converged), T_max_C=d.T_max_C, T_end_avg_C=d.T_end_avg_C,
                         rise_K=d.T_max_C - amb, Rth_KW=(d.T_max_C - amb) / q,
                         balance_pct=d.balance_pct, rad_share_pct=d.get("rad_share_pct", float("nan"))))
df = pd.DataFrame(rows)
df.to_csv(EXP / "results" / "exp08_summary.csv", index=False)
print(df.to_string(index=False))

fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
for label, lab, c in (("no_rad", "No radiation", "#c0392b"), ("eps0.1", "Emissivity 0.1", "#2a5d9f")):
    p = df[(df.radiation == label) & df.case.isin(CASES[:3])]
    t = [1, 2, 3]
    ax.plot(t, p.T_max_C, "o-", color=c, label=lab)
ax.set_xticks([1, 2, 3])
ax.set_xlabel("Fin thickness t [mm] (H = 30 mm, N = 24)")
ax.set_ylabel("Maximum housing temperature [°C]")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(EXP / "images" / "tmax_vs_thickness.png")
plt.close(fig)

labels = ["40 W, 25 °C", "50 W, 25 °C", "40 W, 40 °C"]
tags = ["H30_t2_N24", "H30_t2_N24_q50", "H30_t2_N24_amb40"]
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
w = 0.35
for k, (label, lab, c) in enumerate((("no_rad", "No radiation", "#c0392b"), ("eps0.1", "Emissivity 0.1", "#2a5d9f"))):
    vals = [df[(df.case == t) & (df.radiation == label)].T_max_C.iloc[0] for t in tags]
    bars = ax.bar([i + (k - 0.5) * w for i in range(3)], vals, w, color=c, label=lab)
    for b in bars:
        ax.annotate(f"{b.get_height():.1f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
ax.set_xticks(range(3))
ax.set_xticklabels(labels)
ax.set_xlabel("Motor loss, ambient temperature (H30·t2·N24)")
ax.set_ylabel("Maximum housing temperature [°C]")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(EXP / "images" / "sensitivity.png")
plt.close(fig)
print("plots written")
