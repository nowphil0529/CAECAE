# Experiment 01: mesh and boundary-condition setup record

Source: `apdl/exp01_fin_thermal.inp`, `scripts/run_exp01.py`. The lines that confirm each item are in `logs/exp01_<mesh>.out` (DALIST / SFALIST output).

## Coordinates and geometry (SI, m)
- x: fin length 0 → 0.020 (root x=0, tip x=0.020)
- y: fin thickness 0 → 0.002
- z: fin width 0 → 0.100
- Volume: `BLOCK,0,0.020,0,0.002,0,0.100` (1 volume, 6 areas)

## Element and material
- `SOLID70` (8-node 3D thermal hexahedron, DOF = TEMP), `MSHAPE,0,3D` + `MSHKEY,1` (mapped hex mesh)
- `MP,KXX,1,167` (isotropic, W/(m·K))

## Mesh levels (refinement ratio 2)
| Mesh | Thickness divisions | Length divisions | Width divisions | Element size (t × L × w, mm) | Nodes | Elements |
|---|---|---|---|---|---|---|
| coarse | 2 | 10 | 20 | 1.0 × 2.0 × 5.0 | 693 | 400 |
| medium | 4 | 20 | 40 | 0.5 × 1.0 × 2.5 | 4,305 | 3,200 |
| fine (final) | 8 | 40 | 80 | 0.25 × 0.5 × 1.25 | 29,889 | 25,600 |

Thickness and width divisions are even, so a node sits exactly at the face centre (y = t/2, z = w/2).

## Boundary conditions (from the fine-mesh log)
| Area | Location | Condition | Value |
|---|---|---|---|
| 5 | Root face x = 0 | `DA,TEMP` fixed temperature | 60 °C (729 nodes) |
| 1, 2, 3, 4, 6 | Tip face, two large faces (y = 0, t), two narrow side faces (z = 0, w) | `SFA,CONV` convection | h = 15 W/(m²·K), T∞ = 25 °C |

- No face has both fixed temperature and convection applied.
- No internal heat generation, no radiation.
- Analysis: `ANTYPE,STATIC` (steady-state thermal), linear.
