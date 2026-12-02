# Python Script, API Version = V261
# -*- coding: utf-8 -*-
# SpaceClaim: single rectangular fin, 20 (x, length) x 2 (y, thickness) x 100 (z, width) mm.
# Root face at x = 0, same coordinate layout as the MAPDL model in Experiment_01.
import System
# repo root: FIN_CAE_ROOT, or <Desktop>\fin-housing-cae
ROOT = System.Environment.GetEnvironmentVariable("FIN_CAE_ROOT") or System.IO.Path.Combine(
    System.Environment.GetFolderPath(System.Environment.SpecialFolder.Desktop), u"fin-housing-cae")
OUT = ROOT + u"\\Experiment_01_Workbench\\geometry\\fin_20x2x100.scdoc"

ClearAll()
BlockBody.Create(Point.Create(MM(0), MM(0), MM(0)),
                 Point.Create(MM(20), MM(2), MM(100)),
                 ExtrudeType.ForceAdd)
DocumentSave.Execute(OUT, ExportOptions.Create())
# neutral STEP copy (Mechanical crashed importing .scdocx on this PC; see report)
DocumentSave.Execute(OUT.replace(u".scdoc", u".stp"), ExportOptions.Create())
