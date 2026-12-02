# Experiment 01 — Steady-state thermal analysis of a single aluminium fin

- **Analysis program**: ANSYS Mechanical APDL 2026 R1 Student (Build 26.1, UP20260202), batch mode
- **Run date**: 2026-11-03
- **Nature of the experiment**: a **preliminary verification test** to confirm that ANSYS automation and the numerical solution work correctly. It is **not** a reproduction of a published SCI paper, and it is not validation against measured data.
- **Status**: all three mesh levels solved; 0 errors and 0 warnings in the solver logs.

---

## 1. Purpose

Hold the root of a single rectangular aluminium fin at a fixed temperature, apply natural convection to the exposed surfaces, compute the steady temperature field and heat rate with ANSYS, and compare the result with 1D fin theory to check that the analysis setup (units, boundary conditions, mesh, result extraction) is correct.

## 2. Model geometry

| Item | Value |
|---|---|
| Fin length L (root → tip, x) | 20 mm |
| Fin thickness t (y) | 2 mm |
| Fin width w (motor axial direction, z) | 100 mm |
| Shape | Simple rectangular block (idealised single fin, not the full housing) |

## 3. Material properties

| Property | Value | Note |
|---|---|---|
| Material | Al6061 | |
| Thermal conductivity k | 167 W/(m·K) | Isotropic, temperature-independent |

(Density and specific heat do not enter a steady-state thermal analysis, so they are not defined.)

## 4. Boundary conditions

| Surface | Condition |
|---|---|
| Root face (x = 0) | Fixed temperature 60 °C |
| Tip face + two large faces + two narrow side faces (5 faces) | Convection h = 15 W/(m²·K), T∞ = 25 °C |
| Internal heat generation | None |
| Radiation | Not included |

- Units: SI throughout (m, W, W/(m·K), W/(m²·K)), so no mm conversion is needed.
- Temperatures are entered in °C. The problem has only linear conduction and convection, so °C and K give the same temperature differences.
- The solver log (`logs/exp01_fine.out`, DALIST/SFALIST) confirms that the root area (area 5) carries only TEMP and the other five areas carry only CONV, with no face loaded twice. Details: `results/exp01_mesh_bc_record.md`.

## 5. Mesh

- Element: `SOLID70` (8-node linear thermal hexahedron), mapped hex mesh
- Three mesh levels refined uniformly by a factor of 2 in every direction. Even the coarse mesh has 2 elements through the thickness; the final mesh has 8.

| Mesh | Divisions (t × L × w) | Nodes | Elements | Tip-centre T [°C] | Tip-face avg. T [°C] | Root heat rate [W] |
|---|---|---|---|---|---|---|
| coarse | 2 × 10 × 20 | 693 | 400 | 59.318583 | 59.307490 | 2.217269 |
| medium | 4 × 20 × 40 | 4,305 | 3,200 | 59.318328 | 59.307476 | 2.217207 |
| **fine** | **8 × 40 × 80** | **29,889** | **25,600** | **59.318264** | **59.307473** | **2.217192** |

**Convergence check**
- Coarse to fine, the tip temperature changes by 3.2×10⁻⁴ K and the heat rate by 3.5×10⁻³ %.
- Richardson analysis gives an observed order of **p ≈ 2.00** (temperature) and **1.98** (heat rate). This matches the theoretical order of linear elements (2), so the solutions are in the asymptotic convergence range.
- Estimated discretisation error of the fine mesh: tip temperature about 2×10⁻⁵ K, heat rate about 5×10⁻⁶ W.
- **The fine mesh was chosen as the final model.** Even the coarse mesh is practically converged; the fine mesh was kept as a margin. It is well within the Student-licence node limit.

## 6. Results (fine mesh, ANSYS)

| Item | Value | Source |
|---|---|---|
| Maximum temperature | 60.0000 °C | ANSYS NSORT (root face) |
| Minimum temperature | 59.2732 °C | ANSYS NSORT (tip-face corner, where the narrow side face meets the tip) |
| Root temperature (centre node) | 60.0000 °C | ANSYS nodal temperature |
| Tip-centre temperature (x=L, y=t/2, z=w/2) | **59.3183 °C** | ANSYS nodal temperature |
| Tip-face average temperature (area-weighted) | **59.3075 °C** | ANSYS nodal temperatures, area-integrated in Python |
| Root–tip drop (centre) | 0.6817 K | |
| Root–tip drop (face average) | 0.6925 K | |
| Root heat inflow (reaction heat rate) | **2.21719 W** | ANSYS RF,HEAT sum (729 root nodes) |
| Convective heat loss (5 faces) | 2.21719 W | ANSYS nodal temperatures, ∫h(T−T∞)dA |
| Energy balance error | 3.9×10⁻⁹ % | |
| Temperature spread across the tip face | thickness 0.0015 K / width 0.044 K | |

