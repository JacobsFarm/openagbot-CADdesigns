# DIN-rail clip voor de Linovision 5-poorts gigabit PoE switch (DC12/24/48V ingang).
#
# Maten uit linovision.txt: 2 gaten in de switch, 20 mm hart-op-hart, voor M3. De switch hangt rechtop: de 20 mm
# loopt DWARS op de rail (x, op het paneel verticaal).
#
# Montage: de switch wordt VANAF DE RAILKANT vastgeschroefd. 2x M3 gaan van achteren door de clip de switch in,
# daarna klik je het geheel op de rail. Geen inserts in de clip.
#
# Aanpassing van het clipprofiel (../Din rail clip/dins_clip_m4_insert.step):
# - De twee pootjes (origineel x = +-8.3..12.2, tot y = -8, 6 mm diep in het railkanaal) en de holte ertussen zijn
#   vervangen door een massief middenblok dat maar tot LEG_BOTTOM gaat (1 mm in het kanaal). Daaronder blijft
#   5.5 mm vrij boven de railbodem voor de koppen van de schroeven waarmee de rail vastzit. De pootjes konden niet
#   blijven geleiden: de verzinking voor een kop op x = +-10 snijdt hun buitenkant (x = 12.2) toch weg. De clip
#   wordt zijwaarts op zijn plek gehouden door de haken, net als zonder pootjes.
# - Per gat een doorgaand M3-gat met een verzinking vanaf de railkant. De kop ligt op HEAD_SEAT_Y, boven het
#   vlak van de railflens (y = -2), zodat hij nooit tegen de wand van het railkanaal (|x| = 12.5..13.5) komt.
#   Wat er buiten de verzinking van het oude pootje overblijft (een randje van 0.2 mm) wordt weggesneden.
# - Het gatpatroon ligt HOLE_SHIFT mm naar de veerkant (x = -11 en +9 bij 1 mm): rechts naast het pootje staat een
#   smalle kolom van de vaste haak (x = 12.3); met de verschuiving blijft de verzinking daar 0.3 mm van af. Links is
#   ruimte genoeg (open spleet tot de veerarm op x = -16.7).
# - Haken, veer en ontgrendellip zijn ongewijzigd.
#
# Assen in het resultaat (gelijk aan de andere clips, printorientatie):
#   x = dwars op de rail (60 mm, op het paneel verticaal); de veerkant/ontgrendellip zit op x = -30
#   y = van de rail af (rail-kant onderaan, bovenkant van de clip y = 8 + TOP_EXTRA)
#   z = langs de rail (0 .. WIDTH)
#
# Draaien (vanuit deze map):
#   "C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_linovision_din_clip.py').read())"

import os
import FreeCAD as App
import Part
import Mesh

WIDTH = 32.0        # Langs de rail
TOP_EXTRA = 0.0     # Extra plaat bovenop het profiel (mag tot 10 mm); de schroef wordt dan even veel langer
HOLE_PITCH = 20.0   # Hart-op-hart van de 2 gaten in de switch (linovision.txt), dwars op de rail
HOLE_SHIFT = 1.0    # Gatpatroon naar de veerkant (-x) geschoven, zie boven
HOLE_D = 3.4        # Doorgaand gat voor M3
CBORE_D = 6.0       # Verzinking voor de kop (M3 inbus Ø5.5) en de inbussleutel
HEAD_SEAT_Y = 3.0   # Onderkant van de kop (plafond van de verzinking); 5 mm materiaal tot y = 8
LEG_BOTTOM = -3.0   # Onderkant van het middenblok (originele pootjes -8, railbodem -8.5)
TOP_Y = 8.0 + TOP_EXTRA
NAME = "linovision_din_clip"

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
src = os.path.join(here, "..", "Din rail clip", "dins_clip_m4_insert.step")
shape = Part.Shape()
shape.read(src)

# Profiel = het platte vlak op z = 0 (de clip ligt in printorientatie, profiel in XY)
profile = [f for f in shape.Faces
           if f.Surface.__class__.__name__ == "Plane"
           and abs(f.BoundBox.ZMin) < 1e-6 and abs(f.BoundBox.ZMax) < 1e-6]
assert len(profile) == 1, "profielvlak op z = 0 niet gevonden"
original = profile[0].extrude(App.Vector(0, 0, WIDTH))
body = original

if TOP_EXTRA > 0:
    slab = Part.makeBox(60.0, TOP_EXTRA + 0.5, WIDTH, App.Vector(-30.0, 7.5, 0))
    body = body.fuse(slab)

# Middenblok: de holte tussen de pootjes dichtzetten (x = -9..9, tot in het dak)
body = body.fuse(Part.makeBox(18.0, 3.5 - LEG_BOTTOM + 1.0, WIDTH, App.Vector(-9.0, LEG_BOTTOM - 1.0, 0)))
# Inkorten: alles onder LEG_BOTTOM binnen |x| < 12.6 weg (daar zitten alleen de pootjes)
body = body.cut(Part.makeBox(25.2, 10.0, WIDTH + 2, App.Vector(-12.6, LEG_BOTTOM - 10.0, -1)))

