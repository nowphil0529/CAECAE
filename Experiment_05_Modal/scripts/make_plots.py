"""Plots for Experiment 05 (data only).

images/fin_freq_vs_H.png        : lowest fin-mode frequency (pre-stressed) vs fin height, per t and N
images/tmax_vs_fin_freq.png     : max housing temperature (Exp 04, emissivity 0.1) vs lowest fin-mode
                                  frequency for the 11 designs with a Fluent result
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

EXP = Path(__file__).resolve().parents[1]
df = pd.read_csv(EXP / "results" / "modal_summary.csv")
(EXP / "images").mkdir(exist_ok=True)

colors = {1: "#2a5d9f", 2: "#c0392b", 3: "#1e8449"}
markers = {8: "o", 16: "s", 24: "^"}
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
for t, g in df.groupby("t_mm"):
    for N, gn in g.groupby("N"):
        ax.plot(gn.H_mm, gn.f_fin_Hz_pre, marker=markers[N], color=colors[t], ls="-" if N == 16 else "none",
                mfc="none" if N != 16 else colors[t], label=f"t = {t} mm, N = {N}")
ax.set_yscale("log")
ax.set_xticks([10, 20, 30])
ax.set_xlabel("Fin height H [mm]")
ax.set_ylabel("Lowest fin-mode frequency [Hz]")
ax.set_title("Pre-stressed (operating temperature)")
ax.legend(frameon=False, fontsize=7, ncol=3)
fig.tight_layout()
fig.savefig(EXP / "images" / "fin_freq_vs_H.png")
plt.close(fig)

cfd = df[df.T_source == "cfd"]
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
ax.plot(cfd.f_fin_Hz_pre, cfd.T_op_C, "o", color="#2a5d9f")
for _, d in cfd.iterrows():
    ax.annotate(d.design.replace("_", " "), (d.f_fin_Hz_pre, d.T_op_C), fontsize=7,
                xytext=(4, 3), textcoords="offset points")
ax.set_xscale("log")
ax.minorticks_off()
ax.set_xticks([1500, 2000, 3000, 5000, 8000, 12000])
ax.set_xticklabels(["1500", "2000", "3000", "5000", "8000", "12000"])
ax.set_xlabel("Lowest fin-mode frequency, pre-stressed [Hz]")
ax.set_ylabel("Max. housing temperature, emissivity 0.1 [°C]")
fig.tight_layout()
fig.savefig(EXP / "images" / "tmax_vs_fin_freq.png")
plt.close(fig)
print("plots written")
