"""Plots for Experiment 07 (data only).

images/sz_along_z.png    : axial stress along the housing length, wall mid-radius between fins, cases A/B/C
                           and the plain tube
images/seqv_along_z.png  : von Mises stress along z for case A, under a fin and between fins
images/ur_along_z.png    : radial displacement along z (between fins), cases A/B/C and the plain tube
images/mesh_peak_vs_mid.png : case A, peak (end corner) vs mid-wall von Mises stress for two meshes
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

EXP = Path(__file__).resolve().parents[1]
PROF = EXP / "results" / "profiles"
IMG = EXP / "images"
CASES = [("H30_t2_N24_bc1", "A: both ends fixed", "#2a5d9f", "-"),
         ("H30_t2_N24_bc2", "B: one end fixed", "#c0392b", "-"),
         ("H30_t2_N24_bc3", "C: axial restraint only", "#1e8449", "-"),
         ("tube_bc3", "Plain tube, axial restraint only", "#7f7f7f", "--")]


def prof(tag, line):
    p = pd.read_csv(PROF / f"{tag}.csv", skipinitialspace=True)
    return p[p.line == line].sort_values("z_m")


fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
for tag, lab, c, ls in CASES:
    p = prof(tag, "between_fins")
    ax.plot(p.z_m * 1000, p.sz_Pa / 1e6, ls, color=c, label=lab)
ax.set_xlabel("Position along housing z [mm]")
ax.set_ylabel("Axial stress, wall mid-radius [MPa]")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(IMG / "sz_along_z.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
for line, lab, c in (("under_fin", "Under a fin", "#2a5d9f"), ("between_fins", "Between fins", "#c0392b")):
    p = prof("H30_t2_N24_bc1", line)
    ax.plot(p.z_m * 1000, p.seqv_Pa / 1e6, color=c, label=lab)
ax.set_xlabel("Position along housing z [mm]")
ax.set_ylabel("von Mises stress, wall mid-radius [MPa]")
ax.set_title("Case A: both ends fixed")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(IMG / "seqv_along_z.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
for tag, lab, c, ls in CASES:
    p = prof(tag, "between_fins")
    ax.plot(p.z_m * 1000, p.ur_m * 1e6, ls, color=c, label=lab)
ax.set_xlabel("Position along housing z [mm]")
ax.set_ylabel("Radial displacement, wall mid-radius [µm]")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(IMG / "ur_along_z.png")
plt.close(fig)

s = pd.read_csv(EXP / "results" / "thermal_stress_summary.csv").set_index("tag")
rows = [("H30_t2_N24_bc1", "1.25 mm"), ("H30_t2_N24_bc1_fine", "0.625 mm")]
fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
x = range(len(rows))
w = 0.35
peak = [s.loc[t, "seqv_max_Pa"] / 1e6 for t, _ in rows]
mid = [s.loc[t, "seqv_wall_mid_max_Pa"] / 1e6 for t, _ in rows]
b1 = ax.bar([i - w / 2 for i in x], peak, w, color="#c0392b", label="Peak (end corner, fin root)")
b2 = ax.bar([i + w / 2 for i in x], mid, w, color="#2a5d9f", label="Wall at mid-length")
for bars in (b1, b2):
    for b in bars:
        ax.annotate(f"{b.get_height():.0f}", (b.get_x() + b.get_width() / 2, b.get_height()),
                    xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
ax.set_xticks(list(x))
ax.set_xticklabels([f"In-plane element {e}\n({int(s.loc[t, 'n_nodes'])} nodes)" for t, e in rows])
ax.set_ylabel("von Mises stress [MPa]")
ax.set_title("Case A: both ends fixed")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(IMG / "mesh_peak_vs_mid.png")
plt.close(fig)
print("plots written")
