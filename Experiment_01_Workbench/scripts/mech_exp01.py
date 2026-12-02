# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script for Experiment 01 in Workbench.
# Sent from the Workbench journal via model.SendCommand; the journal prepends
#   OUTDIR = u"<results folder>"
# Steps: material -> mesh (8 x 40 x 80 linear hex, same as MAPDL fine) ->
#        root 60 C, convection 15 W/m2K / 25 C on other 5 faces -> solve -> export.
import json
import traceback

LOG = []


def log(msg):
    LOG.append(msg)
    f = open(OUTDIR + u"\\mech_log.txt", "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def qval(q):
    return {"value": q.Value, "unit": q.Unit}


def probe_heat(p):
    for name in ("Heat", "HeatValue", "Reaction"):
        if hasattr(p, name):
            return name, qval(getattr(p, name))
    return None, [a for a in dir(p) if not a.startswith("_")]


try:
    model = ExtAPI.DataModel.Project.Model
    analysis = model.Analyses[0]
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "Al6061_k167"
    geo = body.GetGeoBody()
    log("body: %s, faces %d, edges %d" % (body.Name, geo.Faces.Count, geo.Edges.Count))

    # ---- faces by centroid x: min -> root, others (tip, 2 large, 2 side) -> convection
    faces = sorted(geo.Faces, key=lambda f: f.Centroid[0])
    root = faces[0]
    conv_faces = faces[1:]
    tip = faces[-1]
    log("root face id %d centroid %s" % (root.Id, list(root.Centroid)))
    log("tip face id %d centroid %s" % (tip.Id, list(tip.Centroid)))

    # ---- edges by length: 4 shortest = thickness, 4 middle = length, 4 longest = width
    edges = sorted(geo.Edges, key=lambda e: e.Length)
    groups = [(edges[0:4], 8, "thickness"), (edges[4:8], 40, "length"), (edges[8:12], 80, "width")]

    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Linear
    method = mesh.AddAutomaticMethod()
    method.Location = sel([body.GetGeoBody().Id])
    method.Method = MethodType.MultiZone
    for grp, ndiv, name in groups:
        sz = mesh.AddSizing()
        sz.Location = sel([e.Id for e in grp])
        sz.Type = SizingType.NumberOfDivisions
        sz.NumberOfDivisions = ndiv
        sz.Behavior = SizingBehavior.Hard
        sz.Name = "Edge divisions - %s (%d)" % (name, ndiv)
        log("edge sizing %s: %d divisions, lengths %s" % (name, ndiv, [e.Length for e in grp]))
    mesh.GenerateMesh()
    log("mesh: nodes %d, elements %d" % (mesh.Nodes, mesh.Elements))

    # ---- boundary conditions
    bc_T = analysis.AddTemperature()
    bc_T.Location = sel([root.Id])
    bc_T.Magnitude.Output.DiscreteValues = [Quantity("60 [C]")]
    bc_T.Name = "Root temperature 60 C"
    bc_c = analysis.AddConvection()
    bc_c.Location = sel([f.Id for f in conv_faces])
    bc_c.FilmCoefficient.Output.DiscreteValues = [Quantity("15 [W m^-1 m^-1 C^-1]")]
    bc_c.AmbientTemperature.Output.DiscreteValues = [Quantity("25 [C]")]
    bc_c.Name = "Natural convection h=15, 25 C (5 faces)"
    log("BCs applied: temperature on 1 face, convection on %d faces" % len(conv_faces))

    # ---- results
    sol = analysis.Solution
    t_all = sol.AddTemperature()
    t_all.Name = "Temperature - body"
    t_tip = sol.AddTemperature()
    t_tip.Location = sel([tip.Id])
    t_tip.Name = "Temperature - tip face"
    t_root = sol.AddTemperature()
    t_root.Location = sel([root.Id])
    t_root.Name = "Temperature - root face"
    rp_T = sol.AddReactionProbe()
    rp_T.BoundaryConditionSelection = bc_T
    rp_T.Name = "Reaction - root temperature"
    rp_c = sol.AddReactionProbe()
    rp_c.BoundaryConditionSelection = bc_c
    rp_c.Name = "Reaction - convection"

    log("solving ...")
    analysis.Solve(True)
    log("solve status: %s" % sol.Status)

    out = {
        "mesh_nodes": mesh.Nodes, "mesh_elements": mesh.Elements,
        "T_max": qval(t_all.Maximum), "T_min": qval(t_all.Minimum),
        "T_tip_face_max": qval(t_tip.Maximum), "T_tip_face_min": qval(t_tip.Minimum),
        "T_tip_face_average": qval(t_tip.Average),
        "T_root_face_average": qval(t_root.Average),
        "reaction_root_T": probe_heat(rp_T), "reaction_convection": probe_heat(rp_c),
        "solver_working_dir": analysis.WorkingDir,
        "root_face_id": root.Id, "tip_face_id": tip.Id,
    }
    f = open(OUTDIR + u"\\mechanical_results.json", "w")
    f.write(json.dumps(out, indent=2))
    f.close()

    # ---- images
    cam = ExtAPI.Graphics.Camera
    cam.SetSpecificViewOrientation(ViewOrientationType.Iso)
    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = False    # required for a custom resolution
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Width = 1600
    st.Height = 1000
    st.Capture = GraphicsCaptureType.ImageAndLegend
    mesh.Activate()
    cam.SetFit()
    ExtAPI.Graphics.ExportImage(OUTDIR + u"\\wb_mesh.png", GraphicsImageExportFormat.PNG, st)
    t_all.Activate()
    cam.SetFit()
    ExtAPI.Graphics.ExportImage(OUTDIR + u"\\wb_temperature.png", GraphicsImageExportFormat.PNG, st)
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
