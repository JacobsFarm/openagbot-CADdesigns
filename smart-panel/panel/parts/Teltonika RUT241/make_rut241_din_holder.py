# DIN-rail houder voor de Teltonika RUT241 / RUT240 (zelfde kast), in 2 printdelen: base (clip + bodem) en cover.
#
# De router hangt plat tegen het paneel: antennes naar boven, LAN / WAN / voeding naar beneden.
# De ONDERKANT van de router (met het label) wijst naar voren. Daardoor zitten de leds en de lipjes van de
# RJ45-stekkers aan de voorkant en de stekkers zelf erachter.
# Alle leds zitten op het poortenpaneel en schijnen dus naar beneden. Aan de cover zit daarom een spiegelvlak van
# 45 graden dat de power-led, 2G/3G/4G en de signaalsterkte naar voren spiegelt (beplakken met spiegelfolie).
#
# Assen (gelijk aan de andere clips):
#   x = dwars op de rail, +x is BOVEN op het paneel (vaste haak boven, veer en trekkerlip onder)
#   y = van de rail af (bovenkant clipprofiel y = 8)
#   z = langs de rail (0 .. WIDTH), naar rechts als je voor het paneel staat
# Routerassen uit de STEP (xr, yr, zr) -> houder: x = -xr, y = FLOOR_TOP + 25 - zr, z = WIDTH/2 - yr
#
# Draaien (vanuit deze map):
#   "C:/Program Files/FreeCAD 1.1/bin/FreeCADCmd.exe" -c "exec(open(r'make_rut241_din_holder.py').read())"

import os
import FreeCAD as App
import Part
import Mesh

V = App.Vector

# --- Router (gemeten aan Teltonika RUT240.step) ---
R_LEN = 75.0            # Antennepaneel tot poortenpaneel (x)
R_WID = 83.0            # Langs de rail (z)
R_H = 25.0              # Dikte (y)

# --- Houder ---
CLEAR = 0.4             # Speling per kant rond de router
FLOOR_T = 6.0           # Bodem bovenop het clipprofiel; zo blijven de insertgaten boven de veerspleten (y = 5)
WALL = 2.5              # Voorplaat, zijwanden en randjes
PRELOAD = 0.2           # De cover klemt de router zoveel voor
LIP_PORT = 2.5          # Hoogte randje base aan de poortkant (poorten beginnen 4 mm boven de bodem)
LIP_ANT = 5.0           # Hoogte randje base aan de antennekant (antennemoeren beginnen ca. 8 mm boven de bodem)
BOLT_X = 23.0           # Bouten dwars op de rail (+-), gelijk aan de andere clips
INSERT_D = 5.8          # M4 heat insert (standaard, zie AGENTS.md)
INSERT_DEPTH = 9.0
BOLT_D = 4.5            # Doorgaand gat voor M4 in de cover
HEAD_D = 7.8            # Boring voor de M4 inbuskop (Ø7)
LEDGE = 9.0             # Materiaal onder de boutkop: M4x16 -> 7 mm in de insert
BOLT_OUT = 5.9          # Bout hart, buiten de zijkant van de router
EDGE = 5.75             # Bout hart tot de buitenkant

# --- Veer: over de hele breedte doorlopend, maar met vensters in de veerbladen anders is hij te stijf ---
BLADES = 4              # Aantal stukken veerblad
BLADE_W = 12.0          # Breedte per stuk (samen 48 mm, vergelijkbaar met de clips van 40 tot 53 mm)
PULL_LEN = 17.0         # Trekkerlip steekt zoveel onder de veerlip uit
PULL_T = 3.0

# --- Spiegel (in routerassen) ---
M_SUM = 51.0            # Spiegelvlak: xr + zr = M_SUM (45 graden)
M_T = 2.8               # Dikte van de plaat, gemeten langs xr
M_Y = (-36.0, -3.5)     # Vrije breedte: van naast de power-led tot voorbij de laatste signaal-led
M_SPLIT = -25.8         # Vanaf hier richting power mag de plaat niet voorbij M_ZP komen (voedingsstekker)
M_Z = 12.5
M_ZP = 9.0              # Voedingsconnector begint op zr = 10
CHEEK = 2.5

