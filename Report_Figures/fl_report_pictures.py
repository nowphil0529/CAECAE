"""Report pictures from the solved emissivity-0.1 housing cases (no new solve).

Needs a running 3D Fluent session:  python ../Experiment_02_Kim2013/scripts/fl_session.py start 4 3
Usage: python fl_report_pictures.py            -> PNGs in ./fluent
Both designs use the same fixed colour ranges (deg C) so the pictures can be compared side by side:
  housing surfaces 70-100 C, z = 0 mid-plane 25-100 C. A local-range housing picture and a picture of the
  quarter domain (symmetry planes x = 0, z = 0) are saved as well.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Experiment_02_Kim2013" / "scripts"))
from fl_session import connect  # noqa: E402

RUN = Path.home() / "ansys-work" / "exp03_run" / "cases"
TMP = Path.home() / "ansys-work" / "report_pics"   # Fluent cannot write PNGs to the Korean project path
OUT = HERE / "fluent"
CASES = (("H20_t2_N16", "H20_t2_N16_eps0.1"), ("H30_t2_N24", "H30_t2_N24_eps0.1"))
TMP.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

solver = connect()
s = solver.settings
g = s.results.graphics
g.picture.use_window_resolution = False
g.picture.x_resolution, g.picture.y_resolution = 1600, 1000
g.picture.driver_options.hardcopy_format = "png"


def view(name, zoom=1):
    s.results.graphics.views.restore_view(view_name=name)
    s.results.graphics.views.auto_scale()
    if zoom != 1:                         # front view of the z = 0 plane, housing and plume
        cam = s.results.graphics.views.camera
        cam.target(xyz=[0.06, 0.05, 0.0])
        cam.position(xyz=[0.06, 0.05, 1.0])
        cam.up_vector(xyz=[0.0, 1.0, 0.0])
        cam.zoom(factor=zoom)


def contour(name, surfaces, rng):
    if name not in g.contour.keys():
        g.contour.create(name)
    c = g.contour[name]
    c.field = "temperature"
    c.surfaces_list = surfaces
    c.node_values = False                 # cell values: no averaging across zone edges
    if rng is None:
        c.range_option.option = "auto-range-on"
        c.range_option.auto_range_on.global_range = False
    else:                                 # range values are taken in K even with C display units
        c.range_option.option = "auto-range-off"
        c.range_option.auto_range_off.minimum = rng[0] + 273.15
        c.range_option.auto_range_off.maximum = rng[1] + 273.15
    c.display()


def save(stem, what):
    f = TMP / f"{stem}_{what}.png"
    f.unlink(missing_ok=True)
    g.picture.save_picture(file_name=str(f))
    if f.exists():
        shutil.copy2(f, OUT / f.name)
        print("saved", f.name)
    else:
        print("NOT SAVED", f.name)


for tag, stem in CASES:
    s.file.read_case_data(file_name=str(RUN / tag / f"{stem}.cas.h5"))
    solver.tui.define.units("temperature", "C")
    contour("T_housing_fixed", ["fin_interface", "end_wall"], (70, 100))
    view("isometric")
    save(stem, "T_housing_70-100C")
    contour("T_housing_local", ["fin_interface", "end_wall"], None)
    view("isometric")
    save(stem, "T_housing_local")
    contour("T_midplane_fixed", ["sym_z"], (25, 100))
    view("front", zoom=5)
    save(stem, "T_midplane_25-100C")

# quarter domain and symmetry planes (recommended design is the last case read)
if "domain" not in g.mesh.keys():
    g.mesh.create("domain")
m = g.mesh["domain"]
m.surfaces_list = ["sym_x", "sym_z", "fin_interface", "end_wall", "support_wall"]
m.options.edges = False                   # faces coloured by zone type: symmetry planes vs walls
m.options.faces = True
m.display()
view("isometric")
save("H30_t2_N24", "mesh_quarter_domain")
m.surfaces_list = ["sym_z"]
m.options.edges = True
m.options.faces = False
m.display()
view("front", zoom=5)
save("H30_t2_N24", "mesh_midplane")
