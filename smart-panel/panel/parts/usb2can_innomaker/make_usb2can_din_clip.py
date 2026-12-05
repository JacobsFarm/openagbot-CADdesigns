# DIN-rail clip voor de Innomaker USB2CAN klem (usb2can_innomaker_clamp.scad).
#
# De bodem van de klem heeft een ingebouwde plaat (4 mm dik) met 2 bevestigingsgaten (M4, Ø4.5) op
# x = +-mount_dx = +-33 en y = mount_y = -21.5 in de assen van de .scad, dus 66 mm hart-op-hart. Die plaat gaat plat
# op de bovenkant van deze clip, met 2x M4 in heat inserts (Ø4.8) in de clip.
#
# De 66 mm past niet dwars op de rail (clipprofiel is 60 mm), dus de gaten liggen LANGS de rail (z), allebei op
# x = 0. De USB2CAN ligt daarmee met zijn lengte (USB-kant / DB9-kant) dwars op de rail: op het paneel wijst de
# USB-kant naar boven of naar beneden.
#
# Neemt het profiel van ../Din rail clip/dins_clip_m4_insert.step (60 x 16 mm), extrudeert het naar WIDTH mm
# langs de rail en legt er een extra plaat van TOP_EXTRA mm bovenop. Die is nodig omdat op x = 0 onder het dak
# (y = 3..8) de holte tussen de pootjes zit: met alleen het origineel is er 5 mm materiaal, te weinig voor een M4
# insert. De insert-gaten lopen helemaal door (van de bovenkant tot in de open holte tussen de pootjes), zodat een
# langere bout er aan de railkant uit kan steken.
#
# Assen in het resultaat (gelijk aan de andere clips, printorientatie):
#   x = dwars op de rail (60 mm, op het paneel verticaal) = lengte van de USB2CAN
#   y = van de rail af (rail-kant y = -8, bovenkant van de clip y = 8 + TOP_EXTRA)
#   z = langs de rail (0 .. WIDTH)
#
# Draaien (vanuit deze map):
#   "C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_usb2can_din_clip.py').read())"

import os
import FreeCAD as App
import Part
import Mesh

# --- Uit usb2can_innomaker_clamp.scad ---
MOUNT_DX = 33.0     # Bevestigingsgaten in de plaat op x = +-MOUNT_DX (66 mm hart-op-hart)
MOUNT_R = 6.0       # Straal van het oog rond een bevestigingsgat (plaat loopt tot MOUNT_DX + MOUNT_R)

# --- Clip ---
WIDTH = 2 * (MOUNT_DX + MOUNT_R)  # Langs de rail: precies zo breed als de plaat van de klem (78 mm)
TOP_EXTRA = 5.0     # Extra plaat bovenop het clipprofiel (bovenkant van y = 8 naar y = 13)
HOLE_D = 4.8        # M4 heat insert
HOLE_DEPTH = 10.0   # Doorlopend: dak (y = 3..TOP_Y) is TOP_EXTRA + 5 mm dik, de holte eronder is open
TOP_Y = 8.0 + TOP_EXTRA
NAME = "usb2can_din_clip"

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
src = os.path.join(here, "..", "Din rail clip", "dins_clip_m4_insert.step")
shape = Part.Shape()
shape.read(src)

# Profiel = het platte vlak op z = 0 (de clip ligt in printorientatie, profiel in XY)
profile = [f for f in shape.Faces
           if f.Surface.__class__.__name__ == "Plane"
           and abs(f.BoundBox.ZMin) < 1e-6 and abs(f.BoundBox.ZMax) < 1e-6]
assert len(profile) == 1, "profielvlak op z = 0 niet gevonden"
body = profile[0].extrude(App.Vector(0, 0, WIDTH))

# Extra plaat over de hele bovenkant (x = -30..30), iets in het profiel laten overlappen voor een schone fuse
slab = Part.makeBox(60.0, TOP_EXTRA + 0.5, WIDTH, App.Vector(-30.0, 7.5, 0))
body = body.fuse(slab)

hole_z = (WIDTH / 2 - MOUNT_DX, WIDTH / 2 + MOUNT_DX)
for zc in hole_z:
    hole = Part.makeCylinder(HOLE_D / 2, TOP_Y + 9.0,
                             App.Vector(0, TOP_Y + 0.5, zc), App.Vector(0, -1, 0))
    body = body.cut(hole)

body = body.removeSplitter()
assert body.isValid() and len(body.Solids) == 1

body.exportStep(os.path.join(here, NAME + ".step"))
mesh = Mesh.Mesh()
mesh.addFacets(body.tessellate(0.02))
mesh.write(os.path.join(here, NAME + ".stl"))

bb = body.BoundBox
print("%s: %.1f x %.1f x %.1f mm, volume %.2f cm3" % (NAME, bb.XLength, bb.YLength, bb.ZLength, body.Volume / 1000))
print("insert-gaten op x = 0, z = %.1f en %.1f (hart-op-hart %.1f), %.1f mm wand tot de uiteinden"
      % (hole_z[0], hole_z[1], hole_z[1] - hole_z[0], hole_z[0] - HOLE_D / 2))

# ---- Controles ----
# Rondom elk insert-gat (0.5 mm schil, over de hele dikte van het dak) moet massief materiaal zitten, en het gat
# moet echt vrij zijn (doorlopend tot in de open holte, vrij tot onder de clip).
for zc in hole_z:
    shell = Part.makeCylinder(HOLE_D / 2 + 0.5, HOLE_DEPTH, App.Vector(0, TOP_Y - HOLE_DEPTH, zc), App.Vector(0, 1, 0))
    shell = shell.cut(Part.makeCylinder(HOLE_D / 2 + 0.01, HOLE_DEPTH, App.Vector(0, TOP_Y - HOLE_DEPTH, zc), App.Vector(0, 1, 0)))
    bore = Part.makeCylinder(HOLE_D / 2 - 0.01, TOP_Y + 9.0, App.Vector(0, -9.0, zc), App.Vector(0, 1, 0))
    print("gat z %.1f: wand %.0f %% massief, gat %s"
          % (zc, 100 * body.common(shell).Volume / shell.Volume,
             "doorlopend en vrij" if body.common(bore).Volume < 1e-3 else "NIET VRIJ"))
