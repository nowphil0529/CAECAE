# -*- coding: utf-8 -*-
"""Experiment 09 post-processing (standard library only).

Reads results/mechanical_results.json and the per-level mode lists written by mech_exp09.py and makes
  results/sector_modes_<tag>.csv      (base mesh, columns harmonic_index, mode, freq_Hz)
  results/mesh_convergence.csv        (H30_t2_N24, levels coarse / base / fine, plus the axial check)
  results/comparison.csv              (Workbench sector vs MAPDL sector (Exp05) vs Workbench 360 (Exp06))
"""
import csv
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
RES = os.path.join(EXP, "results")

# reference values (TASK.md section 4; Experiment 05 / 06 reports)
MAPDL = {"H30_t2_N24": 1773.740, "H30_t1_N24": 936.38, "H30_t3_N24": 2474.4}   # all harmonic index 5
WB360 = {"H30_t2_N24": 1777.3}
MASS_MAPDL = {"H30_t1_N24": 452.26, "H30_t2_N24": 646.66, "H30_t3_N24": 841.06}

data = json.load(open(os.path.join(RES, "mechanical_results.json")))

# base-mesh mode lists under the names TASK.md asks for
for tag in data:
    src = os.path.join(RES, "sector_modes_%s_base.csv" % tag)
    if os.path.exists(src):
        shutil.copyfile(src, os.path.join(RES, "sector_modes_%s.csv" % tag))

# mesh convergence (t2)
lv = data["H30_t2_N24"]["levels"]
rows, prev = [], None
for name in ("coarse", "base", "fine"):
    if name not in lv:
        continue
    d = lv[name]
    f = d["lowest"]["freq_Hz"]
    chg = "" if prev is None else "%.3f" % ((f - prev) / prev * 100)
    rows.append([name, d["element_size_mm"], d["axial_div"], d["thickness_div"], d["nodes"], d["elements"],
                 "%.3f" % f, chg])
    prev = f
# axial check (same in-plane mesh as base, 80 instead of 40 divisions along z); change vs base
if "axial80" in lv and "base" in lv:
    d, fb = lv["axial80"], lv["base"]["lowest"]["freq_Hz"]
    f = d["lowest"]["freq_Hz"]
    rows.append(["axial80 (vs base)", d["element_size_mm"], d["axial_div"], d["thickness_div"], d["nodes"],
                 d["elements"], "%.3f" % f, "%.3f" % ((f - fb) / fb * 100)])
with open(os.path.join(RES, "mesh_convergence.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["level", "element_size_mm", "axial_div", "thickness_div", "nodes", "elements", "f_lowest_Hz",
                "change_pct"])
    w.writerows(rows)

# comparison
with open(os.path.join(RES, "comparison.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["design", "wb_sector_Hz", "wb_sector_HI", "mapdl_sector_Hz", "diff_vs_mapdl_pct", "wb_360_Hz",
                "diff_vs_wb360_pct", "wb_sector_mass_360_g", "mapdl_mass_g", "nodes"])
    for tag in ("H30_t1_N24", "H30_t2_N24", "H30_t3_N24"):
        if tag not in data or "base" not in data[tag]["levels"]:
            continue
        d = data[tag]["levels"]["base"]
        f = d["lowest"]["freq_Hz"]
        m = MAPDL.get(tag)
        r = WB360.get(tag)
        w.writerow([tag, "%.3f" % f, d["lowest"]["harmonic_index"], m, "%.3f" % ((f - m) / m * 100) if m else "",
                    r or "", "%.3f" % ((f - r) / r * 100) if r else "",
                    "%.2f" % d["mass_360_g"] if d.get("mass_360_g") else "", MASS_MAPDL.get(tag, ""),
                    d["nodes"]])

# every (harmonic index, mode) of the base mesh vs the MAPDL cyclic sector of Experiment 05
# (Exp05 lists the same 6 sets per harmonic index; pair them in frequency order within each index)
ROOT = os.path.dirname(EXP)
with open(os.path.join(RES, "modes_vs_mapdl.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["design", "harmonic_index", "mode", "wb_sector_Hz", "mapdl_sector_Hz", "diff_pct"])
    for tag in ("H30_t1_N24", "H30_t2_N24", "H30_t3_N24"):
        p = os.path.join(ROOT, "Experiment_05_Modal", "results", "cases", "%s_modes.csv" % tag)
        if tag not in data or not os.path.exists(p):
            continue
        ref = {}
        for r in csv.DictReader(open(p)):
            ref.setdefault(int(r["harmonic_index"]), []).append(float(r["freq_Hz"]))
        wb = {}
        for m in data[tag]["levels"]["base"]["modes"]:
            wb.setdefault(m["harmonic_index"], []).append(m["freq_Hz"])
        diffs = []
        for hi in sorted(wb):
            a, b = sorted(wb[hi]), sorted(ref.get(hi, []))
            for k in range(min(len(a), len(b))):
                d = (a[k] - b[k]) / b[k] * 100
                diffs.append(d)
                w.writerow([tag, hi, k + 1, "%.3f" % a[k], "%.3f" % b[k], "%.3f" % d])
        print("%s: %d modes paired with MAPDL, diff %.3f .. %.3f %%" % (tag, len(diffs), min(diffs), max(diffs)))

for fn in ("mesh_convergence.csv", "comparison.csv"):
    print("== " + fn)
    print(open(os.path.join(RES, fn)).read())
