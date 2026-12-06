# -*- coding: utf-8 -*-
"""Experiment 09: why the 1.25 mm mesh is the base mesh (H30_t2_N24 sector).

Reads results/mesh_quality_H30_t2_N24.csv and results/mesh_convergence.csv and draws
images/mesh_quality_compare.png: element quality (average), aspect ratio (average) and skewness (max)
for the 2.5 / 1.25 / 0.625 mm levels, with nodes and lowest frequency under each bar.
Usage: python plot_mesh_quality_compare.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
RES = os.path.join(EXP, "results")

q = pd.read_csv(os.path.join(RES, "mesh_quality_H30_t2_N24.csv"))
conv = pd.read_csv(os.path.join(RES, "mesh_convergence.csv")).set_index("level")
LEVELS = ["coarse", "base", "fine"]


def metric(name, col):
    return q[q.metric == name].set_index("level").loc[LEVELS, col].values


eq_avg = metric("ElementQuality", "average")
ar_avg = metric("AspectRatio", "average")
sk_max = metric("Skewness", "max")
labels = [f"{conv.loc[l, 'element_size_mm']:g} mm\n{conv.loc[l, 'nodes']:,} nodes\n{conv.loc[l, 'f_lowest_Hz']:.1f} Hz"
          for l in LEVELS]

BASE, OTHER = "#0070C0", "#BFBFBF"
cols = [OTHER, BASE, OTHER]
panels = [
    ("Element quality (average)", "1 is best  ↑", eq_avg, (0, 1.0), "{:.2f}", None),
    ("Aspect ratio (average)", "1 is best  ↓", ar_avg, (0, 6.5), "{:.1f}", None),
    ("Skewness (max)", "0 is best  ↓   (limit 0.95)", sk_max, (0, 1.0), "{:.2f}", 0.95),
]

fig, axes = plt.subplots(1, 3, figsize=(12, 4.3), dpi=200)
for ax, (title, sub, vals, ylim, fmt, limit) in zip(axes, panels):
    bars = ax.bar(range(3), vals, color=cols, width=0.6, zorder=3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + ylim[1] * 0.02, fmt.format(v), ha="center", va="bottom",
                fontsize=12, fontweight="bold", color="black")
    if limit is not None:
        ax.axhline(limit, color="#C00000", ls="--", lw=1.5, zorder=2)
        ax.text(2.45, limit + 0.015, f"acceptable < {limit}", color="#C00000", ha="right", va="bottom", fontsize=9)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=18)
    ax.text(0.5, 1.02, sub, transform=ax.transAxes, ha="center", va="bottom", fontsize=9.5, color="#595959")
    ax.set_xticks(range(3)); ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylim(*ylim)
    ax.grid(axis="y", color="#E0E0E0", zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

fig.suptitle("Mesh levels for the H30·t2·N24 sector — 1.25 mm has the best element shape at 0.5 % frequency change",
             fontsize=12.5, y=0.98)
fig.tight_layout(rect=(0, 0, 1, 0.97))
out = os.path.join(EXP, "images", "mesh_quality_compare.png")
fig.savefig(out, facecolor="white")
print("written", out)
