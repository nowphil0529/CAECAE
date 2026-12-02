"""Experiment 09 P8: results/static_results.json (Mechanical static, cyclic sector) ->
results/static_mesh_study.csv (P8-1, H30_t2_N24) and results/static_tube_check.csv (P8-2, tube_N24).

  python make_static.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(HERE), "results")
d = json.load(open(os.path.join(RES, "static_results.json")))

if "H30_t2_N24" in d:
    rows = []
    for lev in ("coarse", "base", "fine"):
        r = d["H30_t2_N24"]["levels"].get(lev)
        if not r:
            continue
        a = r["apdl"]
        rows.append({"level": lev, "element_size_mm": r["element_size_mm"], "axial_div": r["axial_div"],
                     "fin_thickness_div": r["thickness_div"], "nodes": r["nodes"], "elements": r["elements"],
                     "seqv_wall_mid_max_MPa": "%.2f" % a["seqv_wall_mid_max_MPa"],
                     "seqv_fin_mid_max_MPa": "%.2f" % a["seqv_fin_mid_max_MPa"],
                     "seqv_fin_mid_r41_max_MPa": "%.2f" % a["seqv_fin_mid_r41_max_MPa"],
                     "seqv_max_MPa": "%.2f" % a["seqv_max_MPa"],
                     "seqv_max_at_r_mm": "%.3f" % (a["seqv_max_x_mm"] ** 2 + a["seqv_max_y_mm"] ** 2) ** 0.5,
                     "seqv_max_at_z_mm": "%.1f" % a["seqv_max_z_mm"],
                     "seqv_corner_fin_width_max_MPa": "%.2f" % a["seqv_corner_max_MPa"],
                     "ur_bore_mid_um": "%.2f" % (a["ur_bore_mid_mm"] * 1000),
                     "uz_end_max_um": "%.2f" % (a["uz_end_max_mm"] * 1000),
                     "mech_seqv_max_MPa": "%.2f" % r["mechanical"]["seqv"]["max"]})
    with open(os.path.join(RES, "static_mesh_study.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)

if "tube_N24" in d:
    E, NU, A, DT, R = 68900.0, 0.33, 23.6e-6, 74.86 - 25.0, 36.0
    sz_th = -E * A * DT
    ur_th = (1 + NU) * A * DT * R * 1000
    r = d["tube_N24"]["levels"]["base"]
    a, m = r["apdl"], r["mechanical"]
    out = [("sz_min_MPa (Mechanical, base sector)", m["sz"]["min"], sz_th),
           ("sz_max_MPa (Mechanical, base sector)", m["sz"]["max"], sz_th),
           ("sr_absmax_MPa", max(abs(m["sr"]["min"]), abs(m["sr"]["max"])), 0.0),
           ("sh_absmax_MPa", max(abs(m["sh"]["min"]), abs(m["sh"]["max"])), 0.0),
           ("seqv_max_MPa", m["seqv"]["max"], abs(sz_th)),
           ("ur_bore_mid_um", a["ur_bore_mid_mm"] * 1000, ur_th)]
    with open(os.path.join(RES, "static_tube_check.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "workbench", "analytic", "diff_pct"])
        for name, v, th in out:
            w.writerow([name, "%.4f" % v, "%.4f" % th, ("%.4f" % ((v / th - 1) * 100)) if th else ""])
            print(name, "%.4f" % v, "%.4f" % th)
    print("nodes", r["nodes"])
