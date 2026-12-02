"""Experiment 05: finned-housing modal analysis in MAPDL batch (cyclic sector or 360 deg model).

Usage:
  python run_housing_modal.py H_mm t_mm N [--full] [--prestress T_C] [--nz n] [--esz mm] [--tag name]
Writes <run>/<tag>/modes.csv and prints a summary (lowest mode, lowest fin-dominated mode).
"""
import argparse
import re
import subprocess
import time
from pathlib import Path

ANSYS_EXE = Path(r"C:\Program Files\ANSYS Inc\ANSYS Student\v261\ansys\bin\winx64\ANSYS261.exe")
EXP = Path(__file__).resolve().parents[1]
RUN = Path.home() / "ansys-work" / "exp05_run" / "housing"   # ASCII path for MAPDL
APDL_COPY = RUN.parent / "housing_apdl"
FIN_MODE_RATIO = 3.0     # fin-tip / wall displacement ratio above which a mode counts as a fin mode


def run(H, t, N, full=False, prestress=None, nz=40, esz=1.25, tag=None):
    APDL_COPY.mkdir(parents=True, exist_ok=True)
    (APDL_COPY / "housing_modal.inp").write_bytes((EXP / "apdl" / "housing_modal.inp").read_bytes())
    tag = tag or (f"H{H:g}_t{t:g}_N{N}" + ("_full" if full else "")
                  + (f"_pre{prestress:g}" if prestress is not None else ""))
    wd = RUN / tag
    wd.mkdir(parents=True, exist_ok=True)
    (wd / "driver.inp").write_text(
        f"HF = {H / 1000}\nTF = {t / 1000}\nNF = {N}\nFULL = {1 if full else 0}\n"
        f"PRESTR = {0 if prestress is None else 1}\nTOP = {prestress or 25.0}\n"
        f"NZ = {nz}\nESZ = {esz / 1000}\n"
        "/INPUT,housing_modal,inp,..\\..\\housing_apdl\\\n/EXIT,NOSAVE\n")
    out = wd / "solve.out"
    cmd = [str(ANSYS_EXE), "-b", "-smp", "-np", "2", "-j", "housing", "-dir", str(wd),
           "-i", str(wd / "driver.inp"), "-o", str(out)]
    t0 = time.time()
    subprocess.run(cmd, cwd=wd, capture_output=True, text=True)
    log = out.read_text(errors="replace") if out.exists() else ""
    errs = re.findall(r"\*\*\* ERROR \*\*\*.*?\n\s*(.*?)\n", log)
    f = wd / "modes.csv"
    if errs or not f.exists():
        raise RuntimeError(f"{tag}: MAPDL failed: {errs[:3]} (see {out})")

    lines = [l for l in f.read_text().splitlines() if l.strip()]
    nn, ne = [float(v) for v in re.findall(r"[\d.]+", lines[0].split("=")[1])]
    modes = []
    for l in lines[2:]:
        s, fq, ratio, hi = (float(v) for v in l.split(","))
        modes.append(dict(set=int(s), freq_Hz=fq, ratio=ratio,
                          harmonic_index=int(hi) if hi >= 0 else ""))   # -1 = full 360 model
    for m in modes:
        m["type"] = "fin" if m["ratio"] >= FIN_MODE_RATIO else "housing"
    with open(wd / "modes_classified.csv", "w") as fh:
        fh.write("set,harmonic_index,freq_Hz,fin_to_wall_disp_ratio,type\n")
        for m in sorted(modes, key=lambda m: m["freq_Hz"]):
            fh.write(f"{m['set']},{m['harmonic_index']},{m['freq_Hz']:.3f},{m['ratio']:.3f},{m['type']}\n")
    fins = [m for m in modes if m["type"] == "fin"]
    low = min(modes, key=lambda m: m["freq_Hz"])
    lowfin = min(fins, key=lambda m: m["freq_Hz"]) if fins else None
    res = dict(tag=tag, H_mm=H, t_mm=t, N=N, full=full, prestress_T_C=prestress, n_nodes=int(nn),
               n_elements=int(ne), n_modes=len(modes), f_low_Hz=low["freq_Hz"],
               f_low_type=low["type"], f_low_hi=low["harmonic_index"],
               f_fin_Hz=lowfin["freq_Hz"] if lowfin else None,
               f_fin_hi=lowfin["harmonic_index"] if lowfin else None,
               f_housing_Hz=min((m["freq_Hz"] for m in modes if m["type"] == "housing"), default=None),
               time_s=round(time.time() - t0))
    print(res, flush=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("H", type=float)
    ap.add_argument("t", type=float)
    ap.add_argument("N", type=int)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--prestress", type=float)
    ap.add_argument("--nz", type=int, default=40)
    ap.add_argument("--esz", type=float, default=1.25)
    ap.add_argument("--tag")
    a = ap.parse_args()
    run(a.H, a.t, a.N, a.full, a.prestress, a.nz, a.esz, a.tag)
