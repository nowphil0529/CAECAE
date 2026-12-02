# -*- coding: utf-8 -*-
# Ansys Mechanical script for Experiment 09, images only (the project is already solved by mech_exp09.py).
# Sent from wb_images_exp09.wbjn; the journal prepends  IMGDIR = u"..."  LOGF = u"..."
# - lowest mode expanded to all 24 sectors (Solution.NumberofSectors = 24)
# - cyclic region seen from the high side (iso) and from the low side
# - leaves the tree on the expanded mode so the journal's caller can capture the whole window
import traceback

LOG = []


def log(msg):
    LOG.append(msg)
    f = open(LOGF, "w")
    f.write(u"\n".join(LOG).encode("utf-8"))
    f.close()


def st():
    s = Ansys.Mechanical.Graphics.GraphicsImageExportSettings()
    s.CurrentGraphicsDisplay = False
    s.Resolution = GraphicsResolutionType.EnhancedResolution
    s.Width = 1600
    s.Height = 1000
    s.Capture = GraphicsCaptureType.ImageAndLegend
    return s


def save(name):
    ExtAPI.Graphics.ExportImage(IMGDIR + u"\\" + name, GraphicsImageExportFormat.PNG, st())
    log("image %s" % name)


try:
    model = ExtAPI.DataModel.Project.Model
    sol = model.Analyses[0].Solution
    cyc = model.GetChildren(DataModelObjectCategory.CyclicRegion, True)[0]
    tdef = [r for r in sol.Children if r.Name == "Total Deformation - lowest mode"][0]

    # cyclic region: the high face (+7.5 deg) faces +y, the low face (-7.5 deg) faces -y, so one opaque view
    # cannot show both. Two half-width views (from +y and from -y) are joined by join_cyclic.ps1.
    half = st()
    half.Width = 800
    cyc.Activate()
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Top)
    ExtAPI.Graphics.Camera.Rotate(-35, CameraAxisType.ScreenX)
    ExtAPI.Graphics.Camera.Rotate(30, CameraAxisType.ScreenY)
    ExtAPI.Graphics.Camera.SetFit()
    ExtAPI.Graphics.ExportImage(IMGDIR + u"\\_cyc_high.png", GraphicsImageExportFormat.PNG, half)
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Bottom)
    ExtAPI.Graphics.Camera.Rotate(35, CameraAxisType.ScreenX)
    ExtAPI.Graphics.Camera.Rotate(30, CameraAxisType.ScreenY)
    ExtAPI.Graphics.Camera.SetFit()
    ExtAPI.Graphics.ExportImage(IMGDIR + u"\\_cyc_low.png", GraphicsImageExportFormat.PNG, half)
    log("cyclic region half views exported")

    # lowest mode on all 24 sectors
    sol.NumberofSectors = 24
    sol.CyclicSectorDisplayRangeBegin = 1
    log("Solution.NumberofSectors = %s" % sol.NumberofSectors)
    sol.EvaluateAllResults()
    tdef.Activate()
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
    ExtAPI.Graphics.Camera.SetFit()
    save(u"wb_sector_mode_lowest.png")
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Front)
    ExtAPI.Graphics.Camera.SetFit()
    save(u"wb_sector_mode_lowest_front.png")
    # leave the cyclic region selected (tree shows Symmetry / Mesh / Modal; details show low/high scoping)
    cyc.Activate()
    ExtAPI.Graphics.Camera.SetSpecificViewOrientation(ViewOrientationType.Iso)
    ExtAPI.Graphics.Camera.SetFit()
    log("DONE")
except Exception:
    log("FAILED\n" + traceback.format_exc())
