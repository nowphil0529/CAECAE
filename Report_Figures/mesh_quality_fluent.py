"""Mesh quality of the recommended-design Fluent mesh (H30_t2_N24, quarter model). No solve.

Starts its own Fluent (3D, no GUI), reads the solved case, runs mesh check and mesh quality,
and writes the transcript to ./mesh_quality/fluent_H30_t2_N24_quality.txt.
Usage: python mesh_quality_fluent.py
"""
import os
import shutil
from pathlib import Path

os.environ.setdefault("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\ANSYS Student\v261")
import ansys.fluent.core as pyfluent  # noqa: E402

HERE = Path(__file__).resolve().parent
CASE = Path.home() / "ansys-work" / "exp03_run" / "cases" / "H30_t2_N24" / "H30_t2_N24_eps0.1.cas.h5"
TMP = Path.home() / "ansys-work" / "mesh_quality"       # ASCII path for Fluent output
OUT = HERE / "mesh_quality"
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(exist_ok=True)
log = TMP / "fluent_H30_t2_N24_quality.txt"
log.unlink(missing_ok=True)

solver = pyfluent.launch_fluent(product_version="26.1.0", dimension=3, precision="double",
                                processor_count=4, mode="solver", ui_mode="no_gui", cwd=str(TMP))
try:
    solver.tui.file.start_transcript(str(log))
    solver.settings.file.read_case_data(file_name=str(CASE))   # data is needed for report definitions
    solver.tui.mesh.size_info()
    solver.tui.mesh.check()
    solver.tui.mesh.quality()
    # equiangle skewness and aspect ratio are not in the default quality report: take max/mean over all cells
    rd = solver.settings.solution.report_definitions
    rows = []
    for zone in ("housing", "air"):
        for field in ("cell-equiangle-skew", "aspect-ratio", "orthogonal-quality"):
            for kind in ("volume-max", "volume-min", "volume-average"):
                name = f"q-{zone}-{field}-{kind}"
                rd.volume[name] = {"report_type": kind, "field": field, "cell_zones": [zone]}
                val = rd.compute(report_defs=[name])[0][name][0]
                rows.append(f"{zone},{field},{kind.split('-')[1]},{val:.6g}")
    solver.tui.file.stop_transcript()
    (OUT / "fluent_H30_t2_N24_quality.csv").write_text("zone,metric,stat,value\n" + "\n".join(rows) + "\n")
    print("\n".join(rows))
finally:
    solver.exit()

shutil.copy2(log, OUT / log.name)
print(log.read_text(errors="replace"))
