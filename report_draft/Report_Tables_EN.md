# Report tables (English) — T1 to T7 and appendix tables

Numbers only; the team writes the surrounding text.
Fixed conditions: emissivity 0.1, ambient 25 °C, heat load 40 W, still air, pre-stressed modal, both wall ends fixed.
Sources: Fluent (Exp. 03, 04, 08), MAPDL batch (Exp. 05, 07), Workbench Mechanical (Exp. 06, 07).

---

## Table 1. Design conditions and acceptance criteria

| Category | Item | Value | Derivation / note |
|---|---|---|---|
| Geometry | Housing | Al6061-T6, OD 80 mm, ID 72 mm, length 100 mm, horizontal axis | Wall thickness 4 mm |
| Design variables | Fin height H | 10, 20, 30 mm | |
| | Fin thickness t | 1, 2, 3 mm | |
| | Number of fins N | 8, 16, 24 | 27 combinations |
| Thermal | Motor heat loss | 40 W | Inner-surface heat flux 40 W / 0.02262 m² = 1768 W/m² |
| | Ambient | 25 °C, still air | Natural convection only |
| | Surface emissivity | 0.1 | From the Kim et al. validation (0.09–0.18) |
| Vibration | Operation | Max. 6000 rpm, 4 pole pairs | f_e = 4 × 6000 / 60 = 400 Hz |
| | Excitation | 800 Hz | Radial electromagnetic force at 2f_e |
| Criteria | Maximum housing temperature | ≤ 80 °C | |
| | Lowest fin natural frequency | ≥ 1040 Hz | 1.3 × 800 Hz |
| | Mass | Minimum | Among designs passing both criteria |

## Table 2. Material properties

| Material | Property | Value |
|---|---|---|
| Al6061-T6 | Young's modulus E | 68.9 GPa |
| | Poisson's ratio ν | 0.33 |
| | Density ρ | 2700 kg/m³ |
| | Thermal expansion coefficient α | 23.6 × 10⁻⁶ K⁻¹ |
| | Thermal conductivity k | 167 W/(m·K) |
| | Yield strength | ≈ 276 MPa (room temperature) |
| Air | Thermal conductivity k | 0.026 W/(m·K) |
| | Kinematic viscosity ν | 1.6 × 10⁻⁵ m²/s |
| | Thermal diffusivity α | 2.23 × 10⁻⁵ m²/s |
| | Thermal expansion coefficient β | 0.0033 K⁻¹ |
| | Density ρ | 1.165 kg/m³ |

## Table 3. Analysis models and mesh convergence

| Analysis | Environment | Symmetry | Element | Size | Loads and boundary conditions | Mesh convergence |
|---|---|---|---|---|---|---|
| Thermal | Fluent | 1/4 (x = 0, z = 0) | Linear hexahedral | 0.66–0.75 M cells | 1768 W/m² on inner surface; adiabatic end caps; pressure outlet at r = 0.45 m, 25 °C; laminar, Boussinesq; ε = 0.1 | 0.32 M ↔ 0.71 M cells: temperature rise 1.1 % (≈ 1 K) |
| Static structural | MAPDL batch (check: Workbench 360°) | 1/24 cyclic | SOLID186 quadratic hexahedral | 16,372 nodes (Workbench 360°: 125,904) | Uniform 74.86 °C, stress-free 25 °C; wall end faces fixed | 1.25 ↔ 0.625 mm: mid-wall stress 0.3 % (edge corner diverges) |
| Modal | MAPDL batch (check: Workbench 360°) | 1/24 cyclic, harmonic index 0–12 | SOLID186, 2 elements through fin thickness | 16–20 k nodes | Wall end faces fixed, fin end faces free, pre-stressed | 16 k ↔ 53 k nodes: 0.6 % |

> Update the static/modal rows with Workbench cyclic-sector values when Experiment 09 is finished.

## Table 4. FE model validation

| Step | What is checked | Reference | Result |
|---|---|---|---|
| (1) Solver | Single fin conduction (20 × 2 × 100 mm, root 60 °C, h = 15 W/(m²·K)) | 1D fin theory | Heat rate 2.21728 vs 2.217192 W (−0.004 %); tip temperature 59.3074 vs 59.3075 °C |
| | | MAPDL vs Workbench (same mesh) | 1.5 × 10⁻⁶ K |
| (2) Physics | Natural-convection CFD, finned horizontal cylinder | Kim et al. (2013), 15 cases | Optimum N = 36 reproduced at all three ΔT; heat rate 9–33 % lower |
| | 2D section model | Same experiment (N = 18, ΔT = 32.4 K) | 2D −75 %, 3D −14 % → 3D required |
| (3) Symmetry | Cyclic symmetry | 360° model, same mesh (H10·t2·N8) | Lowest 20 modes: 0.0 % |
| | | Workbench 360° (H30·t2·N24) | 30 modes: 0.17–0.24 % |
| (Static) | Thermal-stress set-up | Unfinned tube theory σ = −EαΔT | −81.074 MPa, 0.000 % |

Kim et al. (2013) comparison at ΔT ≈ 32 K

| N | 9 | 12 | 18 | 36 | 72 |
|---|---|---|---|---|---|
| Experiment R_th [K/W] | 6.08 ± 0.1 | 5.05 ± 0.1 | 4.33 ± 0.07 | **3.43 ± 0.08** | 4.21 ± 0.09 |
| CFD R_th [K/W] | 6.76 | 5.99 | 5.06 | **3.86** | 5.32 |
| Heat-rate difference | −10.2 % | −15.7 % | −14.4 % | −11.1 % | −20.7 % |

