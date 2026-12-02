"""Experiment 01 post-processing.

Reads the files written by MAPDL (run/<mesh>/summary.txt, nodal_temperature.csv),
computes quantities that need area integration from the ANSYS nodal temperatures,
checks the energy balance, compares with 1D fin theory and writes results/ + images/.

Everything labelled "ANSYS" comes from the MAPDL output files. The 1D theory is
computed here in Python and is labelled as such.
"""
import math
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

EXP = Path(__file__).resolve().parents[1]
RES = EXP / "results"
IMG = EXP / "images"
MESH_ORDER = ["coarse", "medium", "fine"]

# SI units, same values as apdl/exp01_fin_thermal.inp
L, t, w = 0.020, 0.002, 0.100       # m
k, h = 167.0, 15.0                  # W/(m K), W/(m^2 K)
T_root, T_amb = 60.0, 25.0          # degC


# ---------------------------------------------------------------- 1D theory
def fin_theory():
    """Straight fin of uniform cross-section, convective tip (Incropera Table 3.4, case A)."""
    A = w * t                       # cross-section [m^2]
    P = 2 * (w + t)                 # exposed perimeter [m]
    m = math.sqrt(h * P / (k * A))
    M = math.sqrt(h * P * k * A)
    th_b = T_root - T_amb
    r = h / (m * k)
    den = math.cosh(m * L) + r * math.sinh(m * L)
    profile = lambda x: T_amb + th_b * (np.cosh(m * (L - x)) + r * np.sinh(m * (L - x))) / den
    q = M * th_b * (math.sinh(m * L) + r * math.cosh(m * L)) / den
    return dict(A=A, P=P, m=m, mL=m * L, h_over_mk=r, T_tip=float(profile(L)), q=q,
                Bi=h * (t / 2) / k, profile=profile)


# ---------------------------------------------------------------- ANSYS files
def read_summary(tag):
    d = {}
    for line in (EXP / "run" / tag / "summary.txt").read_text().splitlines():
        key, val = line.split("=", 1)
        nums = [float(v) for v in val.split()]
        d[key.strip()] = nums[0] if len(nums) == 1 else nums
    return d


def read_grid(tag):
    """Nodal temperatures on the structured (x, y, z) grid -> coords and T[ix, iy, iz]."""
    df = pd.read_csv(EXP / "run" / tag / "nodal_temperature.csv", skipinitialspace=True)
    df = df[df["selected"] == 1]
    xs, ys, zs = (np.unique(df[c].round(9)) for c in ("x_m", "y_m", "z_m"))
    T = np.full((len(xs), len(ys), len(zs)), np.nan)
    ix = np.searchsorted(xs, df["x_m"].round(9))
    iy = np.searchsorted(ys, df["y_m"].round(9))
    iz = np.searchsorted(zs, df["z_m"].round(9))
    T[ix, iy, iz] = df["T_C"].to_numpy()
    assert not np.isnan(T).any(), "nodes do not form a full structured grid"
    return xs, ys, zs, T


def face_integral(f, a, b):
    """Exact integral of a bilinear-element field on a structured face (trapezoid rule)."""
    return np.trapezoid(np.trapezoid(f, b, axis=1), a, axis=0)


