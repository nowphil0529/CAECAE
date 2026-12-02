"""Radiation sensitivity: restart a converged housing case with surface radiation added.

Usage: python run_housing_rad.py <tag> <emissivity> [q_motor_W] [t_amb_C]
  q_motor_W, t_amb_C : optional, default 40 W and 25 degC; must match the run_housing.py run
  Reads cases/<tag>/<tag>.cas.h5 (+ .dat.h5) written by run_housing.py, switches on the
  discrete-ordinates radiation model and iterates to convergence with the same criteria.

Radiation set-up: air transparent (absorption 0), housing solid opaque (does not participate),
housing/fin surfaces and the end-shield surface grey-diffuse with the given emissivity,
far boundaries black at ambient temperature (Fluent default for pressure outlets).
Emissivity of the housing is not known; 0.1 and 0.2 bracket the values that closed the
Experiment 02 gap and typical bare/lightly oxidised aluminium.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Experiment_02_Kim2013" / "scripts"))
from fl_session import connect  # noqa: E402

RUN = str(Path.home() / "ansys-work" / "exp03_run")
Q_MOTOR = float(sys.argv[3]) if len(sys.argv) > 3 else 40.0
T_AMB = (float(sys.argv[4]) if len(sys.argv) > 4 else 25.0) + 273.15
CHUNK, MAX_ITER = 200, 6000
TOL_T, TOL_BAL = 0.01, 0.1

tag, eps = sys.argv[1], float(sys.argv[2])
case_dir = Path(RUN) / "cases" / tag
solver = connect()
s = solver.settings
s.file.read_case_data(file_name=str(case_dir / f"{tag}.cas.h5"))

rad = s.setup.models.radiation
rad.model = "discrete-ordinates"
ad = rad.discrete_ordinates.angular_discretization
ad.n_theta_divisions, ad.n_phi_divisions = 3, 3
ad.n_theta_pixels, ad.n_phi_pixels = 3, 3
s.setup.materials.fluid["air"].absorption_coefficient.value = 0.0
s.setup.cell_zone_conditions.solid["housing"].general.participates_in_radiation = False
w = s.setup.boundary_conditions.wall
for name in ("fin_interface", "fin_interface-shadow", "support_wall"):
    w[name].radiation.internal_emissivity.value = eps
# far_r / far_z: opaque, emissivity 1 at the boundary (ambient) temperature


def rep(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


t_prev, it = rep("t_max"), 0
while it < MAX_ITER:
    s.solution.run_calculation.iterate(iter_count=CHUNK)
    it += CHUNK
    t_new = rep("t_max")
    if t_new == t_prev:
        raise RuntimeError(f"{tag} eps={eps}: max temperature unchanged - Fluent did not iterate")
    q_in, q_far = rep("q_in"), rep("q_far")
    bal = (q_in + q_far) / q_in * 100
    print(f"it {it}: T_max {t_new - 273.15:.3f} C, q_in {q_in:.4f} W, q_far {q_far:.4f} W, "
          f"balance {bal:.3f} %", flush=True)
    done = abs(t_new - t_prev) <= TOL_T and abs(bal) <= TOL_BAL
    t_prev = t_new
    if done:
        break

# "flux-heattransfer" (q_far) is the total heat rate (convection + radiation); the radiative
# part leaving through the far boundaries is reported separately
rd = s.solution.report_definitions.flux
if "q_far_rad" not in rd.keys():
    rd.create("q_far_rad")
rd["q_far_rad"].report_type = "flux-radheattransfer"
rd["q_far_rad"].boundaries = ["far_r", "far_z"]
q_far, q_far_rad = rep("q_far"), rep("q_far_rad")
r = dict(tag=tag, emissivity=eps, iterations=it, converged=it < MAX_ITER, q_motor_W=Q_MOTOR,
         T_amb_C=T_AMB - 273.15,
         q_in_W=4 * rep("q_in"), q_far_W=-4 * q_far, q_far_rad_W=-4 * q_far_rad,
         T_max_C=rep("t_max") - 273.15, T_end_avg_C=rep("t_end_avg") - 273.15,
         T_end_max_C=rep("t_end_max") - 273.15, T_bore_avg_C=rep("t_bore_avg") - 273.15)
r["balance_pct"] = (r["q_in_W"] - r["q_far_W"]) / r["q_in_W"] * 100
r["rad_share_pct"] = r["q_far_rad_W"] / r["q_in_W"] * 100
r["Rth_KW"] = (r["T_max_C"] - (T_AMB - 273.15)) / Q_MOTOR
print(json.dumps(r), flush=True)

s.file.write_case_data(file_name=str(case_dir / f"{tag}_eps{eps:g}.cas.h5"))
pd.DataFrame([r]).to_csv(case_dir / f"results_eps{eps:g}.csv", index=False)
