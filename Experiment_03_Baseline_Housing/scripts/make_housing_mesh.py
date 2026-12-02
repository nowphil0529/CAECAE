"""Write the 3D quarter-model housing mesh into the Fluent run folder.

Usage: python make_housing_mesh.py H_mm t_mm N [--scale s] [--info-only]
  e.g. python make_housing_mesh.py 20 2 16          -> cases/H20_t2_N16/mesh.msh
Mesh parameters scale like Experiment 02 (scale 0.75 = coarse mesh for the mesh check).
"""
import sys
import time
from pathlib import Path

from housing_mesh3d import build, write_msh

RUN = str(Path.home() / "ansys-work" / "exp03_run")

args = sys.argv[1:]
scale, info_only = 1.0, "--info-only" in args
args = [a for a in args if a != "--info-only"]
if "--scale" in args:
    i = args.index("--scale")
    scale = float(args[i + 1])
    del args[i:i + 2]
H_mm, t_mm, N = float(args[0]), float(args[1]), int(args[2])

t0 = time.time()
even = lambda v: max(2, 2 * round(v / 2))  # noqa: E731
nodes, cells, solid, geo, info = build(
    N, H_mm / 1000, t_mm / 1000, gap_ds=0.6e-3 / scale, n_gap_min=even(8 * scale),
    n_fin_rad=round(24 * scale), growth=1.12 ** (1 / scale), nz_fin=round(16 * scale),
    dz_end=1.0e-3 / scale, z_growth=1.15 ** (1 / scale), n_wall=max(2, round(4 * scale)))
print(f"scale={scale}: {info}")
if not info_only:
    tag = f"H{H_mm:g}_t{t_mm:g}_N{N}" + ("" if scale == 1 else f"_s{scale:g}")
    out = Path(RUN) / "cases" / tag
    out.mkdir(parents=True, exist_ok=True)
    counts = write_msh(out / "mesh.msh", nodes, cells, solid, geo)
    print(f"  written {out / 'mesh.msh'} in {time.time() - t0:.0f} s, faces {counts}")