def analyse(tag):
    s = read_summary(tag)
    xs, ys, zs, T = read_grid(tag)
    th = T - T_amb
    # convective heat loss on the 5 exposed faces: integral of h (T - T_amb) dA
    q_faces = {
        "tip (x=L)": h * face_integral(th[-1, :, :], ys, zs),
        "large face y=0": h * face_integral(th[:, 0, :], xs, zs),
        "large face y=t": h * face_integral(th[:, -1, :], xs, zs),
        "side face z=0": h * face_integral(th[:, :, 0], xs, ys),
        "side face z=w": h * face_integral(th[:, :, -1], xs, ys),
    }
    q_conv = sum(q_faces.values())
    T_tip_avg = T_amb + face_integral(th[-1, :, :], ys, zs) / (t * w)
    iy_c, iz_c = np.argmin(abs(ys - t / 2)), np.argmin(abs(zs - w / 2))
    return dict(
        tag=tag,
        div_t=int(s["mesh_div_t_l_w"][0]), div_L=int(s["mesh_div_t_l_w"][1]),
        div_w=int(s["mesh_div_t_l_w"][2]),
        n_nodes=int(s["n_nodes"]), n_elements=int(s["n_elements"]),
        T_max=s["T_max_C"], T_min=s["T_min_C"],
        T_root_center=s["T_root_center_C"], T_tip_center=s["T_tip_center_C"],
        T_tip_face_avg=T_tip_avg, T_tip_face_nodal_mean=s["T_tip_face_nodal_mean_C"],
        dT_root_tip_center=s["T_root_center_C"] - s["T_tip_center_C"],
        Q_root_reaction=s["Q_root_reaction_W"], Q_convection=q_conv,
        energy_imbalance_pct=(s["Q_root_reaction_W"] - q_conv) / s["Q_root_reaction_W"] * 100,
        T_tip_thickness_spread=th[-1, :, iz_c].max() - th[-1, :, iz_c].min(),
        T_tip_width_spread=th[-1, iy_c, :].max() - th[-1, iy_c, :].min(),
        q_faces=q_faces, centerline=(xs, T[:, iy_c, iz_c]),
    )


def richardson(f_c, f_m, f_f, r=2.0):
    """Observed order and extrapolated value from three systematically refined meshes."""
    e1, e2 = f_m - f_c, f_f - f_m
    if e1 == 0 or e2 == 0 or e1 * e2 < 0:
        return float("nan"), float("nan")
    p = math.log(e1 / e2) / math.log(r)
    return p, f_f + e2 / (r**p - 1)


