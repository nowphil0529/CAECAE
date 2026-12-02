"""Experiment 10 laptop A (P1, P2): dumps of A_mech_static.py -> tables and graphs.

  python A_make_tables.py            (all cases found in results/A_static_results.json)

Inputs (per case, copied from the solver folder by A_mech_static.py into wb_project/A/dumps/<case>/):
  exp09_static.csv  Experiment 09 P8 APDL values (unchanged definitions)
  A_nodes.csv       node, x, y, z [mm], averaged SEQV [MPa], radial and axial displacement [mm], NSEL status
  A_presol.txt      PRESOL,S,PRIN: element-nodal (unaveraged) principal stresses and SEQV
  A_path_[ABC].csv  PAGET table: x, y, z, s, SEQV averaged, SEQV unaveraged (NOAV)
Outputs:
  results/A_corner_refinement.csv   columns of TASK.md 6 (+ _unavg columns)
  results/A_check_exp09.csv         WORK_A 3 check table vs Experiment 09 P8-1
  results/A_path_A.csv, A_path_B.csv, A_path_C.csv
  images/A_path_A.png, A_path_B.png, A_path_C.png, A_P2_refinement.png (when P2 cases exist)
Definitions: TASK.md 2.2 (Experiment 09 definitions with tolerance 1e-3 mm, plus the new values).
"""
import csv
import json
import math
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
RES = os.path.join(BASE, "results")
IMG = os.path.join(BASE, "images")
TOL = 1e-3
ZTOL_MID = 1e-2
T_HALF = 1.0          # fin half thickness [mm]
HALF_DEG = 7.5        # sector half angle [deg]
EXP09 = {"P1_1.25": {"nodes": 16005, "wall_mid_max_MPa": 95.74, "fin_mid_max_MPa": 77.40,
                     "overall_max_MPa": 301.48, "corner_max_MPa": 202.92, "bore_radial_um": 65.57,
                     "fin_end_axial_um": 77.69},
         "P1_0.625": {"nodes": 53201, "wall_mid_max_MPa": 95.61, "fin_mid_max_MPa": 79.56,
                      "overall_max_MPa": 344.15, "corner_max_MPa": 279.04, "bore_radial_um": 65.54,
                      "fin_end_axial_um": 77.65}}
CASE_ORDER = ["P1_1.25", "P1_0.625", "P2_0.625", "P2_0.3125", "P2_0.156"]


def read_nodes(path):
    nodes = {}
    for line in open(path):
        p = line.split(",")
        if len(p) < 8:
            continue
        n, x, y, z, s, ur, uz, st = [float(v) for v in p[:8]]
        if st <= 0:          # node number not used / not selected
            continue
        nodes[int(n)] = {"x": x, "y": y, "z": z, "r": math.hypot(x, y),
                         "th": math.degrees(math.atan2(y, x)), "s": s, "ur": ur, "uz": uz}
    return nodes


def read_presol(path):
    """max element-nodal SEQV per node over all elements sharing the node"""
    un = {}
    num = re.compile(r"^\s*(\d+)((\s+[-+0-9.Ee]+){5})\s*$")
    for line in open(path, errors="replace"):
        m = num.match(line)
        if not m:
            continue
        vals = m.group(2).split()
        try:
            seqv = float(vals[4])
        except ValueError:
            continue
        n = int(m.group(1))
        if seqv > un.get(n, -1.0):
            un[n] = seqv
    return un


def region_max(nodes, un, pick, key="s"):
    best, bn = None, None
    for n, d in nodes.items():
        if not pick(d):
            continue
        v = d[key] if un is None else un.get(n)
        if v is None:
            continue
        if best is None or v > best:
            best, bn = v, n
    return best, bn


def f2(v, fmt="%.2f"):
    return "" if v is None else fmt % v


