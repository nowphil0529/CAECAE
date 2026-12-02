"""Build the MSDE327 report template (Word) with the figures and tables that exist today.

The prose is written by the team: every section gets a grey guide box (what to write, which numbers),
real figures and filled tables, and red [PENDING] markers where data are still missing.

    python build_report_template.py      -> report_draft/MSDE327_Report_Template.docx
    python build_report_template.py ko   -> report_draft/MSDE327_Report_Draft_KO.docx (Korean draft text,
                                            report_text_ko.py, in place of the guide boxes)
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DRAFT_KO = len(sys.argv) > 1 and sys.argv[1] == "ko"
OUT = HERE / ("MSDE327_Report_Draft_KO.docx" if DRAFT_KO else "MSDE327_Report_Template.docx")
if DRAFT_KO:
    sys.path.insert(0, str(HERE))
    from report_text_ko import KO
EQ_DIR = HERE / "equations"
EQS = {1: r"\nabla\cdot\left(k\,\nabla T\right)=0",
       2: r"\rho\approx\rho_0\left[1-\beta\,(T-T_0)\right]",
       3: r"Ra=\frac{g\,\beta\,\Delta T\,D^3}{\nu\,\alpha}",
       4: r"q_{rad}=\varepsilon\,\sigma\left(T_s^4-T_\infty^4\right)",
       5: r"[K]\{u\}=\{F_{th}\}",
       6: r"\sigma=-E\,\alpha\,\Delta T",
       7: r"\left([K]+[K_\sigma]-\omega^2[M]\right)\{\phi\}=\{0\}",
       8: r"f_1=\frac{1.875^2}{2\pi}\,\frac{t}{H^2}\,\sqrt{\frac{E}{12\rho}}"}
FIG = ROOT / "Report_Figures"
E09 = E07 = FIG / "wb_clean"          # Mechanical images with the garbled date line removed (clean_wb_images.py)
ALL27 = ROOT / "Experiment_09_Workbench_Cyclic" / "results" / "all27_summary.csv"
wb27 = {}                               # (H, t, N) -> row, filled as the other laptop pushes P7 results
if ALL27.exists():
    with open(ALL27, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wb27[(int(r["H"]), int(r["t"]), int(r["N"]))] = r


def f27(h, t, n, digits=1):
    r = wb27.get((h, t, n))
    return f"{float(r['f_fin_Hz']):.{digits}f}" if r else "[PENDING: P7]"
GREY, RED = RGBColor(0x59, 0x59, 0x59), RGBColor(0xC0, 0x00, 0x00)

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2.2))
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    st = doc.styles[name]
    st.font.name, st.font.size, st.font.color.rgb = "Times New Roman", Pt(size), RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")

counter = {"fig": 0, "tab": 0}


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def guide(points, title="Write here (team, in your own words)"):
    """Grey box listing what the paragraph must say and the numbers to use."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    shade(cell, "EDEFF2")
    p = cell.paragraphs[0]
    r = p.add_run(title)
    r.bold, r.font.size, r.font.color.rgb = True, Pt(9), GREY
    for pt in points:
        q = cell.add_paragraph(style="List Bullet")
        rr = q.add_run(pt)
        rr.font.size, rr.font.color.rgb = Pt(9), GREY
    doc.add_paragraph()


def equation(n):
    """Equation n rendered with matplotlib mathtext, centred, number on the right."""
    EQ_DIR.mkdir(exist_ok=True)
    png = EQ_DIR / f"eq{n}.png"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${EQS[n]}$", fontsize=15)
    fig.savefig(png, dpi=300, bbox_inches="tight", pad_inches=0.03, transparent=True)
    plt.close(fig)
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    left, right = t.rows[0].cells
    left.width, right.width = Cm(14.5), Cm(2)
    p = left.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    from PIL import Image
    h_px = Image.open(png).size[1]
    p.add_run().add_picture(str(png), height=Cm(min(h_px / 300 * 2.54 * 0.75, 1.6)))
    q = right.paragraphs[0]
    q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    q.add_run(f"({n})")


def body_paragraph(s):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.5) if not s[:2].rstrip(".").isdigit() else None
    for i, part in enumerate(s.split("[PENDING")):
        if i == 0:
            p.add_run(part)
        else:
            tag, _, rest = part.partition("]")
            r = p.add_run(f"[PENDING{tag}]")
            r.bold, r.font.color.rgb = True, RED
            p.add_run(rest)


