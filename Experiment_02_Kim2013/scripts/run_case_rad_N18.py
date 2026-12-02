"""Kim 2013 N18 (H20, t1), dT = 32 K: restart the converged no-radiation case with surface
radiation (discrete ordinates), emissivity EPS on all walls that face the air.
Same set-up as Experiment_03 run_housing_rad.py; same convergence rule as Experiment_02 run_case.py.

Usage (Fluent session running, after `run_case.py 3D_H20_N18 32`):
  python run_case_rad_N18.py [emissivity]      # default 0.1
Reads <run>\cases\3D_H20_N18\3D_H20_N18_dT32.cas.h5 and writes results_eps<e>.csv there.
Pictures are written by fl_pictures_N18.py (the contour objects are not stored in the case file).
"""
import faulthandler, json, os, sys
faulthandler.enable()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fl_session import connect  # noqa: E402
import pandas as pd  # noqa: E402

EPS = float(sys.argv[1]) if len(sys.argv) > 1 else 0.1
TAG, DT = "3D_H20_N18", 32.0
D = os.path.expanduser(r"~\ansys-work\exp02_run\cases\3D_H20_N18")
CHUNK, MAX_ITER, TOL = 200, 4000, 1e-4

solver = connect()
s = solver.settings
s.file.read_case_data(file_name=os.path.join(D, f"{TAG}_dT32.cas.h5"))
print("solid zones:", list(s.setup.cell_zone_conditions.solid.keys()), flush=True)
print("walls:", list(s.setup.boundary_conditions.wall.keys()), flush=True)

rad = s.setup.models.radiation
rad.model = "discrete-ordinates"
ad = rad.discrete_ordinates.angular_discretization
ad.n_theta_divisions, ad.n_phi_divisions = 3, 3
ad.n_theta_pixels, ad.n_phi_pixels = 3, 3
s.setup.materials.fluid["air"].absorption_coefficient.value = 0.0
for z in s.setup.cell_zone_conditions.solid.keys():
    s.setup.cell_zone_conditions.solid[z].general.participates_in_radiation = False
w = s.setup.boundary_conditions.wall
for name in w.keys():
    try:
        w[name].radiation.internal_emissivity.value = EPS
        print("emissivity", EPS, "->", name, flush=True)
    except Exception as e:  # walls without a radiation tab (e.g. solid-only) are skipped
        print("skip", name, type(e).__name__, flush=True)


def q(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


rd = s.solution.report_definitions.flux
if "q_base_rad" not in rd.keys():
    rd.create("q_base_rad")
rd["q_base_rad"].report_type = "flux-radheattransfer"
rd["q_base_rad"].boundaries = ["base_wall", "fin_root"]

q_old, it, q_prev = None, 0, q("q_base")
while it < MAX_ITER:
    s.solution.run_calculation.iterate(iter_count=CHUNK)
    it += CHUNK
    q_new = q("q_base")
    if q_new == q_prev:
        raise RuntimeError("heat rate unchanged - Fluent did not iterate")
    q_prev = q_new
    print(f"it {it}: q_quarter {q_new:.6f} W", flush=True)
    if q_old is not None and abs(q_new - q_old) <= TOL * abs(q_new):
        break
    q_old = q_new

q_far, q_rad_base = q("q_far"), q("q_base_rad")
r = dict(tag=TAG, N=18, H_mm=20, dT_K=DT, emissivity=EPS, iterations=it, converged=it < MAX_ITER,
         q_model=q_new, q_far_model=q_far, balance_pct=(q_new + q_far) / q_new * 100,
         q_W=4 * q_new, q_rad_base_W=4 * q_rad_base, Rth_cfd=DT / (4 * q_new))
print(json.dumps(r), flush=True)
s.file.write_case_data(file_name=os.path.join(D, f"{TAG}_dT32_eps{EPS:g}.cas.h5"))
pd.DataFrame([r]).to_csv(os.path.join(D, f"results_eps{EPS:g}.csv"), index=False)
print("done - now run fl_pictures_N18.py for the pictures", flush=True)
