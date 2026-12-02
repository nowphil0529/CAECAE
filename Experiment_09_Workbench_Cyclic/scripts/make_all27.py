"""Experiment 09 P7: results/all27_results.json (Mechanical, one cyclic sector per design) + Experiment 05
MAPDL modal_summary.csv -> results/all27_summary.csv.

  python make_all27.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.dirname(EXP)
RES = os.path.join(EXP, "results")

wb = json.load(open(os.path.join(RES, "all27_results.json")))
mapdl = {r["design"]: r for r in csv.DictReader(open(os.path.join(ROOT, "Experiment_05_Modal", "results",
                                                                     "modal_summary.csv")))}

cols = ["design", "H", "t", "N", "nodes", "f_fin_Hz", "f_fin_HI", "f_lowest_Hz", "lowest_type", "lowest_HI",
        "mass_g", "mapdl_f_fin_Hz", "diff_pct", "mapdl_f_lowest_Hz", "diff_lowest_pct", "mapdl_mass_g"]
rows = []
for H in (30, 20, 10):
    for t in (1, 2, 3):
        for N in (8, 16, 24):
            tag = "H%d_t%d_N%d" % (H, t, N)
            if tag not in wb:
                continue
            r = wb[tag]["levels"]["base"]
            m = mapdl[tag]
            fin = r["lowest_fin"]
            ff = fin["freq_Hz"] if fin else None
            mf = float(m["f_fin_Hz_free"])
            ml = float(m["f_low_Hz_free"])
            rows.append({"design": tag, "H": H, "t": t, "N": N, "nodes": r["nodes"],
                         "f_fin_Hz": "%.2f" % ff if ff else "",
                         "f_fin_HI": fin["harmonic_index"] if fin else "",
                         "f_lowest_Hz": "%.2f" % r["lowest"]["freq_Hz"], "lowest_type": r["lowest"]["type"],
                         "lowest_HI": r["lowest"]["harmonic_index"],
                         "mass_g": "%.2f" % r["mass_360_g"],
                         "mapdl_f_fin_Hz": m["f_fin_Hz_free"],
                         "diff_pct": "%.3f" % ((ff / mf - 1) * 100) if ff else "",
                         "mapdl_f_lowest_Hz": m["f_low_Hz_free"],
                         "diff_lowest_pct": "%.3f" % ((r["lowest"]["freq_Hz"] / ml - 1) * 100),
                         "mapdl_mass_g": m["mass_g"]})

with open(os.path.join(RES, "all27_summary.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print("%-11s nodes %6d  fin %9s Hz (MAPDL %8s, %7s %%)  lowest %9s %-7s  mass %7s g" % (
        r["design"], r["nodes"], r["f_fin_Hz"], r["mapdl_f_fin_Hz"], r["diff_pct"], r["f_lowest_Hz"],
        r["lowest_type"], r["mass_g"]))
print("%d designs" % len(rows))
