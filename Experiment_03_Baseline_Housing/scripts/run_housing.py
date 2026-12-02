"""Set up and solve the conjugate natural-convection model of one finned motor housing.

Usage: python run_housing.py <tag> [q_motor_W] [t_amb_C]
  tag : cases/<tag>/mesh.msh in the Experiment 03 run folder (e.g. H20_t2_N16)
  q_motor_W, t_amb_C : optional, default 40 W and 25 degC (Experiment 08 sensitivity runs)

Model = the Experiment 02 model that reproduced Kim et al. (2013): laminar, steady, Boussinesq
air with the same constant properties, no radiation, pressure-outlet far field at ambient.
Housing (wall + fins) is solid Al6061-T6, k = 167 W/m K. The 40 W motor loss enters as a
uniform heat flux on the housing bore; the end faces (end-shield contact) are adiabatic.
Quarter model: Fluent reports 1/4 of the heat rates.
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Experiment_02_Kim2013" / "scripts"))
from fl_session import connect  # noqa: E402

RUN = str(Path.home() / "ansys-work" / "exp03_run")   # ASCII-only Fluent run folder
Q_MOTOR = float(sys.argv[2]) if len(sys.argv) > 2 else 40.0               # motor heat loss [W]
R_IN, L = 0.036, 0.100        # housing bore radius and length [m]
FLUX = Q_MOTOR / (2 * math.pi * R_IN * L)
T_AMB = (float(sys.argv[3]) if len(sys.argv) > 3 else 25.0) + 273.15     # ambient [K]
AIR = dict(k=0.026, nu=1.6e-5, alpha=2.23e-5, beta=0.0033, rho=1.165)
AIR["mu"] = AIR["nu"] * AIR["rho"]
AIR["cp"] = AIR["k"] / (AIR["rho"] * AIR["alpha"])
K_AL = 167.0
FAR = ["far_r", "far_z"]
CHUNK, MAX_ITER = 200, 6000
TOL_T, TOL_BAL = 0.01, 0.1    # convergence: max-T change per chunk [K], heat balance [%]

tag = sys.argv[1]
solver = connect()
s = solver.settings
s.file.read_case(file_name=rf"{RUN}\cases\{tag}\mesh.msh")

# ---- physics
s.setup.models.energy.enabled = True
s.setup.models.viscous.model = "laminar"
oc = s.setup.general.operating_conditions
oc.gravity.enable = True
oc.gravity.components = [0.0, -9.81, 0.0]
oc.operating_temperature = T_AMB
air = s.setup.materials.fluid["air"]
air.density.option = "boussinesq"
air.density.value = AIR["rho"]
air.viscosity.value = AIR["mu"]
air.specific_heat.value = AIR["cp"]
air.thermal_conductivity.value = AIR["k"]
air.therm_exp_coeff.value = AIR["beta"]
s.setup.materials.solid["aluminum"].thermal_conductivity.value = K_AL

bc = s.setup.boundary_conditions
for name in FAR:
    bc.pressure_outlet[name].thermal.backflow_total_temperature.value = T_AMB
th = bc.wall["inner_wall"].thermal
th.thermal_condition = "Heat Flux"
th.heat_flux.value = FLUX
# end_wall and support_wall keep Fluent's default: adiabatic wall

# ---- numerics
m = s.solution.methods
m.p_v_coupling.flow_scheme = "Coupled"
m.spatial_discretization.discretization_scheme = {
    "pressure": "body-force-weighted", "mom": "second-order-upwind", "temperature": "second-order-upwind"}
s.solution.monitor.residual.options.criterion_type = "none"

rd = s.solution.report_definitions
for name, zones in (("q_in", ["inner_wall"]), ("q_far", FAR)):
    if name not in rd.flux.keys():
        rd.flux.create(name)
    rd.flux[name].report_type = "flux-heattransfer"
    rd.flux[name].boundaries = zones
for name, rtype, surf in (("t_end_avg", "surface-areaavg", "end_wall"),
                          ("t_end_max", "surface-facetmax", "end_wall"),
                          ("t_bore_avg", "surface-areaavg", "inner_wall")):
    if name not in rd.surface.keys():
        rd.surface.create(name)
    rd.surface[name].report_type = rtype
    rd.surface[name].field = "temperature"
    rd.surface[name].surface_names = [surf]
if "t_max" not in rd.volume.keys():
    rd.volume.create("t_max")
rd.volume["t_max"].report_type = "volume-max"
rd.volume["t_max"].field = "temperature"
rd.volume["t_max"].cell_zones = ["housing"]


def rep(name):
    out = rd.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


s.solution.initialization.defaults["temperature"] = T_AMB
s.solution.initialization.standard_initialize()

t_prev, it = rep("t_max"), 0
while it < MAX_ITER:
    s.solution.run_calculation.iterate(iter_count=CHUNK)
    it += CHUNK
    t_new = rep("t_max")
    if t_new == t_prev:
        raise RuntimeError(f"{tag}: max temperature unchanged after {CHUNK} iterations "
                           "- Fluent did not iterate")
    q_in, q_far = rep("q_in"), rep("q_far")
    bal = (q_in + q_far) / q_in * 100
    print(f"it {it}: T_max {t_new - 273.15:.3f} C, q_in {q_in:.4f} W, q_far {q_far:.4f} W, "
          f"balance {bal:.3f} %", flush=True)
    done = abs(t_new - t_prev) <= TOL_T and abs(bal) <= TOL_BAL
    t_prev = t_new
    if done:
        break

r = dict(tag=tag, iterations=it, converged=it < MAX_ITER, q_motor_W=Q_MOTOR, T_amb_C=T_AMB - 273.15,
         q_in_W=4 * rep("q_in"), q_far_W=-4 * rep("q_far"), balance_pct=bal,
         T_max_C=rep("t_max") - 273.15, T_end_avg_C=rep("t_end_avg") - 273.15,
         T_end_max_C=rep("t_end_max") - 273.15, T_bore_avg_C=rep("t_bore_avg") - 273.15)
r["Rth_KW"] = (r["T_max_C"] - (T_AMB - 273.15)) / Q_MOTOR
print(json.dumps(r), flush=True)

out_dir = Path(RUN) / "cases" / tag
s.file.write_case_data(file_name=str(out_dir / f"{tag}.cas.h5"))
pd.DataFrame([r]).to_csv(out_dir / "results.csv", index=False)

g = s.results.graphics
if "temp" not in g.contour.keys():
    g.contour.create("temp")
g.contour["temp"].field = "temperature"
g.contour["temp"].surfaces_list = g.contour["temp"].surfaces_list.allowed_values()
g.contour["temp"].display()
