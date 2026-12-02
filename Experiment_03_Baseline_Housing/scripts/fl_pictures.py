"""Save temperature contour pictures of a solved housing case.

Usage: python fl_pictures.py <tag> [case_file_stem]
  Reads cases/<tag>/<stem>.cas.h5 (default stem = tag) and writes PNGs next to it:
  <stem>_T_housing.png (housing surfaces) and <stem>_T_midplane.png (z = 0 plane, air + solid).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Experiment_02_Kim2013" / "scripts"))
from fl_session import connect  # noqa: E402

RUN = str(Path.home() / "ansys-work" / "exp03_run")
tag = sys.argv[1]
stem = sys.argv[2] if len(sys.argv) > 2 else tag
case_dir = Path(RUN) / "cases" / tag
solver = connect()
s = solver.settings
s.file.read_case_data(file_name=str(case_dir / f"{stem}.cas.h5"))

g = s.results.graphics
g.picture.use_window_resolution = False
g.picture.x_resolution, g.picture.y_resolution = 1600, 1000
g.picture.driver_options.hardcopy_format = "png"

# housing: colour range local to the housing surfaces; mid-plane: zoomed on the housing
for name, surfaces, view, zoom, local in (("T_housing", ["fin_interface", "end_wall"], "isometric", 1, True),
                                          ("T_midplane", ["sym_z"], "front", 5, False)):
    if name not in g.contour.keys():
        g.contour.create(name)
    c = g.contour[name]
    c.field = "temperature"
    c.surfaces_list = surfaces
    c.node_values = False                 # cell values: no averaging across zone edges
    c.range_option.option = "auto-range-on"
    c.range_option.auto_range_on.global_range = not local
    c.display()
    s.results.graphics.views.restore_view(view_name=view)
    s.results.graphics.views.auto_scale()
    if zoom != 1:                         # look at the housing and the plume above it
        cam = s.results.graphics.views.camera
        cam.target(xyz=[0.06, 0.04, 0.0])
        cam.position(xyz=[0.06, 0.04, 1.0])
        cam.up_vector(xyz=[0.0, 1.0, 0.0])
        cam.zoom(factor=zoom)
    g.picture.save_picture(file_name=str(case_dir / f"{stem}_{name}.png"))
    print("saved", case_dir / f"{stem}_{name}.png")