## Table 5. Candidate designs (H = 30 mm, N = 24)

| Design | Max. temperature [°C] | Lowest fin natural frequency [Hz] | Mass [g] | Result |
|---|---|---|---|---|
| H30·t1·N24 | 74.88 | 938 | 452 | Fails frequency (< 1040 Hz) |
| **H30·t2·N24** | **74.86** | **1775** | **647** | **Selected** |
| H30·t3·N24 | 75.45 | 2475 | 841 | Passes, 194 g heavier |

## Table 6. Lowest fin natural frequency [Hz], pre-stressed (MAPDL cyclic symmetry)

| H [mm] | N | t = 1 mm | t = 2 mm | t = 3 mm |
|---|---|---|---|---|
| 10 | 8 | 7983* | 12030* | 16464* |
| 10 | 16 | 7917* | 11189* | 15018* |
| 10 | 24 | 7827* | 11827* | 14251* |
| 20 | 8 | 2088 | 3804 | 4937 |
| 20 | 16 | 2089 | 3841 | 5094 |
| 20 | 24 | 2087 | 3829 | 5051 |
| 30 | 8 | **937** | 1763 | 2406 |
| 30 | 16 | **938** | 1776 | 2462 |
| 30 | 24 | **938** | **1775** | 2475 |

\* For H = 10 mm a housing (shell) mode appears first, at 6940–7110 Hz; all far from 800 Hz.
Bold t = 1 mm values are below 1040 Hz. Pre-stress changes fin frequencies by −0.3 % to +0.2 %.

## Table 7. Final assessment

| Criterion | Baseline H20·t2·N16 | Selected H30·t2·N24 |
|---|---|---|
| Max. temperature ≤ 80 °C | 99.6 °C ✗ | 74.9 °C ✓ |
| Lowest fin natural frequency ≥ 1040 Hz | 3841 Hz ✓ | 1775 Hz ✓ |
| Mass | 431 g | 647 g (+216 g) |
| Representative thermal stress (static) | — | 95.7 MPa, safety factor ≈ 2.9 |
| Mean h (reference) | 6.0 W/(m²·K) (assumed 15) | — |

---

## Appendix tables

### A. Maximum housing temperature of the 13 Fluent designs (ε = 0.1)

| Design | Mass [g] | Max. temperature [°C] |
|---|---|---|
| H10·t2·N8 | 301 | 152.3 |
| H10·t2·N16 | 344 | 135.8 |
| H10·t2·N24 | 388 | 129.3 |
| H20·t2·N8 | 344 | 120.2 |
| H20·t2·N16 (baseline) | 431 | 99.6 |
| H20·t2·N24 | 517 | 92.9 |
| H30·t2·N8 | 388 | 103.2 |
| H30·t2·N16 | 517 | 82.9 |
| H30·t2·N24 (selected) | 647 | 74.9 |
| H20·t1·N16 | 344 | 99.7 |
| H20·t3·N16 | 517 | 100.6 |
| H30·t1·N24 | 452 | 74.9 |
| H30·t3·N24 | 841 | 75.5 |

### B. Hand calculation vs analysis

Temperature, t = 2 mm (hand: T = 25 + 40 / (15 A), A = πDL + N·2HL, fin efficiency 1)

| Design | Hand calc. [°C] | CFD [°C] |
|---|---|---|
| H10·N8 | 89.8 | 152.3 |
| H10·N16 | 71.7 | 135.8 |
| H10·N24 | 61.5 | 129.3 |
| H20·N8 | 71.7 | 120.2 |
| H20·N16 | 54.9 | 99.6 |
| H20·N24 | 47.0 | 92.9 |
| H30·N8 | 61.5 | 103.2 |
| H30·N16 | 47.0 | 82.9 |
| H30·N24 | 40.8 | 74.9 |

Fin frequency (hand: f = 816 t / H², SI; ANSYS without pre-stress)

| Fin | Hand calc. [Hz] | ANSYS [Hz] | Difference |
|---|---|---|---|
| H30·t1 | 907 | 936 | +3.3 % |
| H30·t2 | 1813 | 1774 | −2.2 % |
| H30·t3 | 2720 | 2474 | −9.0 % |
| H20·t1 | 2040 | 2088 | +2.4 % |
| H20·t2 | 4080 | 3841 | −5.9 % |
| H20·t3 | 6120 | 5094 | −16.8 % |
| H10·t2 | 16320 | 11213 | −31.3 % |

### C. MAPDL vs Workbench cross-check (H30·t2·N24)

| Quantity | MAPDL (1/24 cyclic, 1.25 mm) | Workbench (360°, ≈ 2 mm) | Difference |
|---|---|---|---|
| 1st fin mode, no pre-stress | 1773.7 Hz | 1777.3 Hz | +0.20 % |
| 1st fin mode, pre-stressed | 1775.0 Hz | 1778.6 Hz | +0.20 % |
| Mid-wall von Mises stress | 95.7 MPa | 95.3 MPa | −0.4 % |
| Inner-surface radial displacement (mid-length) | 65.56 μm | 65.53 μm | −0.05 % |
| Fin-tip axial displacement | 77.65 μm | 77.74 μm | +0.1 % |
| Mass | 646.7 g | 646.7 g | 0 |
| Edge-corner peak stress (singularity) | 343 MPa (375 MPa finer) | 273 MPa | mesh-dependent, not used |
