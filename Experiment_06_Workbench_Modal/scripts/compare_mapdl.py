"""Compare the Workbench (full 360 deg) modal frequencies with the MAPDL cyclic-symmetry result of Experiment 05.

Workbench frequencies are read from the solver output (wb_project/.../MECH/solve.out). The MAPDL cyclic result
stores each frequency once per harmonic index (degenerate pairs twice), which is exactly the list of modes of the
full model, so the two sorted lists are compared mode by mode.
Writes results/wb_vs_mapdl_modes.csv.
"""
import re
from pathlib import Path

import pandas as pd

EXP = Path(__file__).resolve().parents[1]
SOLVE = EXP / "wb_project" / "exp06_wb_files" / "dp0" / "SYS" / "MECH" / "solve.out"
MAPDL = Path.home() / "ansys-work" / "exp05_run" / "housing" / "H30_t2_N24" / "modes_classified.csv"

text = SOLVE.read_text(errors="replace")
block = text.split("MODE    FREQUENCY (HERTZ)", 1)[1]
wb = []
for line in block.splitlines():
    m = re.match(r"\s+(\d+)\s+([\d.Ee+-]+)\s*$", line)
    if m:
        wb.append(float(m.group(2)))
    elif wb and line.strip():
        break
mass = float(re.search(r"TOTAL MASS =\s*([\d.Ee+-]+)", text).group(1))

ref = pd.read_csv(MAPDL).sort_values("freq_Hz").reset_index(drop=True)
n = len(wb)
df = pd.DataFrame({"mode": range(1, n + 1), "f_workbench_Hz": wb,
                   "f_mapdl_cyclic_Hz": ref.freq_Hz[:n].values,
                   "harmonic_index_mapdl": ref.harmonic_index[:n].values,
                   "type_mapdl": ref.type[:n].values})
df["diff_pct"] = (df.f_workbench_Hz - df.f_mapdl_cyclic_Hz) / df.f_mapdl_cyclic_Hz * 100
out = EXP / "results" / "wb_vs_mapdl_modes.csv"
df.to_csv(out, index=False, float_format="%.5g")
print(df.to_string(index=False))
print(f"solver mass {mass * 1000:.1f} g; diff range {df.diff_pct.min():.2f} .. {df.diff_pct.max():.2f} %")
