"""Pictures for the N18, dT = 32 K, emissivity 0.1 case (run after run_case_rad_N18.py).
Fixed colour ranges (298-330 K, 0-0.483 m/s) = the no-radiation pictures, so both compare directly.
"""
import faulthandler, os, sys
faulthandler.enable()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fl_session import connect  # noqa: E402

OUT = os.path.expanduser(r"~\ansys-work\exp02_run\cases\3D_H20_N18").replace("\\", "/")
solver = connect()
t = solver.execute_tui
# same colour ranges as the no-radiation pictures (298-330 K, 0-0.483 m/s) so they compare directly
t('/display/objects/create contour temp field temperature surfaces-list sym_z base_wall fin_interface () '
  'range-option auto-range-off minimum 298 maximum 330 quit quit')
t('/display/objects/create contour vel field velocity-magnitude surfaces-list sym_z () '
  'range-option auto-range-off minimum 0 maximum 0.483 quit quit')
t('/display/views/mirror-zones sym_x ()')
t('/display/set/picture/use-window-resolution? no')
t('/display/set/picture/x-resolution 1600')
t('/display/set/picture/y-resolution 1000')
t('/display/set/picture/driver png')
for obj, cy, w, fn in (("temp", 0.01, 0.16, "T_closeup"), ("vel", 0.06, 0.30, "velocity_plume"),
                       ("temp", 0.06, 0.30, "T_plume")):
    t(f'/display/objects/display {obj}')
    t('/display/views/restore-view front')
    t(f'/display/views/camera/target 0 {cy} 0')
    t(f'/display/views/camera/position 0 {cy} 1')
    t('/display/views/camera/up-vector 0 1 0')
    t(f'/display/views/camera/field {w} {w * 0.625}')
    t(f'/display/save-picture "{OUT}/N18_dT32_eps0.1_{fn}.png"')
print("done", flush=True)
