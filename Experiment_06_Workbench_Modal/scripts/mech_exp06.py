# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script for Experiment 06 (modal, H30 / t2 / N24, full 360 deg).
# Sent from the Workbench journal via model.SendCommand; the journal prepends
#   OUTDIR = u"<results folder>"
# Steps: material -> quadratic MultiZone hex mesh (about 2 mm in the cross-section, 20 divisions along z,
#        2 across the fin thickness; close to the Experiment 05 sector mesh) -> fixed support on the two
#        wall end faces only (fin end faces free) -> 30 modes -> export.
import json
import traceback

LOG = []
NMODES = 30


def log(msg):
    LOG.append(msg)
    f = open(OUTDIR + u"\\mech_log.txt", "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def export(obj, name, st):
    obj.Activate()
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
    ExtAPI.Graphics.Camera.SetFit()
    ExtAPI.Graphics.ExportImage(OUTDIR + u"\\" + name, GraphicsImageExportFormat.PNG, st)


try:
    model = ExtAPI.DataModel.Project.Model
    analysis = model.Analyses[0]
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    body.Material = "Al6061_T6"
    geo = body.GetGeoBody()
    log("body: %s, faces %d, edges %d, volume %s (geometry units: mm)" % (body.Name, geo.Faces.Count, geo.Edges.Count,
                                                                          geo.Volume))
    log("body volume %s, mass %s" % (body.Volume, body.Mass))

    # ---- end faces: planar faces at z = 0 and z = L; the largest at each end is the wall (fins imprinted off)
    zmax = max(f.Centroid[2] for f in geo.Faces)
    walls = []
    for z in (0.0, zmax):
        ends = [f for f in geo.Faces if abs(f.Centroid[2] - z) < 1e-6 and f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane]
        ends.sort(key=lambda f: -f.Area)
        walls.append(ends[0])
        log("z=%g: %d planar faces, wall area %.4e m2, next %.4e m2" % (z, len(ends), ends[0].Area, ends[1].Area))

    # ---- mesh
    mesh = model.Mesh
    mesh.ElementOrder = ElementOrder.Quadratic
    method = mesh.AddAutomaticMethod()
    method.Location = sel([geo.Id])
    method.Method = MethodType.MultiZone
    sz = mesh.AddSizing()
    sz.Location = sel([geo.Id])
    sz.ElementSize = Quantity("2 [mm]")
    sz.Name = "Body sizing 2 mm"
    edges = [e for e in geo.Edges if e.CurveType == GeoCurveTypeEnum.GeoCurveLine]
    for lo, hi, ndiv, name in ((99.9, 100.1, 20, "along z"), (1.99, 2.01, 2, "fin thickness")):   # mm
        grp = [e.Id for e in edges if lo < e.Length < hi]
        s = mesh.AddSizing()
        s.Location = sel(grp)
        s.Type = SizingType.NumberOfDivisions
        s.NumberOfDivisions = ndiv
        s.Behavior = SizingBehavior.Hard
        s.Name = "Edge divisions - %s (%d)" % (name, ndiv)
        log("edge sizing %s: %d edges, %d divisions" % (name, len(grp), ndiv))
    mesh.GenerateMesh()
    log("mesh: nodes %d, elements %d" % (mesh.Nodes, mesh.Elements))

    # ---- boundary condition and settings
    fix = analysis.AddFixedSupport()
    fix.Location = sel([f.Id for f in walls])
    fix.Name = "Fixed - wall end faces (fin ends free)"
    analysis.AnalysisSettings.MaximumModesToFind = NMODES

    sol = analysis.Solution
    defs = []
    for m in (1, 2, 25):
        d = sol.AddTotalDeformation()
        d.Mode = m
        d.Name = "Total Deformation - mode %d" % m
        defs.append(d)

    log("solving ...")
    analysis.Solve(True)
    log("solve status: %s" % sol.Status)
    sol.EvaluateAllResults()
    log("after EvaluateAllResults: %s" % sol.Status)
    for msg in ExtAPI.Application.Messages:
        log("message [%s]: %s" % (msg.Severity, msg.DisplayString))

    out = {"mesh_nodes": int(mesh.Nodes), "mesh_elements": int(mesh.Elements),
           "solver_working_dir": analysis.WorkingDir,
           "modes": [{"mode": int(d.Mode), "freq_Hz": d.ReportedFrequency.Value} for d in defs]}
    f = open(OUTDIR + u"\\mechanical_results.json", "w")
    f.write(json.dumps(out, indent=2))
    f.close()
    log("results json written")

    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = False    # required for a custom resolution
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Width = 1600
    st.Height = 1000
    st.Capture = GraphicsCaptureType.ImageAndLegend
    export(mesh, u"wb_mesh.png", st)
    export(fix, u"wb_fixed_support.png", st)
    for d in defs:
        export(d, u"wb_mode_%d.png" % d.Mode, st)
    defs[0].Activate()
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
