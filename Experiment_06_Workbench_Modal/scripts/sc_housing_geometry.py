# Python Script, API Version = V261
# -*- coding: utf-8 -*-
# SpaceClaim: full 360 deg finned housing H30 / t2 / N24, same geometry as the MAPDL model of Experiment 05
# (tube RIN 36 / ROUT 40 mm, length 100 mm along z; each fin a rectangle from the wall mid-radius to ROUT + H,
# united with the tube). The fin-root arcs (r = ROUT) are imprinted on both end faces so that Mechanical can
# fix the wall ends without fixing the fin ends (same boundary condition as Experiment 05).
import math
import traceback
import System
from System.Collections.Generic import List

# repo root: FIN_CAE_ROOT, or <Desktop>\fin-housing-cae
ROOT = System.Environment.GetEnvironmentVariable("FIN_CAE_ROOT") or System.IO.Path.Combine(
    System.Environment.GetFolderPath(System.Environment.SpecialFolder.Desktop), u"fin-housing-cae")
BASE = ROOT + u"\\Experiment_06_Workbench_Modal"
OUT = BASE + u"\\geometry\\housing_H30_t2_N24.scdoc"
LOG = BASE + u"\\logs\\sc_geometry_log.txt"

RIN, ROUT, L = 0.036, 0.040, 0.100
HF, TF, NF = 0.030, 0.002, 24


def log(msg):
    System.IO.File.AppendAllText(LOG, msg + u"\r\n", System.Text.Encoding.UTF8)


def build():
    ClearAll()
    plane = Plane.PlaneXY
    body = Body.ExtrudeProfile(CircleProfile(plane, ROUT, PointUV.Create(0, 0), 0), L)
    body.Subtract(List[Body]([Body.ExtrudeProfile(CircleProfile(plane, RIN, PointUV.Create(0, 0), 0), L)]))
    log(u"tube ok")
    r0 = (RIN + ROUT) / 2
    w = ROUT + HF - r0
    rc = r0 + w / 2
    fins = []
    for i in range(NF):
        th = 2 * math.pi * i / NF
        fins.append(Body.ExtrudeProfile(
            RectangleProfile(plane, w, TF, PointUV.Create(rc * math.cos(th), rc * math.sin(th)), th), L))
    body.Unite(List[Body](fins))
    log(u"fins united, faces %d" % body.Faces.Count)

    # fin-root arcs on the two end faces
    d = math.asin(TF / 2 / ROUT)
    for z in (0.0, L):
        circ = Circle.Create(Frame.Create(Point.Create(0, 0, z), Direction.DirX, Direction.DirY), ROUT)
        arcs = [CurveSegment.Create(circ, Interval.Create(2 * math.pi * i / NF - d, 2 * math.pi * i / NF + d))
                for i in range(NF)]
        end = [f for f in body.Faces if isinstance(f.Geometry, Plane)
               and abs(f.Geometry.Frame.Origin.Z - z) < 1e-9 and abs(abs(f.Geometry.Frame.DirZ.Z) - 1) < 1e-9]
        log(u"end faces at z=%g: %d" % (z, len(end)))
        end[0].ImprintCurves(List[ITrimmedCurve](arcs))

    DesignBody.Create(GetRootPart(), "Housing", body)
    log(u"faces %d, edges %d, volume %.6e m3" % (body.Faces.Count, body.Edges.Count, body.Volume))
    DocumentSave.Execute(OUT, ExportOptions.Create())
    DocumentSave.Execute(OUT.replace(u".scdoc", u".stp"), ExportOptions.Create())
    log(u"saved")


try:
    log(u"start %s" % System.DateTime.Now)
    build()
except:
    log(u"FAILED\r\n" + traceback.format_exc())
