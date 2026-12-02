"""Experiment 07 campaign: thermal stress of the recommended housing H30 / t2 / N24.

Operating temperature 74.86 degC = Experiment 04 max temperature (emissivity 0.1), same as the
Experiment 05 prestress. Cases:
  tube_bc3        plain tube (no fins), axial restraint only -> analytic check
  H30_t2_N24_bc1  both ends fixed (worst case, Experiment 05 condition)
  H30_t2_N24_bc2  one end fixed
  H30_t2_N24_bc3  axial restraint only
  H30_t2_N24_bc1_fine  in-plane element size halved (1.25 -> 0.625 mm): mesh check
Writes results/thermal_stress_summary.csv (adds the analytic values for comparison).
"""
from pathlib import Path

import pandas as pd

from run_thermal_stress import run

EXP = Path(__file__).resolve().parents[1]
T_OP, T_REF = 74.86, 25.0
E, NU, ALPHA, RIN, L = 68.9e9, 0.33, 23.6e-6, 0.036, 0.100

rows = [run(30, 2, 24, T_OP, 3, tag="tube_bc3", nofin=True),
        run(30, 2, 24, T_OP, 1),
        run(30, 2, 24, T_OP, 2),
        run(30, 2, 24, T_OP, 3),
        run(30, 2, 24, T_OP, 1, esz=0.625, tag="H30_t2_N24_bc1_fine")]
df = pd.DataFrame(rows)

dT = T_OP - T_REF
df.attrs = {}
theory = {"sz_axial_restrained_Pa": -E * ALPHA * dT,                 # tube, ends axially restrained
          "ur_bore_free_m": ALPHA * dT * RIN,                        # free expansion
          "ur_bore_axial_restrained_m": (1 + NU) * ALPHA * dT * RIN, # + Poisson effect of sigma_z
          "uz_free_end_m": ALPHA * dT * L}                           # one end fixed, other free
for k, v in theory.items():
    df[f"theory_{k}"] = v
out = EXP / "results" / "thermal_stress_summary.csv"
df.to_csv(out, index=False, float_format="%.6g")
print(df[["tag", "n_nodes", "seqv_max_Pa", "seqv_max_r_m", "seqv_max_z_m", "seqv_wall_mid_max_Pa",
          "sz_wall_mid_min_Pa", "sz_wall_mid_max_Pa", "seqv_fin_mid_max_Pa", "ur_bore_z0_m", "ur_bore_mid_m",
          "uz_end_m"]].to_string(index=False))
print(theory)
