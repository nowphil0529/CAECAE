"""Mesh quality of the recommended-design Fluent mesh (H30_t2_N24, quarter model). No solve.

Starts its own Fluent (3D, no GUI), reads the solved case, runs mesh check and mesh quality, prints
cell-count histograms of orthogonal quality and equiangle skewness, and writes to ./mesh_quality/:
  fluent_H30_t2_N24_quality.txt  transcript
  fluent_H30_t2_N24_quality.csv  min / max / average per cell zone
  hist_<metric>.csv              histogram bins parsed from the transcript
Usage: python mesh_quality_fluent.py              (Fluent run + parse)
       python mesh_quality_fluent.py parse        (parse the saved transcript only)
       python mesh_quality_fluent.py pictures     (Fluent GUI: save Fluent's own histogram plots as PNG)
"""
import os
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = Path.home() / "ansys-work" / "exp03_run" / "cases" / "H30_t2_N24" / "H30_t2_N24_eps0.1.cas.h5"
TMP = Path.home() / "ansys-work" / "mesh_quality"       # ASCII path for Fluent output
OUT = HERE / "mesh_quality"
HIST_FIELDS = ("orthogonal-quality", "cell-equiangle-skew")
LOG_NAME = "fluent_H30_t2_N24_quality.txt"


def run_fluent():
    os.environ.setdefault("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\ANSYS Student\v261")
    import ansys.fluent.core as pyfluent

    TMP.mkdir(parents=True, exist_ok=True)
    log = TMP / LOG_NAME
    log.unlink(missing_ok=True)
    solver = pyfluent.launch_fluent(product_version="26.1.0", dimension=3, precision="double",
                                    processor_count=4, mode="solver", ui_mode="no_gui", cwd=str(TMP))
    try:
        solver.tui.file.start_transcript(str(log))
        solver.settings.file.read_case_data(file_name=str(CASE))   # data is needed for report definitions
        solver.tui.mesh.size_info()
        solver.tui.mesh.check()
        solver.tui.mesh.quality()
        # equiangle skewness and aspect ratio are not in the default quality report: take max/mean per zone
        rd = solver.settings.solution.report_definitions
        rows = []
        for zone in ("housing", "air"):
            for field in ("cell-equiangle-skew", "aspect-ratio", "orthogonal-quality"):
                for kind in ("volume-max", "volume-min", "volume-average"):
                    name = f"q-{zone}-{field}-{kind}"
                    rd.volume[name] = {"report_type": kind, "field": field, "cell_zones": [zone]}
                    val = rd.compute(report_defs=[name])[0][name][0]
                    rows.append(f"{zone},{field},{kind.split('-')[1]},{val:.6g}")
        # cell-count histograms (both zones) go to the transcript: write() is inactive without a GUI
        h = solver.settings.results.plot.histogram
        for field in HIST_FIELDS:
            h.cell_function = field
            h.zones = ["housing", "air"]
            h.auto_range = True
            h.num_divisions = 20
            h.print()
        solver.tui.file.stop_transcript()
        (OUT / "fluent_H30_t2_N24_quality.csv").write_text("zone,metric,stat,value\n" + "\n".join(rows) + "\n")
    finally:
        solver.exit()
    shutil.copy2(log, OUT / LOG_NAME)


def fluent_pictures():
    # Fluent's own histogram plots (needs the GUI: plot/picture commands are inactive in no-GUI mode)
    os.environ.setdefault("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\ANSYS Student\v261")
    import ansys.fluent.core as pyfluent

    TMP.mkdir(parents=True, exist_ok=True)
    solver = pyfluent.launch_fluent(product_version="26.1.0", dimension=3, precision="double",
                                    processor_count=4, mode="solver", ui_mode="gui", cwd=str(TMP))
    try:
        s = solver.settings
        s.file.read_case_data(file_name=str(CASE))
        pic = s.results.graphics.picture
        pic.use_window_resolution = False
        pic.x_resolution, pic.y_resolution = 1600, 1000
        pic.driver_options.hardcopy_format = "png"
        h = s.results.plot.histogram
        # default x labels have 2 decimals, which repeats "0.99" on the orthogonal-quality axis
        h.axes.x.number_format.format_type = "float"
        h.axes.x.number_format.precision = 3
        for field in HIST_FIELDS:
            h.cell_function = field
            h.zones = ["housing", "air"]
            h.auto_range = True
            h.num_divisions = 20
            h.plot()
            f = TMP / f"fluent_hist_{field}.png"
            f.unlink(missing_ok=True)
            pic.save_picture(file_name=str(f))
            if f.exists():
                shutil.copy2(f, OUT / f.name)
                print("saved", f.name)
            else:
                print("NOT SAVED", f.name)
    finally:
        solver.exit()


def parse_histograms():
    # blocks of "<n> elements below/between/above ..." lines, in HIST_FIELDS order; Fluent's auto range puts
    # the extreme cells in the "below min" / "above max" lines, so they are added to the first / last bin
    blocks, cur = [], []
    for line in (OUT / LOG_NAME).read_text(errors="replace").splitlines():
        if re.match(r"\d+ elements (below|between|above)", line):
            cur.append(line)
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    for field, block in zip(HIST_FIELDS, blocks[-len(HIST_FIELDS):]):
        bins, low, high = [], 0, 0
        for line in block:
            n = int(line.split()[0])
            m = re.search(r"between ([\d.eE+-]+) and ([\d.eE+-]+) \(([\d.eE+-]+) %\)", line)
            if m:
                bins.append([float(m.group(1)), float(m.group(2)), n])
            elif "below" in line:
                low = n
            else:
                high = n
        bins[0][2] += low
        bins[-1][2] += high
        total = sum(b[2] for b in bins)
        with open(OUT / f"hist_{field}.csv", "w") as f:
            f.write("bin_low,bin_high,cells,percent\n")
            for lo, hi, n in bins:
                f.write(f"{lo:.8g},{hi:.8g},{n},{100 * n / total:.4f}\n")
        print(f"hist_{field}.csv: {len(bins)} bins, {total} cells")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if sys.argv[1:] == ["pictures"]:
        fluent_pictures()
    else:
        if sys.argv[1:] != ["parse"]:
            run_fluent()
        parse_histograms()
