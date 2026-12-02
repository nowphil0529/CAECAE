"""Compare the 3D CFD results with Kim et al. (2013) Table 2 and write tables and plots.

Inputs : <run>/cases/3D_H20_N*/results.csv (Fluent), paper_data/kim2013_table2.csv
Outputs: results/cfd3d_vs_experiment.csv, results/mesh_sensitivity.csv,
         images/rth_vs_N.png, images/rth_vs_dT.png

Radiation is not in the CFD model. The column eps_to_close_gap is the surface emissivity
that would make up the difference, estimated with the envelope approximation:
q_rad = eps * sigma * (Tw^4 - Ta^4) * A_env, A_env = outer cylinder (D + 2H) * L + the two
annular end faces between the base and the fin tips. It is an estimate, not a CFD result.
"""
import math
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from fl_session import RUN

EXP = Path(__file__).resolve().parents[1]
D, L, T_AMB, SIGMA = 0.060, 0.050, 298.15, 5.670374e-8

exp = pd.read_csv(EXP / "paper_data" / "kim2013_table2.csv")
frames = []
for f in sorted(Path(RUN, "cases").glob("3D_H20_N*/results.csv")):
    df = pd.read_csv(f)
    df["mesh"] = "fine" if "_s" not in df.tag.iloc[0] else "coarse(" + df.tag.iloc[0].split("_s")[1] + ")"
    frames.append(df)
    shutil.copy(f, EXP / "results" / f"cfd_{df.tag.iloc[0]}.csv")
cfd = pd.concat(frames, ignore_index=True)

m = cfd.merge(exp, on=["N", "H_mm", "dT_K"], how="left")   # q_W_x = CFD, q_W_y = experiment
m = m.rename(columns={"q_W_x": "q_cfd_W", "q_W_y": "q_exp_W", "Rth_KW": "Rth_exp"})
m["q_err_pct"] = (m.q_cfd_W - m.q_exp_W) / m.q_exp_W * 100
m["Rth_err_pct"] = (m.Rth_cfd - m.Rth_exp) / m.Rth_exp * 100
H = m.H_mm / 1000
A_env = math.pi * (D + 2 * H) * L + 2 * math.pi * ((D / 2 + H) ** 2 - (D / 2) ** 2)
Tw = T_AMB + m.dT_K
q_rad_per_eps = SIGMA * (Tw ** 4 - T_AMB ** 4) * A_env
m["eps_to_close_gap"] = (m.q_exp_W - m.q_cfd_W) / q_rad_per_eps

fine = m[m.mesh == "fine"].sort_values(["N", "dT_K"])
cols = ["N", "H_mm", "dT_K", "q_exp_W", "q_cfd_W", "q_err_pct", "Rth_exp", "Rth_unc_KW", "Rth_cfd",
        "Rth_err_pct", "eps_to_close_gap", "iterations", "balance_pct"]
fine[cols].to_csv(EXP / "results" / "cfd3d_vs_experiment.csv", index=False, float_format="%.4g")

mesh = m[m.tag.str.contains("_s")].copy()
if len(mesh):
    ref = fine.set_index(["N", "dT_K"])
    mesh["q_fine_W"] = [ref.loc[(n, d), "q_cfd_W"] for n, d in zip(mesh.N, mesh.dT_K)]
    mesh["coarse_vs_fine_pct"] = (mesh.q_cfd_W - mesh.q_fine_W) / mesh.q_fine_W * 100
    mesh[["N", "dT_K", "mesh", "q_cfd_W", "q_fine_W", "coarse_vs_fine_pct"]].to_csv(
        EXP / "results" / "mesh_sensitivity.csv", index=False, float_format="%.4g")
    print(mesh[["N", "dT_K", "mesh", "q_cfd_W", "q_fine_W", "coarse_vs_fine_pct"]].to_string(index=False))

pd.set_option("display.width", 200)
print(fine[cols].to_string(index=False, float_format=lambda v: f"{v:.3g}"))

# ---- plots (data only)
mid = fine.loc[fine.groupby("N").dT_K.apply(lambda s: (s - s.median()).abs().idxmin())]
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
ax.errorbar(mid.N, mid.Rth_exp, yerr=mid.Rth_unc_KW, fmt="o", color="#c0392b", capsize=3,
            label="Experiment (Kim et al. 2013)")
ax.plot(mid.N, mid.Rth_cfd, "s-", color="#2a5d9f", label="3D CFD (no radiation)")
ax.set_xscale("log")
ax.set_xticks([9, 12, 18, 36, 72])
ax.set_xticklabels(["9", "12", "18", "36", "72"])
ax.minorticks_off()
ax.set_xlabel("Fin number N")
ax.set_ylabel("Thermal resistance R_th [K/W]")
ax.set_title("H = 20 mm, ΔT ≈ 32 K")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(EXP / "images" / "rth_vs_N.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
colors = ["#2a5d9f", "#c0392b", "#1e8449", "#7d3c98", "#b9770e"]
for c, (n, g) in zip(colors, fine.groupby("N")):
    e = exp[(exp.N == n) & (exp.H_mm == 20)]
    ax.plot(e.dT_K, e.Rth_KW, "o", color=c, mfc="none", label=f"N={n} experiment")
    ax.plot(g.dT_K, g.Rth_cfd, "s-", color=c, ms=4, label=f"N={n} CFD")
ax.set_xlabel("T_w − T_amb [K]")
ax.set_ylabel("Thermal resistance R_th [K/W]")
ax.set_title("H = 20 mm")
ax.legend(frameon=False, fontsize=7, ncol=2)
fig.tight_layout()
fig.savefig(EXP / "images" / "rth_vs_dT.png")
plt.close(fig)