**Convective heat loss by face**: two large faces 1.0364 W each, tip 0.1029 W, two narrow side faces 0.0207 W each.

**Note on the energy-balance check**: the convective loss is not a separate ANSYS output. It is computed by integrating h(T−T∞) over the five faces using the nodal temperatures ANSYS calculated. With linear elements this integral is exact (trapezoidal rule), so it independently checks the root reaction heat rate that ANSYS reports.

Images:
- `images/exp01_fine_temperature_ansys.png` — ANSYS temperature contour
- `images/exp01_fine_mesh_ansys.png` — ANSYS mesh
- `images/exp01_centerline_profile.png` — centreline temperature, ANSYS vs 1D theory

## 7. Comparison with theory

**1D theory** (straight fin of uniform cross-section with a convective tip; computed in Python, not by ANSYS):

A = w·t = 2.0×10⁻⁴ m², P = 2(w+t) = 0.204 m, m = √(hP/kA) = 9.5717 m⁻¹, mL = 0.19143, h/(mk) = 0.009384

θ(L)/θ_b = 1 / [cosh mL + (h/mk) sinh mL] → **T_tip = 59.3074 °C**
q = √(hPkA)·θ_b·[sinh mL + (h/mk) cosh mL] / [cosh mL + (h/mk) sinh mL] → **q = 2.21728 W**

| Item | Theory | ANSYS result | Absolute diff. | Rel. error (°C) | Rel. error (K) | Rel. error (rise above ambient θ) |
|---|---|---|---|---|---|---|
| Fin root temperature | 60 °C | 60.0000 °C | 0 K | 0 % | 0 % | 0 % |
| Fin tip temperature (centre node) | 59.3074 °C | 59.3183 °C | +0.0108 K | 0.018 % | 0.0033 % | 0.032 % |
| Fin tip temperature (face average) | 59.3074 °C | 59.3075 °C | +0.00003 K | 0.00005 % | 0.00001 % | 0.0001 % |
| Fin temperature drop (centre) | 0.6926 K | 0.6817 K | −0.0108 K | — | — | **−1.56 %** of the drop |
| Fin temperature drop (face average) | 0.6926 K | 0.6925 K | −0.00003 K | — | — | −0.004 % of the drop |
| Fin heat rate | 2.2173 W | 2.2172 W | −0.00009 W | −0.004 % | — | — |

Error metrics:
- A relative error on the °C value looks small simply because 60 °C is large, so it is a weak test.
- The **error relative to the rise above ambient (θ = T − 25 °C)** and the **error relative to the root–tip drop** are the more stringent measures. The drop error relative to the centre node, −1.56 %, is the largest difference in this test.

## 8. Error analysis

1. **Why the tip-centre temperature is 0.011 K higher than theory.** 1D theory assumes uniform temperature over each cross-section and spreads the cooling from the narrow side faces (z = 0, w) evenly through the perimeter P. In the 3D model, those side faces cool only the width-wise edges, so heat must also flow in z and a temperature gradient forms across the width (0.044 K at the tip). As a result the centre (z = w/2) is slightly warmer than the cross-section average and the edges are colder. The minimum temperature sits at the tip-face corner for the same reason.
   - The lateral conduction length of this thin plate is √(kt/2h) ≈ 0.105 m, comparable to the half-width (0.05 m). That is why the edge effect reaches the centre.
2. **The cross-section average matches theory to 3×10⁻⁵ K.** 1D fin theory is effectively the energy equation for the cross-section-averaged temperature. The ANSYS face-average temperature and heat rate agree with it to 0.004 % or better, which supports that the units, boundary conditions and result extraction are correct.
3. **Through-thickness direction.** The Biot number is h(t/2)/k = 9×10⁻⁵ ≪ 0.1, and the through-thickness spread at the tip is 0.0015 K. The 1D assumption (uniform temperature through the thickness) holds.
4. **Discretisation error** (about 10⁻⁵ K) is roughly 1/1000 of the theory–3D difference, so the mesh does not explain the difference.
5. **Physical plausibility.** The drop from root to tip is about 0.69 K, small because aluminium's k is high and the fin is short (mL ≈ 0.19, fin efficiency ≈ 98 %). It is consistent with the theoretical estimate. The centreline profile in `images/exp01_centerline_profile.png` follows the theoretical cosh shape.

## 9. Limitations

- This experiment is a **verification**: it checks that ANSYS solves the same mathematical model (conduction + constant-h convection) correctly. It does **not validate** the real physics, because no experimental data were compared.
- Both theory and ANSYS use the same assumed h = 15 W/(m²·K), so the agreement says nothing about whether that h is realistic. Real natural-convection h depends on position, orientation, temperature difference and interference between neighbouring fins.
- Radiation, root contact resistance, housing curvature and the temperature dependence of k are not included.
- Because the fin is nearly isothermal (efficiency ≈ 98 %), the result is not very sensitive to solver or setup errors. A more demanding case (larger mL) would test more strongly.

