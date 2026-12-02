"""Experiment 01 (Workbench): compare Workbench results with MAPDL batch and 1D theory.

Inputs
  results/mechanical_results.json   values reported by Mechanical itself
  ../Experiment_01/results/exp01_results_fine.csv   MAPDL fine-mesh results (identical mesh)

Only quantities computed the same way in both programs are compared directly.
(ansys-mapdl-reader 0.56 cannot read the 2026 R1 .rth format, so node-level
re-integration of the Workbench result is not done here.)
"""
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

EXP = Path(__file__).resolve().parents[1]
MAPDL_EXP = EXP.parent / "Experiment_01"
sys.path.insert(0, str(MAPDL_EXP / "scripts"))
from postprocess_exp01 import fin_theory  # noqa: E402

mech = json.loads((EXP / "results" / "mechanical_results.json").read_text(encoding="utf-8"))
mapdl = pd.read_csv(MAPDL_EXP / "results" / "exp01_results_fine.csv", index_col=0)["value"]
th = fin_theory()

# (item, theory, MAPDL value, Workbench value)
pairs = [
    ("nodes", None, mapdl["n_nodes"], mech["mesh_nodes"]),
    ("elements", None, mapdl["n_elements"], mech["mesh_elements"]),
    ("T_max [C]", 60.0, mapdl["T_max"], mech["T_max"]["value"]),
    ("T_min [C]", None, mapdl["T_min"], mech["T_min"]["value"]),
    ("T_root face [C]", 60.0, mapdl["T_root_center"], mech["T_root_face_average"]["value"]),
    ("T_tip centre = tip-face max [C]", th["T_tip"], mapdl["T_tip_center"],
     mech["T_tip_face_max"]["value"]),
    ("T_tip face, nodal mean [C]", th["T_tip"], mapdl["T_tip_face_nodal_mean"],
     mech["T_tip_face_average"]["value"]),
    ("root-tip drop, centre [K]", 60.0 - th["T_tip"], 60.0 - mapdl["T_tip_center"],
     60.0 - mech["T_tip_face_max"]["value"]),
    ("Q root reaction [W]", th["q"], mapdl["Q_root_reaction"],
     mech["reaction_root_T"][1]["value"]),
    ("Q convection [W]", th["q"], mapdl["Q_convection"],
     -mech["reaction_convection"][1]["value"]),
]
rows = []
for item, t_val, m_val, w_val in pairs:
    m_val, w_val = float(m_val), float(w_val)
    rows.append({"item": item, "theory_1D": t_val, "mapdl_batch": m_val, "workbench": w_val,
                 "wb_minus_mapdl": w_val - m_val,
                 "wb_minus_theory": None if t_val is None else w_val - t_val})
cmp_df = pd.DataFrame(rows)
cmp_df.to_csv(EXP / "results" / "exp01wb_theory_mapdl_workbench.csv", index=False,
              float_format="%.10g")

(EXP / "images").mkdir(exist_ok=True)
shutil.copy(Path(mech["solver_working_dir"]) / "solve.out", EXP / "logs" / "wb_solve.out")
for name in ("wb_mesh.png", "wb_temperature.png"):
    shutil.copy(EXP / "results" / name, EXP / "images" / name)

pd.set_option("display.width", 200, "display.max_columns", 10)
print(cmp_df.to_string(index=False))
