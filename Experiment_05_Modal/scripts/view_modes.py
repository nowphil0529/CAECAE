"""Show the mode shapes of a solved housing case.

Usage:
  python view_modes.py <tag> [n]   -> PNGs of the n lowest modes (default 4), full 360 deg view,
                                      saved as <run>/<tag>/mode_<k>_<freq>Hz_HI<h>.png and copied
                                      to images/<tag>/
  python view_modes.py <tag> --gui -> open the MAPDL GUI with the model and results loaded
                                      (General Postproc > Read Results / Plot Results)
Needs housing.db in the case folder (written by housing_modal.inp).
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

from run_housing_modal import ANSYS_EXE, EXP, RUN

tag = sys.argv[1]
wd = RUN / tag
if not (wd / "housing.db").exists():
    sys.exit(f"{wd / 'housing.db'} not found - rerun the case with the current housing_modal.inp")

if "--gui" in sys.argv:
    (wd / "start_gui.inp").write_text(
        "RESUME,housing,db\n/POST1\nFILE,housing,rst\n/CYCEXPAND,,ON\nSET,FIRST\n"
        "/VIEW,1,1,1,1\n/ANG,1\nPLNSOL,U,SUM\n")
    subprocess.Popen([str(ANSYS_EXE), "-g", "-j", "housing", "-dir", str(wd), "-i",
                      str(wd / "start_gui.inp")], cwd=wd)
    print("MAPDL GUI started")
    sys.exit()

n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
modes = pd.read_csv(wd / "modes_classified.csv").sort_values("freq_Hz")
modes = modes.drop_duplicates("freq_Hz").head(n)          # one of each degenerate pair
lines = ["RESUME,housing,db", "/POST1", "FILE,housing,rst", "/CYCEXPAND,,ON",
         "/VIEW,1,1,1,1", "/ANG,1", "/PLOPTS,INFO,3", "/SHOW,PNG,,0", "PNGR,COMP,1,-1", "/GFILE,1000"]
for _, m in modes.iterrows():
    hi = int(m.harmonic_index)
    ls, sb = hi + 1, int(m.set) - hi * 6                   # NMODE = 6 per harmonic index
    lines += [f"/TITLE,{tag}  {m.freq_Hz:.0f} Hz  harmonic index {hi}  ({m.type} mode)",
              f"SET,{ls},{sb}", "PLNSOL,U,SUM"]
lines += ["/SHOW,CLOSE", "FINISH", "/EXIT,NOSAVE"]
(wd / "view.inp").write_text("\n".join(lines) + "\n")
before = set(wd.glob("*.png"))
subprocess.run([str(ANSYS_EXE), "-b", "-j", "housing", "-dir", str(wd), "-i", str(wd / "view.inp"),
                "-o", str(wd / "view.out")], cwd=wd, capture_output=True)
pngs = sorted(set(wd.glob("*.png")) - before)
dest = EXP / "images" / tag
dest.mkdir(parents=True, exist_ok=True)
for k, (png, (_, m)) in enumerate(zip(pngs, modes.iterrows()), start=1):
    name = f"mode_{k}_{m.freq_Hz:.0f}Hz_HI{int(m.harmonic_index)}.png"
    png.rename(wd / name)
    shutil.copy(wd / name, dest / name)
    print("saved", dest / name)