FLOOR_TOP = 8.0 + FLOOR_T
WIDTH = R_WID + 2 * (BOLT_OUT + EDGE)
ZC = WIDTH / 2
XI = R_LEN / 2 + CLEAR
XO = XI + WALL
Y_IN = FLOOR_TOP + R_H          # Binnenkant voorplaat
Y_OUT = Y_IN + WALL
BOLT_Z = [ZC - R_WID / 2 - BOLT_OUT, ZC + R_WID / 2 + BOLT_OUT]

here = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl_y(x, z, d, y0, y1):
    return Part.makeCylinder(d / 2, y1 - y0, V(x, y0, z), V(0, 1, 0))


def prism(pts, vec):
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(vec)


def to_holder(s):
    s = s.copy()
    s.transformShape(App.Matrix(-1, 0, 0, 0,   0, 0, -1, FLOOR_TOP + R_H,   0, -1, 0, ZC,   0, 0, 0, 1))
    return s


def rbox(xr0, xr1, yr0, yr1, zr0, zr1):
    return to_holder(box(xr0, xr1, yr0, yr1, zr0, zr1))


def rounded_window(x0, x1, z0, z1, r, y0, y1):
    b = box(x0, x1, y0, y1, z0, z1)
    return b.makeFillet(r, [e for e in b.Edges if abs(e.BoundBox.YLength - (y1 - y0)) < 1e-6])


# ================= BASE =================
src = Part.Shape()
src.read(os.path.join(here, "..", "Din rail clip", "dins_clip_m4_insert.step"))
profile = [f for f in src.Faces
           if f.Surface.__class__.__name__ == "Plane"
           and abs(f.BoundBox.ZMin) < 1e-6 and abs(f.BoundBox.ZMax) < 1e-6]
assert len(profile) == 1, "profielvlak op z = 0 niet gevonden"
base = profile[0].extrude(V(0, 0, WIDTH))

# Bodem en randjes boven en onder
base = base.fuse([box(-XO, XO, 7.5, FLOOR_TOP, 0, WIDTH),
                  box(-XO, -XI, FLOOR_TOP - 0.5, FLOOR_TOP + LIP_PORT, 0, WIDTH),
                  box(XI, XO, FLOOR_TOP - 0.5, FLOOR_TOP + LIP_ANT, 0, WIDTH)])
# Randjes weg onder de boutblokken van de cover, en bij het lipje van de voedingsstekker (yr = -30)
for z0, z1 in ((-1, ZC - R_WID / 2 + 4), (ZC + R_WID / 2 - 4, WIDTH + 1)):
    base = base.cut(box(-XO - 1, XO + 1, FLOOR_TOP, FLOOR_TOP + 10, z0, z1))
base = base.cut(box(-XO - 1, -XI + 0.01, FLOOR_TOP, FLOOR_TOP + 10, ZC + 30 - 8, WIDTH))

# Trekkerlip aan de veerlip (45 graden schuin, dus printbaar zonder support)
pull = prism([V(-28, -7.0, ZC - 27), V(-28.0 - PULL_LEN - 2, -7.0, ZC - 8),
              V(-28.0 - PULL_LEN - 2, -7.0, ZC + 8), V(-28, -7.0, ZC + 27)], V(0, PULL_T, 0))
pull = pull.cut(cyl_y(-40.5, ZC, 7.0, -10, 0))
base = base.fuse(pull)

# Vensters in de twee veerbladen; de lip, de haak en de vaste kern lopen door
pitch = (WIDTH - BLADE_W) / (BLADES - 1)
for i in range(BLADES - 1):
    z0 = i * pitch + BLADE_W
    dz = V(0, 0, pitch - BLADE_W)
    base = base.cut(prism([V(-18.6, -1.6, z0), V(-16.9, -1.6, z0), V(-16.9, 3.6, z0), V(-18.6, 3.6, z0)], dz))
    base = base.cut(prism([V(-28.6, -2.9, z0), V(-25.45, -2.9, z0), V(-27.2, 3.5, z0), V(-28.95, 3.5, z0)], dz))

for x in (-BOLT_X, BOLT_X):
    for z in BOLT_Z:
        base = base.cut(cyl_y(x, z, INSERT_D, FLOOR_TOP - INSERT_DEPTH, FLOOR_TOP + 1))
base = base.removeSplitter()

