"""Experiment 01: run the single-fin steady thermal APDL model in MAPDL batch mode.

For each mesh level a small driver.inp sets the mesh divisions and then
/INPUTs the common model file apdl/exp01_fin_thermal.inp.

Usage:  python run_exp01.py [coarse medium fine ...]
"""
import re
import subprocess
import sys
import time
from pathlib import Path

ANSYS_EXE = Path(r"C:\Program Files\ANSYS Inc\ANSYS Student\v261\ansys\bin\winx64\ANSYS261.exe")
EXP = Path(__file__).resolve().parents[1]
APDL = EXP / "apdl" / "exp01_fin_thermal.inp"

# elements through thickness (y), along length (x), along width (z); refinement ratio 2.
# NDT and NDW must be even so that a node sits exactly at the face centre (y=t/2, z=w/2).
MESHES = {
    "coarse": (2, 10, 20),
    "medium": (4, 20, 40),
    "fine": (8, 40, 80),
}


def run(tag):
    ndt, ndl, ndw = MESHES[tag]
    wd = EXP / "run" / tag
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "driver.inp").write_text(
        f"! driver for mesh level '{tag}'\n"
        f"NDT = {ndt}\nNDL = {ndl}\nNDW = {ndw}\nMKIMG = 1\n"
        # relative path: MAPDL garbles non-ASCII (e.g. Korean) characters inside /INPUT paths
        "/INPUT,exp01_fin_thermal,inp,..\\..\\apdl\\\n"
        "/EXIT,NOSAVE\n"
    )
    out = EXP / "logs" / f"exp01_{tag}.out"
    cmd = [str(ANSYS_EXE), "-b", "-smp", "-np", "2", "-j", f"exp01_{tag}",
           "-dir", str(wd), "-i", str(wd / "driver.inp"), "-o", str(out)]
    print(f"[{tag}] {' '.join(cmd)}")
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=wd, capture_output=True, text=True)
    dt = time.time() - t0

    log = out.read_text(errors="replace") if out.exists() else ""
    n_err = len(re.findall(r"\*\*\* ERROR \*\*\*", log))
    n_warn = len(re.findall(r"\*\*\* WARNING \*\*\*", log))
    ok = (out.exists() and n_err == 0 and (wd / "summary.txt").exists()
          and (wd / "nodal_temperature.csv").exists())
    print(f"[{tag}] exit code {proc.returncode}, {dt:.1f} s, errors {n_err}, warnings {n_warn}, "
          f"{'OK' if ok else 'FAILED'}")
    if proc.stdout.strip():
        print(proc.stdout[-2000:])
    if proc.stderr.strip():
        print(proc.stderr[-2000:])
    return ok


if __name__ == "__main__":
    tags = sys.argv[1:] or list(MESHES)
    results = {t: run(t) for t in tags}
    sys.exit(0 if all(results.values()) else 1)