def text(key, points, title="Write here (team, in your own words)"):
    """Korean draft paragraphs (ko mode) or the guide box (template mode)."""
    if DRAFT_KO and key in KO:
        for item in KO[key]:
            if isinstance(item, tuple):
                equation(item[1])
            else:
                body_paragraph(item)
    else:
        if points:
            guide(points, title)
        if key == "3":
            for n in EQS:
                equation(n)


def pending(text):
    p = doc.add_paragraph()
    r = p.add_run(f"[PENDING] {text}")
    r.bold, r.font.size, r.font.color.rgb = True, Pt(9.5), RED


def caption(kind, text):
    counter[kind] += 1
    label = "Figure" if kind == "fig" else "Table"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"<{label} {counter[kind]}. {text}>")
    r.font.size = Pt(9.5)
    return p


def figure(paths, text, width_cm=13, cols=None):
    """One image, or several in a borderless grid (cols per row)."""
    paths = [Path(p) for p in paths]
    missing = [p for p in paths if not p.exists()]
    if missing:
        pending("missing image: " + ", ".join(str(m.relative_to(ROOT)) for m in missing))
    paths = [p for p in paths if p.exists()]
    if len(paths) == 1:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(paths[0]), width=Cm(width_cm))
    elif paths:
        cols = cols or len(paths)
        rows = (len(paths) + cols - 1) // cols
        t = doc.add_table(rows=rows, cols=cols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, path in enumerate(paths):
            cp = t.rows[i // cols].cells[i % cols].paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.add_run().add_picture(str(path), width=Cm(width_cm / cols - 0.3))
    caption("fig", text)


def table(header, rows, text, widths=None, size=8.5):
    caption("tab", text)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.rows[0].cells[j]
        shade(c, "D9DEE5")
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size = True, Pt(size)
    for i, row in enumerate(rows, start=1):
        for j, v in enumerate(row):
            r = t.rows[i].cells[j].paragraphs[0].add_run(str(v))
            r.font.size = Pt(size)
            if "[PENDING" in str(v):
                r.font.color.rgb, r.bold = RED, True
    if widths:
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
    doc.add_paragraph()


def toc():
    p = doc.add_paragraph()
    run = p.add_run()
    for tag, text in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
            run._r.append(el)
            if tag == "separate":
                t = OxmlElement("w:t")
                t.text = "Right-click → Update Field to build the table of contents."
                run._r.append(t)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = text
            run._r.append(it)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ================= front page (guideline template)
for line, size, bold in (("MSDE 327_ Computer Aided Engineering", 14, True), ("", 11, False),
                         ("Thermal and Modal Analysis of Heat-Sink Fin Design\nfor a Motor Housing", 20, True),
                         ("", 11, False), ("Team (  )", 12, False), ("", 11, False),
                         ("Registration No.  Student Name (team leader)\nRegistration No.  Student Name\n"
                          "Registration No.  Student Name\nRegistration No.  Student Name\n"
                          "Registration No.  Student Name", 11, False),
                         ("", 11, False), ("Supervisor", 12, False), ("Prof. Lee, Seunghyun", 13, True),
                         ("", 11, False),
                         ("Department of Manufacturing Systems and Design Engineering,\nSeoul National University of "
                          "Science and Technology, Korea, in association with\nNorthumbria University at Newcastle "
                          "Upon Tyne, United Kingdom.", 10, False),
                         ("3rd December 2026", 11, False)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(line)
    r.font.size, r.bold = Pt(size), bold
pending("University logos (SeoulTech, Northumbria) as in the guideline front page; team number, names, IDs; "
        "check the subject title.")
page_break()

doc.add_heading("Contents", level=1)
toc()
page_break()

# ================= 1 Summary
doc.add_heading("1. Summary", level=1)
text("1", ["One paragraph, written last (about 250 words). Keep the numbers exactly as below.",
       "Problem: fin height H, thickness t and number N of an aluminium motor housing (3 levels each, 27 designs).",
       "Criteria: maximum temperature ≤ 80 °C, lowest fin natural frequency ≥ 1040 Hz, then minimum mass.",
       "Method: conjugate heat-transfer CFD (Fluent, 1/4 model) → static structural thermal stress → modal analysis "
       "with cyclic symmetry (Workbench Mechanical).",
       "Validation: 1D fin theory −0.004 %; Kim et al. (2013) experiment, optimum N = 36 reproduced; "
       "cyclic sector vs full 360° model −0.05 %.",
       "Results: baseline H20·t2·N16 reaches 99.6 °C (fails). Temperature is controlled by H > N ≫ t; "
       "fin frequency scales with t/H².",
       "Selected design H30·t2·N24: 74.9 °C, 1776 Hz, 647 g; thermal stress 95 MPa (safety factor ≈ 2.9).",
       "Lesson: the planning assumption h = 15 W/(m²·K) was 2.5 times too optimistic (CFD: 6.0)."])
page_break()

# ================= 2 Introduction
doc.add_heading("2. Introduction", level=1)
doc.add_heading("2.1 Project background", level=2)
text("2.1", ["Housing role: encloses the stator, carries the heat out, mounts the actuator; heat and vibration meet in one part.",
       "Fins: larger fins cool better but vibrate at lower frequency and add mass → heat and vibration conflict."])
doc.add_heading("2.2 Identifying problem", level=2)
text("2.2", ["Planning hand calculation with constant h = 15 W/(m²·K): baseline H20·t2·N16 ≈ 55 °C, apparently passing.",
       "In natural convection h is not constant: closely spaced fins trap warm air and h drops.",
       "→ an analysis that computes h (air flow) instead of assuming it, plus a vibration check, is needed."])
doc.add_heading("2.3 Project objectives", level=2)
text("2.3", ["Find the lightest of the 27 designs meeting both criteria, and check its strength at operating temperature.",
       "Assumptions stated as such: 40 W loss, 25 °C still air, 6000 rpm / 4 pole pairs, 80 °C limit.",
       "1.3 margin: speed range 0–6000 rpm sweeps 0–800 Hz; stricter than the common ±20 % rule; "
       "dynamic amplification ≈ 2.4 at ratio 1.3."])
table(["Category", "Item", "Value", "Derivation / note"],
      [["Geometry", "Housing", "Al6061-T6, OD 80 mm, ID 72 mm, L 100 mm, horizontal", "Wall 4 mm"],
       ["Design variables", "H / t / N", "10, 20, 30 mm / 1, 2, 3 mm / 8, 16, 24", "27 combinations"],
       ["Thermal", "Heat loss", "40 W", "1768 W/m² on inner surface (assumed)"],
       ["", "Ambient", "25 °C still air", "Natural convection (assumed)"],
       ["", "Emissivity", "0.1", "Kim validation: 0.09–0.18"],
       ["Vibration", "Excitation", "800 Hz", "6000 rpm, 4 pole pairs: 2f_e = 2 × 400 Hz"],
       ["Criteria", "Max. temperature", "≤ 80 °C", "Design requirement (assumed)"],
       ["", "Lowest fin frequency", "≥ 1040 Hz", "1.3 × 800 Hz"],
       ["", "Mass", "minimum", "among designs passing both"]],
      "Design conditions and acceptance criteria", widths=[2.6, 3.2, 5.4, 5.2])
doc.add_heading("2.4 Methodology", level=2)
text("2.4", ["Validate the model in three steps first, then thermal → static structural → pre-stressed modal (one-way).",
       "Tools: ANSYS Student 2026 R1 — Fluent (thermal CFD), Workbench Mechanical (static, modal, cyclic symmetry)."])
figure([FIG / "F1_analysis_flow.png"], "Analysis flow: validation steps and the design analysis chain", width_cm=12)
doc.add_heading("2.5 Structure of report", level=2)
text("2.5", ["One or two sentences: Ch. 3 theory, Ch. 4 FE model and validation, Ch. 5 results and discussion, Ch. 6 conclusion."])

# ================= 3 Theory
doc.add_heading("3. Theory", level=1)
text("3", ["One equation + one or two sentences each; say which analysis uses it.",
       "Conjugate heat transfer: solid ∇·(k∇T) = 0; air continuity, momentum, energy with Boussinesq "
       "ρ ≈ ρ₀[1 − β(T − T₀)]; h is a result. Ra = gβΔTD³/(να) ≈ 4×10⁶–2×10⁷ < 10⁹ → laminar.",
       "Radiation: q = εσ(T_s⁴ − T∞⁴).",
       "Static structural: [K]{u} = {F_th}; restrained expansion σ = −EαΔT.",
       "Modal with pre-stress: ([K] + [K_σ] − ω²[M]){φ} = 0; cyclic symmetry: one sector + harmonic index k = 0…N/2.",
       "Fin as a cantilever plate: f₁ = (1.875²/2π)(t/H²)√(E/12ρ) → f ∝ t/H² (used to read the results)."])

# ================= 4 FE model
doc.add_heading("4. Finite Element Model", level=1)
doc.add_heading("4.1 3D model (CAD)", level=2)
text("4.1", ["Extruded section defined by three numbers H, t, N; all geometries generated by script (SpaceClaim).",
       "First fin at the top; end caps, bearings and bolts not modelled (replaced by boundary conditions).",
       "Mass = wall 257.9 g + fin volume × 2.7 g/cm³ (H30·t2·N24: 646.7 g)."])
figure([E09 / "wb_cad_360.png", FIG / "F2b_section_design_variables.png"],
       "(a) Workbench CAD model of H30·t2·N24, (b) cross-section and design variables")
doc.add_heading("4.2 Material properties", level=2)
text("4.2", [])
table(["Material", "Property", "Value"],
      [["Al6061-T6", "E / ν / ρ", "68.9 GPa / 0.33 / 2700 kg/m³"],
       ["", "α / k", "23.6 × 10⁻⁶ K⁻¹ / 167 W/(m·K)"],
       ["", "Yield strength", "≈ 276 MPa"],
       ["Air", "k / ν / α", "0.026 W/(m·K) / 1.6 × 10⁻⁵ m²/s / 2.23 × 10⁻⁵ m²/s"],
       ["", "β / ρ", "0.0033 K⁻¹ / 1.165 kg/m³"]],
      "Material properties [ref. ASM data sheet; Kim et al.]", widths=[3, 4, 8])
doc.add_heading("4.3 Loads, boundary conditions and symmetry", level=2)
text("4.3", ["Thermal: 1768 W/m² on inner surface; adiabatic end caps (conservative); pressure outlet r = 0.45 m at 25 °C; "
       "laminar Boussinesq; ε = 0.1.",
       "Static / modal: only the wall end faces fixed, fin end faces free; uniform 74.86 °C, stress-free 25 °C.",
       "Symmetry rule: use a plane only if geometry, load and gravity are all symmetric about it.",
       "Thermal 1/4 (x = 0, z = 0); static/modal 1/24 cyclic sector. Without symmetry ≈ 3 × the student limit.",
       "Not used, and why: y = 0 (hot air rises), one-fin sector for thermal (top/side/bottom fins cool differently), "
       "2D (misses axial inflow, −75 % in 4.5), mirror symmetry for modal (finds only symmetric modes)."])
figure([FIG / "F3_symmetry_models.png"], "Symmetry used in each analysis (modelled part in blue)", width_cm=15)
figure([FIG / "fluent" / "H30_t2_N24_mesh_quarter_domain.png", E09 / "wb_cyclic_region.png",
        E09 / "wb_sector_fixed_support.png"],
       "(a) Fluent quarter domain with the two symmetry planes, (b) Workbench Cyclic Region (high/low faces), "
       "(c) fixed support on the wall end faces only", width_cm=15, cols=3)
doc.add_heading("4.4 Mesh design and sensitivity", level=2)
text("4.4", ["Order: element shape → size from physical lengths → distribute within the licence limit → convergence.",
       "Fluent: linear hexahedra (shapes fill with hexes, low numerical diffusion); ≥ 10 cells across the ≈ 8–9 mm "
       "boundary layer, ≤ 0.6 mm in fin gaps; 0.66–0.75 M cells; same rule for every design.",
       "Workbench: quadratic hexahedra SOLID186 (thin-fin bending; linear elements lock in shear), "
       "2 elements through fin thickness, 1.25 mm in-plane, 40 along the length; 16,005 nodes per sector.",
       "Mesh error (≈ 1 K, ≤ 0.6 %) is far below the margins (5.1 K, 70 %).",
       "Quality (Fluent report quality, Mechanical Mesh Metric): Fluent max equiangle skewness 0.057, min orthogonal "
       "quality 0.98; Workbench max skewness 0.16, Jacobian ratio ≤ 1.62 (all ≤ 0.25 'excellent' skewness band).",
       "Modal convergence is monotonic but not asymptotic (−0.50 %, −0.57 %): say so honestly."])
figure([FIG / "fluent" / "H30_t2_N24_mesh_midplane.png", E09 / "wb_sector_mesh_front.png"],
       "(a) Fluent mesh on the mid-length plane, (b) Workbench sector mesh, 2 elements through the fin thickness",
       cols=2)
table(["Analysis", "Model", "Element / size", "Boundary conditions", "Mesh quality", "Mesh convergence"],
      [["Thermal (Fluent)", "1/4 (x = 0, z = 0)", "Linear hex, 0.66–0.75 M cells",
        "1768 W/m²; adiabatic ends; outlet r 0.45 m; ε 0.1",
        "Skewness max 0.057; orthogonal quality min 0.98",
        "0.32 M → 0.71 M cells: ΔT_rise 1.1 % (≈ 1 K)"],
       ["Modal (Workbench)", "1/24 cyclic, HI 0–12", "SOLID186, 1.25 mm, 16,005 nodes",
        "Wall ends fixed, fin ends free",
        "Skewness max 0.16; Jacobian ratio max 1.62; element quality avg 0.63",
        "4,497 / 16,005 / 53,201 nodes: 1785.4 / 1776.4 / 1766.4 Hz"],
       ["Static (Workbench)", "1/24 cyclic", "SOLID186, 1.25 mm, 16,005 nodes",
        "74.86 °C uniform, ref. 25 °C; wall ends fixed", "Same mesh as modal",
        "4,497 / 16,005 / 53,201 nodes: mid-wall 95.97 / 95.74 / 95.61 MPa (−0.24 %, −0.14 %)"]],
      "Analysis models, mesh quality and mesh convergence", widths=[2.2, 2.2, 2.8, 3.3, 3, 3.3])
doc.add_heading("4.5 FE model validation", level=2)
text("4.5", ["Three steps, each against a different reference.",
       "Kim et al.: why this paper (same physics, full geometry, uncertainty); 2D first → −75 % → 3D; "
       "optimum N = 36 reproduced; heat rate always 9–33 % low → missing radiation → back-calculated ε 0.09–0.18 "
       "→ ε = 0.1 used for the housing."])
table(["Step", "Checked", "Reference", "Result"],
      [["(1) Solver", "Single fin conduction (20 × 2 × 100 mm)", "1D fin theory",
        "Heat rate 2.217192 vs 2.217277 W (−0.004 %)"],
       ["(2) Physics", "Natural-convection CFD", "Kim et al. (2013), 15 cases",
        "Optimum N = 36 reproduced; heat rate 9–33 % low"],
       ["", "2D section model", "same (N 18, ΔT 32.4 K)", "2D −75 %, 3D −14 % → 3D required"],
       ["(3) Symmetry", "Cyclic sector, H30·t2·N24", "Workbench 360° model", "1776.4 vs 1777.3 Hz (−0.05 %)"],
       ["(Static)", "Thermal-stress set-up, unfinned tube", "σ_z = −EαΔT, u_r = (1+ν)αΔT·r",
        "−81.074 MPa and 56.340 μm: 0.000 %"]],
      "FE model validation (curve and all 15 cases in Appendix B)", widths=[2.2, 4.4, 4, 5.8])

# ================= 5 Results
doc.add_heading("5. Analysis Results", level=1)
doc.add_heading("5.1 Thermal analysis", level=2)
text("5.1", ["Baseline 99.6 °C (fails 80 °C); R_th 1.86 K/W; mean h 6.0 W/(m²·K) vs assumed 15.",
       "Housing nearly isothermal (≈ 2 K); the temperature drop sits in the air.",
       "Top fin gaps open upward → plume carries warm air away; side/bottom gaps trap warm air.",
       "13 designs: H 10→30 −52.9 K, N 8→24 −27.3 K, t 1→3 +1.0 K; diminishing returns.",
       "Only H30·N24 passes: t1 74.88, t2 74.86, t3 75.45 °C."])
figure([FIG / "fluent" / "H20_t2_N16_eps0.1_T_housing_70-100C.png",
        FIG / "fluent" / "H30_t2_N24_eps0.1_T_housing_70-100C.png",
        FIG / "fluent" / "H20_t2_N16_eps0.1_T_midplane_25-100C.png",
        FIG / "fluent" / "H30_t2_N24_eps0.1_T_midplane_25-100C.png"],
       "Temperature (ε = 0.1): housing surface 70–100 °C (top) and mid-length air plane 25–100 °C (bottom); "
       "left baseline H20·t2·N16, right selected H30·t2·N24", width_cm=14, cols=2)
figure([FIG / "F7_parametric_temperature.png"], "Effect of H, N and t on the maximum housing temperature")
doc.add_heading("5.2 Modal analysis", level=2)
text("5.2", ["All 27 designs, cyclic sector; lowest mode: fin tips bend circumferentially, wall almost still (HI 5 for N24).",
       "f ∝ t/H²; N has almost no effect; housing (shell) modes ≈ 7000–14500 Hz, far from 800 Hz.",
       "Only H30·t1 (≈ 935 Hz) is below 1040 Hz. Pre-stress changes the frequency by only +0.07 % (Workbench)."])
pending("Body: short table or one sentence summarising the 27-design frequencies (full table in Appendix C) — "
        "Workbench values from Experiment 09 P7 (other laptop).")
figure([E09 / "wb_sector_mode_lowest.png"],
       "Lowest fin mode of H30·t2·N24, 1776.4 Hz (harmonic index 5), sector expanded to 360°", width_cm=10)
doc.add_heading("5.3 Design selection", level=2)
text("5.3", ["Four steps: 80 °C needs H30·N24 → t hardly changes temperature (0.6 K) → t1 fails 1040 Hz → "
       "t2 passes and is 194 g lighter than t3.",
       "Versus baseline: −24.7 K, +216 g (+50 %).",
       "Optional: Campbell diagram (Appendix D) — H30·t1 crosses 4f_e near 3500 rpm; H30·t2 never crosses."])
table(["Design", "Max. temperature [°C]", "Lowest fin frequency [Hz]", "Mass [g]", "Result"],
      [["H30·t1·N24", "74.88", "934.5", "452", "Fails frequency"],
       ["H30·t2·N24", "74.86", "1776.4", "647", "Selected"],
       ["H30·t3·N24", "75.45", "2474.8", "841", "Passes, 194 g heavier"]],
      "Candidate designs (H = 30 mm, N = 24); frequencies from the Workbench cyclic sector",
      widths=[3, 3.2, 3.6, 2, 4])
figure([FIG / "F9_decision_map.png"], "Mass vs maximum temperature of the 13 CFD designs, by result", width_cm=10.5)
doc.add_heading("5.4 Static structural analysis (thermal stress)", level=2)
text("5.4", ["Uniform 74.86 °C, both wall ends fixed: the most restrictive case.",
       "Mid-wall von Mises 95.7 MPa → yield 276 MPa → safety factor ≈ 2.9; inner radius grows 65.6 μm at mid-length; "
       "fin mid-length 77.4 MPa.",
       "Mesh study: mid-wall 96.0 → 95.7 → 95.6 MPa (converges); edge corner 243.6 → 301.5 → 344.1 MPa (keeps growing).",
       "Peak at the wall-end / fin-end corner grows with mesh refinement → stress singularity, not used; "
       "a fillet would remove it.",
       "Pre-stress effect on the fin frequency: +0.07 % (1777.35 → 1778.61 Hz, Workbench 360°)."])
figure([ROOT / "Experiment_09_Workbench_Cyclic" / "images" / "wb_static_sector_seqv.png",
        FIG / "F10c_static_mesh_study.png"],
       "Static structural analysis of H30·t2·N24 at 74.86 °C: (a) von Mises stress, sector expanded to 360°, "
       "(b) mesh study — mid-wall stress converges, edge-corner peak keeps growing (stress singularity)",
       width_cm=15, cols=2)
doc.add_heading("5.5 Discussion", level=2)
text("5.5", ["Hand calculation vs analysis (figure): temperature rise underestimated 2–3 × (H30·N24: 40.8 vs 74.9 °C) "
       "because h was fixed; fin frequency within ±3 % for thin tall fins, overestimated for thick short fins.",
       "Why t does not change temperature: fin efficiency ≈ 0.99, Biot ≈ 10⁻⁴ → t is chosen by vibration and mass.",
       "Diminishing returns of H and N: boundary layers merge between fins (same physics as N = 36 optimum in Kim).",
       "Margins: 5.1 K (mesh error ≈ 1 K), 70 % in frequency.",
       "Limitations: no prototype test (paper validation instead); adiabatic, fully fixed ends; "
       "80 °C margin relies on ε = 0.1 (80.16 °C without radiation); 2nd harmonic 1600 Hz is 11 % below 1776 Hz."])
figure([FIG / "F11_hand_calc_vs_analysis.png"],
       "Planning hand calculation vs analysis: (a) temperature, (b) fin natural frequency")
pending("Update figure (b) with the Workbench 27-design frequencies after P7.")

# ================= 6 Conclusion
doc.add_heading("6. Conclusion", level=1)
table(["Criterion", "Baseline H20·t2·N16", "Selected H30·t2·N24"],
      [["Max. temperature ≤ 80 °C", "99.6 °C ✗", "74.9 °C ✓"],
       ["Lowest fin frequency ≥ 1040 Hz", (f27(20, 2, 16, 0) + " Hz ✓") if (20, 2, 16) in wb27
        else "[PENDING: Workbench P7] (MAPDL 3841 Hz) ✓", "1776 Hz ✓"],
       ["Mass", "431 g", "647 g (+216 g)"],
       ["Thermal stress (static)", "—", "95.7 MPa, SF ≈ 2.9"]],
      "Final assessment", widths=[5, 5.5, 5.5])
text("6", ["Five numbered conclusions: validated model; H > N ≫ t for temperature; f ∝ t/H²; H30·t2·N24 is the "
       "lightest design meeting both criteria and withstands the thermal stress; h = 15 assumption 2.5 × optimistic.",
       "Optional next steps: prototype thermal and tap tests, end-cap heat path, excitation harmonics."])

# ================= references and appendices
doc.add_heading("References", level=1)
for i, ref in enumerate([
        "H. J. Kim, B. H. An, J. Park, D.-K. Kim, \"Experimental study on natural convection heat transfer from "
        "horizontal cylinders with longitudinal plate fins,\" J. Mech. Sci. Technol., vol. 27, no. 2, pp. 593–599, "
        "2013, doi: 10.1007/s12206-012-1236-3.",
        "M. Grabowski et al., \"Numerical simulation and experimental verification of heat transfer from a finned "
        "housing of an electric motor,\" Energy Convers. Manag., vol. 125, pp. 91–96, 2016, "
        "doi: 10.1016/j.enconman.2016.05.038.",
        "T. L. Bergman, A. S. Lavine, F. P. Incropera, D. P. DeWitt, Fundamentals of Heat and Mass Transfer, "
        "7th ed. Wiley, 2011. [check edition]",
        "ASM Aerospace Specification Metals, \"Aluminum 6061-T6; 6061-T651,\" material data sheet (MatWeb).",
        "J. F. Gieras, C. Wang, J. C. Lai, Noise of Polyphase Electric Motors. CRC Press, 2006. [check the 2f_e statement]",
        "American Petroleum Institute, API Standard 618 (separation margin). [check original or remove]",
        "Ansys Inc., Ansys 2026 R1 Help: Mechanical (cyclic symmetry, SOLID186), Fluent Theory Guide "
        "(Boussinesq model, discrete ordinates radiation)."], start=1):
    p = doc.add_paragraph()
    r = p.add_run(f"[{i}] {ref}")
    r.font.size = Pt(9.5)

doc.add_heading("Appendix", level=1)
guide(["Appendices are outside the 12-page body [check with the tutor]. Then the Copykiller report including "
       "the GPT check."], title="Appendix note")

doc.add_heading("Appendix A. Basis of the conditions and changes from the proposal", level=2)
text("A", ["Why each condition was chosen (Table 1) and what changed from the proposal and why: CFD instead of a "
       "constant h; paper validation instead of a prototype test; 13 thermal + 27 modal designs instead of 11; "
       "heat flux on the whole inner surface; harmonic analysis replaced by the Campbell diagram; "
       "bearing-seat criterion (66 °C) not assessed because end caps and bearings are not modelled [decide]."])

doc.add_heading("Appendix B. Reproduction of Kim et al. (2013)", level=2)
table(["N", "ΔT [K]", "q exp. [W]", "q CFD [W]", "Diff.", "R_th exp. [K/W]", "R_th CFD [K/W]"],
      [["9", "12.4", "1.66", "1.34", "−19.2 %", "7.45 ± 0.4", "9.25"],
       ["9", "32.6", "5.37", "4.82", "−10.2 %", "6.08 ± 0.1", "6.76"],
       ["9", "49.6", "9.35", "8.42", "−10.0 %", "5.31 ± 0.09", "5.89"],
       ["12", "12.9", "1.92", "1.55", "−19.1 %", "6.74 ± 0.3", "8.30"],
       ["12", "32.0", "6.33", "5.34", "−15.7 %", "5.05 ± 0.1", "5.99"],
       ["12", "49.3", "10.9", "9.51", "−12.8 %", "4.54 ± 0.06", "5.19"],
       ["18", "12.7", "2.34", "1.82", "−22.3 %", "5.45 ± 0.4", "6.98"],
       ["18", "32.4", "7.49", "6.41", "−14.4 %", "4.33 ± 0.07", "5.06"],
       ["18", "48.8", "12.9", "11.2", "−12.9 %", "3.78 ± 0.05", "4.34"],
       ["36", "12.9", "2.92", "2.19", "−24.8 %", "4.43 ± 0.3", "5.88"],
       ["36", "32.0", "9.32", "8.29", "−11.1 %", "3.43 ± 0.08", "3.86"],
       ["36", "47.4", "16.0", "14.5", "−9.2 %", "2.96 ± 0.06", "3.26"],
       ["72", "12.5", "2.35", "1.56", "−33.4 %", "5.31 ± 0.3", "7.99"],
       ["72", "31.8", "7.54", "5.98", "−20.7 %", "4.21 ± 0.09", "5.32"],
       ["72", "47.6", "13.0", "10.9", "−16.0 %", "3.66 ± 0.06", "4.36"]],
      "Kim et al. (2013) reproduction, all 15 cases (H = 20 mm, t = 1 mm, no radiation)", size=8)
figure([ROOT / "Experiment_02_Kim2013" / "images" / "rth_vs_N.png"],
       "Thermal resistance vs number of fins: CFD and Kim et al. (2013) experiment", width_cm=11)

doc.add_heading("Appendix C. All design results", level=2)
table(["Design", "Mass [g]", "Max. temperature [°C]", "Design", "Mass [g]", "Max. temperature [°C]"],
      [["H10·t2·N8", "301", "152.3", "H30·t2·N8", "388", "103.2"],
       ["H10·t2·N16", "344", "135.8", "H30·t2·N16", "517", "82.9"],
       ["H10·t2·N24", "388", "129.3", "H30·t2·N24", "647", "74.9"],
       ["H20·t2·N8", "344", "120.2", "H20·t1·N16", "344", "99.7"],
       ["H20·t2·N16", "431", "99.6", "H20·t3·N16", "517", "100.6"],
       ["H20·t2·N24", "517", "92.9", "H30·t1·N24", "452", "74.9"],
       ["", "", "", "H30·t3·N24", "841", "75.5"]],
      "Maximum housing temperature of the 13 CFD designs (ε = 0.1)", size=8)
rows27 = []
for h in (10, 20, 30):
    for n in (8, 16, 24):
        rows27.append([str(h), str(n)] + [f27(h, t, n) for t in (1, 2, 3)])
table(["H [mm]", "N", "t = 1 mm", "t = 2 mm", "t = 3 mm"], rows27,
      "Lowest fin natural frequency [Hz] of all 27 designs (Workbench cyclic sector, no pre-stress); "
      "below 1040 Hz only for H = 30 mm, t = 1 mm", size=8)
table(["Design (t = 2 mm)", "Hand calc. [°C]", "CFD [°C]", "Fin (N = 24)", "Hand calc. [Hz]", "ANSYS [Hz]"],
      [["H10·N8", "89.8", "152.3", "H30·t1", "907", f27(30, 1, 24)],
       ["H10·N16", "71.7", "135.8", "H30·t2", "1813", f27(30, 2, 24)],
       ["H10·N24", "61.5", "129.3", "H30·t3", "2720", f27(30, 3, 24)],
       ["H20·N8", "71.7", "120.2", "H20·t1", "2040", f27(20, 1, 24)],
       ["H20·N16", "54.9", "99.6", "H20·t2", "4080", f27(20, 2, 24)],
       ["H20·N24", "47.0", "92.9", "H20·t3", "6120", f27(20, 3, 24)],
       ["H30·N8", "61.5", "103.2", "H10·t2", "16320", f27(10, 2, 24)],
       ["H30·N16", "47.0", "82.9", "", "", ""],
       ["H30·N24", "40.8", "74.9", "", "", ""]],
      "Planning hand calculation vs analysis (temperature: T = 25 + 40/(15A); frequency: f = 816 t/H²)", size=8)

doc.add_heading("Appendix D. Campbell diagram", level=2)
figure([FIG / "D_campbell.png"], "Campbell diagram: excitation orders 2f_e and 4f_e vs fin modes of the H30·N24 "
                                   "candidates", width_cm=12)

doc.add_heading("Appendix E. Mesh quality", level=2)
figure([FIG / "mesh_quality" / "fluent_hist_orthogonal-quality.png",
        FIG / "mesh_quality" / "fluent_hist_cell-equiangle-skew.png"],
       "Fluent histograms of the selected-design mesh (750,528 cells; vertical axis: % of cells): "
       "(a) orthogonal quality (min 0.98), (b) equiangle skewness (max 0.057)", cols=2)
figure([ROOT / "Experiment_09_Workbench_Cyclic" / "images" / "wb_mesh_skewness.png",
        ROOT / "Experiment_09_Workbench_Cyclic" / "images" / "wb_mesh_element_quality.png"],
       "Workbench sector mesh of the selected design (16,005 nodes) coloured by (a) skewness (max 0.16) and "
       "(b) element quality (min 0.43, elongated along the length)", cols=2)

doc.add_heading("Appendix F. Scripts and computing environment", level=2)
text("E", ["ANSYS Student 2026 R1 (Fluent, Workbench Mechanical, SpaceClaim), Python 3.11 automation, laptop spec; "
       "repository link if the team decides to share it."])

doc.save(OUT)
print("saved", OUT, "| figures", counter["fig"], "| tables", counter["tab"])
