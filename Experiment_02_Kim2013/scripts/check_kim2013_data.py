"""Consistency check of the transcribed Kim et al. (2013) Table 2 and their Nusselt correlation.

1. Rth = dT / q must hold for every row (catches transcription errors).
2. Nu correlation, Eq. (11)-(13): Nu = (1 + C1 N + C2 H/D) * Nu_cyl(Ra_D), Churchill-Chu Nu_cyl.
   The paper prints C1 = -0.0117 in Eq. (13) but "-0.117" in Eq. (14); both are evaluated.
Air properties from the caption of the paper's Fig. 7.
"""
from pathlib import Path

import numpy as np
import pandas as pd

EXP = Path(__file__).resolve().parents[1]
df = pd.read_csv(EXP / "paper_data" / "kim2013_table2.csv")

D = 0.060                                    # cylinder diameter [m]
k_f, nu, alpha, beta, g = 0.026, 1.6e-5, 2.23e-5, 0.0033, 9.81
Pr = nu / alpha

# 1) Rth consistency
df["Rth_calc"] = df.dT_K / df.q_W
df["Rth_dev_pct"] = (df.Rth_calc - df.Rth_KW) / df.Rth_KW * 100
bad = df[abs(df.Rth_dev_pct) > 3]
print(f"rows: {len(df)},  max |Rth deviation| = {abs(df.Rth_dev_pct).max():.2f} %")
print("rows deviating > 3 %:" if len(bad) else "no row deviates > 3 %")
if len(bad):
    print(bad[["heat_sink", "q_W", "dT_K", "Rth_KW", "Rth_calc", "Rth_dev_pct"]].to_string(index=False))

# 2) correlation
Ra = g * beta * df.dT_K * D**3 / (nu * alpha)
Nu_cyl = (0.60 + 0.387 * Ra**(1 / 6) / (1 + (0.559 / Pr)**(9 / 16))**(8 / 27))**2
for C1 in (-0.0117, -0.117):
    f = 1 + C1 * df.N + 0.353 * df.H_mm / 1000 / D
    err = (f * Nu_cyl - df.Nu_D) / df.Nu_D * 100
    print(f"C1 = {C1:+.4f}: Nu_corr/Nu_exp error  mean {err.mean():+.1f} %, "
          f"max |err| {abs(err).max():.1f} %, rows within 15 %: {(abs(err) <= 15).sum()}/{len(df)}")
print(f"Ra_D range in data: {Ra.min():.3g} - {Ra.max():.3g}")
df.assign(Ra_D=Ra).to_csv(EXP / "results" / "kim2013_table2_checked.csv", index=False, float_format="%.6g")
