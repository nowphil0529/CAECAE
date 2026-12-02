"""Tidy results/mesh_convergence_uniform.csv after the uniform-refinement runs (mech_exp09.py, UNIFORM mode).

Levels were added in more than one run, so the rows are sorted by element type and node count and
change_pct is recomputed against the previous SOLVED level of the same element type. The lowest_type
column is dropped: in these runs the fin-tip node selection of the APDL post snippet picked no nodes
(log: "fin modes 0 of 78"), so every mode was labelled "housing"; the 1.25 mm hex value (1776.406 Hz)
is the same mode that P7 labels a fin mode (HI 5, all27_summary.csv).
Usage: python tidy_uniform.py
"""
import csv
from pathlib import Path

P = Path(__file__).resolve().parent.parent / "results" / "mesh_convergence_uniform.csv"
rows = list(csv.DictReader(open(P, newline="")))
order = {"hex": 0, "tet": 1}
rows.sort(key=lambda r: (order.get(r["element"], 9), int(r["nodes"])))
prev = {}
for r in rows:
    r.pop("lowest_type", None)
    r["change_pct"] = ""
    if r["status"] != "solved":
        continue
    f = float(r["f_lowest_Hz"])
    if r["element"] in prev:
        r["change_pct"] = "%.3f" % ((f / prev[r["element"]] - 1) * 100)
    prev[r["element"]] = f
cols = ["element", "element_size_mm", "axial_div", "thickness_div", "wall_div", "nodes", "elements",
        "f_lowest_Hz", "change_pct", "status"]
with open(P, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(",".join(r[c] for c in cols))