zc = WIDTH / 2
hole_x = [-HOLE_PITCH / 2 - HOLE_SHIFT, HOLE_PITCH / 2 - HOLE_SHIFT]
for x in hole_x:
    body = body.cut(Part.makeCylinder(HOLE_D / 2, TOP_Y - LEG_BOTTOM + 2,
                                      App.Vector(x, LEG_BOTTOM - 1, zc), App.Vector(0, 1, 0)))
    body = body.cut(Part.makeCylinder(CBORE_D / 2, HEAD_SEAT_Y - LEG_BOTTOM + 1,
                                      App.Vector(x, LEG_BOTTOM - 1, zc), App.Vector(0, 1, 0)))
    # Randje buiten de verzinking weg (tot |x| = 12.6, onder y = -1 waar de haakkolom rechts nog ver genoeg weg is)
    x_out = 12.6 if x > 0 else -12.6
    body = body.cut(Part.makeBox(abs(x_out - x), -1.0 - LEG_BOTTOM + 1, CBORE_D,
                                 App.Vector(min(x, x_out), LEG_BOTTOM - 1, zc - CBORE_D / 2)))

body = body.removeSplitter()
assert body.isValid() and len(body.Solids) == 1

body.exportStep(os.path.join(here, NAME + ".step"))
mesh = Mesh.Mesh()
mesh.addFacets(body.tessellate(0.02))
mesh.write(os.path.join(here, NAME + ".stl"))

bb = body.BoundBox
print("%s: %.1f x %.1f x %.1f mm, volume %.2f cm3" % (NAME, bb.XLength, bb.YLength, bb.ZLength, body.Volume / 1000))
print("gaten op x = %.1f en %.1f (hart-op-hart %.1f), z = %.1f" % (hole_x[0], hole_x[1], hole_x[1] - hole_x[0], zc))

# ---- Controles ----
# TS35 x 7.5 rail zoals hij in het originele profiel valt (afgeleid uit de haken): flens y = -3..-2 op
# |x| = 13.5..17.5, kanaalwand |x| = 12.5..13.5 tot y = -9.5, bodem y = -9.5..-8.5.
def rail_solid(L):
    parts = []
    for sx in (-1, 1):
        parts.append(Part.makeBox(4.0, 1.0, L, App.Vector(13.5 if sx > 0 else -17.5, -3.0, 0)))   # flens
        parts.append(Part.makeBox(1.0, 7.5, L, App.Vector(12.5 if sx > 0 else -13.5, -9.5, 0)))   # wand
    parts.append(Part.makeBox(27.0, 1.0, L, App.Vector(-13.5, -9.5, 0)))                          # bodem
    r = parts[0]
    for p in parts[1:]:
        r = r.fuse(p)
    return r.removeSplitter()

rail = rail_solid(WIDTH)
print("overlap rail / origineel profiel: %.3f mm3 (controle van de railpositie)" % original.common(rail).Volume)
print("overlap rail / nieuwe clip:       %.3f mm3" % body.common(rail).Volume)

for x in hole_x:
    # Kop (M3 inbus Ø5.5 x 3) op zijn plek: geen overlap met clip of rail
    head = Part.makeCylinder(5.5 / 2, 3.0, App.Vector(x, HEAD_SEAT_Y - 3.0, zc), App.Vector(0, 1, 0))
    # Vrije toegang voor kop en sleutel vanaf de railkant (clip los van de rail)
    access = Part.makeCylinder(5.5 / 2, HEAD_SEAT_Y - LEG_BOTTOM + 5 - 0.05,
                               App.Vector(x, LEG_BOTTOM - 5, zc), App.Vector(0, 1, 0))
    seat = Part.makeCylinder(5.5 / 2, 0.5, App.Vector(x, HEAD_SEAT_Y, zc), App.Vector(0, 1, 0)).cut(
        Part.makeCylinder(HOLE_D / 2 + 0.01, 0.5, App.Vector(x, HEAD_SEAT_Y, zc), App.Vector(0, 1, 0)))
    print("gat x %+.1f: toegang vanaf railkant %s, kop/rail overlap %.3f mm3, steun onder kop %.0f %%"
          % (x, "vrij" if body.common(access).Volume < 1e-3 else "GEBLOKKEERD",
             head.common(rail).Volume, 100 * body.common(seat).Volume / seat.Volume))

# Geen dunne randjes naast de verzinkingen: in een strook van 0.25 mm buiten de verzinking (aan de buitenkant,
# van LEG_BOTTOM tot 0.6 mm onder de kop, daar sluit het dak aan) mag geen materiaal zitten; anders blijft er een onprintbaar wandje over.
for x in hole_x:
    sx = 1 if x > 0 else -1
    edge = x + sx * CBORE_D / 2
    strip = Part.makeBox(0.25, HEAD_SEAT_Y - LEG_BOTTOM - 0.6, 1.0,
                         App.Vector(edge if sx > 0 else edge - 0.25, LEG_BOTTOM, zc - 0.5))
    print("strook 0.25 mm buiten verzinking x %+.1f: materiaal %.3f mm3 (0 = geen dun randje)"
          % (x, body.common(strip).Volume))
print("materiaal onder de kop: %.1f mm -> M3 x (%.0f + schroefdiepte in de switch)" % (TOP_Y - HEAD_SEAT_Y, TOP_Y - HEAD_SEAT_Y))
