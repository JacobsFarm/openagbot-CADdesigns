# Eindplaat in de vorm van de Phoenix Contact PT 10-TWIN (3208746), 4 mm dik, voor 3D-printen.
#
# Neemt het zijvlak van pxc_3208746_09_04_PT-10-TWIN_3D.stp (het blok is 10.15 mm breed langs de rail, x),
# controleert dat dit vlak het volledige silhouet van het blok is, en extrudeert het THICKNESS mm.
# De railvoeten, de veersleuf en de haak zitten dus precies waar ze bij het klemmenblok zitten.
#
# Assenstelsel van het resultaat (= printorientatie, plaat plat op het bed):
#   x langs de lengte van het blok (88.9 mm), y omhoog van de rail af (49.55 mm), z = dikte 0 .. THICKNESS
#
# Draaien (vanuit deze map):
#   "C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_end_plate_pt10twin.py').read())"

import os
import FreeCAD as App
import Part
import Mesh

THICKNESS = 4.0

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
src = os.path.join(here, "pxc_3208746_09_04_PT-10-TWIN_3D.stp")

block = Part.Shape()
block.read(src)
bb = block.BoundBox


def side_face(x):
    """Doorsnede van het blok op hoogte x langs de rail, als vlak(ken) in het YZ-vlak op x = 0."""
    slab = block.common(Part.makeBox(0.01, 300, 300, App.Vector(x, bb.YMin - 100, bb.ZMin - 100)))
    faces = [f.copy() for f in slab.Faces
             if abs(f.BoundBox.XMin - x) < 1e-6 and abs(f.BoundBox.XMax - x) < 1e-6]
    for f in faces:
        f.translate(App.Vector(-x, 0, 0))
    return faces


# Silhouet = vereniging van doorsneden over de hele breedte.
sil = None
for x in [bb.XMin + 0.02, 0.3, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9.5, bb.XMax - 0.02]:
    for f in side_face(x):
        sil = f if sil is None else sil.fuse(f)
sil = sil.removeSplitter()
assert len(sil.Faces) == 1, "silhouet is niet een enkel vlak"
face = sil.Faces[0]
# Gaten in het silhouet dichtmaken (een eindplaat is dicht).
face = Part.Face(face.OuterWire)

# YZ-vlak -> XY-vlak: blok-y wordt x, blok-z wordt y.
m = App.Matrix(0, 1, 0, 0,
               0, 0, 1, 0,
               1, 0, 0, 0,
               0, 0, 0, 1)
face = face.transformGeometry(m)
face.translate(App.Vector(-face.BoundBox.XMin, -face.BoundBox.YMin, -face.BoundBox.ZMin))

body = face.extrude(App.Vector(0, 0, THICKNESS))
assert body.isValid() and len(body.Solids) == 1, "geen enkel geldig solid"

name = "PHOENIX_3208746_PT10TWIN_eindplaat_4mm"
body.exportStep(os.path.join(here, name + ".step"))
mesh = Mesh.Mesh()
mesh.addFacets(body.tessellate(0.02))
mesh.write(os.path.join(here, name + ".stl"))

b = body.BoundBox
print("%s: %.2f x %.2f x %.2f mm, volume %.2f cm3, gesloten mesh: %s"
      % (name, b.XLength, b.YLength, b.ZLength, body.Volume / 1000, mesh.isSolid()))
