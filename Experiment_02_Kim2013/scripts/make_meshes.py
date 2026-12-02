"""Write Fluent meshes for the Kim et al. (2013) H = 20 mm heat sinks and plot a close-up check.

Usage: python make_meshes.py [N ...] [--scale s]
  --scale s  multiplies every cell-count control by s (mesh-convergence study), default 1.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

from finned_cylinder_mesh import build, write_msh

EXP = Path(__file__).resolve().parents[1]
args = sys.argv[1:]
scale = 1.0
if "--scale" in args:
    i = args.index("--scale")
    scale = float(args[i + 1])
    del args[i:i + 2]
fin_numbers = [int(a) for a in args] or [9, 12, 18, 36, 72]

for N in fin_numbers:
    tag = f"H20_N{N}" + ("" if scale == 1 else f"_s{scale:g}")
    out = EXP / "cases" / tag
    out.mkdir(parents=True, exist_ok=True)
    nodes, cells, solid, r, info = build(
        N, H=0.020, n_fin=max(2, round(2 * scale)), gap_ds=0.4e-3 / scale,
        n_gap_min=round(10 * scale), n_fin_rad=round(40 * scale), growth=1.06 ** (1 / scale))
    counts = write_msh(out / "mesh.msh", nodes, cells, solid, r)
    print(tag, info, counts)

    fig, axes = plt.subplots(1, 2, figsize=(12, 6), dpi=130)
    polys = nodes[[[n - 1 for n in c] for c in cells]]
    for ax, lim in zip(axes, (0.06, 0.012)):
        ax.add_collection(PolyCollection(polys, facecolors=["#c8a165" if s else "white" for s in solid],
                                         edgecolors="k", linewidths=0.15))
        cx = 0.0 if lim > 0.02 else 0.0
        cy = 0.0 if lim > 0.02 else 0.035
        ax.set_xlim(cx - lim, cx + lim)
        ax.set_ylim(cy - lim, cy + lim)
        ax.set_aspect("equal")
        ax.set_xlabel("x [m]")
        ax.set_ylabel("y [m]")
    axes[0].set_title(f"N = {N}, H = 20 mm")
    axes[1].set_title("close-up near top fin")
    fig.tight_layout()
    fig.savefig(out / "mesh_check.png")
    plt.close(fig)