def case_values(nodes, un):
    out = {}
    # Experiment 09 tolerance is 1e-3 mm. With the biased axial mesh of P2 the mid-length node plane can sit
    # up to ~2e-3 mm off z = 50 (P2_0.625: 49.998), so the mid-length plane uses 1e-2 mm (A_notes.md).
    at = lambda d, z: abs(d["z"] - z) < (ZTOL_MID if z == 50 else TOL)
    picks = {
        "overall_max": lambda d: True,
        "corner_max": lambda d: (at(d, 0) or at(d, 100)) and abs(d["r"] - 40) < TOL and abs(d["y"]) <= T_HALF + TOL,
        "end_section_max": lambda d: d["z"] >= 99.5 - TOL or d["z"] <= 0.5 + TOL,
        "wall_mid_max": lambda d: at(d, 50) and d["r"] <= 40 + TOL,
        "wall_mid_between_fins": lambda d: at(d, 50) and 36 - TOL <= d["r"] <= 40 + TOL
        and abs(abs(d["th"]) - HALF_DEG) < 0.01,
        "fin_mid_max": lambda d: at(d, 50) and d["r"] > 40 + TOL,
        # fin root line without fillet: r = 40, |y| = t/2 (x = 39.987)
        "fillet_mid_max": lambda d: abs(d["r"] - 40) < TOL and abs(abs(d["y"]) - T_HALF) < TOL
        and 30 - TOL <= d["z"] <= 70 + TOL,
        "fillet_max": lambda d: abs(d["r"] - 40) < TOL and abs(abs(d["y"]) - T_HALF) < TOL and d["z"] <= 98 + TOL,
        # added by A: TASK "z <= 98" also contains the other fixed end z = 0; this one excludes both ends
        "fillet_max_2to98": lambda d: abs(d["r"] - 40) < TOL and abs(abs(d["y"]) - T_HALF) < TOL
        and 2 - TOL <= d["z"] <= 98 + TOL,
    }
    for name, pk in picks.items():
        v, n = region_max(nodes, None, pk)
        vu, nu = region_max(nodes, un, pk)
        out[name + "_MPa" if not name.endswith("fins") else name + "_MPa"] = v
        out[name + "_MPa_unavg"] = vu
        if name == "overall_max":
            for c in "xyz":
                out["overall_max_%s_mm" % c] = nodes[n][c]
                out["overall_max_unavg_%s_mm" % c] = nodes[nu][c] if nu else None
        if name.startswith("fillet_max"):
            out[name + "_z_mm"] = nodes[n]["z"] if n else None
            out[name.replace("fillet_max", "fillet_max_unavg") + "_z_mm"] = nodes[nu]["z"] if nu else None
    v, _ = region_max(nodes, None, lambda d: abs(d["r"] - 36) < TOL and at(d, 50), "ur")
    out["bore_radial_um"] = v * 1000 if v is not None else None
    v, _ = region_max(nodes, None, lambda d: at(d, 100) and d["r"] <= 40 + TOL, "uz")
    out["wall_end_axial_um"] = v * 1000 if v is not None else None
    v, _ = region_max(nodes, None, lambda d: at(d, 100), "uz")
    out["fin_end_axial_um"] = v * 1000 if v is not None else None
    out["n_root_nodes"] = sum(1 for d in nodes.values() if abs(d["r"] - 40) < TOL and abs(abs(d["y"]) - T_HALF) < TOL)
    out["n_between_fins_nodes"] = sum(1 for d in nodes.values() if at(d, 50) and 36 - TOL <= d["r"] <= 40 + TOL
                                      and abs(abs(d["th"]) - HALF_DEG) < 0.01)
    return out


def read_path(path):
    rows = []
    for line in open(path):
        p = line.split(",")
        if len(p) >= 6:
            rows.append([float(v) for v in p[:6]])
    return rows