## 10. Conclusion

- Claude Code ran ANSYS MAPDL 2026 R1 Student in batch mode end to end: geometry, mesh, boundary conditions, steady-state thermal solve, and result extraction.
- The temperature and heat rate converged with second order under mesh refinement. The energy balance between root inflow and convective loss holds to about 10⁻⁹ %.
- The tip-face average temperature (59.3075 °C) and fin heat rate (2.2172 W) agree with 1D theory (59.3074 °C, 2.2173 W) within 0.004 %.
- The tip-centre temperature is 0.011 K higher than theory (1.56 % of the drop). This is explained physically by the width-wise temperature gradient caused by the narrow side faces, a 3D effect.
- The analysis automation pipeline and setup are therefore verified. It can be used as the base for later housing analyses (the reference model and the SCI-paper reproduction).

---

## Appendix A. How to run

```powershell
$py = "$env:USERPROFILE\ansys-work\.venv\Scripts\python.exe"
$e  = "$env:FIN_CAE_ROOT\Experiment_01"   # FIN_CAE_ROOT = repo folder (see docs/02)
& $py "$e\scripts\run_exp01.py"          # runs MAPDL batch for coarse/medium/fine
& $py "$e\scripts\postprocess_exp01.py"  # theory comparison, CSVs, images
```

Actual MAPDL call for each mesh (fine shown):
```
"C:\Program Files\ANSYS Inc\ANSYS Student\v261\ansys\bin\winx64\ANSYS261.exe" -b -smp -np 2 -j exp01_fine
  -dir ...\Experiment_01\run\fine -i ...\run\fine\driver.inp -o ...\logs\exp01_fine.out
```
`driver.inp` sets only the mesh divisions (NDT, NDL, NDW) and then `/INPUT`s the common model `apdl/exp01_fin_thermal.inp`.

## Appendix B. Problems hit during runs and fixes

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | `*** ERROR *** Invalid character in parameter name ... AX(1)` (results were still computed) | `AX/AY/AZ` are DOF labels reserved by MAPDL and cannot be used as array names | Renamed the arrays to `VCX/VCY/VCZ/VTMP` |
| 2 | Warning: "Both solid model and finite element model boundary conditions" | Root temperature was applied to nodes (`D`) while convection was applied to areas (`SFA`) | Applied the root temperature to the area as well (`DA`) |
| 3 | Tip-centre node returned at z = 0.052 m | Width divisions of 25 (odd) left no node at z = w/2, so `NODE()` returned the nearest node | Changed width divisions to 20/40/80 (even) and reran all meshes |
| 4 | After moving the project to a Korean-named folder: `/INPUT ... does not exist` | MAPDL garbles non-ASCII characters inside the `/INPUT` path in driver.inp (the `-dir`, `-i`, `-o` command-line arguments handle the Korean path correctly) | `/INPUT` now uses a relative path (`..\..\apdl\`); all meshes rerun at the new location with identical results |

## Appendix C. File list

| File | Contents |
|---|---|
| `apdl/exp01_fin_thermal.inp` | ANSYS APDL input (model, BCs, solve, result output) |
| `run/<mesh>/driver.inp` | Mesh-division settings for each level |
| `scripts/run_exp01.py` | MAPDL batch run and log checks |
| `scripts/postprocess_exp01.py` | Theory, area integration, energy balance, comparison table, plots |
| `logs/exp01_{coarse,medium,fine}.out` | MAPDL solver logs (including BC listings) |
| `run/<mesh>/summary.txt` | Key values written by ANSYS |
| `run/<mesh>/nodal_temperature.csv` | Coordinates and temperatures of all nodes (ANSYS) |
| `run/<mesh>/exp01_<mesh>.rth` | ANSYS thermal results file |
| `results/exp01_mesh_convergence.csv` | Mesh-convergence table |
| `results/exp01_results_fine.csv` | Final (fine) results and per-face heat loss |
| `results/exp01_theory_vs_ansys.csv` | Theory vs ANSYS comparison table |
| `results/exp01_theory_1D.csv` | 1D theory parameters |
| `results/exp01_centerline_profile.csv` | Centreline temperature (ANSYS, theory) |
| `results/exp01_mesh_bc_record.md` | Mesh and BC setup record |
| `images/exp01_<mesh>_temperature_ansys.png` | ANSYS temperature contours |
| `images/exp01_<mesh>_mesh_ansys.png` | ANSYS mesh images |
| `images/exp01_centerline_profile.png` | Centreline temperature plot |
