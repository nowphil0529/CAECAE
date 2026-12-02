# -*- coding: utf-8 -*-
# Ansys Mechanical (2026 R1) script for Experiment 07 (thermal stress + pre-stressed modal, H30 / t2 / N24).
# Sent from the Workbench journal via model.SendCommand; the journal prepends
#   OUTDIR = u"<results folder>"
# The mesh, material and modal set-up come from Experiment 06. This script sets up the new Static
# Structural analysis: uniform 74.86 C (stress free at 25 C), wall end faces fixed (same as the modal,
# = MAPDL case A), solves it, then re-solves the modal with this pre-stress, and exports values and images.
import json
import traceback

LOG = []
T_OP = "74.86 [C]"


def log(msg):
    LOG.append(msg)
    f = open(OUTDIR + u"\\mech_log.txt", "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def sel(ids):
    s = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
    s.Ids = ids
    return s


def qv(q):
    return {"value": q.Value, "unit": q.Unit}


def probe_values(p):
    out = {}
    for name in ("XAxisDeformation", "YAxisDeformation", "ZAxisDeformation", "TotalDeformation",
                 "XAxisDeformationValue", "Maximum"):
        if hasattr(p, name):
            try:
                out[name] = qv(getattr(p, name))
            except Exception:
                pass
    return out


def export(obj, name, st, view=ViewOrientationType.Iso):
    obj.Activate()
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(view)
    ExtAPI.Graphics.Camera.SetFit()
    ExtAPI.Graphics.ExportImage(OUTDIR + u"\\" + name, GraphicsImageExportFormat.PNG, st)


try:
    model = ExtAPI.DataModel.Project.Model
    static = [a for a in model.Analyses if a.AnalysisType == AnalysisType.Static][0]
    modal = [a for a in model.Analyses if a.AnalysisType == AnalysisType.Modal][0]
    body = model.Geometry.GetChildren(DataModelObjectCategory.Body, True)[0]
    geo = body.GetGeoBody()
    log("analyses: static '%s', modal '%s'; mesh nodes %d" % (static.Name, modal.Name, model.Mesh.Nodes))

    # pre-stressed modal takes its supports from the static analysis: remove the Experiment 06 modal support
    for c in list(modal.Children):
        if c.DataModelObjectCategory == DataModelObjectCategory.FixedSupport:
            log("removing modal support '%s' (supports now come from the static analysis)" % c.Name)
            c.Delete()
    # the distributed solve restarts the modal without updating the result files (Mechanical warning)
    try:
        cfg = ExtAPI.Application.SolveConfigurations["My Computer"]
        cfg.SolveProcessSettings.DistributeSolution = False
        log("distributed solve off")
    except Exception as ex:
        log("could not switch off distributed solve: %s" % ex)

    static.EnvironmentTemperature = Quantity("25 [C]")
    log("environment (reference) temperature: %s" % static.EnvironmentTemperature)

    zmax = max(f.Centroid[2] for f in geo.Faces)
    walls = []
    for z in (0.0, zmax):
        ends = [f for f in geo.Faces if abs(f.Centroid[2] - z) < 1e-6 and f.SurfaceType == GeoSurfaceTypeEnum.GeoSurfacePlane]
        ends.sort(key=lambda f: -f.Area)
        walls.append(ends[0])
    fix = static.AddFixedSupport()
    fix.Location = sel([f.Id for f in walls])
    fix.Name = "Fixed - wall end faces (fin ends free)"
    tc = static.AddThermalCondition()
    tc.Location = sel([geo.Id])
    tc.Magnitude.Output.DiscreteValues = [Quantity(T_OP)]
    tc.Name = "Operating temperature 74.86 C (Exp 04)"
    log("static BCs: fixed %d faces, thermal condition %s" % (len(walls), T_OP))

    # point at the bore, mid-length, under the fin at 0 deg: x = radial direction there
    cs = model.CoordinateSystems.AddCoordinateSystem()
    cs.Name = "Probe point bore r36 z50"
    cs.OriginX = Quantity("36 [mm]")
    cs.OriginY = Quantity("0 [mm]")
    cs.OriginZ = Quantity("50 [mm]")

    sol = static.Solution
    seqv = sol.AddEquivalentStress()
    seqv.Name = "Equivalent stress"
    td = sol.AddTotalDeformation()
    td.Name = "Total deformation"
    sz = sol.AddNormalStress()
    sz.NormalOrientation = NormalOrientationType.ZAxis
    sz.Name = "Axial stress (Z)"
    dz = sol.AddDirectionalDeformation()
    dz.NormalOrientation = NormalOrientationType.ZAxis
    dz.Name = "Axial deformation (Z)"
    pr = sol.AddDeformationProbe()
    pr.LocationMethod = LocationDefinitionMethod.CoordinateSystem
    pr.CoordinateSystemSelection = cs
    pr.Name = "Deformation probe - bore mid-length"

    log("solving static ...")
    static.Solve(True)
    sol.EvaluateAllResults()
    log("static status: %s" % sol.Status)
    log("modal pre-stress environment: %s" % modal.Children[0].Name)
    log("solving pre-stressed modal ...")
    modal.Solve(True)
    modal.Solution.EvaluateAllResults()
    log("modal status: %s" % modal.Solution.Status)
    for msg in ExtAPI.Application.Messages:
        log("message [%s]: %s" % (msg.Severity, msg.DisplayString))

    modes = [c for c in modal.Solution.Children if hasattr(c, "ReportedFrequency")]
    out = {"mesh_nodes": int(model.Mesh.Nodes),
           "static": {"seqv_max": qv(seqv.Maximum), "usum_max": qv(td.Maximum),
                      "sz_min": qv(sz.Minimum), "sz_max": qv(sz.Maximum),
                      "uz_min": qv(dz.Minimum), "uz_max": qv(dz.Maximum),
                      "probe_bore_mid": probe_values(pr)},
           "static_dir": static.WorkingDir, "modal_dir": modal.WorkingDir,
           "modal_prestressed": [{"name": c.Name, "mode": int(c.Mode), "freq_Hz": c.ReportedFrequency.Value}
                                 for c in modes]}
    f = open(OUTDIR + u"\\mechanical_results.json", "w")
    f.write(json.dumps(out, indent=2))
    f.close()
    log("results json written")

    st = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    st.CurrentGraphicsDisplay = False
    st.Resolution = GraphicsResolutionType.EnhancedResolution
    st.Width = 1600
    st.Height = 1000
    st.Capture = GraphicsCaptureType.ImageAndLegend
    export(tc, u"wb_thermal_condition.png", st)
    export(fix, u"wb_fixed_support.png", st)
    export(seqv, u"wb_equivalent_stress.png", st)
    export(td, u"wb_total_deformation.png", st)
    export(sz, u"wb_axial_stress.png", st)
    export(dz, u"wb_axial_deformation.png", st)
    if modes:
        export(modes[0], u"wb_prestressed_mode_1.png", st)
    seqv.Activate()
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