def main():
    meta = json.load(open(os.path.join(RES, "A_static_results.json")))
    cases = [c for c in CASE_ORDER if c in meta]
    stress_cols = ["overall_max_MPa", "corner_max_MPa", "end_section_max_MPa", "fillet_mid_max_MPa",
                   "fillet_max_MPa", "fillet_max_2to98_MPa", "wall_mid_max_MPa", "wall_mid_between_fins_MPa",
                   "fin_mid_max_MPa"]
    cols = ["case", "constraint", "fillet_R_mm", "element_size_mm", "nodes", "overall_max_MPa", "overall_max_x_mm",
            "overall_max_y_mm", "overall_max_z_mm", "corner_max_MPa", "end_section_max_MPa", "fillet_mid_max_MPa",
            "fillet_max_MPa", "fillet_max_z_mm", "wall_mid_max_MPa", "wall_mid_between_fins_MPa", "fin_mid_max_MPa",
            "bore_radial_um", "wall_end_axial_um", "fin_end_axial_um"]
    cols += [c + "_unavg" for c in stress_cols] + ["overall_max_unavg_x_mm", "overall_max_unavg_y_mm",
                                                    "overall_max_unavg_z_mm", "fillet_max_unavg_z_mm",
                                                    "fillet_max_2to98_MPa", "fillet_max_2to98_z_mm",
                                                    "fillet_max_unavg_2to98_z_mm",
                                                    "mesh_method", "sphere_radius_mm", "element_types"]
    rows, checks, paths = [], [], {"A": [], "B": [], "C": []}
    for c in cases:
        m = meta[c]
        dd = m["dump_dir"]
        nodes = read_nodes(os.path.join(dd, "A_nodes.csv"))
        un = read_presol(os.path.join(dd, "A_presol.txt"))
        v = case_values(nodes, un)
        size = m["sphere_element_size_mm"] or m["element_size_mm"]
        row = {"case": c, "constraint": "fixed", "fillet_R_mm": 0, "element_size_mm": size, "nodes": m["nodes"],
               "mesh_method": m["mesh_method"], "sphere_radius_mm": m["sphere_radius_mm"] or "",
               "element_types": json.dumps(m.get("element_types"))}
        for k in cols:
            if k in v:
                row[k] = f2(v[k], "%.3f" if k.endswith("_mm") else "%.2f")
        rows.append(row)
        print("%s: nodes %d (dump %d), unaveraged nodes %d, root-line nodes %d, between-fins nodes %d"
              % (c, m["nodes"], len(nodes), len(un), v["n_root_nodes"], v["n_between_fins_nodes"]))
        a = m["apdl_exp09"] or {}
        ref = EXP09.get(c)
        pairs = [("nodes", m["nodes"], None), ("wall_mid_max_MPa", v["wall_mid_max_MPa"], a.get("seqv_wall_mid_max_MPa")),
                 ("fin_mid_max_MPa", v["fin_mid_max_MPa"], a.get("seqv_fin_mid_max_MPa")),
                 ("overall_max_MPa", v["overall_max_MPa"], a.get("seqv_max_MPa")),
                 ("corner_max_MPa", v["corner_max_MPa"], a.get("seqv_corner_max_MPa")),
                 ("bore_radial_um", v["bore_radial_um"], a.get("ur_bore_mid_mm", 0) * 1000 if a else None),
                 ("fin_end_axial_um", v["fin_end_axial_um"], a.get("uz_end_max_mm", 0) * 1000 if a else None)]
        for name, dump_v, apdl_v in pairs:
            r = ref.get(name) if ref else None
            diff = (100.0 * ((apdl_v if apdl_v is not None else dump_v) / r - 1)) if r else None
            checks.append({"case": c, "value": name, "exp10_apdl": f2(apdl_v) if name != "nodes" else dump_v,
                           "exp10_from_dump": f2(dump_v) if name != "nodes" else len(nodes),
                           "exp09": r if r is not None else "", "diff_pct": f2(diff, "%.3f")})
        for k in "ABC":
            pf = os.path.join(dd, "A_path_%s.csv" % k)
            if os.path.exists(pf):
                for p in read_path(pf):
                    paths[k].append([c] + p)

    with open(os.path.join(RES, "A_corner_refinement.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(RES, "A_check_exp09.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["case", "value", "exp10_apdl", "exp10_from_dump", "exp09", "diff_pct"])
        w.writeheader()
        w.writerows(checks)
    for ch in checks:
        print("  check", ch)
    for k, rr in paths.items():
        if not rr:
            continue
        with open(os.path.join(RES, "A_path_%s.csv" % k), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["case", "x_mm", "y_mm", "z_mm", "s_mm", "seqv_avg_MPa", "seqv_unavg_MPa"])
            for p in rr:
                w.writerow([p[0]] + ["%.4f" % p[1], "%.4f" % p[2], "%.4f" % p[3], "%.4f" % p[4],
                                     "%.3f" % p[5], "%.3f" % p[6]])
        zeros = sum(1 for p in rr if p[5] == 0.0)
        print("path %s: %d points, %d zero (outside the mesh?)" % (k, len(rr), zeros))
        # graph: data only
        fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=150)
        xi = 1 if k == "A" else 3
        for c in [c for c in CASE_ORDER if c.startswith("P1")]:
            pts = [p for p in rr if p[0] == c]
            if not pts:
                continue
            xs = [math.hypot(p[1], p[2]) if k == "A" else p[3] for p in pts]
            ax.plot(xs, [p[5] for p in pts], "-", lw=1.3, label="%s mm averaged" % c[3:])
            ax.plot(xs, [p[6] for p in pts], "--", lw=1.0, label="%s mm unaveraged" % c[3:])
        ax.set_xlabel("r [mm]" if k == "A" else "z [mm]")
        ax.set_ylabel("von Mises stress [MPa]")
        ax.legend(fontsize=8, frameon=False)
        fig.tight_layout()
        fig.savefig(os.path.join(IMG, "A_path_%s.png" % k))
        plt.close(fig)
    p2 = [r for r in rows if r["case"].startswith("P2")]
    if p2:
        fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=150)
        xs = [float(r["element_size_mm"]) for r in p2]
        for col, lab in (("overall_max_MPa", "overall max"), ("corner_max_MPa", "corner (fin width)"),
                         ("end_section_max_MPa", "end section z >= 99.5 mm"), ("wall_mid_max_MPa", "wall mid-length")):
            ax.plot(xs, [float(r[col]) for r in p2], "o-", lw=1.2, label=lab)
        ax.set_xscale("log")
        ax.set_xlabel("local element size at the corner [mm]")
        ax.set_ylabel("von Mises stress (averaged) [MPa]")
        ax.legend(fontsize=8, frameon=False)
        fig.tight_layout()
        fig.savefig(os.path.join(IMG, "A_P2_refinement.png"))
        plt.close(fig)
    for r in rows:
        print({k: r.get(k) for k in ["case", "element_size_mm", "nodes", "overall_max_MPa", "corner_max_MPa",
                                     "end_section_max_MPa", "fillet_mid_max_MPa", "fillet_max_MPa", "fillet_max_z_mm",
                                     "fillet_max_2to98_MPa", "fillet_max_2to98_z_mm", "wall_mid_max_MPa", "overall_max_MPa_unavg", "corner_max_MPa_unavg"]})


if __name__ == "__main__":
    main()