# ================= COVER =================
y_low = FLOOR_TOP + PRELOAD
cover = box(-XO, XO, Y_IN, Y_OUT, 0, WIDTH)
cover = cover.makeFillet(4.0, [e for e in cover.Edges if abs(e.BoundBox.YLength - WALL) < 1e-6])
solids = []
for s in (-1, 1):
    zi = ZC + s * (R_WID / 2 + CLEAR)
    zo = zi + s * WALL
    solids.append(box(-XI, XI, y_low, Y_IN + 0.5, min(zi, zo), max(zi, zo)))
    edge = 0 if s < 0 else WIDTH
    for x in (-BOLT_X, BOLT_X):
        t = box(x - 6.0, x + 6.0, y_low, Y_IN + 0.5, min(zi, edge), max(zi, edge))
        outer = [e for e in t.Edges if e.BoundBox.YLength > 10 and abs(e.BoundBox.ZMin - edge) < 1e-6]
        solids.append(t.makeFillet(2.0, outer))
# Randjes aan de antenne- en de poortkant, houden de router en maken de rand stijf
solids.append(box(XI, XO, Y_IN - 2.0, Y_IN + 0.5, ZC - R_WID / 2, ZC + R_WID / 2))
solids.append(box(-XO, -XI, Y_IN - 1.5, Y_IN + 0.5, ZC - R_WID / 2, ZC + R_WID / 2))
cover = cover.fuse(solids)

# Spiegelplaat tussen twee wangen
zo = -WALL


def wedge(y0, y1, s0, s1, ztop, xmin):
    """Strook tussen xr+zr = s0 en s1, zr van -WALL tot ztop, xr vanaf xmin."""
    p = prism([V(s0 - zo, y0, zo), V(s1 - zo, y0, zo), V(s1 - ztop, y0, ztop), V(s0 - ztop, y0, ztop)], V(0, y1 - y0, 0))
    return to_holder(p.common(box(xmin, 100, y0 - 1, y1 + 1, zo, ztop)))


s1 = M_SUM + M_T
cover = cover.fuse([
    wedge(M_Y[0] - 1, M_SPLIT, M_SUM, s1, M_ZP, XI),
    wedge(M_SPLIT, M_Y[1] + 1, M_SUM, s1, M_Z, XI),
    wedge(M_Y[0] - CHEEK, M_Y[0], 0, s1, M_ZP, XI),
    wedge(M_Y[1], M_Y[1] + CHEEK, 0, s1, M_Z, XI)])

# Venster voor het label (wifi-wachtwoord, IMEI) en de warmte, en sleuven in de zijwanden
cover = cover.cut(rounded_window(-25, 25, ZC - 31, ZC + 31, 5.0, Y_IN - 1, Y_OUT + 1))
for x in (-10, 0, 10, -33, 33):
    cover = cover.cut(box(x - 2.5, x + 2.5, FLOOR_TOP + 5, Y_IN - 5, -1, WIDTH + 1))
for x in (-BOLT_X, BOLT_X):
    for z in BOLT_Z:
        cover = cover.cut(cyl_y(x, z, BOLT_D, y_low - 1, Y_OUT + 1))
        cover = cover.cut(cyl_y(x, z, HEAD_D, y_low + LEDGE, Y_OUT + 1))
cover = cover.removeSplitter()

for n, s in (("base", base), ("cover", cover)):
    assert s.isValid() and len(s.Solids) == 1, "%s: geldig %s, %d solids" % (n, s.isValid(), len(s.Solids))

# ================= EXPORT =================
router = Part.Shape()
router.read(os.path.join(here, "Teltonika RUT240.step"))
router = to_holder(router)

rail = box(-13.5, 13.5, -9.5, -8.5, -40, WIDTH + 40).fuse(
    [box(-17.5, -13.5, -3, -2, -40, WIDTH + 40), box(13.5, 17.5, -3, -2, -40, WIDTH + 40),
     box(-13.5, -12.5, -9.5, -2, -40, WIDTH + 40), box(12.5, 13.5, -9.5, -2, -40, WIDTH + 40)]).removeSplitter()

cover_print = cover.copy()      # Voorplaat op het bed
cover_print.rotate(V(0, 0, 0), V(1, 0, 0), -90)
cover_print.translate(V(0, 0, -cover_print.BoundBox.ZMin))


