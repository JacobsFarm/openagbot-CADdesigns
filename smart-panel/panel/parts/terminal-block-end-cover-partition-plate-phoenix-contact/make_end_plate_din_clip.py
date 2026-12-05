# Eindplaat (Phoenix Contact 3209510, 3 mm) met de DIN-rail aansluiting van de DIN rail clip.
#
# Neemt het platte plaatprofiel van PHOENIX_3209510_3mm.stp, haalt de eigen railhaken en de veersleuf eraf
# en zet daar het onderste deel (veerarm, haak en voetjes) van ../Din rail clip/dins_clip_m4_insert.step
# onder, zodat de plaat even hoog boven de rail blijft als het origineel.
#
# Assenstelsel van het resultaat (= printorientatie, plaat plat op het bed):
#   x langs de rail-breedte, rail-hart op x = 0
#   y omhoog van de rail af, bovenkant railflens op y = 0
#   z = dikte, 0 .. THICKNESS
#
# Draaien (vanuit deze map):
#   "C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_end_plate_din_clip.py').read())"

import math
import os
import FreeCAD as App
import Part
import Mesh

THICKNESS = 3.0     # dikte van de plaat en van de clip-aansluiting
PLATE_CUT_Y = 6.7   # plaat onder deze hoogte (boven de railflens) eraf: haken + veersleuf (tot 6.1)
CLIP_TOP_Y = 3.0    # clip boven deze hoogte (clip-coordinaten) is de volle balk die in de plaat opgaat

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
plate_src = os.path.join(here, "PHOENIX_3209510_3mm.stp")
clip_src = os.path.join(here, "..", "Din rail clip", "dins_clip_m4_insert.step")


def flat_face(shape, z):
    faces = [f for f in shape.Faces
             if f.Surface.__class__.__name__ == "Plane"
             and abs(f.BoundBox.ZMin - z) < 1e-6 and abs(f.BoundBox.ZMax - z) < 1e-6]
    return max(faces, key=lambda f: f.Area)


# ---- plaat: profiel op z = -8.15, rail-referentie meten en naar het nieuwe assenstelsel brengen ----
plate = Part.Shape()
plate.read(plate_src)
pf = flat_face(plate, plate.BoundBox.ZMin)

# Onderrand tussen de haken = bovenkant railflens. Het langste rechte stuk onder in het profiel.
lines = [e for e in pf.Edges if e.Curve.__class__.__name__ == "Line"]
bottom = max([e for e in lines if e.BoundBox.YMax < plate.BoundBox.YMin + 12], key=lambda e: e.Length)
p0, p1 = bottom.Vertexes[0].Point, bottom.Vertexes[1].Point
if p0.x > p1.x:
    p0, p1 = p1, p0
angle = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))

pf = pf.copy()
pf.rotate(p0, App.Vector(0, 0, 1), -angle)
pf.translate(App.Vector(0, -p0.y, -pf.BoundBox.ZMin))

# Buitenkanten van de railflenzen = binnenkant van de twee haak-nokken, net onder de flens (y = -0.5).
probe = Part.makeLine(App.Vector(pf.BoundBox.XMin - 1, -0.5, 0), App.Vector(pf.BoundBox.XMax + 1, -0.5, 0))
xs = sorted(v.Point.x for v in pf.section(probe).Vertexes)
# xs: [haak links buiten, haak links binnen (flensrand), haak rechts binnen (flensrand), haak rechts buiten]
rail_w = xs[2] - xs[1]
rail_cx = (xs[1] + xs[2]) / 2
pf.translate(App.Vector(-rail_cx, 0, 0))
print("plaat: gedraaid %.2f graden, railbreedte tussen de haken %.2f mm" % (-angle, rail_w))

plate_body = pf.extrude(App.Vector(0, 0, THICKNESS))
keep = Part.makeBox(200, 200, THICKNESS + 2, App.Vector(-100, PLATE_CUT_Y, -1))
plate_body = plate_body.common(keep)

# ---- clip: profiel op z = 0, flens zit tussen y = -1.95 (bovenkant) en de nok eronder ----
clip = Part.Shape()
clip.read(clip_src)
cf = flat_face(clip, 0.0)
CLIP_FLANGE_TOP = -1.95
cf = cf.copy()
cf.translate(App.Vector(0, -CLIP_FLANGE_TOP, 0))
clip_body = cf.extrude(App.Vector(0, 0, THICKNESS))

# Clip-balk loopt tot y = 8 + 1.95 = 9.95, de plaat begint op PLATE_CUT_Y: overlap 3.25 mm.
assert PLATE_CUT_Y < 8.0 - CLIP_FLANGE_TOP - 1.0

body = plate_body.fuse(clip_body).removeSplitter()
assert body.isValid() and len(body.Solids) == 1, "geen enkel geldig solid"

name = "PHOENIX_3209510_3mm_din_clip"
body.exportStep(os.path.join(here, name + ".step"))
mesh = Mesh.Mesh()
mesh.addFacets(body.tessellate(0.02))
mesh.write(os.path.join(here, name + ".stl"))

bb = body.BoundBox
print("%s: %.1f x %.1f x %.1f mm (x %.1f..%.1f, y %.1f..%.1f), volume %.2f cm3"
      % (name, bb.XLength, bb.YLength, bb.ZLength, bb.XMin, bb.XMax, bb.YMin, bb.YMax, body.Volume / 1000))
