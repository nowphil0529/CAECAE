"""Experiment 07: thermal stress and deformation of a finned housing in MAPDL batch (cyclic sector).

Usage:
  python run_thermal_stress.py H_mm t_mm N T_op_C BC [--nz n] [--esz mm] [--tag name] [--nofin]
    BC = 1 (both ends fixed), 2 (one end fixed), 3 (axial restraint only)
    --nofin: plain tube (no fins) for the analytic check
Writes <run>/<tag>/summary.csv, renames the four PNG plots and copies them to images/<tag>/.
"""
import argparse
import re
import shutil
import subprocess
import time
from pathlib import Path

ANSYS_EXE = Path(r"C:\Program Files\ANSYS Inc\ANSYS Student\v261\ansys\bin\winx64\ANSYS261.exe")
EXP = Path(__file__).resolve().parents[1]
RUN = Path.home() / "ansys-work" / "exp07_run"          # ASCII path for MAPDL
APDL_COPY = RUN / "apdl"
PLOTS = ["seqv", "usum_deformed", "ur_radial", "sz_axial"]   # order of the PLNSOL calls


def run(H, t, N, T_op, bc, nz=40, esz=1.25, tag=None, nofin=False):
    APDL_COPY.mkdir(parents=True, exist_ok=True)
    (APDL_COPY / "thermal_stress.inp").write_bytes((EXP / "apdl" / "thermal_stress.inp").read_bytes())
    tag = tag or f"H{H:g}_t{t:g}_N{N}_bc{bc}"
    wd = RUN / tag
    if wd.exists():
        for f in wd.glob("*.png"):
            f.unlink()
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "driver.inp").write_text(
        f"HF = {H / 1000}\nTF = {t / 1000}\nNF = {N}\nTOP = {T_op}\nBC = {bc}\n"
        f"NZ = {nz}\nESZ = {esz / 1000}\nNOFIN = {1 if nofin else 0}\n"
        "/INPUT,thermal_stress,inp,..\\apdl\\\n/EXIT,NOSAVE\n")
    out = wd / "solve.out"
    t0 = time.time()
    subprocess.run([str(ANSYS_EXE), "-b", "-smp", "-np", "2", "-j", "tstress", "-dir", str(wd),
                    "-i", str(wd / "driver.inp"), "-o", str(out)], cwd=wd, capture_output=True, text=True)
    log = out.read_text(errors="replace") if out.exists() else ""
    errs = re.findall(r"\*\*\* ERROR \*\*\*.*?\n\s*(.*?)\n", log)
    f = wd / "summary.csv"
    if errs or not f.exists():
        raise RuntimeError(f"{tag}: MAPDL failed: {errs[:3]} (see {out})")
    head, vals = [l for l in f.read_text().splitlines() if l.strip()][:2]
    res = dict(zip(head.split(","), (float(v) for v in vals.split(","))))
    res.update(tag=tag, H_mm=H, t_mm=t, N=N, nz=nz, esz_mm=esz, time_s=round(time.time() - t0))

    prof = EXP / "results" / "profiles"
    prof.mkdir(parents=True, exist_ok=True)
    shutil.copy(wd / "profile.csv", prof / f"{tag}.csv")

    pngs = sorted(wd.glob("*.png"))
    dest = EXP / "images" / tag
    dest.mkdir(parents=True, exist_ok=True)
    for name, png in zip(PLOTS, pngs):
        png.rename(wd / f"{name}.png")
        shutil.copy(wd / f"{name}.png", dest / f"{name}.png")
    print({k: res[k] for k in ("tag", "n_nodes", "seqv_max_Pa", "seqv_wall_mid_max_Pa", "sz_wall_mid_min_Pa",
                               "ur_bore_mid_m", "uz_end_m", "time_s")}, flush=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("H", type=float)
    ap.add_argument("t", type=float)
    ap.add_argument("N", type=int)
    ap.add_argument("T_op", type=float)
    ap.add_argument("bc", type=int)
    ap.add_argument("--nz", type=int, default=40)
    ap.add_argument("--esz", type=float, default=1.25)
    ap.add_argument("--tag")
    ap.add_argument("--nofin", action="store_true")
    a = ap.parse_args()
    run(a.H, a.t, a.N, a.T_op, a.bc, a.nz, a.esz, a.tag, a.nofin)
