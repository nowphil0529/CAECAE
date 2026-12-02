"""Report figures drawn from the existing result CSVs (no new ANSYS runs).

Fixed report conditions: emissivity 0.1, 25 C, 40 W, pre-stressed modal.
Plots show data only (no reference lines, shading or decorated titles).

    python make_report_figures.py      -> PNGs next to this script
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
T_LIMIT, F_LIMIT = 80.0, 1040.0

plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.3, "savefig.dpi": 200,
                     "savefig.bbox": "tight"})


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def name(h, t, n):
    return f"H{h}·t{t}·N{n}"


# ---- data
thermal = {}   # (H, t, N) -> (mass g, Tmax C) at emissivity 0.1, Fluent only
for r in rows(ROOT / "Experiment_04_Design_Study/results/design_summary.csv"):
    thermal[(int(r["H_mm"]), int(r["t_mm"]), int(r["N"]))] = (float(r["mass_g"]), float(r["Tmax_eps0.1_C"]))
for r in rows(ROOT / "Experiment_08_Sensitivity/results/exp08_summary.csv"):
    if r["radiation"] == "eps0.1" and r["case"] in ("H30_t1_N24", "H30_t3_N24"):
        h, t, n = (int(p[1:]) for p in r["case"].split("_"))
        thermal[(h, t, n)] = (None, float(r["T_max_C"]))

modal = {}     # (H, t, N) -> dict
for r in rows(ROOT / "Experiment_05_Modal/results/modal_summary.csv"):
    key = (int(r["H_mm"]), int(r["t_mm"]), int(r["N"]))
    modal[key] = {"mass": float(r["mass_g"]), "f_pre": float(r["f_fin_Hz_pre"]), "f_free": float(r["f_fin_Hz_free"])}
for key, (m, T) in list(thermal.items()):
    thermal[key] = (modal[key]["mass"], T)

# Workbench cyclic-sector fin frequencies (Experiment 09 P7, no pre-stress) replace the MAPDL values when present
WB27 = ROOT / "Experiment_09_Workbench_Cyclic" / "results" / "all27_summary.csv"
if not WB27.exists():                    # project folder layout: the repo copy sits on the Desktop
    WB27 = Path.home() / "Desktop" / "fin-housing-cae" / WB27.relative_to(ROOT)
if WB27.exists():
    for r in rows(WB27):
        key = (int(r["H"]), int(r["t"]), int(r["N"]))
        modal[key]["f_pre"] = modal[key]["f_free"] = float(r["f_fin_Hz"])


# ---- F7: one-factor parametric study of the maximum housing temperature
def fig_parametric():
    sets = [("Fin height H [mm]", [(h, 2, 16) for h in (10, 20, 30)], 0, "t = 2 mm, N = 16"),
            ("Number of fins N", [(20, 2, n) for n in (8, 16, 24)], 2, "H = 20 mm, t = 2 mm"),
            ("Fin thickness t [mm]", [(20, t, 16) for t in (1, 2, 3)], 1, "H = 20 mm, N = 16")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for ax, (xlabel, keys, idx, fixed) in zip(axes, sets):
        x = [k[idx] for k in keys]
        y = [thermal[k][1] for k in keys]
        ax.plot(x, y, "o-", color="C0")
        for xi, yi in zip(x, y):
            ax.annotate(f"{yi:.1f}", (xi, yi), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9)
        ax.set_xticks(x)
        ax.margins(x=0.15)
        ax.set_xlabel(xlabel)
        ax.set_title(fixed, fontsize=9)
    axes[0].set_ylabel("Maximum housing temperature [°C]")
    axes[0].set_ylim(60, 150)
    fig.savefig(HERE / "F7_parametric_temperature.png")
    plt.close(fig)


# ---- F9: mass vs maximum temperature for the 13 Fluent designs, coloured by verdict
def fig_decision_map():
    ok, bad_t, bad_f = "Pass (≤ 80 °C and ≥ 1040 Hz)", "Fail: temperature", "Fail: fin natural frequency"
    groups = {ok: [], bad_t: [], bad_f: []}
    for key, (m, T) in thermal.items():
        f = modal[key]["f_pre"]
        g = bad_t if T > T_LIMIT else bad_f if f < F_LIMIT else ok
        groups[g].append((m, T, key))
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for (label, pts), color, marker in zip(groups.items(), ("C2", "C7", "C3"), ("o", "s", "^")):
        if pts:
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], c=color, marker=marker, s=46, label=label, zorder=3)
        for m, T, key in pts:
            below = (key[0] == 30 and key[2] == 24) or key in ((20, 1, 16), (20, 2, 16))
            ax.annotate(name(*key), (m, T), textcoords="offset points", xytext=(6, -11 if below else 3), fontsize=8)
    ax.set_xlabel("Mass [g]")
    ax.set_ylabel("Maximum housing temperature [°C]")
    ax.set_xlim(260, 900)
    ax.legend(fontsize=8, loc="upper right")
    fig.savefig(HERE / "F9_decision_map.png")
    plt.close(fig)


# ---- F11: planning hand calculation vs analysis
def fig_hand_vs_analysis():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8))
    # (a) temperature: T = 25 + 40 / (15 A), A = pi D L + N 2 H L (fin efficiency 1), t = 2 mm designs
    hs = (10, 20, 30)
    for n, c in zip((8, 16, 24), ("C0", "C1", "C2")):
        hand = [25 + 40 / (15 * (3.14159265 * 0.08 * 0.1 + n * 2 * h / 1000 * 0.1)) for h in hs]
        cfd = [thermal[(h, 2, n)][1] for h in hs]
        a1.plot(hs, cfd, "o-", color=c, label=f"CFD, N = {n}")
        a1.plot(hs, hand, "o--", color=c, mfc="white", label=f"Hand calc., N = {n}")
    a1.set_xticks(hs)
    a1.set_xlabel("Fin height H [mm]")
    a1.set_ylabel("Maximum housing temperature [°C]")
    a1.set_title("(a) Temperature (t = 2 mm)", fontsize=9)
    a1.legend(fontsize=7, ncol=2)
    # (b) fin frequency: f = 816 t / H^2 (SI) vs ANSYS (Workbench cyclic sector), N = 24, no pre-stress
    hc = [h / 10 for h in range(100, 301)]
    for t, c in zip((1, 2, 3), ("C0", "C1", "C2")):
        a2.plot(hc, [816 * (t / 1000) / (h / 1000) ** 2 for h in hc], "--", color=c, label=f"Hand calc., t = {t} mm")
        a2.plot(hs, [modal[(h, t, 24)]["f_free"] for h in hs], "o", color=c, label=f"ANSYS, t = {t} mm")
    a2.set_yscale("log")
    a2.set_xticks(hs)
    a2.set_xlabel("Fin height H [mm]")
    a2.set_ylabel("Lowest fin natural frequency [Hz]")
    a2.set_title("(b) Fin natural frequency (N = 24)", fontsize=9)
    a2.legend(fontsize=7)
    fig.savefig(HERE / "F11_hand_calc_vs_analysis.png")
    plt.close(fig)


# ---- Appendix D: Campbell diagram, electromagnetic orders 2fe and 4fe vs fin modes of the H30·N24 candidates
def fig_campbell():
    rpm = [0, 6000]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for k, ls in ((2, "-"), (4, "--")):
        ax.plot(rpm, [k * 4 * r / 60 for r in rpm], ls, color="k", label=f"Excitation {k}$f_e$ (4 pole pairs)")
    for t, c in ((1, "C3"), (2, "C2"), (3, "C0")):
        f = modal[(30, t, 24)]["f_pre"]
        ax.plot(rpm, [f, f], color=c, label=f"{name(30, t, 24)} fin mode {f:.0f} Hz")
    ax.set_xlabel("Motor speed [rpm]")
    ax.set_ylabel("Frequency [Hz]")
    ax.set_xlim(0, 6000)
    ax.set_ylim(0, 2700)
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.02, 1.0))
    fig.savefig(HERE / "D_campbell.png")
    plt.close(fig)


# ---- F1: analysis flow (validation band above the thermal -> static -> modal -> selection chain)
def fig_flow():
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3.2)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=fc, ec="0.3", lw=1))
        ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=10, weight="bold")
        ax.text(x + w / 2, y + 0.15, body, ha="center", va="bottom", fontsize=8.5, linespacing=1.4)

    def arrow(x0, y0, x1, y1, label=""):
        ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color="0.3", lw=1.2))
        if label:                         # above the box tops so the label never overlaps a box
            ax.text((x0 + x1) / 2, 1.55, label, ha="center", va="bottom", fontsize=8, color="0.3")

    # validation band
    vals = [("(1) Solver verification", "Single fin conduction\nvs 1D fin theory: −0.004 %"),
            ("(2) Physics validation", "Kim et al. (2013) experiment\noptimum N = 36 reproduced"),
            ("(3) Symmetry check", "Cyclic sector vs 360° model\n0.0 % / 0.2 %")]
    for i, (t, b) in enumerate(vals):
        box(0.3 + i * 3.2, 2.05, 2.9, 1.05, t, b, "#e8eef5")
    ax.text(5.0, 2.0, "Validated model and settings reused for the design analyses",
            ha="center", va="top", fontsize=8.5, color="0.35")

    # main chain
    chain = [("Thermal (Fluent)", "Conjugate heat transfer\n1/4 model, 13 designs\n→ max. temperature"),
             ("Static structural", "Uniform operating\ntemperature\n→ thermal stress"),
             ("Modal", "Pre-stressed, 1/24 cyclic\n27 designs\n→ fin frequency"),
             ("Design selection", "≤ 80 °C and ≥ 1040 Hz\n→ lightest design")]
    xs = [0.1, 2.6, 5.1, 7.6]
    for x, (t, b), fc in zip(xs, chain, ("#fbe9e1", "#eeeeee", "#e3edf8", "#e4f2e6")):
        box(x, 0.15, 2.05, 1.35, t, b, fc)
    for x0, x1, lab in ((2.15, 2.6, "temperature"), (4.65, 5.1, "pre-stress"), (7.15, 7.6, "")):
        arrow(x0, 0.82, x1, 0.82, lab)
    fig.savefig(HERE / "F1_analysis_flow.png")
    plt.close(fig)


# ---- housing cross-section drawing helpers (mm, true scale; first fin at the top)
R_IN, R_OUT, R_ROOT = 36.0, 40.0, 38.0
BLUE, GREY = "#4a6fa5", "#d5d9de"


def draw_section(ax, n, h, t, keep=lambda deg: True):
    """Wall ring + n fins; parts where keep(angle_deg) is True are drawn in BLUE (modelled), others GREY."""
    import math
    from matplotlib.patches import Polygon, Wedge
    ax.add_patch(Wedge((0, 0), R_OUT, 0, 360, width=R_OUT - R_IN, fc=GREY, ec="0.4", lw=0.8))
    for i in range(n):
        deg = 90 - i * 360 / n
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        pts = [(r * c - w * s, r * s + w * c) for r, w in ((R_ROOT, -t / 2), (R_OUT + h, -t / 2),
                                                          (R_OUT + h, t / 2), (R_ROOT, t / 2))]
        ax.add_patch(Polygon(pts, closed=True, fc=BLUE if keep(deg % 360) else GREY, ec="0.3", lw=0.6))
    ax.set_aspect("equal")
    ax.axis("off")


def highlight_wall(ax, a0, a1):
    from matplotlib.patches import Wedge
    ax.add_patch(Wedge((0, 0), R_OUT, a0, a1, width=R_OUT - R_IN, fc=BLUE, ec="0.3", lw=0.8))


# ---- F2(b): cross-section and design variables (baseline H20 t2 N16)
def fig_section():
    fig, ax = plt.subplots(figsize=(5.2, 5.0))
    draw_section(ax, 16, 20, 2, keep=lambda d: False)
    lim = 72
    ax.set_xlim(-lim, lim + 30)
    ax.set_ylim(-lim, lim)
    # H on the top fin
    ax.annotate("", (6, R_OUT + 20), (6, R_OUT), arrowprops=dict(arrowstyle="<->", lw=0.9))
    ax.text(9, R_OUT + 22, "H (10 / 20 / 30 mm)", va="bottom", fontsize=9)
    # t on the right fin
    ax.annotate("t (1 / 2 / 3 mm)", (R_OUT + 12, 1.2), (R_OUT + 18, 14), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    # N
    ax.text(42, -58, "N fins, equally spaced\n(8 / 16 / 24)", fontsize=9)
    # wall and diameters
    ax.annotate("Wall 4 mm\nØ80 / Ø72 mm", (-21.2, -31.5), (-70, -66), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.text(0, 0, "Stator\n40 W on the\ninner surface", ha="center", va="center", fontsize=9)
    ax.text(-72, 80, "Axial length 100 mm\n(extruded section)", fontsize=8.5, color="0.35", va="top")
    ax.set_ylim(-lim, 82)
    fig.savefig(HERE / "F2b_section_design_variables.png")
    plt.close(fig)


# ---- F3: symmetry used by each analysis (true-scale H30 t2 N24)
def fig_symmetry():
    from matplotlib.patches import Rectangle
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(11, 4.0), gridspec_kw={"width_ratios": [1, 1.25, 1]})
    lim = 75
    # (a) thermal: right half of the section (x >= 0)
    draw_section(a, 24, 30, 2, keep=lambda d: d <= 90 or d >= 270)
    highlight_wall(a, -90, 90)
    a.plot([0, 0], [-lim, lim], "k--", lw=1)
    a.text(2, lim + 1, "Symmetry plane x = 0", fontsize=8.5, va="bottom")
    a.annotate("", (-60, -50), (-60, -30), arrowprops=dict(arrowstyle="->", lw=1))
    a.text(-57, -42, "g", fontsize=10, style="italic")
    a.set_xlim(-lim, lim)
    a.set_ylim(-lim - 2, lim + 12)
    # (b) thermal: half the length (z >= 0), adiabatic end caps
    b.add_patch(Rectangle((-50, -40), 50, 80, fc=GREY, ec="0.3"))
    b.add_patch(Rectangle((0, -40), 50, 80, fc=BLUE, ec="0.3"))
    for x0 in (-100, 50):
        b.add_patch(Rectangle((x0, -40), 50, 80, fc="none", ec="0.5", ls=":"))
        b.text(x0 + 25, 0, "Adiabatic\nend cap", ha="center", va="center", fontsize=8.5)
    b.plot([0, 0], [-44, 52], "k--", lw=1)
    b.text(2, 53, "Symmetry plane z = 0", fontsize=8.5, va="bottom")
    b.annotate("", (50, -50), (-50, -50), arrowprops=dict(arrowstyle="<->", lw=0.9))
    b.text(0, -54, "Housing length 100 mm", ha="center", va="top", fontsize=8.5)
    b.set_xlim(-102, 102)
    b.set_ylim(-70, 66)
    b.set_aspect("equal")
    b.axis("off")
    # (c) static and modal: one 15 deg cyclic sector
    draw_section(c, 24, 30, 2, keep=lambda d: abs(d - 90) < 1)
    highlight_wall(c, 82.5, 97.5)
    import math
    for d in (82.5, 97.5):
        r = R_OUT + 34
        c.plot([0, r * math.cos(math.radians(d))], [0, r * math.sin(math.radians(d))], "k--", lw=0.9)
    c.text(4, lim + 1, "15° sector", fontsize=8.5, va="bottom")
    c.set_xlim(-lim, lim)
    c.set_ylim(-lim - 2, lim + 12)
    # captions at one height under all three panels (equal-aspect axes end up with different heights)
    fig.canvas.draw()
    for ax, txt in ((a, "(a) Thermal, cross-section: right half"),
                    (b, "(b) Thermal, side view: half length → 1/4 model"),
                    (c, "(c) Static / modal: 1/24 cyclic sector")):
        pos = ax.get_position()
        fig.text(pos.x0 + pos.width / 2, 0.06, txt, ha="center", va="top", fontsize=9.5)
    fig.savefig(HERE / "F3_symmetry_models.png")
    plt.close(fig)


# ---- F10(c): static mesh study, Workbench cyclic sector (Experiment 09 P8-1): mid-wall converges, corner does not
def fig_static_mesh():
    src = WB27.parent / "static_mesh_study.csv"
    if not src.exists():
        return
    r = rows(src)
    nodes = [int(x["nodes"]) for x in r]
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    for key, label, c, m in (("seqv_max_MPa", "Edge corner (maximum)", "C3", "s"),
                             ("seqv_wall_mid_max_MPa", "Wall at mid-length", "C0", "o")):
        y = [float(x[key]) for x in r]
        ax.plot(nodes, y, m + "-", color=c, label=label)
        for xi, yi in zip(nodes, y):
            ax.annotate(f"{yi:.1f}", (xi, yi), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xticks(nodes)
    ax.set_xticklabels([f"{n:,}\n({x['element_size_mm']} mm)" for n, x in zip(nodes, r)])
    ax.minorticks_off()
    ax.set_xlabel("Nodes per sector (in-plane element size)")
    ax.set_ylabel("von Mises stress [MPa]")
    ax.set_ylim(0, 400)
    ax.legend(fontsize=8.5, loc="center right")
    fig.savefig(HERE / "F10c_static_mesh_study.png")
    plt.close(fig)


# ---- F6(c): Fluent mesh quality histograms of the recommended design (mesh_quality_fluent.py)
def fig_mesh_quality():
    src = HERE / "mesh_quality"
    if not (src / "hist_orthogonal-quality.csv").exists():
        src = Path.home() / "Desktop" / "fin-housing-cae" / "Report_Figures" / "mesh_quality"
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.2))
    for ax, (field, label) in zip(axes, (("orthogonal-quality", "Orthogonal quality"),
                                         ("cell-equiangle-skew", "Equiangle skewness"))):
        r = rows(src / f"hist_{field}.csv")
        lo = [float(x["bin_low"]) for x in r]
        w = [float(x["bin_high"]) - float(x["bin_low"]) for x in r]
        ax.bar(lo, [float(x["percent"]) for x in r], width=w, align="edge", color="C0", edgecolor="white", lw=0.5)
        ax.set_xlabel(label)
        ax.set_ylabel("Cells [%]")
    fig.tight_layout()
    fig.savefig(HERE / "F6c_fluent_mesh_quality.png")
    plt.close(fig)


# ---- modal mesh convergence, every direction refined together (Experiment 09 mesh_convergence_uniform.csv)
def fig_modal_convergence():
    src = WB27.parent / "mesh_convergence_uniform.csv"
    if not src.exists():
        return
    r = [x for x in rows(src) if x["status"] == "solved"]
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    for elem, label, c, m in (("hex", "Hexahedra (SOLID186)", "C0", "o"), ("tet", "Tetrahedra (SOLID187)", "C1", "^")):
        s = sorted((int(x["nodes"]), float(x["f_lowest_Hz"]), float(x["element_size_mm"])) for x in r
                   if x["element"] == elem)
        if not s:
            continue
        ax.plot([p[0] for p in s], [p[1] for p in s], m + "-", color=c, label=label)
        for n, f, size in s:
            if elem == "hex" and abs(size - 1.25) < 1e-9:     # mesh used in the report
                ax.plot(n, f, m, ms=11, mfc="none", mec="k", mew=1.2)
                ax.annotate(f"Report mesh\n1.25 mm, {n:,} nodes", (n, f), textcoords="offset points",
                            xytext=(0, -30), ha="center", fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xlabel("Nodes per sector")
    ax.set_ylabel("Lowest natural frequency [Hz]")
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo - 8, hi)                   # room for the report-mesh label under its point
    ax.legend(fontsize=8.5)
    fig.savefig(HERE / "F_modal_mesh_convergence.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_modal_convergence()
    fig_mesh_quality()
    fig_static_mesh()
    fig_section()
    fig_symmetry()
    fig_flow()
    fig_parametric()
    fig_decision_map()
    fig_hand_vs_analysis()
    fig_campbell()
    for k in sorted(thermal):
        print(name(*k), thermal[k], modal[k]["f_pre"])
