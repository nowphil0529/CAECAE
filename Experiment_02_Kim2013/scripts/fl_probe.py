"""Read one mesh, run Fluent's mesh check, and print the settings paths needed for setup."""
import sys

from fl_session import RUN, connect

tag = sys.argv[1] if len(sys.argv) > 1 else "H20_N18"
solver = connect()
s = solver.settings
s.file.read_case(file_name=rf"{RUN}\cases\{tag}\mesh.msh")
s.mesh.check()
print("cell zones fluid:", list(s.setup.cell_zone_conditions.fluid.keys()))
print("cell zones solid:", list(s.setup.cell_zone_conditions.solid.keys()))
bc = s.setup.boundary_conditions
for kind in ("wall", "pressure_outlet", "interior"):
    print(kind, list(getattr(bc, kind).keys()))
oc = s.setup.general.operating_conditions
print("operating_conditions children:", oc.child_names)
for name in oc.child_names:
    obj = getattr(oc, name)
    if hasattr(obj, "child_names"):
        print("  ", name, obj.child_names)
print("materials fluid:", list(s.setup.materials.fluid.keys()), "solid:", list(s.setup.materials.solid.keys()))
air = s.setup.materials.fluid["air"]
print("air children:", air.child_names)
print("density children:", air.density.child_names, "options:", air.density.option.allowed_values())
print("wall thermal children:", bc.wall["base_wall"].thermal.child_names)
print("interface wall names:", [k for k in bc.wall.keys() if "fin_interface" in k])
