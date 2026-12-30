"""Los model van het Quinder 16" wiel met 200/70R16 band: FCStd en STL.

De FCStd komt in de map wheel/ naast dit script, een kopie en de STL's in OUT.

Uitvoeren in FreeCAD 1.1 (F6). Maten staan in agbot_params.py, de vormen in agbot_parts.py.
"""
import os
import shutil
import sys

import FreeCAD as App
import Mesh
import MeshPart

sys.dont_write_bytecode = True
try:
    FOLDER = os.path.dirname(os.path.abspath(__file__))
except NameError:
    FOLDER = r"F:\Agbot\openagbot-CADdesigns\robot Ekko\freecad"
if FOLDER not in sys.path:
    sys.path.insert(0, FOLDER)

import agbot_parts as G

OUT = r"F:\veldrobot\3d print files\Quinder 16 inch wiel"
NAME = "quinder_16inch_wiel"


def mesh_of(shape):
    return MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.3, AngularDeflection=0.3, Relative=False)


def export():
    os.makedirs(OUT, exist_ok=True)
    parts = [
        ("band_200_70R16", G.tire(), (0.07, 0.07, 0.07)),
        ("velg_16inch", G.rim(), (0.14, 0.14, 0.15)),
        ("motorhuis", G.hub_motor(), (0.32, 0.33, 0.35)),
        ("as_M24", G.axle(), (0.78, 0.79, 0.81)),
        ("kabel", G.motor_cable(), (0.05, 0.05, 0.05)),
    ]
    if NAME in App.listDocuments():
        App.closeDocument(NAME)
    doc = App.newDocument(NAME)
    for name, shape, color in parts:
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if obj.ViewObject is not None:
            obj.ViewObject.ShapeColor = color
    doc.recompute()
    path = os.path.join(FOLDER, "wheel", NAME + ".FCStd")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.saveAs(path)
    shutil.copy2(path, os.path.join(OUT, NAME + ".FCStd"))

    shapes = [shape for _, shape, _ in parts]
    whole = shapes[0].fuse(shapes[1:])
    for suffix, shape in (("", whole), ("_zonder_band", shapes[1].fuse(shapes[2:]))):
        mesh = mesh_of(shape)
        mesh.write(os.path.join(OUT, NAME + suffix + ".stl"))
        print(NAME + suffix, "solids", len(shape.Solids), "facets", mesh.CountFacets,
              "waterdicht", mesh.isSolid(), "non-manifold", mesh.hasNonManifolds())
    return doc


doc = export()