def write_stl(s, name, tol=0.03):
    m = Mesh.Mesh()
    m.addFacets(s.tessellate(tol))
    m.write(os.path.join(here, name))


base.exportStep(os.path.join(here, "rut241_din_base.step"))
cover.exportStep(os.path.join(here, "rut241_din_cover.step"))
write_stl(base, "rut241_din_base.stl")
write_stl(cover_print, "rut241_din_cover.stl")

doc = App.newDocument("rut241_din_holder")
for n, s in (("Base", base), ("Cover", cover), ("Router", router), ("DIN_rail", rail)):
    doc.addObject("Part::Feature", n).Shape = s
doc.recompute()
doc.saveAs(os.path.join(here, "rut241_din_holder.FCStd"))

# ================= CONTROLES =================
for n, s in (("base", base), ("cover", cover_print)):
    b = s.BoundBox
    print("%s: %.1f x %.1f x %.1f mm, %.1f cm3" % (n, b.XLength, b.YLength, b.ZLength, s.Volume / 1000))


def ov(name, a, b):
    print("overlap %-28s %.3f mm3" % (name, a.common(b).Volume))


ov("base / cover", base, cover)
ov("base / rail", base, rail)
for i, r in enumerate(router.Solids):
    ov("base / router deel %d" % i, base, r)
    ov("cover / router deel %d" % i, cover, r)
# Vrije ruimte voor stekkers (routerassen): RJ45 incl. tule, voedingsstekker, antennemoeren
free = {"RJ45 LAN": rbox(38, 90, 2, 16, 8, 21), "RJ45 WAN": rbox(38, 90, 17, 31, 8, 21),
        "voeding": rbox(38, 80, -34.5, -25.8, 9.5, 22.0)}
for n, y in (("SMA aux", 6.5), ("SMA wifi", 28.5), ("SMA main", -27.5)):
    free[n] = to_holder(Part.makeCylinder(7.0, 40, V(-38, y, 10), V(-1, 0, 0)))
for n, s in free.items():
    ov("base / " + n, base, s)
    ov("cover / " + n, cover, s)
# Lichtweg van elke led: omlaag tot de spiegel, dan naar voren
for n, y, z in [("power", -30, 7.7), ("2G", -22.5, 10.2), ("4G", -16, 10.2), ("signaal 1", -12.7, 10.2), ("signaal 5", -4.8, 10.2)]:
    xh = M_SUM - z
    a = to_holder(Part.makeLine(V(37.6, y, z), V(xh - 0.05, y, z)))
    b = to_holder(Part.makeLine(V(xh - 0.05, y, z), V(xh - 0.05, y, -30)))
    print("led %-10s lichtweg %s" % (n, "vrij" if a.common(cover).Length + b.common(cover).Length < 1e-6 else "GEBLOKKEERD"))
# Materiaal rond elk insertgat: ring van 1.8 mm moet helemaal vol zijn, en het gat moet een dichte bodem hebben
for x in (-BOLT_X, BOLT_X):
    for z in BOLT_Z:
        ring = cyl_y(x, z, INSERT_D + 3.6, FLOOR_TOP - INSERT_DEPTH, FLOOR_TOP).cut(
            cyl_y(x, z, INSERT_D, FLOOR_TOP - INSERT_DEPTH - 1, FLOOR_TOP + 1))
        print("insert x %+.0f z %.2f: wand %.1f %% vol" % (x, z, 100 * base.common(ring).Volume / ring.Volume))
# Bout M4x16 op zijn plek: kop op de rand, punt mag de bodem van het insertgat niet raken
BOLT_L = 16.0
tip = y_low + LEDGE - BOLT_L
print("M4x%.0f: %.1f mm in de insert, %.1f mm vrij onder de punt, kop %.1f mm verzonken"
      % (BOLT_L, FLOOR_TOP - tip, tip - (FLOOR_TOP - INSERT_DEPTH), Y_OUT - (y_low + LEDGE) - 4.0))
for x in (-BOLT_X, BOLT_X):
    for z in BOLT_Z:
        bolt = cyl_y(x, z, 4.0, tip, y_low + LEDGE).fuse(cyl_y(x, z, 7.0, y_low + LEDGE, y_low + LEDGE + 4))
        ov("bout x %+.0f z %.1f" % (x, z), bolt, base.fuse(cover))
