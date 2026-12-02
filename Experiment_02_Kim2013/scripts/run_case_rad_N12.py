"""Experiment 02 re-run with surface radiation (emissivity 0.1), N = 12, dT = 32.0 K.

Physics and numerics copied from the team's run_case.py (laminar, Boussinesq, Kim 2013 air
properties, Al k = 167, base isothermal at T_amb + dT, Coupled, 2nd order, heat-rate criterion).
Radiation copied from Experiment_03 run_housing_rad.py (DO 3x3 / 3x3, air absorption 0,
solid not participating, surfaces grey with eps, far boundaries black at ambient).
Only difference from the team procedure: radiation is on from the first iteration
(no radiation-free restart file exists on this PC). Fluent 2025 R2 Student on this PC.
"""
import json
import os
import sys
import time
from pathlib import Path

import pandas as pd

RUN = Path("C:/Users/Public/ansys_work/exp02_N12/run")
OUT = Path("C:/Users/Public/ansys_work/exp02_N12/out")
SESSION = RUN / "session"
os.environ.setdefault("AWP_ROOT252", "C:/Program Files/ANSYS Inc/ANSYS Student/v252")
import ansys.fluent.core as pyfluent  # noqa: E402

TAG, N, DT, EPS = "3D_H20_N12", 12, 32.0, 0.1
Q_EXP = 6.33                       # Kim 2013 Table 2, N12 H20 dT 32.0 (team csv)
T_AMB = 298.15
AIR = dict(k=0.026, nu=1.6e-5, alpha=2.23e-5, beta=0.0033, rho=1.165)
AIR["mu"] = AIR["nu"] * AIR["rho"]
AIR["cp"] = AIR["k"] / (AIR["rho"] * AIR["alpha"])
K_FIN = 167.0
CHUNK, MAX_ITER, TOL = 200, 6000, 1e-4
NPROC = int(sys.argv[1]) if len(sys.argv) > 1 else 4


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


SESSION.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
log(f"launch Fluent 2025 R2, 3D, {NPROC} processes")
solver = pyfluent.launch_fluent(product_version="25.2.0", dimension=3, precision="double",
                                processor_count=NPROC, mode="solver", ui_mode="hidden_gui",
                                cwd=str(SESSION), cleanup_on_exit=True, start_watchdog=False)
s = solver.settings
s.file.read_case(file_name=str(RUN / "cases" / TAG / "mesh.msh"))
log("mesh read")

# ---- physics (run_case.py)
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
s.setup.materials.solid["aluminum"].thermal_conductivity.value = K_FIN
bc = s.setup.boundary_conditions
FAR = ["far_r", "far_z"]
for name in FAR:
    bc.pressure_outlet[name].thermal.backflow_total_temperature.value = T_AMB
for wall in ("base_wall", "fin_root"):
    th = bc.wall[wall].thermal
    th.thermal_condition = "Temperature"
    th.temperature.value = T_AMB + DT

# ---- radiation (run_housing_rad.py)
rad = s.setup.models.radiation
rad.model = "discrete-ordinates"
ad = rad.discrete_ordinates  # Fluent 2025 R2: angle settings sit directly here (2026 R1: .angular_discretization)
ad.n_theta_divisions, ad.n_phi_divisions = 3, 3
ad.n_theta_pixels, ad.n_phi_pixels = 3, 3
air.absorption_coefficient.value = 0.0
for zname in s.setup.cell_zone_conditions.solid.keys():
    s.setup.cell_zone_conditions.solid[zname].general.participates_in_radiation = False
w = s.setup.boundary_conditions.wall
rad_walls = [n for n in ("base_wall", "fin_interface", "fin_interface-shadow", "support_wall")
             if n in w.keys()]
for name in rad_walls:
    w[name].radiation.internal_emissivity.value = EPS
log(f"radiation on, eps={EPS} on {rad_walls}; wall zones = {list(w.keys())}")

# ---- numerics (run_case.py)
m = s.solution.methods
m.p_v_coupling.flow_scheme = "Coupled"
m.spatial_discretization.discretization_scheme = {
    "pressure": "body-force-weighted", "mom": "second-order-upwind", "temperature": "second-order-upwind"}
s.solution.monitor.residual.options.criterion_type = "none"

rd = s.solution.report_definitions.flux
for name, kind, zones in (("q_base", "flux-heattransfer", ["base_wall", "fin_root"]),
                          ("q_far", "flux-heattransfer", FAR),
                          ("q_far_rad", "flux-radheattransfer", FAR)):
    if name not in rd.keys():
        rd.create(name)
    rd[name].report_type = kind
    rd[name].boundaries = zones


def q(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


s.solution.initialization.defaults["temperature"] = T_AMB
s.solution.initialization.standard_initialize()
log("initialized; iterating")

it, q_old, q_prev = 0, None, q("q_base")
t0 = time.time()
while it < MAX_ITER:
    s.solution.run_calculation.iterate(iter_count=CHUNK)
    it += CHUNK
    q_new = q("q_base")
    if q_new == q_prev:
        raise RuntimeError("heat rate unchanged after a chunk - Fluent did not iterate")
    q_prev = q_new
    bal = (q_new + q("q_far")) / q_new * 100
    log(f"it {it}: q_total {q_new * 4:.4f} W, balance {bal:.4f} %, {time.time() - t0:.0f} s")
    # 중간 저장: 계산이 끊겨도 이어서 할 수 있게 200회마다 같은 이름으로 저장
    s.file.write_case_data(file_name=str(RUN / "cases" / TAG / f"{TAG}_eps0.1_checkpoint.cas.h5"))
    if q_old is not None and abs(q_new - q_old) <= TOL * abs(q_new) and abs(bal) <= 0.1:
        break
    q_old = q_new

q_far, q_rad = q("q_far"), q("q_far_rad")
q_W = q_new * 4
r = dict(tag=TAG, N=N, H_mm=20, dT_K=DT, emissivity=EPS, fluent="2025 R2 Student",
         iterations=it, converged=it < MAX_ITER, q_exp_W=Q_EXP, q_norad_team_W=5.338359568037176,
         q_eps01_W=q_W, q_rad_W=-q_rad * 4, rad_share_pct=-q_rad / q_new * 100,
         err_pct=(q_W - Q_EXP) / Q_EXP * 100, pass_10pct=abs((q_W - Q_EXP) / Q_EXP) <= 0.10,
         balance_pct=(q_new + q_far) / q_new * 100,
         Rth_cfd_eps01=DT / q_W, Rth_exp=5.05, Rth_norad_team=5.994350809862337,
         solve_minutes=(time.time() - t0) / 60)
log(json.dumps(r))
pd.DataFrame([r]).to_csv(OUT / "result_N12_eps0.1.csv", index=False)
s.file.write_case_data(file_name=str(RUN / "cases" / TAG / f"{TAG}_dT32_eps0.1.cas.h5"))
log("case/data written")

# ---- pictures (cross-section at mid-length plane sym_z, and vertical mid-plane sym_x)
try:
    g = s.results.graphics
    for name, field in (("temp", "temperature"), ("vel", "velocity-magnitude")):
        for surf in ("sym_z", "sym_x"):
            key = f"{name}_{surf}"
            if key not in g.contour.keys():
                g.contour.create(key)
            g.contour[key].field = field
            g.contour[key].surfaces_list = [surf]
            g.contour[key].display()
            g.picture.save_picture(file_name=str(OUT / f"N12_eps0.1_{key}.png"))
    log("pictures saved")
except Exception as e:  # pictures are optional; results are already saved
    log(f"picture failed: {e}")

solver.exit()
log("DONE")