def main():
    RES.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    th = fin_theory()
    runs = {tag: analyse(tag) for tag in MESH_ORDER}
    fine = runs["fine"]

    # ---- mesh convergence table
    cols = ["tag", "div_t", "div_L", "div_w", "n_nodes", "n_elements", "T_max", "T_min",
            "T_root_center", "T_tip_center", "T_tip_face_avg", "dT_root_tip_center",
            "Q_root_reaction", "Q_convection", "energy_imbalance_pct"]
    conv = pd.DataFrame([{c: r[c] for c in cols} for r in runs.values()])
    conv.to_csv(RES / "exp01_mesh_convergence.csv", index=False, float_format="%.8f")

    rich = {}
    for q in ("T_tip_center", "Q_root_reaction"):
        p, ext = richardson(*(runs[m][q] for m in MESH_ORDER))
        rich[q] = (p, ext, abs(fine[q] - ext))

    # ---- final (fine mesh) results
    res = {c: fine[c] for c in cols[1:]}
    res["T_tip_face_nodal_mean"] = fine["T_tip_face_nodal_mean"]
    res["T_tip_thickness_spread"] = fine["T_tip_thickness_spread"]
    res["T_tip_width_spread"] = fine["T_tip_width_spread"]
    for name, q in fine["q_faces"].items():
        res[f"Q_conv[{name}]"] = q
    pd.Series(res, name="value").to_csv(RES / "exp01_results_fine.csv", float_format="%.10f")

    # ---- theory vs ANSYS (fine mesh)
    def temp_row(item, T_th, T_an):
        d = T_an - T_th
        return dict(item=item, theory=T_th, ansys=T_an, abs_diff_K=d,
                    rel_err_on_degC_pct=d / T_th * 100,
                    rel_err_on_kelvin_pct=d / (T_th + 273.15) * 100,
                    rel_err_on_rise_above_ambient_pct=d / (T_th - T_amb) * 100)

    drop_th = T_root - th["T_tip"]
    drop_an = fine["T_root_center"] - fine["T_tip_center"]
    drop_an_avg = fine["T_root_center"] - fine["T_tip_face_avg"]
    rows = [
        temp_row("root temperature [C]", T_root, fine["T_root_center"]),
        temp_row("tip temperature, centre node [C]", th["T_tip"], fine["T_tip_center"]),
        temp_row("tip temperature, face area-average [C]", th["T_tip"], fine["T_tip_face_avg"]),
        dict(item="root-to-tip drop, centre [K]", theory=drop_th, ansys=drop_an,
             abs_diff_K=drop_an - drop_th, rel_err_on_drop_pct=(drop_an - drop_th) / drop_th * 100),
        dict(item="root-to-tip drop, face average [K]", theory=drop_th, ansys=drop_an_avg,
             abs_diff_K=drop_an_avg - drop_th,
             rel_err_on_drop_pct=(drop_an_avg - drop_th) / drop_th * 100),
        dict(item="fin heat rate, root reaction [W]", theory=th["q"], ansys=fine["Q_root_reaction"],
             abs_diff_W=fine["Q_root_reaction"] - th["q"],
             rel_err_pct=(fine["Q_root_reaction"] - th["q"]) / th["q"] * 100),
        dict(item="fin heat rate, convective loss [W]", theory=th["q"], ansys=fine["Q_convection"],
             abs_diff_W=fine["Q_convection"] - th["q"],
             rel_err_pct=(fine["Q_convection"] - th["q"]) / th["q"] * 100),
    ]
    cmp_df = pd.DataFrame(rows)
    cmp_df.to_csv(RES / "exp01_theory_vs_ansys.csv", index=False, float_format="%.8f")

    # ---- centreline profile (ANSYS fine nodes vs 1D theory) as CSV + plot
    xs, Tc = fine["centerline"]
    pd.DataFrame({"x_mm": xs * 1e3, "T_ansys_C": Tc, "T_theory_1D_C": th["profile"](xs)}).to_csv(
        RES / "exp01_centerline_profile.csv", index=False, float_format="%.8f")
    xf = np.linspace(0, L, 200)
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
    ax.plot(xf * 1e3, th["profile"](xf), color="#2a5d9f", lw=2, label="1D fin theory")
    ax.plot(xs * 1e3, Tc, "o", ms=4, color="#c0392b", label="ANSYS (fine mesh, y=t/2, z=w/2)")
    ax.set_xlabel("Distance from fin root x [mm]")
    ax.set_ylabel("Temperature [°C]")
    ax.set_title("Fin centreline temperature")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(IMG / "exp01_centerline_profile.png")
    plt.close(fig)

    # ---- copy ANSYS-generated images (MAPDL numbers PNGs onward instead of overwriting,
    #      so the latest run's pair is the last two: mesh, then temperature contour)
    for tag in MESH_ORDER:
        pngs = sorted((EXP / "run" / tag).glob(f"exp01_{tag}[0-9][0-9][0-9].png"))
        shutil.copy(pngs[-2], IMG / f"exp01_{tag}_mesh_ansys.png")
        shutil.copy(pngs[-1], IMG / f"exp01_{tag}_temperature_ansys.png")

    # ---- theory parameters
    pd.Series({k_: v for k_, v in th.items() if k_ != "profile"}, name="value").to_csv(
        RES / "exp01_theory_1D.csv", float_format="%.10g")

    # ---- console report
    pd.set_option("display.width", 220, "display.max_columns", 30)
    print("1D theory:", {k_: round(v, 6) for k_, v in th.items() if k_ != "profile"})
    print("\nMesh convergence:\n", conv.to_string(index=False))
    for q, (p, ext, err) in rich.items():
        print(f"Richardson {q}: order p={p:.3f}, extrapolated={ext:.8f}, |fine-ext|={err:.2e}")
    print("\nFine-mesh convective loss by face [W]:",
          {k_: round(v, 6) for k_, v in fine["q_faces"].items()})
    print(f"Tip-face spread: through thickness {fine['T_tip_thickness_spread']:.2e} K, "
          f"across width {fine['T_tip_width_spread']:.2e} K")
    print("\nTheory vs ANSYS (fine):\n", cmp_df.to_string(index=False))


if __name__ == "__main__":
    main()
