# -*- coding: utf-8 -*-
"""Experiment 10, laptop B: results/B_static_results.json -> results/B_corner_refinement.csv (TASK.md section 6
columns) and images/B_convergence.png (element size vs stress, data only).

Entries whose APDL values are missing (failed mesh or solve) are skipped.
Displacements: mm in the JSON -> um in the CSV. Stresses: averaged; unaveraged values in *_unavg columns.
Run:  python scripts/B_make_tables.py
"""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = "H30_t2_N24_R1"
R_MM = 1.0
LEVEL_K = {"R2": 2, "R3": 3, "R4": 4, "R5": 5, "R6": 6, "R8": 8}
CASE_NAME = {"fixed": "P3", "relaxed": "P4", "one_end": "P4b"}

COLS = ["case", "constraint", "fillet_R_mm", "element_size_mm", "nodes", "overall_max_MPa", "overall_max_x_mm",
        "overall_max_y_mm", "overall_max_z_mm", "corner_max_MPa", "end_section_max_MPa", "fillet_mid_max_MPa",
        "fillet_max_MPa", "fillet_max_z_mm", "wall_mid_max_MPa", "wall_mid_between_fins_MPa", "fin_mid_max_MPa",
        "bore_radial_um", "wall_end_axial_um", "fin_end_axial_um",
        # added by B (definitions in B_notes.md)
        "overall_max_MPa_unavg", "fillet_all_max_MPa_unavg", "fillet_max_2_98_MPa", "fillet_max_2_98_z_mm",
        "solver_nodes"]
UM = {"bore_radial_um": "bore_radial_mm", "wall_end_axial_um": "wall_end_axial_mm",
      "fin_end_axial_um": "fin_end_axial_mm"}


def rows():
    data = json.load(open(os.path.join(BASE, "results", "B_static_results.json")))[TAG]
    out = []
    for cons in ("one_end", "fixed", "relaxed"):
        for lev in sorted(data.get(cons, {}), key=lambda l: LEVEL_K[l]):
            e = data[cons][lev]
            a = e.get("apdl")
            if not a:
                continue
            k = LEVEL_K[lev]
            r = {"case": "%s_R%g_R/%d" % (CASE_NAME[cons], R_MM, k), "constraint": cons, "fillet_R_mm": R_MM,
                 "element_size_mm": round(R_MM / k, 4), "nodes": e["nodes"],
                 "overall_max_MPa_unavg": e["mechanical"]["seqv_unavg"]["max"],
                 "fillet_all_max_MPa_unavg": e["mechanical"]["fillet_unavg"]["max"]}
            for c in COLS:
                if c in r:
                    continue
                if c in UM:
                    r[c] = a[UM[c]] * 1000.0
                elif c in a:
                    r[c] = a[c]
            out.append(r)
    return out


def main():
    rs = rows()
    path = os.path.join(BASE, "results", "B_corner_refinement.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in rs:
            w.writerow({c: (round(v, 4) if isinstance(v, float) else v) for c, v in r.items()})
    print("wrote", path, len(rs), "rows")

    # convergence: element size vs stress, fixed and relaxed side by side (same y scale), data only
    series = [("fillet_mid_max_MPa", "fillet_mid_max (z 30-70)", "#257de0", "o"),
              ("corner_max_MPa", "corner_max", "#f47230", "s"),
              ("end_section_max_MPa", "end_section_max", "#00b894", "^")]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
    for ax, cons in zip(axs, ("fixed", "relaxed")):
        sel = [r for r in rs if r["constraint"] == cons]
        x = [r["element_size_mm"] for r in sel]
        for key, lab, col, mk in series:
            ax.plot(x, [r[key] for r in sel], color=col, marker=mk, lw=2, ms=8, label=lab)
        ax.set_xlabel("fillet element size (mm)")
        ax.set_title("%s (%s)" % (CASE_NAME[cons], cons), fontsize=10)
        ax.set_xticks(x)
        ax.set_xticklabels(["%g" % v for v in x])
        ax.invert_xaxis()
        ax.grid(alpha=0.25)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylabel("von Mises (MPa, averaged)")
    axs[0].set_ylim(0, None)
    axs[1].legend(frameon=False, fontsize=8, loc="lower left")
    fig.tight_layout()
    img = os.path.join(BASE, "images", "B_convergence.png")
    fig.savefig(img, dpi=150)
    print("wrote", img)


if __name__ == "__main__":
    main()
